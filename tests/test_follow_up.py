import random
from fractions import Fraction

import pytest

from marking.follow_up import (
    ARMS,
    FOLLOW_UP,
    NONE,
    PRACTICE,
    SLIP,
    Reading,
    Written,
    answers_to,
    difference,
    first_answer,
    irregular,
    make_cases,
    make_items,
    reader_sets,
    results_of,
    separation,
    texts,
    values,
    writer_jobs,
)
from marking.rules import BY_ID, FORMS, draw, pupil_answer, read, show, write

CASES = make_cases(seed=1)


def questions(seed: str) -> list[Written]:
    return [
        Written(case=c.id, numbers=texts(draw(BY_ID[c.form], random.Random(f"{seed}-{c.id}")))) for c in CASES
    ]


@pytest.mark.parametrize(
    ("form", "cause", "numbers", "answer"),
    [
        ("order", SLIP, {"a": -7, "b": 3, "c": -2}, "−13"),
        ("order", "left", {"a": -7, "b": 3, "c": -2}, "8"),
        ("order", "product_sign", {"a": -7, "b": 3, "c": -2}, "−1"),
        ("add_fractions", "tops_bottoms", {"a": 1, "b": 2, "c": 1, "d": 3}, "2/5"),
        ("largest_decimal", "as_whole", {"x": "0.8", "y": "0.35", "z": "0.012"}, "0.35"),
        ("largest_decimal", "first_digit", {"x": "0.09", "y": "0.5", "z": "0.61"}, "0.09"),
        ("percent_off", "subtracts", {"p": 80, "r": 15}, "65"),
        ("recipe", "additive", {"n": 4, "g": 300, "m": 10}, "306"),
        ("ratio", "divides_each", {"t": 60, "a": 2, "b": 3}, "30 and 20"),
        ("mean", "mode", {"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}, "(left blank)"),
        ("significant", SLIP, {"x": "0.04962", "k": 2}, "0.05"),
        ("significant", "cuts", {"x": "0.04962", "k": 2}, "0.049"),
        ("significant", "counts_zeros", {"x": "0.04962", "k": 2}, "0"),
        ("nth_term", SLIP, {"a": 5, "d": -3}, "−3n + 8"),
        ("gradient", "sign", {"p": 1, "q": 2, "s": 3, "t": 6}, "−2"),
    ],
)
def test_a_rule_gives_the_answer_that_a_pupil_writes(form, cause, numbers, answer):
    form = BY_ID[form]
    found = pupil_answer(form, cause, {k: Fraction(v) for k, v in numbers.items()})
    assert show(form, found) == answer


def test_code_reads_back_every_answer():
    for form in FORMS:
        rng = random.Random(form.id)
        for _ in range(200):
            numbers = draw(form, rng)
            assert "{" not in write(form, numbers) and "--" not in write(form, numbers)
            for cause in [*form.wrong, SLIP]:
                answer = pupil_answer(form, cause, numbers)
                assert read(form, show(form, answer)) == answer


def test_an_answer_can_have_more_than_one_spelling():
    assert read(BY_ID["nth_term"], "3 + 4n") == read(BY_ID["nth_term"], "4n+3") == (4, 3)
    assert read(BY_ID["add_fractions"], "10/12") == read(BY_ID["add_fractions"], "5/6")
    assert read(BY_ID["ratio"], "£12 and £30") == (12, 30)
    with pytest.raises(ValueError):
        read(BY_ID["order"], "3 or 4")


def test_all_pupils_of_a_case_give_the_same_wrong_first_answer():
    assert len(CASES) == 3 * len(FORMS)
    for case in CASES:
        form, numbers = BY_ID[case.form], values(case.numbers)
        rules = [c for c in case.causes if c != SLIP]
        assert len(rules) >= 2 and len(set(answers_to(form, rules, numbers))) == 1
        assert first_answer(case) != pupil_answer(form, SLIP, numbers)
        for hidden in case.hidden:  # Each hidden question tells the pupils apart.
            assert separation(form, case.causes, values(hidden)) == 1


def test_the_jobs_hold_no_cause(tmp_path):
    writer_jobs(CASES, tmp_path, 2)
    for path in tmp_path.glob("*/cases.json"):
        text = path.read_text()
        assert not any(name in text for form in FORMS for name in form.wrong if "_" in name)
        assert "hidden" not in text and "causes" not in text


def test_no_reader_sees_a_case_twice():
    items = make_items(CASES, {arm: questions(arm) for arm in ARMS})
    groups = reader_sets(items, 14)
    assert sorted(i.id for g in groups for i in g) == [i.id for i in items]
    assert all(len({i.case for i in g}) == len(g) for g in groups)


def test_a_perfect_reader_finds_fewer_causes_when_pupils_are_less_regular():
    best = {c.id: values(c.hidden[0]) for c in CASES}  # These questions tell the pupils apart.
    assert irregular(CASES, best, 1.0, 0.0) == pytest.approx(1)
    assert irregular(CASES, best, 0.6, 0.1) < irregular(CASES, best, 0.8, 0.1) < 1


def test_a_reader_who_knows_the_pupil_scores_full_marks_when_the_answers_differ():
    asked = {arm: questions(arm) for arm in ARMS}
    items = make_items(CASES, asked)
    by_id = {c.id: c for c in CASES}
    second = {(arm, w.case): values(w.numbers) for arm in ARMS for w in asked[arm]}
    readings = []
    for item in items:
        case = by_id[item.case]
        form = BY_ID[case.form]
        fits = [
            c
            for c in case.causes
            if item.arm == NONE or show(form, pupil_answer(form, c, second[item.arm, case.id])) == item.second
        ]
        guess = [show(form, pupil_answer(form, fits[0], values(h))) for h in case.hidden]
        readings.append(Reading(item=item.id, cause="", predictions=guess))
    results = results_of(CASES, asked, items, readings)
    assert all(r.found for r in results if r.separate)
    assert sum(r.found for r in results if r.arm == NONE) == len(CASES)
    gain, low, high = difference(results, lambda r: r.found, FOLLOW_UP, PRACTICE)
    assert low <= gain <= high
