"""The count of a habit across the class: what the counter may see, and how code uses the count."""

import json

import pytest

from marking import count_habits as count
from marking import habits
from marking.ten_subjects import NEW, pupils

PUPILS = [f"p{n}" for n in range(6)]


def answers(**numbers):
    """So many answers for each pupil, each with its own place."""
    return [("maths-4", f"q{n}", p) for p, many in numbers.items() for n in range(many)]


def test_the_count_ignores_the_names_of_mistakes():
    mistakes = answers(p0=10, p1=10, p2=10, p3=10, p4=10, p5=10)
    shown = {a for a in mistakes if a[2] == "p0" and int(a[1][1:]) < 6}
    seen, expected = count.against_class(shown, mistakes, "p0")
    assert (seen, expected) == (6, 0)
    # The others show it 6 times in 5 pupils. p1 has 10 other mistakes, and the others have 8.8.
    assert count.against_class(shown, mistakes, "p1") == (0, pytest.approx(6 / 5 * (10 + 3) / (8.8 + 3)))


def test_a_second_pupil_with_the_habit_does_not_hide_the_first():
    mistakes = answers(p0=10, p1=10, p2=10, p3=10, p4=10, p5=10)
    shown = {a for a in mistakes if a[2] in ("p0", "p1") and int(a[1][1:]) < 5}
    assert count.against_class(shown, mistakes, "p0")[1] > 0
    assert count.against_class(shown, mistakes, "p0", leave_one=True) == (5, 0)


@pytest.mark.parametrize("search", ["homework-2", "new-1"])
def test_the_counter_sees_no_pupil_no_name_and_no_key(tmp_path, search):
    made = count.prepare(tmp_path / "jobs", search)
    homeworks = habits.load_homeworks(habits.SEARCHES[search])
    folders = sorted((tmp_path / "jobs").glob("set-*"))
    assert len(folders) == made
    seen = []
    for f in folders:
        assert sorted(p.name for p in f.iterdir()) == ["PROMPT.md", "answers.json", "habits.json"]
        text = (f / "answers.json").read_text()
        for p in pupils(NEW if search == "new-1" else 1):
            assert p.id not in text and p.name not in text
        for g in json.loads(text):
            assert set(g) == {"homework", "question", "text", "scheme", "answers"}
            for a in g["answers"]:
                assert set(a) == {"answer", "lines", "marks"}
                seen.append(a["answer"])
        assert all(set(h) == {"habit", "title", "text"} for h in json.loads((f / "habits.json").read_text()))
    assert sorted(seen) == sorted(count.answer_codes(homeworks, search))
    assert len(seen) == len(set(seen)) == len(count.read(homeworks))
