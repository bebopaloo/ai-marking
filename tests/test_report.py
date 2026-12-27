"""When a claim counts as planned, and when the work supports it."""

import pytest

from marking import report
from marking.classes import NEW_PRESCRIBED, PRESCRIBED
from marking.contracts import KeyEntry, Theme
from marking.habits import Habit

SLIP, SIGN = PRESCRIBED[0], PRESCRIBED[7]
ALWAYS = next(p for p in NEW_PRESCRIBED if p.habit == "always")
WIDE = [("maths", "q1"), ("history", "q2"), ("french", "q3"), ("biology", "q4")]
ONE = [("maths", f"q{n}") for n in range(1, 5)]


def key(places, kind, habit=None):
    return {
        p: KeyEntry(pupil_id="c01", question_id=p[1], expected_marks=0, theme=kind, habit=habit)
        for p in places
    }


def claim(places, *mistakes):
    return Habit.model_construct(
        title="", text="", try_next="", mistakes=list(mistakes),
        evidence=[report_place(s, q) for s, q in places],
    )  # fmt: skip


def report_place(subject, question):
    cited = Habit.model_fields["evidence"].annotation.__args__[0]
    return cited(subject=subject, question_id=question, note="")


def test_a_claim_must_rest_on_planned_examples():
    assert report.matches(SLIP, claim(WIDE), key(WIDE, Theme.SLIP))
    assert not report.matches(SLIP, claim(WIDE), key(WIDE, Theme.IDEA))
    half = key(WIDE[:2], Theme.SLIP) | key(WIDE[2:], Theme.IDEA)
    assert not report.matches(SLIP, claim(WIDE), half)


def test_the_place_of_a_pattern_must_be_right():
    assert not report.matches(SLIP, claim(ONE), key(ONE, Theme.SLIP))  # It is in all the subjects.
    assert report.matches(SIGN, claim(ONE), key(ONE, Theme.SIGN))
    wide = [*ONE, ("physics", "q1")]
    assert not report.matches(SIGN, claim(wide), key(wide, Theme.SIGN))


def test_a_pattern_with_no_name_needs_its_own_examples():
    assert report.matches(ALWAYS, claim(WIDE), key(WIDE, Theme.OTHER, "always"))
    assert not report.matches(ALWAYS, claim(WIDE), key(WIDE, Theme.OTHER, "echo"))
    assert not report.matches(ALWAYS, claim(WIDE), key(WIDE, Theme.OTHER))


def test_the_work_can_support_a_claim_that_nobody_planned():
    assert report.is_supported(claim(WIDE, Theme.VAGUE), key(WIDE, Theme.VAGUE))
    three = key(WIDE[:3], Theme.VAGUE) | key(WIDE[3:], Theme.IDEA)
    assert report.is_supported(claim(WIDE, Theme.VAGUE), three)
    two = key(WIDE[:2], Theme.VAGUE) | key(WIDE[2:], Theme.IDEA)
    assert not report.is_supported(claim(WIDE, Theme.VAGUE), two)


@pytest.fixture(scope="module", params=["9T", "9S"])
def scored(request):
    return request.param, report.score(request.param)


def test_the_saved_run_passes_the_rules_of_the_plan(scored):
    group, r = scored
    marks = r["marks"]
    assert marks["agree"] >= 0.9 * marks["answers"]
    assert marks["wrong_with_no_flag"] <= 0.02 * marks["answers"]
    assert len(r["patterns_found"]) >= 7
    assert r["claims"] - r["claims_with_support"] <= 1
    back = set(map(tuple, r["sent_back"]))
    assert set(r["rushed"]) <= back and len(back - set(r["rushed"])) <= 2


def test_the_app_gets_no_plan(scored):
    group, _ = scored
    text = (report.APP / f"class-{group}.json").read_text().lower()
    # The names of fields: a pupil's feedback may hold the plain word "supported".
    assert not any(f'"{name}"' in text for name in ("planned", "supported", "expected_marks"))
