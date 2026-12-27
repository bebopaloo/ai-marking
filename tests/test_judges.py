"""What the judges of class 9S may see."""

import json

import pytest

from marking import judges as judges_of_9s
from marking.classes import NEW, NEW_PRESCRIBED, PRESCRIBED, pupils


def test_the_judge_chooses_between_sixteen_patterns():
    codes = judges_of_9s.pattern_codes()
    assert sorted(codes.values()) == sorted(p.text for p in [*PRESCRIBED, *NEW_PRESCRIBED])
    assert list(codes.values()) != [p.text for p in [*PRESCRIBED, *NEW_PRESCRIBED]]


@pytest.fixture
def judges(tmp_path):
    judges_of_9s.prepare(tmp_path / "jobs")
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
