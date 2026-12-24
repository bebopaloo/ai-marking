import math
import random
from collections import Counter

import pytest

from marking.contracts import Subject
from marking.strengths import (
    MAIN,
    QUESTIONS,
    Answer,
    Skill,
    World,
    claim_of,
    each_subject,
    make_learners,
    make_year,
    render,
    run_world,
    surprise,
    templates,
    three_full_marks,
    together,
)

M, S = Subject.MATHS, Subject.SCIENCE
LONG, WORDS = Skill.LONG, Skill.WORDS
ONE = range(1)


def answers(long, other):
    """One homework. The class misses half of the full marks on every question."""
    return [
        [Answer(bool(x), 0.5, frozenset({LONG})) for x in long]
        + [Answer(bool(x), 0.5, frozenset()) for x in other]
    ]


def test_both_subjects_have_each_kind_of_question():
    for skill in Skill:
        for subject in Subject:
            tagged = [skill in skills for _, skills in templates(subject)]
            assert sum(tagged) == len(QUESTIONS[skill][subject]) >= 3 and not all(tagged)


def test_a_year_group_has_the_planned_pupils():
    learners = make_learners(random.Random(1))
    assert len(learners) == 300
    assert Counter(p.strength for p in learners if p.true_skill()) == {"weak": 50, "medium": 50, "strong": 50}
    assert Counter(p.subjects for p in learners if len(p.subjects) == 1) == {(M,): 15, (S,): 15}
    assert sum(not p.lasts for p in learners) == 30


def test_a_strong_strength_removes_most_mistakes_on_its_questions_only():
    pupils = [
        p
        for i in range(5)
        for p in make_year(random.Random(i), MAIN)
        if p.lasts and p.true_skill() == LONG and p.strength == "strong"
    ]

    def missed(inside):
        found = [
            a for p in pupils for s in Subject for h in p.record[s] for a in h if (LONG in a.skills) == inside
        ]
        return sum(not a.full for a in found) / sum(a.misses for a in found)

    assert missed(True) < 0.3 and 0.8 < missed(False) < 1.2


def test_surprise_is_the_exact_chance():
    assert surprise(3, [0.5] * 3) == pytest.approx(-math.log(1 / 8))
    assert surprise(2, [0.5] * 3) == pytest.approx(-math.log(4 / 8))
    assert surprise(1, [0.5] * 3) == 0  # Fewer than the class.


def test_a_strength_is_against_the_other_questions_of_the_pupil():
    special = {s: answers([1, 1, 1, 1], [0, 0, 0, 0]) for s in Subject}
    good_at_all = {s: answers([1, 1, 1, 1], [1, 1, 1, 1]) for s in Subject}
    assert three_full_marks(special, ONE, LONG) == three_full_marks(good_at_all, ONE, LONG) == 8
    for rule in (together, each_subject):
        assert rule(special, ONE, LONG) > rule(good_at_all, ONE, LONG)


def test_one_subject_is_not_enough():
    one = {M: answers([1, 1, 1, 1], [0, 0]), S: answers([0, 0, 0, 0], [0, 0])}
    assert three_full_marks(one, ONE, LONG) == together(one, ONE, LONG) == each_subject(one, ONE, LONG) == 0
    weak = {M: answers([1, 1, 1, 1], [0, 0]), S: answers([1, 0, 0, 0], [0, 0])}
    assert together(weak, ONE, LONG) >= each_subject(weak, ONE, LONG)
    assert claim_of(each_subject, one, ONE, 0.0) is None


def test_a_run_gives_a_row_for_each_rule_and_size():
    rows = run_world(World("small", read=(1, 4)), groups=2)
    assert len(rows) == 3 * 2
    assert rows == run_world(World("small", read=(1, 4)), groups=2)
    strong = {(r.rule, r.homeworks): r.strong for r in rows}
    assert strong["Class, together", 4] > strong["Class, together", 1]
    assert "Conditions: small" in render(rows, ["none"])
