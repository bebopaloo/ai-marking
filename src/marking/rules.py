"""Pupils made of code, for the test of a follow-up question.

Each form is a kind of maths question with open numbers. It has the correct rule, and some wrong rules that
real pupils are known to use. So code can say what a pupil with a wrong rule answers to any question.
"""

from __future__ import annotations

import math
import random
import re
from collections import Counter
from collections.abc import Callable
from fractions import Fraction
from statistics import median
from typing import NamedTuple

Numbers = dict[str, Fraction]
# One number, two shares, or the two parts of px + q. None is a blank answer.
Answer = tuple[Fraction, ...] | None


class Form(NamedTuple):
    id: str
    text: str
    fields: dict[str, str]  # What each open number is, with its limits.
    draw: Callable[[random.Random], dict]
    valid: Callable[..., bool]
    correct: Callable[..., object]
    wrong: dict[str, tuple[str, Callable[..., object]]]
    shape: str = "number"  # number, fraction, shares, or a letter for an expression in that letter


def whole(value: Fraction, low: int, high: int) -> bool:
    return value.denominator == 1 and low <= value <= high


def places(value: Fraction) -> int:
    """How many decimal places the number needs. 99 if it never ends."""
    return next((n for n in range(8) if (value * 10**n).denominator == 1), 99)


def show_number(value: Fraction) -> str:
    n = places(value)
    text = f"{value.numerator}/{value.denominator}" if n > 5 else f"{float(value):.{n}f}"
    return text.replace("-", "−")


def show(form: Form, answer: Answer) -> str:
    if answer is None:
        return "(left blank)"
    if form.shape == "number":
        return show_number(answer[0])
    if form.shape == "fraction":
        return str(answer[0]).replace("-", "−")
    if form.shape == "shares":
        return f"{show_number(answer[0])} and {show_number(answer[1])}"
    p, q = answer
    first = "" if p == 0 else {1: "", -1: "−"}.get(p, show_number(p)) + form.shape
    if q == 0 and first:
        return first
    return f"{first} {'−' if q < 0 else '+'} {show_number(abs(q))}" if first else show_number(q)


def read(form: Form, text: str) -> Answer:
    """Reads an answer that Claude typed. Equal values are equal answers."""
    plain = text.lower().replace("−", "-").replace("–", "-").replace("£", "")
    if "blank" in plain:
        return None
    number = r"\d+(?:\.\d+)?(?:\s*/\s*\d+)?"
    if form.shape in ("number", "fraction", "shares"):
        plain = plain.split("=")[-1]
        found = [Fraction(n.replace(" ", "")) for n in re.findall(rf"-?{number}", plain)]
        if len(found) != (2 if form.shape == "shares" else 1):
            raise ValueError(f"{form.id}: cannot read {text!r}")
        return tuple(found)
    plain = plain.replace(" ", "")
    p = q = Fraction(0)
    terms = re.findall(rf"([+-]?)({number})?\*?({form.shape})?", plain)
    if "".join(a + b + c for a, b, c in terms) != plain.replace("*", "") or not plain:
        raise ValueError(f"{form.id}: cannot read {text!r}")
    for sign, size, letter in terms:
        if size or letter:
            value = Fraction(size or 1) * (-1 if sign == "-" else 1)
            p, q = (p + value, q) if letter else (p, q + value)
    return p, q


def pupil_answer(form: Form, cause: str, numbers: Numbers) -> Answer:
    """What a pupil answers. The cause is a wrong rule, or "slip" for a pupil who now works correctly."""
    rule = form.correct if cause == "slip" else form.wrong[cause][1]
    try:
        found = rule(**numbers)
    except ZeroDivisionError:
        return None
    if found is None:
        return None
    return tuple(Fraction(v) for v in (found if isinstance(found, tuple) else (found,)))


def write(form: Form, numbers: Numbers) -> str:
    shown = {k: show_number(v) for k, v in numbers.items()}
    if form.id == "nth_term":
        a, d = numbers["a"], numbers["d"]
        shown["terms"] = ", ".join(show_number(a + i * d) for i in range(4))
    if form.id == "significant":
        shown["figures"] = "figure" if numbers["k"] == 1 else "figures"
    for k, v in numbers.items():  # A negative number after a sign needs a bracket.
        shown[f"{k}_"] = f"({shown[k]})" if v < 0 else shown[k]
    return form.text.format(**shown)


def is_valid(form: Form, numbers: Numbers) -> bool:
    return set(numbers) == set(form.fields) and bool(form.valid(**numbers))


def draw(form: Form, rng: random.Random) -> Numbers:
    """A normal question for a textbook, inside the limits of the form."""
    while True:
        numbers = {k: Fraction(v) for k, v in form.draw(rng).items()}
        if is_valid(form, numbers):
            return numbers


# The rules that need more than one line.


def _add_sizes(a, b, c):
    product = b * c
    return a + product if a * product > 0 else (abs(a) + abs(product)) * (-1 if a < 0 else 1)


def _digits(value: Fraction) -> str:
    return f"{float(value):.{places(value)}f}".split(".")[1]


def _fewest_digits(x, y, z):
    return max((x, y, z), key=lambda v: (-places(v), v))


def _as_whole(x, y, z):
    return max((x, y, z), key=lambda v: (int(_digits(v)), v))


def _first_digit(x, y, z):
    return max((x, y, z), key=lambda v: (int(_digits(v).lstrip("0")[0]), v))


def _mode(**n):
    ranked = Counter(n.values()).most_common(2)
    return None if ranked[0][1] == 1 or (len(ranked) > 1 and ranked[1][1] == ranked[0][1]) else ranked[0][0]


def _step(x: Fraction, k: Fraction) -> Fraction:
    """The size of the last figure that stays, for k significant figures."""
    return Fraction(10) ** (math.floor(math.log10(float(x)) + 1e-12) + 1 - int(k))


def _half_up(value: Fraction) -> int:
    return math.floor(value + Fraction(1, 2))


def _count_zeros(x, k):
    """Counts every digit from the left, also the zeros in front."""
    size = 1 if x < 1 else math.floor(math.log10(float(x)) + 1e-12) + 1
    step = Fraction(10) ** (size - int(k))
    return _half_up(x / step) * step


def _five(r: random.Random) -> dict:
    return {k: r.randint(1, 15) for k in "abcde"}


INT = "a whole number from {} to {}"
FORMS = [
    Form(
        "order",
        "Work out {a} + {b_} × {c_}.",
        dict.fromkeys("abc", "a whole number from −12 to 12, not 0"),
        lambda r: {k: r.randint(-9, 9) for k in "abc"},
        lambda a, b, c: all(whole(v, -12, 12) and v != 0 for v in (a, b, c)),
        lambda a, b, c: a + b * c,
        {
            "left": ("works from left to right", lambda a, b, c: (a + b) * c),
            "product_sign": ("ignores minus signs in the product", lambda a, b, c: a + abs(b * c)),
            "add_sizes": ("adds the sizes when the signs differ, and keeps the first sign", _add_sizes),
            "first_pair": ("multiplies the first two numbers, then adds", lambda a, b, c: a * b + c),
        },
    ),
    Form(
        "add_fractions",
        "Work out {a}/{b} + {c}/{d}. Give the answer in its simplest form.",
        {
            "a": "a whole number, less than b",
            "b": INT.format(2, 12),
            "c": "a whole number, less than d",
            "d": INT.format(2, 12) + ", not equal to b",
        },
        lambda r: {"a": r.randint(1, 7), "b": r.randint(2, 10), "c": r.randint(1, 7), "d": r.randint(2, 10)},
        lambda a, b, c, d: (
            whole(b, 2, 12)
            and whole(d, 2, 12)
            and b != d
            and whole(a, 1, int(b) - 1)
            and whole(c, 1, int(d) - 1)
        ),
        lambda a, b, c, d: a / b + c / d,
        {
            "tops_bottoms": ("adds the tops and adds the bottoms", lambda a, b, c, d: (a + c) / (b + d)),
            "tops_only": (
                "multiplies the bottoms but only adds the tops",
                lambda a, b, c, d: (a + c) / (b * d),
            ),
            "larger_bottom": ("adds the tops over the larger bottom", lambda a, b, c, d: (a + c) / max(b, d)),
            "multiplies": ("multiplies in place of adding", lambda a, b, c, d: a * c / (b * d)),
        },
        "fraction",
    ),
    Form(
        "subtract",
        "Work out {a} − {b_}.",
        dict.fromkeys("ab", "a whole number from −30 to 30, not 0"),
        lambda r: {k: r.randint(-15, 15) for k in "ab"},
        lambda a, b: all(whole(v, -30, 30) and v != 0 for v in (a, b)),
        lambda a, b: a - b,
        {
            "one_minus": ("ignores the minus sign of the second number", lambda a, b: a - abs(b)),
            "sizes": ("takes the smaller size from the larger size", lambda a, b: abs(abs(a) - abs(b))),
            "makes_plus": (
                "adds the sizes, because two minus signs make a plus",
                lambda a, b: abs(a) + abs(b),
            ),
            "keeps_minus": ("adds the sizes and writes a minus sign", lambda a, b: -abs(a) - abs(b)),
        },
    ),
    Form(
        "largest_decimal",
        "Which is the largest of these numbers: {x}, {y}, {z}?",
        dict.fromkeys("xyz", "a decimal between 0 and 1 with at most 4 decimal places, not equal to another"),
        lambda r: {k: Fraction(r.randint(1, 999), 10 ** r.randint(1, 3)) for k in "xyz"},
        lambda x, y, z: len({x, y, z}) == 3 and all(0 < v < 1 and places(v) <= 4 for v in (x, y, z)),
        lambda x, y, z: max(x, y, z),
        {
            "fewest_digits": ("picks the number with the fewest decimal digits", _fewest_digits),
            "as_whole": ("reads the decimal digits as a whole number", _as_whole),
            "first_digit": ("compares the first digit that is not zero", _first_digit),
        },
    ),
    Form(
        "percent_off",
        "A price of £{p} is reduced by {r}%. Work out the new price in pounds.",
        {"p": INT.format(5, 400), "r": INT.format(1, 95)},
        lambda r: {"p": r.randint(2, 60) * 5, "r": r.randint(1, 15) * 5},
        lambda p, r: whole(p, 5, 400) and whole(r, 1, 95) and places(p * r / 100) <= 2,
        lambda p, r: p - p * r / 100,
        {
            "subtracts": ("subtracts the percentage as pounds", lambda p, r: p - r),
            "reduction_only": ("gives the reduction, not the new price", lambda p, r: p * r / 100),
            "increases": ("increases the price", lambda p, r: p + p * r / 100),
            "divides": ("divides the price by the percentage to find the reduction", lambda p, r: p - p / r),
        },
    ),
    Form(
        "equation",
        "Solve {a}x + {b} = {c}x + {d}.",
        {
            "a": INT.format(2, 12) + ", larger than c",
            "b": INT.format(1, 40),
            "c": INT.format(2, 11),
            "d": INT.format(1, 40) + ", not equal to b",
        },
        lambda r: {"a": r.randint(3, 9), "b": r.randint(1, 20), "c": r.randint(2, 8), "d": r.randint(1, 30)},
        lambda a, b, c, d: (
            whole(a, 2, 12)
            and whole(c, 2, 11)
            and a > c
            and whole(b, 1, 40)
            and whole(d, 1, 40)
            and b != d
            and ((d - b) / (a - c)).denominator == 1
        ),
        lambda a, b, c, d: (d - b) / (a - c),
        {
            "adds_x": ("adds the x terms", lambda a, b, c, d: (d - b) / (a + c)),
            "adds_numbers": ("adds the numbers", lambda a, b, c, d: (d + b) / (a - c)),
            "adds_both": ("adds the x terms and the numbers", lambda a, b, c, d: (d + b) / (a + c)),
            "drops_x": ("ignores the x term on the right", lambda a, b, c, d: (d - b) / a),
            "subtracts": ("subtracts the last x number, not divides", lambda a, b, c, d: (d - b) - (a - c)),
        },
    ),
    Form(
        "volume",
        "A box is {n} cm long, {w} cm wide and {h} cm high. Work out its volume in cm³.",
        dict.fromkeys("nwh", INT.format(1, 20)),
        lambda r: {k: r.randint(2, 10) for k in "nwh"},
        lambda n, w, h: all(whole(v, 1, 20) for v in (n, w, h)),
        lambda n, w, h: n * w * h,
        {
            "adds": ("adds the three lengths", lambda n, w, h: n + w + h),
            "one_face": ("multiplies only the length and the width", lambda n, w, h: n * w),
            "face_plus": ("multiplies two lengths, then adds the height", lambda n, w, h: n * w + h),
            "surface": ("gives the area of all the faces", lambda n, w, h: 2 * (n * w + w * h + n * h)),
            "edges": ("gives the total length of the edges", lambda n, w, h: 4 * (n + w + h)),
        },
    ),
    Form(
        "ratio",
        "Share £{t} in the ratio {a} : {b}. Give the two shares in order.",
        {"t": INT.format(4, 300), "a": INT.format(1, 9), "b": INT.format(1, 9) + ", not equal to a"},
        lambda r: {"t": r.randint(4, 120), "a": r.randint(1, 7), "b": r.randint(1, 7)},
        lambda t, a, b: (
            whole(t, 4, 300)
            and whole(a, 1, 9)
            and whole(b, 1, 9)
            and a != b
            and (t / (a + b)).denominator == 1
        ),
        lambda t, a, b: (t * a / (a + b), t * b / (a + b)),
        {
            "divides_each": ("divides the total by each number", lambda t, a, b: (t / a, t / b)),
            "swaps": (
                "gives the shares in the wrong order",
                lambda t, a, b: (t * b / (a + b), t * a / (a + b)),
            ),
            "one_part": ("gives one part, then the rest", lambda t, a, b: (t / (a + b), t - t / (a + b))),
            "first_then_rest": (
                "divides by the first number, then gives the rest",
                lambda t, a, b: (t / a, t - t / a),
            ),
            "last_then_rest": (
                "divides by the last number, then gives the rest",
                lambda t, a, b: (t / b, t - t / b),
            ),
        },
        "shares",
    ),
    Form(
        "recipe",
        "A recipe for {n} people uses {g} g of flour. How many grams do {m} people need?",
        {"n": INT.format(2, 12), "g": INT.format(10, 900), "m": INT.format(2, 30) + ", not equal to n"},
        lambda r: {"n": r.randint(2, 8), "g": r.randint(2, 80) * 5, "m": r.randint(2, 20)},
        lambda n, g, m: (
            whole(n, 2, 12) and whole(g, 10, 900) and whole(m, 2, 30) and m != n and (g / n).denominator == 1
        ),
        lambda n, g, m: g / n * m,
        {
            "additive": ("adds the difference in people", lambda n, g, m: g + m - n),
            "one_person": ("gives the amount for one person", lambda n, g, m: g / n),
            "no_divide": ("multiplies by the people, and does not divide", lambda n, g, m: g * m),
            "upside": ("scales the wrong way", lambda n, g, m: g * n / m),
            "one_each": ("adds one person's amount once", lambda n, g, m: g + g / n),
            "doubles": ("always doubles", lambda n, g, m: 2 * g),
        },
    ),
    Form(
        "triangle",
        "A triangle has a base of {b} cm and a height of {h} cm. Work out its area in cm².",
        {"b": INT.format(1, 30), "h": INT.format(1, 30)},
        lambda r: {"b": r.randint(2, 16), "h": r.randint(2, 16)},
        lambda b, h: whole(b, 1, 30) and whole(h, 1, 30),
        lambda b, h: b * h / 2,
        {
            "no_half": ("does not halve", lambda b, h: b * h),
            "adds": ("adds the base and the height", lambda b, h: b + h),
            "around": ("adds the lengths and doubles", lambda b, h: 2 * (b + h)),
            "half_sum": ("adds the lengths and halves", lambda b, h: (b + h) / 2),
            "halves_both": ("halves the base and the height", lambda b, h: b * h / 4),
        },
    ),
    Form(
        "squares",
        "Work out {a}² − {b}².",
        {"a": INT.format(2, 15) + ", larger than b", "b": INT.format(1, 14)},
        lambda r: {"a": r.randint(3, 12), "b": r.randint(1, 10)},
        lambda a, b: whole(a, 2, 15) and whole(b, 1, 14) and a > b,
        lambda a, b: a * a - b * b,
        {
            "subtracts_first": ("subtracts, then squares", lambda a, b: (a - b) ** 2),
            "doubles": ("doubles in place of squaring", lambda a, b: 2 * a - 2 * b),
            "first_only": ("squares only the first number", lambda a, b: a * a - b),
            "last_only": ("squares only the last number", lambda a, b: a - b * b),
            "adds": ("adds the squares", lambda a, b: a * a + b * b),
        },
    ),
    Form(
        "substitute",
        "Work out the value of {a}x + {b} when x = {k}.",
        {"a": INT.format(2, 12), "b": INT.format(1, 20), "k": INT.format(1, 12)},
        lambda r: {"a": r.randint(2, 9), "b": r.randint(1, 12), "k": r.randint(2, 9)},
        lambda a, b, k: whole(a, 2, 12) and whole(b, 1, 20) and whole(k, 1, 12),
        lambda a, b, k: a * k + b,
        {
            "adds": ("adds x in place of multiplying", lambda a, b, k: a + k + b),
            "adds_first": ("adds the last number to x, then multiplies", lambda a, b, k: a * (k + b)),
            "multiplies_all": ("multiplies all the numbers", lambda a, b, k: a * k * b),
            "no_x": ("ignores x", lambda a, b, k: a + b),
            "side_by_side": (
                "writes x after the first number as a digit",
                lambda a, b, k: a * (100 if k > 9 else 10) + k + b,
            ),
        },
    ),
    Form(
        "mean",
        "Work out the mean of these numbers: {a}, {b}, {c}, {d}, {e}.",
        dict.fromkeys("abcde", INT.format(0, 30)),
        _five,
        lambda **n: all(whole(v, 0, 30) for v in n.values()) and (sum(n.values()) / 5).denominator == 1,
        lambda **n: sum(n.values()) / 5,
        {
            "median": ("gives the median", lambda **n: median(n.values())),
            "middle": ("gives the number in the middle of the list, not in order", lambda **n: n["c"]),
            "mode": ("gives the most common number", _mode),
            "midpoint": (
                "gives halfway between the smallest and the largest",
                lambda **n: (min(n.values()) + max(n.values())) / 2,
            ),
            "range": ("gives the range", lambda **n: max(n.values()) - min(n.values())),
        },
    ),
    Form(
        "significant",
        "Round {x} to {k} significant {figures}.",
        {
            "x": "a number from 0.001 to 999 with at most 5 decimal places, that needs rounding",
            "k": INT.format(1, 3),
        },
        lambda r: {"x": Fraction(r.randint(101, 9999), 10 ** r.randint(1, 5)), "k": r.randint(1, 3)},
        lambda x, k: (
            Fraction(1, 1000) <= x <= 999
            and places(x) <= 5
            and whole(k, 1, 3)
            and (x / _step(x, k)).denominator != 1
        ),
        lambda x, k: _half_up(x / _step(x, k)) * _step(x, k),
        {
            "cuts": (
                "cuts the digits off, and never rounds up",
                lambda x, k: math.floor(x / _step(x, k)) * _step(x, k),
            ),
            "always_up": ("always rounds up", lambda x, k: math.ceil(x / _step(x, k)) * _step(x, k)),
            "decimal_places": (
                "rounds to decimal places",
                lambda x, k: Fraction(_half_up(x * 10 ** int(k)), 10 ** int(k)),
            ),
            "counts_zeros": ("counts zeros at the front as figures", _count_zeros),
        },
    ),
    Form(
        "nth_term",
        "Here are the first four terms of a sequence: {terms}. Write the nth term.",
        {
            "a": "the first term, a whole number from −20 to 30",
            "d": "the step, a whole number from −9 to 9, not 0",
        },
        lambda r: {"a": r.randint(-5, 15), "d": r.randint(-4, 9)},
        lambda a, d: whole(a, -20, 30) and whole(d, -9, 9) and d != 0,
        lambda a, d: (d, a - d),
        {
            "n_plus_step": ("writes n plus the step", lambda a, d: (1, d)),
            "first_as_constant": ("uses the first term as the number to add", lambda a, d: (d, a)),
            "swapped": ("swaps the step and the first term", lambda a, d: (a, d)),
            "step_only": ("writes only the step times n", lambda a, d: (d, 0)),
            "adds_step": ("adds the step to the first term", lambda a, d: (d, a + d)),
        },
        "n",
    ),
    Form(
        "gradient",
        "A straight line goes through ({p}, {q}) and ({s}, {t}). Work out its gradient.",
        dict.fromkeys("pqst", "a whole number from −10 to 12. p must not equal s, and q must not equal t"),
        lambda r: {k: r.randint(0, 10) for k in "pqst"},
        lambda p, q, s, t: all(whole(v, -10, 12) for v in (p, q, s, t)) and p != s and q != t,
        lambda p, q, s, t: (t - q) / (s - p),
        {
            "upside": ("divides the change in x by the change in y", lambda p, q, s, t: (s - p) / (t - q)),
            "sign": ("subtracts in different orders", lambda p, q, s, t: (t - q) / (p - s)),
            "last_point": ("divides y by x at the last point", lambda p, q, s, t: t / s),
            "rise_only": ("gives only the change in y", lambda p, q, s, t: t - q),
            "adds": ("adds the coordinates in place of subtracting", lambda p, q, s, t: (t + q) / (s + p)),
        },
        "fraction",
    ),
]
BY_ID = {f.id: f for f in FORMS}
# Limits that hold for all the numbers together.
TOGETHER = {
    "percent_off": "The reduction in pounds must need at most 2 decimal places.",
    "equation": "The correct answer must be a whole number. It can be negative or 0.",
    "ratio": "One part must be a whole number of pounds.",
    "recipe": "The amount for one person must be a whole number of grams.",
    "mean": "The correct mean must be a whole number.",
}
