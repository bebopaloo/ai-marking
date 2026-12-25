from fractions import Fraction

import pytest

from marking.rule_language import RuleError, run

NUMBERS = {"a": Fraction(6), "b": Fraction(-4), "c": Fraction(0)}


@pytest.mark.parametrize(
    ("line", "answer"),
    [
        ("a + b * 2", (-2,)),
        ("-a / 4", (Fraction(-3, 2),)),
        ("[a, a - b]", (6, 10)),
        ("abs(b) if a > 0 and b < 0 else a", (4,)),
        ("sorted([a, b, c])[0]", (-4,)),
        ("a // 4 + a % 4", (3,)),
        ("a ** 2", (36,)),
        ("round(2.345, 2)", (Fraction(235, 100),)),
        ("max(a, b) - min(a, b)", (10,)),
        ("median([a, b, c, 2])", (1,)),
        ("sum([a, b, c]) / len([a, b, c])", (Fraction(2, 3),)),
        ("mode([a, a, b])", (6,)),
        ("(a > 0) + (b > 0) + (c >= 0)", (2,)),
        ("2 ** a", (64,)),
    ],
)
def test_works_out_a_line(line, answer):
    assert run(line, NUMBERS) == answer


@pytest.mark.parametrize(
    "line", ["a / c", "a % c", "mode([a, b])", "(10 ** 6) ** 6", "2 ** 1000", "a ** 0.5"]
)
def test_some_numbers_give_no_answer(line):
    assert run(line, NUMBERS) is None


@pytest.mark.parametrize(
    "line",
    [
        "__import__('os').system('ls')",
        "open('key.json')",
        "a.__class__",
        "(lambda: a)()",
        "[x for x in [a]]",
        "'text'",
        "x + 1",
        "a = 3",
        "True",
        "eval('a')",
        "abs(a, key=b)",
        "f'{a}'",
        "[a, b][5]",
        "[a, b] + [c]",
        "[a, b] == [a, b]",
        "a +",
        "a + " * 200 + "a",
        "(" * 140 + "a" + ")" * 140,
    ],
)
def test_nothing_else_is_in_the_language(line):
    try:
        found = run(line, NUMBERS)
    except RuleError:
        return
    assert line.startswith("(((") and found == (6,)
