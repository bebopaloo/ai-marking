import random
from collections import Counter

from marking.shuffled_limit import NONE, OLD, limit_from, limits_of, name_of, run_world
from marking.year_group import World, make_learners


def test_no_limit_is_good_enough_when_real_pupils_match_like_shuffled_pairs():
    rng = random.Random(1)
    real, shuffled = [rng.random() for _ in range(300)], [rng.random() for _ in range(1500)]
    assert limit_from(real, shuffled, 2.0) == NONE
    assert limits_of(real, shuffled)[OLD] < NONE  # The old limit still makes claims.


def test_the_limit_is_the_lowest_one_where_real_pupils_match_twice_as_often():
    real = [1.0] * 10 + [2.0] * 10 + [3.0] * 10
    shuffled = [1.0] * 15 + [2.0] * 11 + [3.0] * 4
    # Above 1: 20 real and 15 shuffled. Above 2: 10 real and 4 shuffled, and one extra.
    assert limit_from(real, shuffled, 2.0) == 2.0
    assert limit_from(real, shuffled, 3.0) == NONE


def test_one_lucky_pupil_cannot_set_a_limit():
    assert limit_from([0.0] * 27 + [5.0], [0.0] * 280, 2.0) == NONE
    assert limit_from([0.0] * 26 + [5.0] * 2, [0.0] * 280, 2.0) == 0.0


def test_a_year_group_can_have_fewer_habits():
    for each, habits, one_subject in ((25, 75, 15), (0, 0, 0)):
        learners = make_learners(random.Random(1), each)
        kinds = Counter(len(p.subjects) for p in learners)
        assert len(learners) == 300 and (kinds[2], kinds[1]) == (habits, one_subject)


def test_a_run_compares_each_limit_from_both_sources():
    rows = run_world(World("small", read=(1, 4)), groups=2)
    assert len(rows) == 2 * 4 * 2
    found = {(r.homeworks, r.limit, r.source): r for r in rows}
    loose, tight = (found[4, name_of(t), "other year groups"] for t in (1.5, 3.0))
    assert loose.medium >= tight.medium and loose.claims >= tight.claims
