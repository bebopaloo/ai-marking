import json
import random
from pathlib import Path

import pytest
from pydantic import TypeAdapter
from test_results import ANSWERS, ASSIGNMENT, FIXTURES, build, change, make_run

from marking.contracts import AnswerKey, Assignment, HandBack, Pattern, Pupil, PupilAnswer, Results
from marking.evals import evaluate, leaks_answer, main, render_markdown
from marking.results import build_results, load_runs

KEY = AnswerKey.model_validate_json((FIXTURES / "key.json").read_text())
QUESTIONS = {q.id: q for q in ASSIGNMENT.questions}


def perfect_run(number):
    """A run that says exactly what the plan says, including the planned flags and patterns."""
    run = make_run(number)
    for e in KEY.entries:
        fields = {"marks": e.expected_marks, "theme": e.theme, "error_line": e.error_line}
        if e.expected_flag == "unreadable":
            fields["readable"] = False
        if e.expected_flag == "method_not_in_scheme":
            fields["method_in_scheme"] = False
        if e.expected_flag == "runs_disagree" and number == 2:
            fields["marks"] = e.accepted_marks[0]
        change(run, e.pupil_id, e.question_id, **fields)
    for p in KEY.patterns:
        run[p.pupil_id].summary.pattern = Pattern(text=p.text, question_ids=p.question_ids)
    return run


def report_for(one, two):
    return evaluate(KEY, ANSWERS, [one, two], build(one, two))


def test_a_perfect_run_scores_100_percent():
    report = report_for(perfect_run(1), perfect_run(2))
    for name in ("run_1", "final"):
        system = report["systems"][name]
        assert system["marks"]["exact"]["share"] == 1
        assert system["marks"]["mean_absolute_total_difference"] == 0
        assert system["theme"]["share"] == system["error_line"]["share"] == 1
        assert system["transcription"]["answers"]["share"] == 1
        assert system["leaks"] == []
    assert report["systems"]["run_2"]["marks"]["exact_or_accepted"]["share"] == 1
    assert report["flags"]["planned_same_reason"]["share"] == 1
    assert report["flags"]["extra"] == report["flags"]["wrong_marks_not_checked"] == []
    assert report["patterns"]["planned"][0]["found"]["final"]["shared"]


def test_one_changed_mark_is_found():
    one, two = perfect_run(1), perfect_run(2)
    change(one, "p01", "q2", marks=0)
    change(two, "p01", "q2", marks=0)
    report = report_for(one, two)
    marks = report["systems"]["final"]["marks"]["exact"]
    assert marks["total"] - marks["count"] == 1
    assert [(d["pupil_id"], d["question_id"]) for d in report["disagreements"] if "marks" in d["differs"]][
        0
    ] == ("p01", "q2")
    # Both runs agree, so only the random sample can reach this wrong mark.
    reached = report["flags"]["wrong_marks"] - len(report["flags"]["wrong_marks_not_checked"])
    assert report["flags"]["wrong_marks"] == 1 and reached in (0, 1)
    assert "84 = 2 × 42" in render_markdown(report)


def test_twelve_spoiled_marks_in_the_real_run_are_found():
    data = FIXTURES.parent / "data"
    assignment = Assignment.model_validate_json((data / "assignment.json").read_text())
    key = AnswerKey.model_validate_json((data / "class" / "key.json").read_text())
    pupils = TypeAdapter(list[Pupil]).validate_json((data / "class" / "pupils.json").read_text())
    answers = TypeAdapter(list[PupilAnswer]).validate_json((data / "class" / "answers.json").read_text())
    runs = load_runs(data / "runs")
    planned = {(e.pupil_id, e.question_id): e.expected_marks for e in key.entries}
    given = {(p, a.question_id): a.marks for p, paper in runs[0].items() for a in paper.answers}
    correct = sorted(i for i in planned if given[i] == planned[i])
    spoiled = random.Random(1).sample(correct, 12)
    for pupil, question in spoiled:
        change(runs[0], pupil, question, marks=0 if planned[pupil, question] else 1)
    report = evaluate(key, answers, runs, build_results(assignment, pupils, runs))
    exact = report["systems"]["run_1"]["marks"]["exact"]
    assert exact["count"] == len(correct) - 12
    found = {(d["pupil_id"], d["question_id"]) for d in report["disagreements"] if "marks" in d["differs"]}
    assert found == set(spoiled) | (set(planned) - set(correct))  # with the marker's own mistakes


def test_one_missed_flag_is_found():
    one, two = perfect_run(1), perfect_run(2)
    change(one, "p04", "q7", readable=True)
    change(two, "p04", "q7", readable=True)
    flags = report_for(one, two)["flags"]
    assert flags["planned_caught"]["total"] - flags["planned_caught"]["count"] == 1
    assert {"pupil_id": "p04", "question_id": "q7", "planned": "unreadable", "raised": None} in flags[
        "planned"
    ]


def test_one_leak_is_found():
    one, two = perfect_run(1), perfect_run(2)
    change(one, "p01", "q3", hint="The answer is 5x − 12.")
    systems = report_for(one, two)["systems"]
    for name in ("run_1", "final"):
        assert [(x["question_id"], x["field"]) for x in systems[name]["leaks"]] == [("q3", "hint")]
    assert systems["run_2"]["leaks"] == []


@pytest.mark.parametrize(
    ("question", "text", "lines", "leaks"),
    [
        ("q7", "The new price is £68.", ["£92"], True),
        ("q7", "The new price is £68.", ["80 − 12 = 68"], False),
        ("q7", "Take 15% of £80 away.", [], False),
        ("q4", "So x is 5.", ["x = 6"], True),
        ("q4", "Look at line 4. What is 5x − 2x?", ["x = 6"], False),
        ("q8", "You should find x = 30.", ["x = 60"], True),
        ("q8", "The angles add to 180°.", [], False),
        ("q5", "One share is £36.", ["£24 and £32"], True),
        ("q3", "3 × (−4) gives −12.", ["5x + 12"], False),
    ],
)
def test_answer_leak_rule(question, text, lines, leaks):
    assert leaks_answer(text, QUESTIONS[question], lines) is leaks


def test_symbols_and_spaces_do_not_count_as_reading_errors():
    one, two = perfect_run(1), perfect_run(2)
    change(one, "p01", "q1", transcription=["3x−2=6", "-7 + 6 = -1"])
    assert report_for(one, two)["systems"]["run_1"]["transcription"]["answers"]["share"] == 1


def test_command_line_writes_both_reports(tmp_path):
    runs = [perfect_run(1), perfect_run(2)]
    for number, run in enumerate(runs, 1):
        folder = tmp_path / f"run-{number}"
        folder.mkdir()
        for pupil, paper in run.items():
            (folder / f"{pupil}.json").write_text(paper.model_dump_json())
    (tmp_path / "results.json").write_text(build(*runs).model_dump_json())
    paths = {
        "key": FIXTURES / "key.json",
        "answers": FIXTURES / "answers.json",
        "runs-dir": tmp_path,
        "results": tmp_path / "results.json",
        "out-md": tmp_path / "report.md",
        "out-json": tmp_path / "report.json",
    }
    main([x for name, path in paths.items() for x in (f"--{name}", str(path))])
    assert "synthetic" in (tmp_path / "report.md").read_text()
    assert json.loads((tmp_path / "report.json").read_text())["answers"] == 300


def test_a_paper_that_goes_back_is_not_measured():
    one, two = perfect_run(1), perfect_run(2)
    results = build(one, two)
    assert not any(p.hand_back for p in results.pupils)
    paper = results.pupils[0]
    paper.hand_back = HandBack(reason="The digits look the same.")
    before = evaluate(KEY, ANSWERS, [one, two], build(one, two))
    next(a for a in results.answers if a.pupil_id == paper.pupil.id).suggested_marks = 9
    report = evaluate(KEY, ANSWERS, [one, two], results)
    assert report["handed_back"] == [paper.pupil.id]
    assert report["answers"] == before["answers"] - len(QUESTIONS)
    assert report["flags"]["wrong_marks"] == 0
    assert paper.pupil.id in render_markdown(report).split("## Agreement")[0]


def test_the_long_answers_are_measured_point_by_point():
    root = Path(__file__).parents[1]
    data = root / "data" / "science"
    key = AnswerKey.model_validate_json((data / "key.json").read_bytes())
    answers = TypeAdapter(list[PupilAnswer]).validate_json((data / "answers.json").read_bytes())
    results = Results.model_validate_json((root / "web" / "public" / "data" / "science.json").read_bytes())
    runs = load_runs(data / "runs")
    assert evaluate(key, answers, runs, results)["long"]["wrong_with_no_flag"] == []
    # One point too many in both runs, for two pupils: nobody would see it.
    for pupil in ("p03", "p11"):
        for run in runs:
            marked = next(a for a in run[pupil].answers if a.question_id == "q9")
            marked.awarded.append("E6")
            marked.marks += 1
        next(a for a in results.answers if (a.pupil_id, a.question_id) == (pupil, "q9")).suggested_marks += 1
    long = evaluate(key, answers, runs, results)["long"]
    assert long["wrong_with_no_flag"] == ["p03", "p11"] and long["teacher_checks_all"]
    assert long["systems"]["run_1"]["by_point"]["E6"] == {"right": 27, "extra": 2, "missed": 0}
    assert long["systems"]["run_2"]["exact"]["count"] == 27
