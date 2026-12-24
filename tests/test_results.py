import json
from pathlib import Path

import pytest
from pydantic import TypeAdapter

from marking.contracts import AnswerBox, Assignment, Box, MarkedPaper, Pupil, PupilAnswer, Results
from marking.results import THEMES, build_results, hand_back, main
from marking.tidy import EXAMPLE

FIXTURES = Path(__file__).parent.parent / "fixtures"
ASSIGNMENT = Assignment.model_validate_json((FIXTURES / "assignment.json").read_text())
PUPILS = TypeAdapter(list[Pupil]).validate_json((FIXTURES / "pupils.json").read_text())
ANSWERS = TypeAdapter(list[PupilAnswer]).validate_json((FIXTURES / "answers.json").read_text())


def make_run(number=1):
    """A plain run: full marks, and each line read as written."""
    lines = {(a.pupil_id, a.question_id): a.lines for a in ANSWERS}
    return {
        p.id: MarkedPaper(
            pupil_id=p.id,
            run=number,
            model="test",
            answers=[
                {
                    "question_id": q.id,
                    "transcription": lines[(p.id, q.id)],
                    "readable": True,
                    "marks": q.marks,
                    "awarded": [s.code for s in q.scheme],
                    "method_in_scheme": True,
                    "went_well": "Clear working.",
                }
                for q in ASSIGNMENT.questions
            ],
            summary={"did_well": "Clear work.", "work_on": "Check each line."},
        )
        for p in PUPILS
    }


def change(run, pupil, question, **fields):
    answer = next(a for a in run[pupil].answers if a.question_id == question)
    for name, value in fields.items():
        setattr(answer, name, value)


def find(results, pupil, question):
    return next(a for a in results.answers if (a.pupil_id, a.question_id) == (pupil, question))


def build(*runs, **kwargs):
    return build_results(ASSIGNMENT, PUPILS, list(runs), **kwargs)


def test_theme_list_is_the_one_in_the_fixture_plus_other():
    fixture = Results.model_validate_json((FIXTURES / "results.json").read_text())
    assert THEMES[:-1] == fixture.themes
    assert THEMES[-1].code == "other"


@pytest.mark.parametrize(
    ("first", "second", "reason", "words"),
    [
        ({}, {"marks": 0, "what_changed": "The sign changed."}, "runs_disagree", "The sign changed"),
        ({}, {"readable": False, "unreadable_note": "A blot on line 2"}, "unreadable", "A blot on line 2"),
        (
            {"method_in_scheme": False, "method_note": "Uses a table"},
            {},
            "method_not_in_scheme",
            "Uses a table",
        ),
        ({"method_in_scheme": False}, {"readable": False, "marks": 0}, "unreadable", "unreadable"),
        ({"method_in_scheme": False}, {"marks": 0}, "method_not_in_scheme", "0 marks"),
    ],
)
def test_flag_reasons_and_their_priority(first, second, reason, words):
    one, two = make_run(1), make_run(2)
    change(one, "p01", "q1", **first)
    change(two, "p01", "q1", **second)
    flag = find(build(one, two), "p01", "q1").flag
    assert flag.reason == reason
    assert words in flag.detail


def test_equal_readable_runs_raise_no_flag():
    assert not any(a.flag for a in build(make_run(1), make_run(2)).answers)


def test_marks_come_from_run_1_and_feedback_falls_back_to_run_2():
    one, two = make_run(1), make_run(2)
    change(one, "p01", "q1", marks=1, went_well=None)
    change(two, "p01", "q1", marks=1, hint="Look at the sign.")
    change(one, "p01", "q2", marks=1, hint="From run 1.")
    change(two, "p01", "q2", marks=2, hint="From run 2.")
    results = build(one, two)
    assert find(results, "p01", "q1").feedback.hint == "Look at the sign."
    assert find(results, "p01", "q2").feedback.hint == "From run 1."
    assert find(results, "p01", "q2").run_marks == [1, 2]
    assert find(results, "p01", "q2").suggested_marks == 1


def test_sample_is_repeatable_unflagged_and_from_different_pupils():
    one, two = make_run(1), make_run(2)
    change(two, "p01", "q1", marks=0)

    def chosen(seed):
        results = build(one, two, seed=seed)
        return (
            [(a.pupil_id, a.question_id, a.sample, a.extra_sample) for a in results.answers if a.sample],
            [(a.pupil_id, a.question_id) for a in results.answers if a.extra_sample],
            results,
        )

    sample, extra, results = chosen(7)
    assert chosen(7)[:2] == (sample, extra)
    assert chosen(8)[:2] != (sample, extra)
    picked = [a for a in results.answers if a.sample or a.extra_sample]
    assert (len(sample), len(extra)) == (3, 2)
    assert len({a.pupil_id for a in picked}) == 5
    assert all(a.flag is None and a.transcription for a in picked)


def test_crops_and_line_boxes_only_when_they_are_safe(tmp_path):
    box = Box(x=0, y=0, w=1, h=0.5)
    boxes = [
        AnswerBox(pupil_id="p01", question_id="q1", page=1, box=box, lines=[box, box]),
        AnswerBox(pupil_id="p01", question_id="q2", page=1, box=box, lines=[box]),
    ]
    results = build(make_run(), boxes=boxes)
    assert find(results, "p01", "q1").crop == "crops/p01-q1.webp"
    assert len(find(results, "p01", "q1").line_boxes) == 2
    assert find(results, "p01", "q2").line_boxes == []
    assert find(results, "p01", "q3").crop is None
    assert find(build(make_run(), boxes=boxes, crops_dir=tmp_path), "p01", "q1").crop is None


def test_a_missing_paper_is_an_error():
    run = make_run()
    del run["p02"]
    with pytest.raises(ValueError, match="p02"):
        build(run)


def test_command_line_writes_a_valid_results_file(tmp_path):
    for number in (1, 2):
        folder = tmp_path / "runs" / f"run-{number}"
        folder.mkdir(parents=True)
        for pupil, paper in make_run(number).items():
            (folder / f"{pupil}.json").write_text(paper.model_dump_json())
    out = tmp_path / "out" / "results.json"
    main(
        [
            *("--assignment", str(FIXTURES / "assignment.json")),
            *("--pupils", str(FIXTURES / "pupils.json")),
            *("--runs-dir", str(tmp_path / "runs")),
            *("--out", str(out)),
        ]
    )
    assert Results.model_validate(json.loads(out.read_text())).meta.runs == 2


def blur(run, pupil, count):
    for answer in run[pupil].answers[:count]:
        answer.readable, answer.unreadable_note = False, "The digits are not clear"


@pytest.mark.parametrize(("first", "second", "suggested"), [(4, 4, False), (0, 5, True), (10, 10, True)])
def test_a_paper_goes_back_when_either_run_cannot_read_half_of_it(first, second, suggested):
    pupil = next(p.id for p in PUPILS if all(a.lines for a in ANSWERS if a.pupil_id == p.id))
    one, two = make_run(1), make_run(2)
    blur(one, pupil, first)
    blur(two, pupil, second)
    results = build(one, two)
    found = {p.pupil.id: p.hand_back for p in results.pupils if p.hand_back}
    assert list(found) == ([pupil] if suggested else [])
    if suggested:
        assert (found[pupil].unreadable, found[pupil].written) == (second, 10)
        assert not any(a.sample or a.extra_sample for a in results.answers if a.pupil_id == pupil)


def test_blank_answers_do_not_count_and_one_smudge_does_not_send_a_short_paper_back():
    paper = make_run(1)["p01"]
    for answer in paper.answers:
        answer.transcription = []
    for answer in paper.answers[:2]:
        answer.transcription = ["7"]
    paper.answers[0].readable = False
    assert hand_back([paper]) is None
    for answer in paper.answers[:5]:
        answer.transcription, answer.readable = ["7"], False
    assert hand_back([paper]).written == 5


def test_the_tidy_example_is_not_a_homework_or_practice_question():
    real = Assignment.model_validate_json((FIXTURES.parent / "data" / "assignment.json").read_text())
    assert EXAMPLE.question not in {t for q in real.questions for t in (q.text, q.practice.text)}
    assert not any(q.answer in EXAMPLE.lines or "speed" in q.text for q in real.questions)
