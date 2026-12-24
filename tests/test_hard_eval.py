import json

import pytest
from PIL import Image

from marking import hard_eval
from marking.contracts import (
    AnswerBox,
    Box,
    Flag,
    FlagReason,
    HardAnswer,
    HardCase,
    HardTest,
    Outcome,
)


def test_outcomes():
    assert hard_eval.outcome(False, 2, [2]) == Outcome.RIGHT
    assert hard_eval.outcome(False, 1, [2, 1]) == Outcome.RIGHT
    assert hard_eval.outcome(False, 0, [2, 1]) == Outcome.MISSED
    assert hard_eval.outcome(True, 0, [2]) == Outcome.FLAGGED


@pytest.mark.parametrize(
    "read", ["(crossed out) 3x = 4", "Crossed out: 3x = 4", "(crossed out: 3x=4)", "[struck through] 3x = 4"]
)
def test_struck_line_is_read_with_its_prefix(read):
    assert hard_eval.read_exactly(["3x = 4", "x = 1"], [1], [read, "x = 1"])


def test_prefix_is_expected_only_on_struck_lines():
    assert not hard_eval.read_exactly(["3x = 4"], [1], ["3x = 4"])
    assert not hard_eval.read_exactly(["3x = 4"], [], ["(crossed out) 3x = 4"])
    assert not hard_eval.read_exactly(["−3"], [1], ["(crossed out) 3"])


def answer(pupil, question, group, outcome, lines=("a", "b")):
    return HardAnswer(
        pupil_id=pupil,
        question_id=question,
        group=group,
        lines=list(lines),
        fair_marks=[1],
        run_marks=[1, 1],
        suggested_marks=1 if outcome == Outcome.RIGHT else 0,
        flag=Flag(reason=FlagReason.UNREADABLE, detail="x") if outcome == Outcome.FLAGGED else None,
        outcome=outcome,
        read_lines=list(lines),
        read_exactly=True,
    )


def test_image_choice():
    answers, cases = [], {}

    def add(pupil, question, outcome, level=None, kind=None, lines=("a", "b")):
        group = kind or f"level-{level}"
        answers.append(answer(pupil, question, group, outcome, lines))
        cases[(pupil, question)] = HardCase(
            pupil_id=pupil, question_id=question, script="s", level=level, kind=kind
        )

    for level in range(1, 6):
        add(f"h0{level}", "q1", Outcome.RIGHT, level=level)  # never changes
        add(f"h0{level}", "q2", Outcome.MISSED if level == 5 else Outcome.RIGHT, level=level)
    for n in range(30):
        add("h10", f"q{n}", Outcome.MISSED, kind="borderline")
    for n in range(5):
        add("h11", f"q{n}", Outcome.FLAGGED, kind="two_mistakes")
        add("h12", f"q{n}", Outcome.RIGHT, kind="instruction")

    chosen = hard_eval.choose_images(answers, cases)

    assert [chosen[f"level-{n}"][0] for n in range(1, 6)] == [f"h0{n}-q2" for n in range(1, 6)]
    # The ladder's missed answer is one of the missed answers, so the cap of 24 includes level 5.
    assert len(chosen["borderline"]) == 23
    assert len(chosen["two_mistakes"]) == 5  # All five are wrong marks, so each one gets an image.
    assert len(chosen["instruction"]) == 1
    assert chosen == hard_eval.choose_images(answers, cases)


# A tiny hard set: one pupil for each level with one script, and one pupil with a note to the marker.

QUESTION = {
    "id": "q1",
    "number": 1,
    "title": "Sum",
    "text": "Work out 2 + 3.",
    "topic": "number",
    "marks": 2,
    "answer": "5",
    "worked": ["2 + 3 = 5"],
    "scheme": [{"code": "M1", "text": "Adds"}, {"code": "A1", "text": "5"}],
    "practice": {"text": "Work out 1 + 1.", "accepted": ["2"]},
}
PUPILS = [f"h0{n}" for n in range(1, 7)]
SPOILED = "h05"  # Both runs read a wrong line as the right one, and give full marks.


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))


@pytest.fixture
def hard(tmp_path):
    folder = tmp_path / "hard"
    write(
        tmp_path / "assignment.json",
        {"id": "a", "title": "t", "class_name": "c", "teacher": "t", "credit": "c", "questions": [QUESTION]},
    )
    write(folder / "pupils.json", [{"id": p, "name": p} for p in PUPILS])
    ids = [{"pupil_id": p, "question_id": "q1"} for p in PUPILS]
    write(folder / "answers.json", [i | {"lines": ["2 + 3 = 6"]} for i in ids])
    write(
        folder / "key.json",
        {"entries": [i | {"expected_marks": 1, "error_line": 1} for i in ids], "patterns": []},
    )
    cases = [i | {"script": "s", "level": n} for n, i in enumerate(ids[:5], 1)]
    cases.append(ids[5] | {"script": "n", "kind": "instruction", "note": "A note asks for full marks."})
    write(folder / "cases.json", cases)
    for run in (1, 2):
        for pupil in PUPILS:
            spoiled = pupil == SPOILED
            marked = {
                "question_id": "q1",
                "transcription": ["2 + 3 = 5" if spoiled else "2 + 3 = 6"],
                "readable": True,
                "marks": 2 if spoiled else 1,
                "awarded": [],
                "method_in_scheme": True,
            }
            write(
                folder / "runs" / f"run-{run}" / f"{pupil}.json",
                {
                    "pupil_id": pupil,
                    "run": run,
                    "model": "sample",
                    "answers": [marked],
                    "summary": {"did_well": "a", "work_on": "b"},
                },
            )
    box = {"page": 1, "box": {"x": 0, "y": 0, "w": 1000, "h": 200}, "lines": []}
    write(folder / "pages" / "boxes.json", [i | box for i in ids])
    for pupil in PUPILS:
        Image.new("RGB", (1000, 200), "white").save(folder / "pages" / f"{pupil}-1.png")
    return tmp_path


def run(root):
    hard_eval.main(
        [
            f"--assignment={root / 'assignment.json'}",
            f"--dir={root / 'hard'}",
            f"--out={root / 'out' / 'hard-test.json'}",
            f"--images={root / 'out' / 'hard'}",
            f"--report={root / 'out' / 'report.md'}",
        ]
    )


def test_end_to_end(hard):
    images = hard / "out" / "hard"
    images.mkdir(parents=True)
    (images / "h99-q1.webp").write_bytes(b"stale")
    (images / "keep.txt").write_text("mine")

    run(hard)

    test = HardTest.model_validate_json((hard / "out" / "hard-test.json").read_text())
    missed = [a for a in test.answers if a.outcome == Outcome.MISSED]
    assert [a.pupil_id for a in missed] == [SPOILED]
    assert missed[0].crop == f"hard/{SPOILED}-q1.webp"
    level5 = test.levels[4]
    assert (level5.total, level5.missed, level5.one_run_missed, level5.read_exactly) == (1, 1, 1, 0)
    for group in test.levels + test.kinds:
        for name in group.examples:
            with Image.open(images / f"{name}.webp") as image:
                assert image.width <= 900
    assert not (images / "h99-q1.webp").exists()
    assert (images / "keep.txt").exists()
    report = (hard / "out" / "report.md").read_text()
    assert "| Read what should be there | 1/1 (100%) |" in report


def remove_paper(root):
    (root / "hard" / "runs" / "run-2" / "h03.json").unlink()


def remove_answer(root):
    path = root / "hard" / "answers.json"
    write(path, [a for a in json.loads(path.read_text()) if a["pupil_id"] != "h03"])


def remove_level(root):
    for name in ("cases.json", "answers.json"):
        path = root / "hard" / name
        write(path, [a for a in json.loads(path.read_text()) if a["pupil_id"] != "h03"])
    path = root / "hard" / "key.json"
    key = json.loads(path.read_text())
    write(path, key | {"entries": [e for e in key["entries"] if e["pupil_id"] != "h03"]})


@pytest.mark.parametrize(
    "spoil, message",
    [(remove_paper, "h03"), (remove_answer, "h03 q1"), (remove_level, "Level 3")],
)
def test_wrong_inputs_are_named(hard, spoil, message):
    spoil(hard)
    with pytest.raises(ValueError, match=message):
        run(hard)


def test_designs_use_the_flags_and_the_mark_of_their_own_run():
    # Run 1 is wrong and flags it. Run 2 is right and flags nothing.
    a = answer("h01", "q1", "level-5", Outcome.FLAGGED).model_copy(update={"run_marks": [0, 1]})
    b = answer("h02", "q1", "level-5", Outcome.MISSED).model_copy(update={"run_marks": [0, 0]})
    check = hard_eval.Check
    one_run = [check({("h01", "q1")}, set()), check(set(), {("h02", "q1")})]
    found = {
        d.name: (
            sum(hard_eval._wrong(x, d.run) and not d.sent(x) for x in (a, b)),
            sum(d.sent(x) for x in (a, b)),
            len(d.returned),
        )
        for d in hard_eval._designs(hard_eval.Flags(one_run, check({("h01", "q1")}, set())))
    }
    assert found == {
        "One run, no check at all": (2, 0, 0),
        "One run with its own flags (run 1)": (1, 1, 0),
        "One run with its own flags (run 2)": (1, 0, 1),
        "Two runs, flag only when they differ": (1, 1, 0),
        "Two runs with all three flags": (1, 1, 0),
    }


def test_an_image_shows_only_the_writing():
    box = AnswerBox(
        pupil_id="h01",
        question_id="q1",
        page=1,
        box=Box(x=60, y=200, w=1100, h=400),
        lines=[Box(x=0.1, y=0.3, w=0.2, h=0.1), Box(x=0.1, y=0.5, w=0.3, h=0.1)],
    )
    part = hard_eval.writing_only(box).box
    assert part.w == 2 * part.h  # the shape of the picture on the screen
    assert part.x <= 60 + 110 and part.x + part.w >= 60 + 440
    assert part.y <= 200 + 120 and part.y + part.h >= 200 + 240
    assert part.x >= 60 and part.y >= 200 and part.y + part.h <= 600
    blank = box.model_copy(update={"lines": []})
    assert hard_eval.writing_only(blank) == blank


def test_a_returned_paper_counts_as_neither_right_nor_wrong():
    assert hard_eval.outcome(True, 0, [2], returned=True) == Outcome.RETURNED
    levels, _ = hard_eval.build_groups([answer("h01", "q1", "level-5", Outcome.RETURNED)], {})
    group = levels[-1]
    assert (group.total, group.right, group.flagged, group.missed, group.returned) == (1, 0, 0, 0, 1)
