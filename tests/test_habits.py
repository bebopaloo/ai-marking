"""The three ways to find a habit, and their score."""

from collections import Counter

import pytest

from marking import habits
from marking.contracts import KeyEntry, Theme
from marking.ten_subjects import PRESCRIBED, SUBJECTS, pupils

SLIP, SIGN = PRESCRIBED[0], PRESCRIBED[7]


def key(places, kind):
    return {p: KeyEntry(pupil_id="c01", question_id=p[1], expected_marks=0, theme=kind) for p in places}


def counts(pupil_slips: int, other_slips: int):
    out = {p.id: {s: Counter() for s in SUBJECTS} for p in pupils()}
    for p, by_subject in out.items():
        for n, s in enumerate(SUBJECTS):
            by_subject[s][Theme.IDEA] = 1
            by_subject[s][Theme.SLIP] = int(n < (pupil_slips if p == "c01" else other_slips))
    return out


def test_the_class_decides_if_a_habit_stands_out():
    seen, expected = habits.against_class(counts(9, 2), "c01", {Theme.SLIP}, list(SUBJECTS))
    assert (seen, expected) == (9, 2)
    assert habits.surprise(seen, expected) > habits.LIMIT
    seen, expected = habits.against_class(counts(9, 8), "c01", {Theme.SLIP}, list(SUBJECTS))
    assert habits.surprise(seen, expected) < habits.LIMIT  # Everybody does it, so it says nothing.


def test_a_claim_must_rest_on_planned_examples():
    places = [("maths", "q1"), ("history", "q2"), ("french", "q3"), ("biology", "q4")]
    assert habits.matches(SLIP, ("", places), key(places, Theme.SLIP))
    assert not habits.matches(SLIP, ("", places), key(places, Theme.IDEA))
    half = key(places[:2], Theme.SLIP) | key(places[2:], Theme.IDEA)
    assert not habits.matches(SLIP, ("", places), half)


def test_the_place_of_a_pattern_must_be_right():
    one = [("maths", f"q{n}") for n in range(1, 5)]
    assert not habits.matches(SLIP, ("", one), key(one, Theme.SLIP))  # It is in all the subjects.
    assert habits.matches(SIGN, ("", one), key(one, Theme.SIGN))
    wide = [*one, ("physics", "q1")]
    assert not habits.matches(SIGN, ("", wide), key(wide, Theme.SIGN))


def test_the_score_counts_the_other_pupils():
    places = [("maths", "q1"), ("history", "q2"), ("french", "q3")]
    keys = {p.id: key(places, Theme.SLIP) for p in pupils()}
    claims = {p.id: [] for p in pupils()} | {
        "c01": [("a", places)],
        "c02": [("b", places)],
        "c10": [("c", places)],
    }
    score = habits.score_way(claims, keys)
    assert (score.found, score.others_with_claim, score.extra) == (["c01"], ["c10"], 1)


@pytest.mark.parametrize("word", ["careless", "lazy", "weak"])
def test_no_claim_about_the_person(word):
    assert habits.LABELS.search(f"The pupil is {word}")


def test_the_instructions_have_a_place_for_the_names():
    assert habits.SKILL.read_text().count("{names}") == 1


def test_the_class_comparison_must_use_every_subject():
    homeworks, records = habits.load_homeworks(), habits.load_records("run-1")
    chosen, everywhere = (habits.check_all(records, homeworks, e) for e in (False, True))
    kept = {p: [c for c in cs if not c.faults] for p, cs in everywhere.items()}
    assert [p for p, cs in chosen.items() if p > "c08" and any(not c.faults for c in cs)] == [
        "c09",
        "c10",
        "c12",
    ]
    assert all(len(kept[p.pupil_id]) == 1 for p in PRESCRIBED)
    assert not any(kept[p] for p in ("c09", "c10", "c11", "c12"))
