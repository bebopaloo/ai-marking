"""A small language for one line of arithmetic, so that Claude can write a pupil's rule as code.

This program reads the line itself. It never gives the line to Python to run. So a line can only calculate:
it has no names except the numbers of the question, and no way to reach a file or the network.
"""

from __future__ import annotations

import ast
import math
from collections import Counter
from collections.abc import Callable
from fractions import Fraction
from functools import lru_cache

MAX_LENGTH = 300
MAX_POWER = 30
MAX_PLACES = 6
MAX_SIZE = 10**12


class RuleError(ValueError):
    """The line is not in the language."""


class NoAnswer(ArithmeticError):
    """The rule gives no answer for these numbers, such as a division by 0."""


def _median(values: list) -> Fraction:
    ordered, middle = sorted(values), len(values) // 2
    return ordered[middle] if len(values) % 2 else (ordered[middle - 1] + ordered[middle]) / 2


def _mode(values: list) -> Fraction:
    ranked = Counter(values).most_common(2)
    if ranked[0][1] == 1 or (len(ranked) > 1 and ranked[1][1] == ranked[0][1]):
        raise NoAnswer("no mode")
    return ranked[0][0]


def _round(value: Fraction, figures: Fraction = Fraction(0)) -> Fraction:
    if figures.denominator != 1 or abs(figures) > MAX_PLACES:
        raise RuleError("round() needs a small whole number")
    step = Fraction(10) ** int(figures)
    return math.floor(value * step + Fraction(1, 2)) / step


FUNCTIONS: dict[str, Callable] = {
    "abs": abs,
    "min": min,
    "max": max,
    "sum": lambda v: sum(v, Fraction(0)),
    "len": lambda v: Fraction(len(v)),
    "sorted": sorted,
    "round": _round,
    "floor": lambda v: Fraction(math.floor(v)),
    "ceil": lambda v: Fraction(math.ceil(v)),
    "median": _median,
    "mode": _mode,
}
COMPARE: dict[type, Callable] = {
    ast.Lt: lambda a, b: a < b,
    ast.LtE: lambda a, b: a <= b,
    ast.Gt: lambda a, b: a > b,
    ast.GtE: lambda a, b: a >= b,
    ast.Eq: lambda a, b: a == b,
    ast.NotEq: lambda a, b: a != b,
}


def _power(a: Fraction, b: Fraction) -> Fraction:
    if b.denominator != 1 or abs(b) > MAX_POWER:
        raise NoAnswer("the power is too large, or not a whole number")
    return a ** int(b)


OPERATORS: dict[type, Callable] = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.FloorDiv: lambda a, b: Fraction(a // b),
    ast.Mod: lambda a, b: a % b,
    ast.Pow: _power,
}


def _number(value: object) -> Fraction:
    if isinstance(value, bool):  # A comparison can count as 1 or 0.
        value = Fraction(value)
    if not isinstance(value, Fraction):
        raise RuleError("a number is needed here")
    if abs(value) > MAX_SIZE or value.denominator > MAX_SIZE:
        raise NoAnswer("too large")
    return value


def _value(node: ast.AST, numbers: dict[str, Fraction]):
    def of(child: ast.AST):
        return _value(child, numbers)

    match node:
        case ast.Constant(value=bool()):
            raise RuleError("True and False are not in the language")
        case ast.Constant(value=int() | float()):
            return _number(Fraction(str(node.value)))
        case ast.Name(id=name):
            if name not in numbers:
                raise RuleError(f"unknown name {name}")
            return numbers[name]
        case ast.List(elts=parts) | ast.Tuple(elts=parts):
            return [of(p) for p in parts]
        case ast.UnaryOp(op=ast.USub(), operand=operand):
            return -_number(of(operand))
        case ast.UnaryOp(op=ast.Not(), operand=operand):
            return not of(operand)
        case ast.BinOp(left=left, op=op, right=right) if type(op) in OPERATORS:
            return _number(OPERATORS[type(op)](_number(of(left)), _number(of(right))))
        case ast.BoolOp(op=op, values=parts):
            found = [bool(of(p)) for p in parts]
            return all(found) if isinstance(op, ast.And) else any(found)
        case ast.Compare(left=left, ops=ops, comparators=others) if all(type(o) in COMPARE for o in ops):
            values = [_number(of(v)) for v in (left, *others)]
            pairs = zip(ops, values, values[1:], strict=False)
            return all(COMPARE[type(o)](a, b) for o, a, b in pairs)
        case ast.IfExp(test=test, body=body, orelse=other):
            return of(body) if of(test) else of(other)
        case ast.Subscript(value=value, slice=index):
            items, place = of(value), _number(of(index))
            if not isinstance(items, list) or place.denominator != 1 or not -len(items) <= place < len(items):
                raise RuleError("there is no such place in the list")
            return items[int(place)]
        case ast.Call(func=ast.Name(id=name), args=args, keywords=[]) if name in FUNCTIONS:
            return FUNCTIONS[name](*[of(a) for a in args])
    raise RuleError(f"{type(node).__name__} is not in the language")


@lru_cache(maxsize=2000)
def _tree(line: str) -> ast.AST:
    if len(line) > MAX_LENGTH:
        raise RuleError("the line is too long")
    try:
        return ast.parse(line.strip(), mode="eval").body
    except (SyntaxError, ValueError, RecursionError, MemoryError) as error:
        raise RuleError(f"cannot read {line!r}") from error


def run(line: str, numbers: dict[str, Fraction]) -> tuple[Fraction, ...] | None:
    """The answer of a rule: one number or more. None if it gives no answer for these numbers."""
    tree = _tree(line)
    try:
        found = _value(tree, numbers)
        return tuple(_number(v) for v in (found if isinstance(found, list) else [found]))
    except (NoAnswer, ZeroDivisionError):
        return None
    except RuleError:
        raise
    except (TypeError, ValueError, IndexError, AttributeError) as error:
        raise RuleError(f"{line!r}: {error}") from error
