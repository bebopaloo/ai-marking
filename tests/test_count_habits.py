"""The count of a habit across the class: what the counter may see, and how code uses the count."""

import json

import pytest

from marking import classes, habits
from marking import count_habits as count

PUPILS = [f"p{n}" for n in range(6)]


def answers(**numbers):
    """So many answers for each pupil, each with its own place."""
    return [("maths-4", f"q{n}", p) for p, many in numbers.items() for n in range(many)]


def test_the_count_compares_the_pupil_with_the_class():
    mistakes = answers(p0=10, p1=10, p2=10, p3=10, p4=10, p5=10)
    shown = {a for a in mistakes if a[2] == "p0" and int(a[1][1:]) < 6}
    assert count.against_class(shown, mistakes, "p0") == (6, 0)


def test_a_second_pupil_with_the_habit_does_not_hide_the_first():
    mistakes = answers(p0=10, p1=10, p2=10, p3=10, p4=10, p5=10)
    shown = {a for a in mistakes if a[2] in ("p0", "p1") and int(a[1][1:]) < 5}
    assert count.against_class(shown, mistakes, "p0") == (5, 0)
    everybody = {a for a in mistakes if int(a[1][1:]) < 5}
    seen, expected = count.against_class(everybody, mistakes, "p0")
    assert count.surprise(seen, expected) < count.LIMIT  # A habit of the whole class says nothing.


@pytest.mark.parametrize("group", habits.CLASSES)
def test_the_counter_sees_no_pupil_no_name_and_no_key(tmp_path, group):
    made = count.prepare(tmp_path / "jobs", group)
    homeworks = habits.load_homeworks(group)
    folders = sorted((tmp_path / "jobs").glob("set-*"))
    assert len(folders) == made
    seen = []
    for f in folders:
        assert sorted(p.name for p in f.iterdir()) == ["PROMPT.md", "answers.json", "habits.json"]
        text = (f / "answers.json").read_text()
        for p in classes.pupils(habits.CLASSES[group][0]):
            assert p.id not in text and p.name not in text
        for g in json.loads(text):
            assert set(g) == {"homework", "question", "text", "scheme", "answers"}
            for a in g["answers"]:
                assert set(a) == {"answer", "lines", "marks"}
                seen.append(a["answer"])
        assert all(set(h) == {"habit", "title", "text"} for h in json.loads((f / "habits.json").read_text()))
    assert sorted(seen) == sorted(count.answer_codes(homeworks, group))
    assert len(seen) == len(set(seen)) == len(count.read(homeworks))


@pytest.mark.parametrize("group", habits.CLASSES)
def test_every_kept_claim_has_three_confirmed_answers(group):
    shown = count.load_shown(group)
    for pupil, claims in count.check_all(group, habits.load_homeworks(group)).items():
        for n, c in enumerate(claims):
            cited = {(e.subject, e.question_id, pupil) for e in c.habit.evidence}
            assert c.faults or len(cited & shown[pupil, n]) >= habits.MIN_EVIDENCE
