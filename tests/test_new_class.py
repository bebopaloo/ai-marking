"""The second class: what the judges may see, and when a claim counts."""

import json

import pytest

from marking import habits, new_class
from marking.contracts import KeyEntry, Theme
from marking.ten_subjects import NEW, NEW_PRESCRIBED, PRESCRIBED, pupils

ALWAYS = next(p for p in NEW_PRESCRIBED if p.habit == "always")


def entries(places, habit):
    return {
        p: KeyEntry(pupil_id="c18", question_id=p[1], expected_marks=0, theme=Theme.OTHER, habit=habit)
        for p in places
    }


def test_a_pattern_with_no_name_needs_its_own_examples():
    places = [("maths-4", "q1"), ("history-4", "q2"), ("french-4", "q3")]
    assert habits.matches(ALWAYS, ("", places), entries(places, "always"))
    assert not habits.matches(ALWAYS, ("", places), entries(places, "echo"))
    assert not habits.matches(ALWAYS, ("", places), entries(places, None))
    one = [("maths-4", f"q{n}") for n in range(1, 4)]
    assert not habits.matches(ALWAYS, ("", one), entries(one, "always"))  # It is in all the subjects.


def test_the_judge_chooses_between_sixteen_patterns():
    codes = new_class.pattern_codes()
    assert sorted(codes.values()) == sorted(p.text for p in [*PRESCRIBED, *NEW_PRESCRIBED])
    assert list(codes.values()) != [p.text for p in [*PRESCRIBED, *NEW_PRESCRIBED]]


def test_the_two_classes_have_their_own_codes():
    assert set(habits.codes(NEW)) == {p.id for p in pupils(NEW)}
    assert habits.codes()["c01"] == "r474"  # The saved records of the first class use these codes.


@pytest.fixture
def judges(tmp_path):
    if not (habits.DATA / "habits" / "new-1" / "c13.json").exists():
        pytest.skip("no search of the second class is saved")
    new_class.prepare(tmp_path / "jobs")
    return tmp_path / "jobs"


def test_the_judges_do_not_see_the_pupil_or_the_plan(judges):
    words = json.loads((judges / "words" / "claims.json").read_text())
    assert all(set(c) == {"claim", "title", "text"} for c in words)
    text = "".join(p.read_text() for p in judges.rglob("*.json"))
    assert not any(p.name in text or f'"{p.id}"' in text for p in pupils(NEW))
    evidence = [c for p in judges.glob("set-*/claims.json") for c in json.loads(p.read_text())]
    assert sorted(c["claim"] for c in evidence) == sorted(c["claim"] for c in words)
    shown = {k for c in evidence for a in c["answers"] for k in a}
    assert shown == {"subject", "question_id", "question", "scheme", "lines"}
