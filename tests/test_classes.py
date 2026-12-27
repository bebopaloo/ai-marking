"""The two classes: the plan of their patterns, and their homework."""

from collections import Counter

import pytest

from marking import classes
from marking.hand import make_hand


@pytest.fixture(scope="module", params=classes.EVERY)
def homework(request):
    return request.param


@pytest.fixture(scope="module")
def drafts(homework):
    return {s: classes.load_draft(classes.name_of(s, homework)) for s in classes.SUBJECTS}


@pytest.fixture(scope="module")
def planned(drafts, homework):
    return classes.plan_kinds(drafts, homework)


def test_every_draft_is_valid(drafts, homework):
    faults = {s: classes.draft_faults(d, classes.name_of(s, homework)) for s, d in drafts.items()}
    assert faults == {s: [] for s in classes.SUBJECTS}


def test_a_homework_has_a_name():
    assert classes.name_of("french") == "french" and classes.name_of("french", 3) == "french-3"
    assert classes.split_name("religious-studies-2") == ("religious-studies", 2)
    assert classes.split_name("religious-studies") == ("religious-studies", 1)


def test_the_harder_homeworks_hold_answers_with_two_mistakes():
    for name in classes.names_in((2, 3)):
        entries = classes.key_of(name).values()
        assert any(e.second for e in entries)
        assert all(e.theme and e.second != e.theme for e in entries if e.second)
    assert not any(e.second for name in classes.names_in((1,)) for e in classes.key_of(name).values())


def test_the_same_pattern_moves_to_other_questions():
    plans = []
    for n in classes.ROUNDS:
        drafts = {s: classes.load_draft(classes.name_of(s, n)) for s in classes.SUBJECTS}
        plans.append(classes.plan_kinds(drafts, n)["c01"])
    assert plans[0] != plans[1] and plans[1] != plans[2] and plans[0] != plans[2]


def test_a_faulty_draft_is_refused():
    draft = classes.load_draft("history").model_copy(deep=True)
    draft.answers["q1"].wrong[0].awarded = [p.code for p in draft.assignment.questions[0].scheme]
    draft.answers["q2"].correct[0] = "→ no pen for this"
    faults = classes.draft_faults(draft, "history")
    assert any("at least one must be missing" in f for f in faults)
    assert any("cannot write →" in f for f in faults)


def test_each_pattern_has_its_planned_examples(planned, homework):
    for p in classes.prescribed_in(homework):
        places = [slot for slot, kind in planned[p.pupil_id].items() if classes.is_example(p, slot, kind)]
        # An ordinary mistake can be of the same kind, so there can be one or two more.
        assert p.examples <= len(places) <= p.examples + 2
        if len(p.subjects) == len(classes.SUBJECTS):
            assert max(Counter(s for s, _ in places).values()) <= 2, "one homework must not show the pattern"


def test_four_pupils_have_no_pattern(planned, homework):
    others = {p.id for p in classes.pupils(homework)} - {p.pupil_id for p in classes.prescribed_in(homework)}
    assert len(others) == 4
    for pupil in others:
        assert len(set(planned[pupil].values())) >= 4  # Ordinary mistakes of many kinds.


def test_the_key_is_the_plan(planned, homework):
    for subject in classes.SUBJECTS:
        for (pupil, question), entry in classes.key_of(classes.name_of(subject, homework)).items():
            assert (entry.habit or entry.theme) == planned[pupil].get((subject, question))


def test_the_second_class_is_new():
    first, second = ({p.id for p in classes.pupils(n)} for n in (1, classes.NEW))
    assert len(second) == 12 and not first & second
    assert not {p.name for p in classes.pupils()} & {p.name for p in classes.pupils(classes.NEW)}
    assert not {p.what for p in classes.PRESCRIBED} & {p.what for p in classes.NEW_PRESCRIBED}
    unnamed = {p.habit for p in classes.NEW_PRESCRIBED if p.habit}
    assert unnamed == set(classes.HABITS) and not unnamed & {t.code.value for t in classes.THEMES}


def test_the_wrong_line_is_marked_after_the_wrap():
    hand = make_hand("x", 1)
    lines, error = classes.wrap("one\ntwo ¦three\nfour", hand)
    assert (lines, error) == (["one", "two three", "four"], 2)
    long, error = classes.wrap("word " * 30 + "¦wrong " + "word " * 5, hand)
    assert "wrong" in long[error - 1]
    assert classes.wrap("if x:\n  print(x)", hand)[0][1].startswith("    print")


def test_a_pupil_has_one_neatness_and_only_the_rushed_papers_differ():
    assert set(classes.NEATNESS) == {p.id for p in classes.pupils()}
    assert max(classes.NEATNESS.values()) < 5
    assert {name for name, _ in classes.RUSHED} <= set(classes.names_in(classes.ROUNDS))
