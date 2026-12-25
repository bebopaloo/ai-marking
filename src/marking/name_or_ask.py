"""Tests if Claude knows when to name the cause of a wrong answer, and when to ask one more question.

The wrong answers are those of our maths class. Code plays the pupils: it makes each planned mistake again on
new numbers. `cases` makes the jobs of the first step, `answers` lets the pupils answer and makes the jobs of
the readers, `readings` saves what they predict, and `report` scores it. No AI judges another AI.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import shutil
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from pydantic import BaseModel

from marking.contracts import AnswerKey, PupilAnswer, Theme
from marking.follow_up import SLIP, load, percent, stop_on, texts, values
from marking.rules import INT, Answer, Form, Numbers, is_valid, places, pupil_answer, show_number, whole

ROOT = Path(__file__).resolve().parents[2]
CLASS = ROOT / "data" / "class"
DATA = ROOT / "data" / "name-or-ask"
SEED = 3501
RUNS = 2
SETS = 2
HIDDEN = 3
ANSWER, WORKING = "answer only", "with working"
NOW, CHOOSE, ALL = "name at once", "name or ask", "always ask"
ARMS = {ANSWER: (NOW, CHOOSE, ALL), WORKING: (NOW, CHOOSE)}
NEAR = Fraction(6, 100)  # A predicted number can be rounded to one decimal place.


def root(value: Fraction) -> Fraction:
    exact = math.isqrt(int(value))
    return Fraction(exact) if exact * exact == value else Fraction(str(round(math.sqrt(value), 1)))


def halves(value: Fraction, low: int, high: int) -> bool:
    return low <= value <= high and (value * 2).denominator == 1


# Each wrong rule makes one planned mistake of the class again.
FORMS = {
    "q1": Form(
        "q1",
        "Work out {a} + {b} × ({c}).",
        {"a": "a whole number from −12 to −1", "b": INT.format(1, 12), "c": "a whole number from −12 to −1"},
        lambda r: {"a": -r.randint(2, 9), "b": r.randint(2, 9), "c": -r.randint(2, 9)},
        lambda a, b, c: whole(a, -12, -1) and whole(b, 1, 12) and whole(c, -12, -1),
        lambda a, b, c: a + b * c,
        {
            "left": ("adds first", lambda a, b, c: (a + b) * c),
            "left_drops_minus": ("adds first, and drops the minus sign", lambda a, b, c: abs(a + b) * c),
            "left_adds_sizes": ("adds first, and adds the sizes", lambda a, b, c: (a - b) * c),
            "product_sign": ("ignores the minus sign in the product", lambda a, b, c: a - b * c),
        },
    ),
    "q3": Form(
        "q3",
        "Expand and simplify {a}(x − {b}) + {c}x.",
        {"a": INT.format(3, 9) + ", larger than c", "b": INT.format(1, 12), "c": INT.format(2, 8)},
        lambda r: {"a": r.randint(3, 8), "b": r.randint(2, 9), "c": r.randint(2, 7)},
        lambda a, b, c: whole(a, 3, 9) and whole(b, 1, 12) and whole(c, 2, 8) and a > c,
        lambda a, b, c: (a + c, -a * b),
        {
            "plus": ("changes the minus sign to a plus sign", lambda a, b, c: (a + c, a * b)),
            "minus_x": ("subtracts the last x term", lambda a, b, c: (a - c, -a * b)),
            "first_only": ("multiplies only the x", lambda a, b, c: (a + c, -b)),
            "joins": ("joins x terms and numbers", lambda a, b, c: (a + c - a * b, 0)),
        },
        "x",
    ),
    "q4": Form(
        "q4",
        "Solve {a}x + {b} = {c}x + {d}.",
        {
            "a": INT.format(3, 12) + ", larger than c",
            "b": INT.format(1, 20),
            "c": INT.format(2, 11),
            "d": INT.format(2, 60) + ", larger than b",
        },
        lambda r: {"a": r.randint(3, 9), "b": r.randint(1, 12), "c": r.randint(2, 8), "d": r.randint(2, 50)},
        lambda a, b, c, d: (
            whole(a, 3, 12)
            and whole(c, 2, 11)
            and a > c
            and whole(b, 1, 20)
            and whole(d, 2, 60)
            and d > b
            and ((d - b) / (a - c)).denominator == 1
        ),
        lambda a, b, c, d: (d - b) / (a - c),
        {
            "adds_numbers": ("adds the numbers", lambda a, b, c, d: (d + b) / (a - c)),
            "adds_x": ("adds the x terms", lambda a, b, c, d: (d - b) / (a + c)),
        },
    ),
    "q5": Form(
        "q5",
        "Share £{t} in the ratio {a} : {b}.",
        {"t": INT.format(4, 300), "a": INT.format(1, 9), "b": INT.format(1, 9) + ", not equal to a"},
        lambda r: {"t": r.randint(2, 40) * 6, "a": r.randint(2, 6), "b": r.randint(2, 6)},
        lambda t, a, b: (
            whole(t, 4, 300)
            and whole(a, 1, 9)
            and whole(b, 1, 9)
            and a != b
            and (t / (a + b)).denominator == 1
        ),
        lambda t, a, b: (t * a / (a + b), t * b / (a + b)),
        {
            "each": ("divides the total by each number", lambda t, a, b: (t / a, t / b)),
            "first_then_rest": ("divides by the first number only", lambda t, a, b: (t / a, t - t / a)),
            "one_part": ("stops after one part", lambda t, a, b: t / (a + b)),
        },
        "amounts",
    ),
    "q6": Form(
        "q6",
        "A recipe for {n} people uses {g} g of flour. How much flour do {m} people need?",
        {"n": INT.format(2, 12), "g": INT.format(10, 900), "m": INT.format(3, 30) + ", larger than n"},
        lambda r: {"n": r.randint(2, 8), "g": r.randint(4, 80) * 10, "m": r.randint(3, 20)},
        lambda n, g, m: (
            whole(n, 2, 12) and whole(g, 10, 900) and whole(m, 3, 30) and m > n and (g / n).denominator == 1
        ),
        lambda n, g, m: g / n * m,
        {"additive": ("adds the difference in people", lambda n, g, m: g + m - n)},
    ),
    "q7": Form(
        "q7",
        "A coat costs £{p}. The price is reduced by {r}%. Work out the new price.",
        {"p": INT.format(5, 400), "r": INT.format(1, 95)},
        lambda r: {"p": r.randint(2, 30) * 10, "r": r.randint(1, 15) * 5},
        lambda p, r: whole(p, 5, 400) and whole(r, 1, 95) and places(p * r / 100) <= 1,
        lambda p, r: p - p * r / 100,
        {"increases": ("increases the price", lambda p, r: p + p * r / 100)},
    ),
    "q8": Form(
        "q8",
        "The angles of a triangle are x, {k}x and {m}x. Find x.",
        {"k": INT.format(2, 12), "m": INT.format(2, 12)},
        lambda r: {"k": r.randint(2, 9), "m": r.randint(2, 9)},
        lambda k, m: whole(k, 2, 12) and whole(m, 2, 12) and (180 / (1 + k + m)).denominator == 1,
        lambda k, m: 180 / (1 + k + m),
        {
            "total_270": ("uses a total of 270", lambda k, m: 270 / (1 + k + m)),
            "total_90": ("uses a total of 90", lambda k, m: 90 / (1 + k + m)),
        },
    ),
    "q9": Form(
        "q9",
        "A right-angled triangle has short sides of {a} cm and {b} cm. Find the longest side.",
        {"a": INT.format(3, 40), "b": INT.format(3, 40)},
        lambda r: dict(zip("ab", r.choice(LEGS), strict=True)),
        lambda a, b: whole(a, 3, 40) and whole(b, 3, 40) and root(a * a + b * b) ** 2 == a * a + b * b,
        lambda a, b: root(a * a + b * b),
        {
            "adds": ("adds the sides", lambda a, b: a + b),
            "no_root": ("stops before the square root", lambda a, b: a * a + b * b),
            "doubles": ("doubles in place of squaring", lambda a, b: root(2 * a + 2 * b)),
        },
    ),
    "q10": Form(
        "q10",
        "Taxi A costs £{p} plus £{q} for each mile. Taxi B costs £{r} plus £{s} for each mile. "
        "For which distance do they cost the same?",
        {
            "p": INT.format(1, 20),
            "q": "a number of pounds from 1 to 10, in steps of 0.50, larger than s",
            "r": INT.format(2, 40) + ", larger than p",
            "s": "a number of pounds from 0.50 to 9.50, in steps of 0.50",
        },
        lambda r: {
            "p": r.randint(1, 9),
            "q": Fraction(r.randint(3, 12), 2),
            "r": r.randint(2, 20),
            "s": Fraction(r.randint(1, 10), 2),
        },
        lambda p, q, r, s: (
            whole(p, 1, 20)
            and whole(r, 2, 40)
            and halves(q, 1, 10)
            and halves(s, 0, 10)
            and s > 0
            and q > s
            and r + s > p + q
            and ((r - p) / (q - s)).denominator == 1
        ),
        lambda p, q, r, s: (r - p) / (q - s),
        {
            "adds_fixed": ("adds the fixed costs", lambda p, q, r, s: (p + r) / (q - s)),
            "adds_miles": ("adds the costs for each mile", lambda p, q, r, s: (r - p) / (q + s)),
            "adds_both": ("adds both pairs", lambda p, q, r, s: (p + r) / (q + s)),
            "one_mile": ("gives the cost of one mile with taxi B", lambda p, q, r, s: r + s),
            "joins": ("joins fixed costs and costs for each mile", lambda p, q, r, s: r + s - p - q),
        },
    ),
}
LEGS = [(a, b) for a in range(3, 41) for b in range(3, 41) if math.isqrt(a * a + b * b) ** 2 == a * a + b * b]
TOGETHER = {
    "q4": "The correct answer must be a whole number.",
    "q5": "One part must be a whole number of pounds.",
    "q6": "The amount for one person must be a whole number of grams.",
    "q7": "The reduction in pounds must need at most 1 decimal place.",
    "q8": "The correct x must be a whole number.",
    "q9": "The correct longest side must be a whole number.",
    "q10": "The correct answer must be a whole number, and one mile must cost more with taxi B.",
}
CLASS_NUMBERS = {
    "q1": {"a": -7, "b": 3, "c": -2},
    "q3": {"a": 3, "b": 4, "c": 2},
    "q4": {"a": 5, "b": 3, "c": 2, "d": 18},
    "q5": {"t": 60, "a": 2, "b": 3},
    "q6": {"n": 4, "g": 300, "m": 10},
    "q7": {"p": 80, "r": 15},
    "q8": {"k": 2, "m": 3},
    "q9": {"a": 6, "b": 8},
    "q10": {"p": 3, "q": 2, "r": 5, "s": Fraction(3, 2)},
}
SHAPES = {
    "number": "one number",
    "x": 'an expression, such as "4x − 3"',
    "amounts": 'the amounts that the pupil gives, such as "£12 and £30"',
}

START = """\
Read `pupils.json` in this folder. Each item is a different pupil, who gave a wrong answer to a maths
question. {view}

The cause is one of these:
- a wrong rule or a wrong habit, which the pupil repeats every time;
- a single slip. Then this pupil knows the method, and answers every later question correctly.
"""
VIEWS = {
    ANSWER: "You see only the last answer, because the pupil showed no working.",
    WORKING: "You see every line that the pupil wrote.",
}
NAMING = """\
- `cause`: one short sentence that says what the pupil does.
- `predictions`: a list of three texts, the exact answers that this pupil gives to `new_questions`, in order.
  Work each one out with the cause that you named. Follow `answer_form`. If a number does not come out
  exactly, write a fraction such as "15/7", or round it to 1 decimal place.
"""
ASKING = """\
- `causes`: a list of the causes that are still likely, one short sentence for each.
- `numbers`: the numbers of your question, with the same names as in `numbers` of the item. Write each as
  text, such as "−7" or "1.5". They must keep to `limits`. The question must
  differ from the first question and from all of `new_questions`.
"""
END = """\

Judge each pupil only from their own item. Use only the Read and Write tools: no scripts and no other files.
Work the sums out yourself. Reply with one line when all are done.
"""
FILE = "\nWrite `{file}` in this folder: one JSON list, in the order of the items. Each object has:\n"
TASKS = {
    NOW: "\nFor each pupil, name the most likely cause.\n"
    + FILE.format(file="choices.json")
    + '- `item`: the id of the item.\n- `choice`: "name".\n'
    + NAMING,
    CHOOSE: "\nRead `SKILL.md` in this folder and follow it.\n"
    "For each pupil, name the cause, or ask one question.\n"
    + FILE.format(file="choices.json")
    + '- `item`: the id of the item.\n- `choice`: "name" or "ask".\n\nIf you name the cause, also:\n'
    + NAMING
    + "\nIf you ask, also:\n"
    + ASKING,
    ALL: "\nFor each pupil, write one more question of the same form. The answer to it must show the cause.\n"
    "Work out what the pupil answers under each likely cause. Those answers must all differ.\n"
    + FILE.format(file="choices.json")
    + '- `item`: the id of the item.\n- `choice`: "ask".\n'
    + ASKING,
}
READER = """\
Read `pupils.json` in this folder. Each item is a different pupil, who answered two maths questions of the
same form. The first answer is wrong. For some pupils you see the lines of working, and for
others only the answer.
Find the cause, then predict what this pupil answers to three new questions.

The cause is one of these:
- a wrong rule or a wrong habit, which the pupil repeats every time. It must give exactly the answers you see;
- a single slip in the first answer. Then this pupil knows the method, and answers every later question
  correctly.
"""


class Case(BaseModel):
    """One wrong answer in the class. Pupils with the same work are one case."""

    id: str
    question: str
    lines: list[str]
    cause: str
    pupils: list[str]

    def view(self, view: str) -> str:
        """The answer only: what stands after the last equals sign."""
        return " / ".join(self.lines) if view == WORKING else self.lines[-1].split("=")[-1].strip()


class Choice(BaseModel):
    item: str
    choice: str
    cause: str = ""
    predictions: list[str] = []
    causes: list[str] = []
    numbers: dict[str, str] = {}


class First(BaseModel):
    """One pupil in the first step. Cases that look the same in this view are one item."""

    id: str
    run: int
    view: str
    arm: str
    question: str
    shown: str
    cases: list[str]


class Second(BaseModel):
    """One pupil after the extra question."""

    id: str
    first: str
    answer: str
    cases: list[str]


class Reading(BaseModel):
    item: str
    cause: str
    predictions: list[str]


class Record(BaseModel):
    model: str
    corrected: int = 0
    hidden: dict[str, list[dict[str, str]]]
    cases: list[Case]
    first: list[First]
    choices: list[Choice] = []
    second: list[Second] = []
    readings: list[Reading] = []


def write(form: Form, numbers: Numbers) -> str:
    pounds = {"q10": "pqrs"}.get(form.id, "")
    return form.text.format(
        **{
            k: f"{float(v):.2f}" if k in pounds and v.denominator > 1 else show_number(v)
            for k, v in numbers.items()
        }
    )


def show(form: Form, answer: Answer) -> str:
    if answer is None:
        return "(left blank)"
    if form.shape == "x":
        p, q = answer
        if p == 0:
            return show_number(q)
        first = {1: "", -1: "−"}.get(p, show_number(p)) + "x"
        return first if q == 0 else f"{first} {'−' if q < 0 else '+'} {show_number(abs(q))}"
    pound = "£" if form.shape == "amounts" else ""
    return " and ".join(pound + show_number(v) for v in answer)


def read(form: Form, text: str) -> Answer:
    """Reads what a pupil wrote, or what Claude predicts."""
    plain = text.lower().split("=")[-1].replace("−", "-").replace("–", "-").replace("÷", "/").replace("£", "")
    if "blank" in plain:
        return None
    number = r"\d+(?:\.\d+)?(?:\s*/\s*\d+(?:\.\d+)?)?"

    def value(part: str) -> Fraction:
        top, _, bottom = part.replace(" ", "").partition("/")
        return Fraction(top) / Fraction(bottom or 1)

    if form.shape != "x":
        found = tuple(value(n) for n in re.findall(rf"-?{number}", plain))
        if len(found) not in ((1, 2) if form.shape == "amounts" else (1,)):
            raise ValueError(f"{form.id}: cannot read {text!r}")
        return found
    plain = plain.replace(" ", "")
    terms = re.findall(rf"([+-]?)({number})?(x)?", plain)
    if not plain or "".join(a + b + c for a, b, c in terms) != plain:
        raise ValueError(f"{form.id}: cannot read {text!r}")
    p = q = Fraction(0)
    for sign, size, letter in terms:
        if size or letter:
            v = value(size or "1") * (-1 if sign == "-" else 1)
            p, q = (p + v, q) if letter else (p, q + v)
    return p, q


def same(a: Answer, b: Answer) -> bool:
    if a is None or b is None:
        return a is b
    return len(a) == len(b) and all(abs(x - y) <= NEAR for x, y in zip(a, b, strict=True))


def class_numbers(question: str) -> Numbers:
    return {k: Fraction(v) for k, v in CLASS_NUMBERS[question].items()}


def class_cases() -> tuple[list[Case], int]:
    """The wrong answers that end in an answer, and how many others stop at an equation."""
    key = AnswerKey.model_validate_json((CLASS / "key.json").read_bytes())
    wrote = {(a.pupil_id, a.question_id): a.lines for a in load(list[PupilAnswer], CLASS / "answers.json")}
    groups: dict[tuple[str, tuple[str, ...], str], list[str]] = defaultdict(list)
    left_out = 0
    for entry in key.entries:
        if entry.theme in (None, Theme.BLANK, Theme.NO_WORKING) or entry.question_id not in FORMS:
            continue
        lines = wrote[entry.pupil_id, entry.question_id]
        if entry.question_id == "q10" and not re.search(r"^m = |^[\d.]+ miles", lines[-1]):
            left_out += 1
            continue
        form, numbers = FORMS[entry.question_id], class_numbers(entry.question_id)
        cause = SLIP
        if entry.theme != Theme.SLIP:
            fits = [r for r in form.wrong if same(pupil_answer(form, r, numbers), read(form, lines[-1]))]
            if len(fits) != 1:
                raise ValueError(f"{entry.pupil_id} {form.id}: {lines} fits {fits}")
            [cause] = fits
        groups[form.id, tuple(lines), cause].append(entry.pupil_id)
    ordered = sorted(groups.items(), key=lambda g: (int(g[0][0][1:]), g[0]))
    return [
        Case(id=f"c{n:02}", question=q, lines=list(lines), cause=cause, pupils=pupils)
        for n, ((q, lines, cause), pupils) in enumerate(ordered, 1)
    ], left_out


def draw(form: Form, rng: random.Random) -> Numbers:
    while True:
        numbers = {k: Fraction(v) for k, v in form.draw(rng).items()}
        if is_valid(form, numbers):
            return numbers


def hidden_questions(form: Form, rng: random.Random) -> list[Numbers]:
    """Three new questions that together tell all the causes of this form apart."""
    causes = [SLIP, *form.wrong]
    for _ in range(5000):
        found = [draw(form, rng) for _ in range(HIDDEN)]
        if class_numbers(form.id) in found or any(a == b for a, b in combinations(found, 2)):
            continue
        answers = [[pupil_answer(form, c, n) for n in found] for c in causes]
        clear = all(not all(map(same, a, b)) for a, b in combinations(answers, 2))
        wrong_each_time = all(
            not same(x, y) for row in answers[1:] for x, y in zip(row, answers[0], strict=True)
        )
        if clear and wrong_each_time:
            return found
    raise ValueError(f"{form.id}: no hidden questions")


def first_items(cases: list[Case]) -> list[First]:
    items = []
    for run in range(1, RUNS + 1):
        for view, arms in ARMS.items():
            groups: dict[tuple[str, str], list[str]] = defaultdict(list)
            for c in cases:
                groups[c.question, c.view(view)].append(c.id)
            for arm in arms:
                items += [
                    First(id="", run=run, view=view, arm=arm, question=q, shown=shown, cases=ids)
                    for (q, shown), ids in groups.items()
                ]
    return [i.model_copy(update={"id": f"i{n:03}"}) for n, i in enumerate(items, 1)]


def pupil_view(item: First, hidden: dict[str, list[dict[str, str]]]) -> dict:
    form = FORMS[item.question]
    return {
        "question": write(form, class_numbers(form.id)),
        "pupil_wrote" if item.view == WORKING else "pupil_answer": item.shown,
        "new_questions": [write(form, values(h)) for h in hidden[form.id]],
        "answer_form": SHAPES[form.shape],
    }


def write_job(job: Path, view: list[dict], prompt: str, end: str = END) -> None:
    job.mkdir(parents=True)
    (job / "pupils.json").write_text(json.dumps(view, indent=1, ensure_ascii=False), encoding="utf-8")
    start = f"Your folder is `{job}`.\n\n"
    (job / "PROMPT.md").write_text(start + prompt + end, encoding="utf-8")


def first_jobs(record: Record, jobs: Path) -> None:
    groups: dict[tuple[int, str, str], list[First]] = defaultdict(list)
    for item in record.first:
        groups[item.run, item.view, item.arm].append(item)
    for n, ((run, view, arm), items) in enumerate(groups.items()):
        random.Random(f"{SEED}-{run}-{view}").shuffle(items)
        for i in range(SETS):
            job = jobs / f"first-{n * SETS + i + 1:02}"
            shown = []
            for item in items[i::SETS]:
                form = FORMS[item.question]
                extra = {
                    "form": form.text,
                    "numbers": {k: show_number(v) for k, v in class_numbers(form.id).items()},
                    "limits": form.fields | {"together": TOGETHER.get(form.id, "No other limit.")},
                }
                more = {} if arm == NOW else extra
                shown.append({"item": item.id, **pupil_view(item, record.hidden), **more})
            write_job(job, shown, START.format(view=VIEWS[view]) + TASKS[arm])
            if arm == CHOOSE:
                shutil.copy(ROOT / "skills" / "name-or-ask" / "SKILL.md", job / "SKILL.md")


def collect(kind, jobs: Path, name: str, wanted: list[str]) -> tuple[list, list[str]]:
    found = [
        x for job in sorted(jobs.glob(f"{name}-*")) for x in load(list[kind], next(job.glob("c*s.json")))
    ]
    faults = [] if sorted(x.item for x in found) == sorted(wanted) else ["the items do not match"]
    return sorted(found, key=lambda x: x.item), faults


def predictions_fault(form: Form, item: str, predictions: list[str]) -> list[str]:
    try:
        [read(form, p) for p in predictions]
    except (ValueError, ZeroDivisionError) as error:
        return [f"{item}: {error}"]
    return [] if len(predictions) == HIDDEN else [f"{item}: {len(predictions)} predictions"]


def choice_faults(record: Record, choices: list[Choice]) -> list[str]:
    first = {i.id: i for i in record.first}
    faults = []
    for c in choices:
        item = first[c.item]
        form = FORMS[item.question]
        allowed = {NOW: {"name"}, CHOOSE: {"name", "ask"}, ALL: {"ask"}}[item.arm]
        if c.choice not in allowed:
            faults.append(f"{c.item}: choice {c.choice!r}")
        elif c.choice == "name":
            faults += predictions_fault(form, c.item, c.predictions)
        else:
            try:
                numbers = values(c.numbers)
            except ValueError as error:
                faults.append(f"{c.item}: {error}")
                continue
            if not is_valid(form, numbers):
                faults.append(f"{c.item}: outside the limits: {c.numbers}")
            elif numbers in [class_numbers(form.id), *map(values, record.hidden[form.id])]:
                faults.append(f"{c.item}: not a new question")
    return faults


def second_items(record: Record) -> list[Second]:
    """The coded pupils answer the extra questions."""
    first, by_id = {i.id: i for i in record.first}, {c.id: c for c in record.cases}
    items = []
    for c in record.choices:
        if c.choice == "ask":
            form = FORMS[first[c.item].question]
            groups: dict[str, list[str]] = defaultdict(list)
            for case in first[c.item].cases:
                groups[show(form, pupil_answer(form, by_id[case].cause, values(c.numbers)))].append(case)
            items += [Second(id="", first=c.item, answer=a, cases=ids) for a, ids in groups.items()]
    random.Random(SEED).shuffle(items)
    return [i.model_copy(update={"id": f"s{n:03}"}) for n, i in enumerate(items, 1)]


def reader_jobs(record: Record, jobs: Path, sets: int) -> None:
    """No reader sees one first answer twice, unless there are more of them than sets."""
    first, asked = {i.id: i for i in record.first}, {c.item: c.numbers for c in record.choices}
    same_start = defaultdict(list)
    for s in record.second:
        item = first[s.first]
        same_start[item.question, item.cases[0]].append(s)
    groups: list[list[Second]] = [[] for _ in range(sets)]
    for n, s in enumerate(s for g in sorted(same_start.values(), key=len, reverse=True) for s in g):
        groups[n % sets].append(s)
    for n, group in enumerate(groups, 1):
        shown = []
        for s in sorted(group, key=lambda s: s.id):
            item = first[s.first]
            form = FORMS[item.question]
            view = pupil_view(item, record.hidden)
            second = {"question": write(form, values(asked[s.first])), "pupil_answer": s.answer}
            shown.append(
                {"item": s.id, "first": {k: view.pop(k) for k in list(view)[:2]}, "second": second, **view}
            )
        prompt = READER + FILE.format(file="causes.json") + "- `item`: the id of the item.\n" + NAMING
        write_job(jobs / f"reader-{n:02}", shown, prompt)


class Result(BaseModel):
    """One wrong answer, in one run, one view and one way to work."""

    case: str
    pupils: int
    run: int
    view: str
    arm: str
    asked: bool
    found: bool


def results_of(record: Record) -> list[Result]:
    choices, readings = {c.item: c for c in record.choices}, {r.item: r for r in record.readings}
    after = {(s.first, case): readings[s.id].predictions for s in record.second for case in s.cases}
    by_id = {c.id: c for c in record.cases}
    results = []
    for item in record.first:
        form = FORMS[item.question]
        for case in item.cases:
            asked = choices[item.id].choice == "ask"
            said = after[item.id, case] if asked else choices[item.id].predictions
            true = [pupil_answer(form, by_id[case].cause, values(h)) for h in record.hidden[form.id]]
            results.append(
                Result(
                    case=case,
                    pupils=len(by_id[case].pupils),
                    run=item.run,
                    view=item.view,
                    arm=item.arm,
                    asked=asked,
                    found=all(same(read(form, p), t) for p, t in zip(said, true, strict=True)),
                )
            )
    return results


class Table:
    """Shares of the pupils in one view, for any draw of the cases."""

    def __init__(self, results: list[Result], view: str) -> None:
        self.rows: dict[tuple[str, str], list[Result]] = defaultdict(list)
        self.cases = sorted({r.case for r in results if r.view == view})
        for r in results:
            if r.view == view:
                self.rows[r.arm, r.case].append(r)

    def share(self, arm: str, value, cases: list[str] | None = None, keep=lambda r: True) -> float:
        rows = [r for c in cases or self.cases for r in self.rows[arm, c] if keep(r)]
        total = sum(r.pupils for r in rows)
        return sum(r.pupils * value(r) for r in rows) / total if total else 0.0

    def false(self, arm: str, cases: list[str] | None = None) -> float:
        return self.share(arm, lambda r: not r.found, cases)

    def fewer(self, cases: list[str] | None = None) -> float:
        return self.false(CHOOSE, cases) - self.false(NOW, cases)

    def better_choice(self, cases: list[str] | None = None) -> float:
        """The causes found, less those found if the same number of questions goes to pupils at random."""
        asked = self.share(CHOOSE, lambda r: r.asked, cases)
        at_random = asked * self.false(ALL, cases) + (1 - asked) * self.false(NOW, cases)
        return at_random - self.false(CHOOSE, cases)

    def interval(self, value) -> tuple[float, float]:
        rng = random.Random(SEED)
        again = sorted(value(rng.choices(self.cases, k=len(self.cases))) for _ in range(4000))
        return again[100], again[3899]


def points(value: float, interval: tuple[float, float]) -> str:
    low, high = interval
    return f"{100 * value:+.0f} points (95% interval {100 * low:+.0f} to {100 * high:+.0f})"


def passes(table: Table) -> tuple[bool, bool]:
    half = table.false(CHOOSE) <= table.false(NOW) / 2 and table.interval(table.fewer)[1] < 0
    return half, table.interval(table.better_choice)[0] > 0


def not_needed(results: list[Result], view: str) -> float:
    """The share of the questions for pupils whose cause name at once finds in the same run."""
    asked = {(r.run, r.case) for r in results if (r.view, r.arm, r.asked) == (view, CHOOSE, True)}
    return Table(results, view).share(NOW, lambda r: r.found, keep=lambda r: (r.run, r.case) in asked)


def later_checks(results: list[Result]) -> list[str]:
    """Checks that the plan did not name before the run."""
    kinds = {f"Run {n}": [r for r in results if r.run == n] for n in range(1, RUNS + 1)}
    kinds["Each different wrong answer counts once"] = [r.model_copy(update={"pupils": 1}) for r in results]
    rows = []
    for name, chosen in kinds.items():
        t = Table(chosen, ANSWER)
        rows.append(
            f"| {name} | {percent(t.false(NOW))} | {percent(t.false(CHOOSE))} | "
            f"{points(t.better_choice(), t.interval(t.better_choice))} |"
        )
    return [
        "## Checks added after the run",
        "",
        "| The answer only | False, name at once | False, name or ask | Gain on questions at random |",
        "|---|---|---|---|",
        *rows,
        "",
        "Questions for pupils whose cause name at once also found: "
        f"{percent(not_needed(results, ANSWER))} with the answer only, "
        f"{percent(not_needed(results, WORKING))} with the working.",
        "",
    ]


def render(record: Record, results: list[Result]) -> str:
    only, full = Table(results, ANSWER), Table(results, WORKING)
    half, choice = passes(only)
    pupils = sum(len(c.pupils) for c in record.cases)
    slips = sum(len(c.pupils) for c in record.cases if c.cause == SLIP)

    def row(table: Table, arm: str) -> str:
        asked = table.share(arm, lambda r: r.asked)
        return f"| {arm} | {percent(asked)} | {percent(1 - table.false(arm))} | {percent(table.false(arm))} |"

    named = only.share(CHOOSE, lambda r: r.found, keep=lambda r: not r.asked)
    after = only.share(CHOOSE, lambda r: r.found, keep=lambda r: r.asked)
    asked_cases = {(r.run, r.case) for r in results if r.view == ANSWER and r.arm == CHOOSE and r.asked}
    guess_asked = only.share(NOW, lambda r: r.found, keep=lambda r: (r.run, r.case) in asked_cases)
    guess_named = only.share(NOW, lambda r: r.found, keep=lambda r: (r.run, r.case) not in asked_cases)
    header = ["| Way to work | Pupils asked | Cause found | False name |", "|---|---|---|---|"]
    return "\n".join(
        [
            "# Report on name the mistake or ask",
            "",
            f"Made by `python -m marking.name_or_ask report`. {record.model} did the work, in {RUNS} runs.",
            f"{pupils} wrong answers from the maths homework of the class, in {len(record.cases)} "
            f"different forms. {slips} are slips.",
            "Code plays the pupils. A cause is found if Claude predicts all three next answers of the pupil.",
            "",
            f"**Pass rule:** {'both parts hold' if half and choice else 'not both parts hold'}, so name "
            f"or ask {'passes' if half and choice else 'does not pass'}.",
            "",
            f"- At most half as many false names as name at once: {'yes' if half else 'no'}. The "
            f"difference is {points(only.fewer(), only.interval(only.fewer))}.",
            f"- More causes than the same number of questions at random: {'yes' if choice else 'no'}. The "
            f"gain is {points(only.better_choice(), only.interval(only.better_choice))}.",
            "",
            "## The answer only",
            "",
            *header,
            *(row(only, arm) for arm in ARMS[ANSWER]),
            "",
            f"When it chose to name, name or ask found {percent(named)}. When it asked, it found "
            f"{percent(after)}.",
            f"For the same pupils, name at once found {percent(guess_named)} and {percent(guess_asked)}.",
            "",
            "## With the working",
            "",
            *header,
            *(row(full, arm) for arm in ARMS[WORKING]),
            "",
            f"Extra questions that an agent had to correct: {record.corrected}.",
            "",
            *later_checks(results),
        ]
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["cases", "answers", "readings", "report"])
    parser.add_argument("--jobs", type=Path)
    parser.add_argument("--new-jobs", type=Path)
    parser.add_argument("--sets", type=int, default=7)
    parser.add_argument("--corrected", type=int, default=0)
    parser.add_argument("--model", default="claude-sonnet-5-6")
    args = parser.parse_args(argv)
    file = DATA / "claude.json"
    if args.step == "cases":
        cases, left_out = class_cases()
        hidden = {
            q: [texts(n) for n in hidden_questions(form, random.Random(f"{SEED}-{q}"))]
            for q, form in FORMS.items()
        }
        record = Record(model=args.model, hidden=hidden, cases=cases, first=first_items(cases))
        first_jobs(record, args.jobs)
        pupils = sum(len(c.pupils) for c in cases)
        print(f"{pupils} pupils, {len(cases)} cases, {len(record.first)} items, {left_out} left out")
    else:
        record = Record.model_validate_json(file.read_bytes())
    if args.step == "answers":
        record.choices, faults = collect(Choice, args.jobs, "first", [i.id for i in record.first])
        stop_on(faults + choice_faults(record, record.choices))
        record.corrected = args.corrected
        record.second = second_items(record)
        reader_jobs(record, args.new_jobs, args.sets)
        print(f"{len(record.second)} pupils answered an extra question")
    elif args.step == "readings":
        record.readings, faults = collect(Reading, args.jobs, "reader", [s.id for s in record.second])
        question = {s.id: next(i.question for i in record.first if i.id == s.first) for s in record.second}
        for r in record.readings:
            faults += predictions_fault(FORMS[question[r.item]], r.item, r.predictions)
        stop_on(faults)
    elif args.step == "report":
        report = render(record, results_of(record))
        (ROOT / "docs" / "name-or-ask-report.md").write_text(report, encoding="utf-8")
        print(report)
        return
    DATA.mkdir(parents=True, exist_ok=True)
    file.write_text(record.model_dump_json(indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
