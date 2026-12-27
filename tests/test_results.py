import pytest
from pydantic import TypeAdapter

from marking.classes import EVERY, folder, names_in, pupils
from marking.contracts import (
    AnswerBox,
    Assignment,
    Box,
    MarkedPaper,
    PupilAnswer,
    Tidiness,
)
from marking.results import build_results, load_runs
from marking.tidy import EXAMPLE

ASSIGNMENT = Assignment.model_validate_json((folder("maths") / "assignment.json").read_bytes())
PUPILS = pupils()
ANSWERS = TypeAdapter(list[PupilAnswer]).validate_json((folder("maths") / "answers.json").read_bytes())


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
    change(one, "c01", "q1", **first)
    change(two, "c01", "q1", **second)
    flag = find(build(one, two), "c01", "q1").flag
    assert flag.reason == reason
    assert words in flag.detail


def test_equal_readable_runs_raise_no_flag():
    assert not any(a.flag for a in build(make_run(1), make_run(2)).answers)


def test_marks_come_from_run_1_and_feedback_falls_back_to_run_2():
    one, two = make_run(1), make_run(2)
    change(one, "c01", "q1", marks=1, went_well=None)
    change(two, "c01", "q1", marks=1, hint="Look at the sign.")
    change(one, "c01", "q2", marks=1, hint="From run 1.")
    change(two, "c01", "q2", marks=2, hint="From run 2.")
    results = build(one, two)
    assert find(results, "c01", "q1").feedback.hint == "Look at the sign."
    assert find(results, "c01", "q2").feedback.hint == "From run 1."
    assert find(results, "c01", "q2").run_marks == [1, 2]
    assert find(results, "c01", "q2").suggested_marks == 1


def test_sample_is_repeatable_unflagged_and_from_different_pupils():
    one, two = make_run(1), make_run(2)
    change(two, "c01", "q1", marks=0)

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
        AnswerBox(pupil_id="c01", question_id="q1", page=1, box=box, lines=[box] * len(ANSWERS[0].lines)),
        AnswerBox(pupil_id="c01", question_id="q2", page=1, box=box, lines=[box] * 9),
    ]
    results = build(make_run(), boxes=boxes)
    assert find(results, "c01", "q1").crop == "crops/c01-q1.webp"
    assert len(find(results, "c01", "q1").line_boxes) == len(ANSWERS[0].lines) > 1
    assert find(results, "c01", "q2").line_boxes == []
    assert find(results, "c01", "q3").crop is None
    assert find(build(make_run(), boxes=boxes, crops_dir=tmp_path), "c01", "q1").crop is None


def test_a_missing_paper_is_an_error():
    run = make_run()
    del run["c02"]
    with pytest.raises(ValueError, match="c02"):
        build(run)


def test_runs_that_the_app_cannot_use_are_an_error(tmp_path):
    with pytest.raises(ValueError, match="no marking runs"):
        build()
    with pytest.raises(ValueError, match="No run folders"):
        load_runs(tmp_path)
    short, high = make_run(), make_run()
    short["c01"].answers.pop()
    with pytest.raises(ValueError, match="Run 1 has no answer for c01 q6"):
        build(short)
    change(high, "c01", "q1", marks=9)
    with pytest.raises(ValueError, match="Run 1 gives 9 marks to c01 q1"):
        build(high)


def test_a_messy_paper_is_suggested_for_a_rewrite_and_gives_no_sample():
    check = [
        Tidiness(
            pupil_id=p.id,
            model="test",
            level="very_messy" if p.id == "c01" else "messy",
            reason="The digits look the same.",
        )
        for p in PUPILS
    ]
    results = build(make_run(1), make_run(2), tidiness=check)
    assert {p.pupil.id: p.hand_back.reason for p in results.pupils if p.hand_back} == {
        "c01": "The digits look the same."
    }
    assert not any((a.sample or a.extra_sample) and a.pupil_id == "c01" for a in results.answers)
    assert sum(a.sample for a in results.answers) == 3


def test_the_tidy_example_is_not_a_homework_or_practice_question():
    for name in names_in(EVERY):
        real = Assignment.model_validate_json((folder(name) / "assignment.json").read_bytes())
        assert EXAMPLE.question not in {t for q in real.questions for t in (q.text, q.practice.text)}
