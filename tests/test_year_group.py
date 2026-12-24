import random
from collections import Counter

import pytest

from marking.contracts import Subject, Theme
from marking.year_group import (
    HABITS,
    MAIN,
    RULES,
    Learner,
    World,
    claims_of,
    each_subject,
    limit_for,
    make_learners,
    make_year,
    mix,
    real_class,
    render,
    run_world,
    seen_again,
    surprise,
    templates,
    three_answers,
    together,
    usual_of,
)

M, S = Subject.MATHS, Subject.SCIENCE
SLIP = Theme.SLIP


def record(maths, science):
    """The number of slips in each homework."""
    return {M: [Counter({SLIP: n}) for n in maths], S: [Counter({SLIP: n}) for n in science]}


USUAL = record([1] * 4, [1] * 4)


def test_a_year_group_has_the_planned_pupils():
    learners = make_learners(random.Random(1))
    assert len(learners) == 300
    assert Counter(p.strength for p in learners if p.true_habit()) == {"weak": 50, "medium": 50, "strong": 50}
    assert sum(len(p.subjects) == 1 for p in learners) == 30
    assert sum(not p.lasts for p in learners) == 30
    assert {p.habit for p in learners} == {*HABITS, None}


def test_a_habit_shows_only_where_the_question_allows_it():
    can_slip = [SLIP in possible for _, possible in templates(S)]
    assert sum(can_slip) == 3 and len(can_slip) == 9
    assert all(Theme.BLANK in possible for s in Subject for _, possible in templates(s))


def test_the_same_seed_gives_the_same_year():
    first, second = (make_year(random.Random(3), MAIN) for _ in range(2))
    assert first == second
    assert all(len(p.counts[s]) == MAIN.homeworks for p in first for s in Subject)


def test_a_habit_that_stops_leaves_the_later_homeworks():
    def rate(learners, homeworks):
        return sum(p.counts[s][h][p.habit] for p in learners for s in Subject for h in homeworks) / len(
            learners
        )

    stopped = [
        p
        for i in range(10)
        for p in make_year(random.Random(i), MAIN)
        if p.strength == "strong" and p.true_habit() and not p.lasts
    ]
    assert rate(stopped, range(3)) > 2 * rate(stopped, range(3, 6))


def test_a_mixed_record_never_joins_a_pupil_with_themselves():
    learners = make_year(random.Random(2), MAIN)
    own = {id(p.counts[M]): id(p.counts[S]) for p in learners}
    records = mix(random.Random(2), learners)
    assert len({id(r[M]) for r in records}) == len({id(r[S]) for r in records}) == 300
    assert all(own[id(r[M])] != id(r[S]) for r in records)


def test_surprise_grows_with_the_count():
    assert surprise(0, 1) == 0
    assert surprise(1, 1) == pytest.approx(0.4587, abs=1e-3)  # The chance of 1 or more is 63%.
    assert surprise(4, 1) > surprise(3, 1) > surprise(3, 2)


def test_the_rules_look_at_different_things():
    read = range(4)
    usual_pupil, one_side = record([1] * 4, [1] * 4), record([5] * 4, [2, 1, 1, 1])
    both, early = record([3] * 4, [3] * 4), record([6, 6, 0, 0], [6, 6, 0, 0])
    # A pupil who is like the class passes the limit of three answers, but does not stand out.
    assert three_answers(usual_pupil, USUAL, read, SLIP) == 8
    assert together(usual_pupil, USUAL, read, SLIP) == 0
    assert together(one_side, USUAL, read, SLIP) > 5 * each_subject(one_side, USUAL, read, SLIP) > 0
    assert each_subject(both, USUAL, read, SLIP) > 2
    assert seen_again(both, USUAL, read, SLIP) > 2 and seen_again(early, USUAL, read, SLIP) == 0
    assert all(rule(record([4] * 4, [0] * 4), USUAL, read, SLIP) == 0 for rule in RULES.values())


def test_the_limit_lets_one_in_twenty_through():
    scores = [float(i) for i in range(100)]
    assert sum(s > limit_for(scores) for s in scores) == 5
    assert claims_of([(9.0, SLIP), (8.0, Theme.BLANK), (7.0, Theme.SIGN)], 1.0) == [SLIP, Theme.BLANK]


def test_the_usual_number_is_the_mean_of_the_class():
    learners = [Learner(1.0, counts=record([n] * MAIN.homeworks, [0] * MAIN.homeworks)) for n in (1, 3)]
    assert usual_of(learners)[M][0][SLIP] == 2


def test_a_run_gives_a_row_for_each_rule_and_size():
    rows = run_world(World("small"), groups=2)
    assert len(rows) == 4 * 4 - 1  # One homework cannot show a mistake again in a second half.
    assert all(0 <= r.mixed <= 1 and 0 <= r.true_claims <= 1 for r in rows)
    strong = {(r.rule, r.homeworks): r.strong for r in rows}
    assert strong["Class, together", 4] > strong["Class, together", 1]
    assert "Conditions: small" in render(rows)


def test_the_best_rule_reads_the_class_that_claude_marked():
    everyone, nobody = real_class(0.0), real_class(100.0)
    assert Theme.BLANK in everyone["p04"] and nobody == {}
    assert not {"p01", "p13"} & set(everyone)  # Their papers have no marks.
