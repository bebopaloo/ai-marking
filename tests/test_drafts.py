"""The build of a homework from its draft, and what the code refuses in a draft."""

import json

import pytest

from marking import classes
from marking.contracts import Theme


class OneProcess:
    """Runs the work here, so that it uses the paths of the desk."""

    def __init__(self, **_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    map = staticmethod(map)


@pytest.mark.parametrize("homework", classes.EVERY)
def test_the_drafts_give_the_saved_homeworks_answers_and_keys(desk, same, monkeypatch, homework):
    drawn = []
    monkeypatch.setattr(classes, "ProcessPoolExecutor", OneProcess)
    monkeypatch.setattr(classes, "draw", drawn.append)
    names = classes.names_in((homework,))
    made = [f"data/{n}/{f}.json" for n in names for f in ("assignment", "answers", "key")]
    made.append("data/pupils-4.json" if homework == classes.NEW else "data/pupils.json")
    for name in made:
        (desk / name).unlink()
    assert classes.main(["build", "--homework", str(homework)]) == 0
    same(*made)
    assert [job[0] for job in drawn] == names


def test_the_drawing_gives_the_images_of_the_app(desk, same, monkeypatch):
    two = classes.pupils()[:2]
    monkeypatch.setattr(classes, "pupils", lambda homework=1: two)
    drawn = []
    monkeypatch.setattr(classes, "ProcessPoolExecutor", OneProcess)
    draw = classes.draw
    monkeypatch.setattr(classes, "draw", drawn.append)
    monkeypatch.setattr(classes, "plan_kinds", lambda drafts, homework: {p.id: {} for p in two})
    monkeypatch.setattr(classes, "build_subject", lambda s, *_: (saved_answers(s), classes_key(s)))
    classes.build(1)
    draw(next(job for job in drawn if job[0] == "french"))
    crops = sorted((desk / "web/public/data/french/crops").iterdir())
    assert [c.name for c in crops] == [f"{p.id}-q{n}.webp" for p in two for n in range(1, 7)]
    same(*(f"web/public/data/french/crops/{c.name}" for c in crops))


def saved_answers(subject):
    rows = json.loads((classes.folder(subject) / "answers.json").read_text())
    return [classes.PupilAnswer.model_validate(r) for r in rows]


def classes_key(subject):
    return classes.AnswerKey.model_validate_json((classes.folder(subject) / "key.json").read_bytes())


def marked_wrong(draft):
    """A wrong answer that shows where the mistake starts."""
    return next(w for texts in draft.answers.values() for w in texts.wrong if "¦" in w.text)


def no_wrong_answers(draft):
    for texts in draft.answers.values():
        texts.wrong.clear()


def no_second_mistakes(draft):
    for texts in draft.answers.values():
        for w in texts.wrong:
            w.second = None


def too_many_marks(draft):
    question = draft.assignment.questions[0]
    question.scheme[0].marks += 9 - question.marks
    question.marks = 9


def repeat_a_code(draft):
    scheme = draft.assignment.questions[0].scheme
    scheme[1].code = scheme[0].code


@pytest.mark.parametrize(
    ("name", "spoil", "words"),
    [
        ("history", lambda d: d.assignment.questions.pop(), "the questions must be q1 to q6"),
        ("history", lambda d: d.answers.pop("q1"), "one entry for each question"),
        ("history", too_many_marks, "9 marks, but it needs 2 to 3"),
        ("history", repeat_a_code, "one point with its own code"),
        ("history", lambda d: setattr(d.assignment.questions[0], "text", "漢"), "cannot print: 漢"),
        ("history", lambda d: setattr(d.assignment.questions[0], "text", "a" * 331), "The most is 330"),
        ("history", lambda d: d.answers["q1"].correct.pop(), "needs 4 different correct answers"),
        ("history", lambda d: d.answers["q1"].correct.append("a " * 131), "too long (262 characters)"),
        ("history", lambda d: d.answers["q1"].correct.append("a ¦b"), "a correct answer has the sign ¦"),
        ("history", lambda d: setattr(marked_wrong(d), "habit", "echo"), "this subject has no such habit"),
        ("history", lambda d: setattr(marked_wrong(d), "text", "no sign"), "wrong number of ¦ signs"),
        ("history", lambda d: setattr(marked_wrong(d), "second", marked_wrong(d).kind), "another kind"),
        ("history", lambda d: setattr(marked_wrong(d), "kind", Theme.BLANK), "do not write blank answers"),
        ("history", no_wrong_answers, "idea: possible in 0 questions, but it needs 6"),
        ("history-2", no_second_mistakes, "0 wrong answers have a second kind of mistake"),
    ],
)
def test_each_rule_of_a_draft(tmp_path, capsys, name, spoil, words):
    draft = classes.load_draft(name)
    spoil(draft)
    file = tmp_path / "draft.json"
    file.write_text(draft.model_dump_json())
    assert classes.main(["check", name, str(file)]) == 1
    assert words in capsys.readouterr().out


def test_the_check_of_a_draft_says_that_it_is_valid_or_damaged(tmp_path, capsys):
    file = tmp_path / "draft.json"
    file.write_text(classes.load_draft("maths-4").model_dump_json())
    assert classes.main(["check", "maths-4", str(file)]) == 0
    assert "The draft is valid." in capsys.readouterr().out
    file.write_text("{}")
    assert classes.main(["check", "maths-4", str(file)]) == 1
    assert "assignment: Field required" in capsys.readouterr().out


def test_the_build_stops_at_a_faulty_draft(desk):
    path = desk / "data/drafts/maths.json"
    draft = classes.load_draft("maths")
    draft.answers["q1"].correct.pop()
    path.write_text(draft.model_dump_json())
    with pytest.raises(ValueError, match="maths: q1: needs 4 different correct answers"):
        classes.build(1)


def test_a_pattern_needs_enough_questions():
    drafts = {s: classes.load_draft(s) for s in classes.SUBJECTS}
    for draft in drafts.values():
        no_wrong_answers(draft)
    with pytest.raises(ValueError, match="too few questions allow"):
        classes.plan_kinds(drafts)
