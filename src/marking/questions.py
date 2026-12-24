"""Load the assignment and prove its answers.

Each solver reads the numbers from the question text and calculates the answer.
The same solver checks the question and its practice question.
"""

from __future__ import annotations

import re
import sys
from collections.abc import Callable
from pathlib import Path

from sympy import Expr, Rational, expand, factorint, isprime, solve, sqrt
from sympy.parsing.sympy_parser import (
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

from marking.contracts import Assignment

DEFAULT_PATH = Path(__file__).parents[2] / "data" / "assignment.json"
TRANSFORMS = (*standard_transformations, implicit_multiplication_application)


def load_assignment(path: str | Path = DEFAULT_PATH) -> Assignment:
    return Assignment.model_validate_json(Path(path).read_text(encoding="utf-8"))


def _plain(text: str) -> str:
    """Make typed maths readable: one minus sign, no spaces, no pound or degree signs."""
    return re.sub(r"[\s£°]", "", text.lower().replace("−", "-").replace("–", "-"))


def _expression(text: str) -> Expr:
    return parse_expr(_plain(text).replace("×", "*"), transformations=TRANSFORMS)


def _numbers(text: str) -> list[Rational]:
    return [Rational(n) for n in re.findall(r"\d+(?:\.\d+)?", text)]


def _number(answer: str, *units: str) -> Rational:
    """Read one number, with an optional 'x=' before it and an optional unit after it."""
    unit = "|".join(units) or "(?!)"
    match = re.fullmatch(rf"(?:[a-z]=)?(-?\d+(?:\.\d+)?)(?:{unit})?", _plain(answer))
    if not match:
        raise ValueError(f"not a number with a correct unit: {answer!r}")
    return Rational(match[1])


def _order_of_operations(question: str, answer: str) -> bool:
    calculation = question.removeprefix("Work out ").rstrip(".")
    return _number(answer) == _expression(calculation)


def _prime_factors(question: str, answer: str) -> bool:
    (n,) = _numbers(question)
    factors: dict[int, int] = {}
    for part in re.split(r"[x×*]", _plain(answer).replace("²", "^2").replace("³", "^3")):
        base, _, power = part.partition("^")
        if not isprime(int(base)):
            return False
        factors[int(base)] = factors.get(int(base), 0) + int(power or 1)
    return factors == factorint(int(n))


def _expand_and_simplify(question: str, answer: str) -> bool:
    wanted = expand(_expression(question.removeprefix("Expand and simplify ").rstrip(".")))
    plain = _plain(answer)
    given = _expression(plain)
    # No brackets and no extra terms: the pupil must finish the work.
    terms = re.findall(r"[^+-]+", plain)
    return "(" not in plain and len(terms) == len(wanted.as_ordered_terms()) and expand(given - wanted) == 0


def _solve_equation(question: str, answer: str) -> bool:
    left, right = question.removeprefix("Solve ").rstrip(".").split("=")
    (root,) = solve(_expression(left) - _expression(right))
    return _number(answer) == root


def _share_in_ratio(question: str, answer: str) -> bool:
    total, first, second = _numbers(question)
    match = re.fullmatch(r"(\d+(?:\.\d+)?)(?:and|,|:|&)(\d+(?:\.\d+)?)", _plain(answer))
    if not match:
        raise ValueError(f"not two shares: {answer!r}")
    one_part = total / (first + second)
    return [Rational(match[1]), Rational(match[2])] == [first * one_part, second * one_part]


def _scale_recipe(question: str, answer: str) -> bool:
    people, amount, wanted = _numbers(question)
    return _number(answer, "g", "grams") == amount / people * wanted


def _percentage_decrease(question: str, answer: str) -> bool:
    price, percent = _numbers(question)
    return _number(answer) == price * (100 - percent) / 100


def _triangle_angles(question: str, answer: str) -> bool:
    angles = re.search(r"are (.+?), (.+?) and (.+?)\. Find", question)
    (root,) = solve(sum(_expression(a) for a in angles.groups()) - 180)
    return _number(answer, "degrees") == root


def _longest_side(question: str, answer: str) -> bool:
    a, b = _numbers(question)
    return _number(answer, "cm") == sqrt(a**2 + b**2)


def _same_cost(question: str, answer: str) -> bool:
    fixed_a, rate_a, fixed_b, rate_b = _numbers(question)
    return _number(answer, "miles", "visits") == (fixed_b - fixed_a) / (rate_a - rate_b)


SOLVERS: dict[str, Callable[[str, str], bool]] = {
    "q1": _order_of_operations,
    "q2": _prime_factors,
    "q3": _expand_and_simplify,
    "q4": _solve_equation,
    "q5": _share_in_ratio,
    "q6": _scale_recipe,
    "q7": _percentage_decrease,
    "q8": _triangle_angles,
    "q9": _longest_side,
    "q10": _same_cost,
}


def verify(assignment: Assignment) -> list[str]:
    """Return one line for each fault. An empty list means that every answer is correct."""
    faults = []
    for q in assignment.questions:
        solver = SOLVERS.get(q.id)
        if solver is None:
            faults.append(f"{q.id}: no calculation checks this question")
            continue
        if not q.practice.accepted:
            faults.append(f"{q.id}: the practice question has no accepted answer")
        checks = [("answer", q.text, q.answer)]
        checks += [("practice answer", q.practice.text, a) for a in q.practice.accepted]
        for kind, text, answer in checks:
            try:
                correct = solver(text, answer)
            except Exception as error:  # an unreadable question or answer is a fault, not a crash
                faults.append(f"{q.id}: cannot check {kind} {answer!r}: {error}")
                continue
            if not correct:
                faults.append(f"{q.id}: wrong {kind} {answer!r}")
    return faults


def main(argv: list[str]) -> int:
    assignment = load_assignment(*argv[:1])
    faults = verify(assignment)
    for fault in faults:
        print(fault)
    if faults:
        print(f"{len(faults)} fault(s)")
        return 1
    print(f"All answers are correct: {len(assignment.questions)} questions and their practice questions.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
