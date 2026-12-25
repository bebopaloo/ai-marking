"""Tests if Claude makes fewer false names when code first runs its list of possible wrong rules.

`cases` makes new pupils and the jobs for the lists and for name or ask. `lists` tests the rules and makes the
jobs where Claude sees the result. `answers` lets the pupils answer, and makes the jobs of the readers.
`readings` saves those, and `report` scores all of it. No AI judges another AI.
"""

from __future__ import annotations

import argparse
import random
import shutil
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from pydantic import BaseModel

from marking.follow_up import SHAPES, SLIP, load, percent, stop_on, texts, values
from marking.name_or_ask import (
    ANSWER,
    CHOOSE,
    FILE,
    NAMING,
    READER,
    START,
    TASKS,
    VIEWS,
    same,
    write_job,
)
from marking.rule_language import RuleError, run
from marking.rules import (
    BY_ID,
    FORMS,
    TOGETHER,
    Answer,
    Form,
    Numbers,
    draw,
    is_valid,
    pupil_answer,
    read,
    show,
    write,
)

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "rules-as-code"
SEED = 3601
# The rules of the first two look at digits, and are not arithmetic. The third almost never gives a doubt.
LEFT_OUT = {"largest_decimal", "significant", "percent_off"}
USED = [f for f in FORMS if f.id not in LEFT_OUT]
# For each kind of question, and for each of the two groups: clear, and in doubt.
RULE_PUPILS, SLIP_PUPILS = 4, 2
HIDDEN = 3
MAX_RULES = 10
SETS = 7
CODE, ALONE = "rules as code", "code alone"
ARMS = (CHOOSE, CODE, ALONE)
OTHER = "other"

RESULTS = {
    "number": "one number",
    "fraction": "one number",
    "shares": "a list of the two shares, such as `[x, y]`",
    "n": "a list of two numbers: the number in front of n, then the number alone. For 4n − 3 it is `[4, -3]`",
}
LISTING = """\
Read `SKILL.md` in this folder and follow it. The kinds of question are in `questions.json` in this folder.

Write `lists.json` in this folder: one JSON list, in the order of the questions. Each object has:
- `form`: the id of the kind of question.
- `correct`: the correct method, as one line of code that gives `result`.
- `rules`: a list of at most 10 objects, the most common first. Each has `rule`, one short sentence that says
  what the pupil does, and `code`, one line that gives `result`.
"""
PICK = """\
- `rule`: the id of the rule that you name, or "slip" for a single slip, or "other" for another wrong rule.
- `cause`: one short sentence that says what the pupil does.
- `predictions`: only for "other": a list of three texts, the exact answers that this pupil gives to
  `new_questions`, in order. Follow `answer_form`. For all others, code works out the answers.
"""
DECIDE = (
    START.format(view=VIEWS[ANSWER])
    + """
Read `SKILL.md` in this folder and follow it, with one change. Code did a part of the work for you. It ran a
list of possible wrong rules on the pupil's question. `rules_tested` is the length of that list, with the most
common rule first. `rules_that_fit` holds each rule that gives exactly the pupil's answer.

- The list is not complete. Another rule can also give this answer.
- If two or more rules fit, the answer alone cannot tell them apart.
- A slip is always possible, and code cannot test for one.

For each pupil, name the cause, or ask one more question. If you ask, code writes the question for you.
"""
    + FILE.format(file="choices.json")
    + '- `item`: the id of the item.\n- `choice`: "name" or "ask".\n\nIf you name the cause, also:\n'
    + PICK
)
READ_CODE = (
    READER
    + """
Code ran a list of possible wrong rules on both questions. `rules_that_fit` holds each rule that gives exactly
both answers. The list is not complete. If the second answer is correct, `second_is_correct` is true.
"""
    + FILE.format(file="causes.json")
    + "- `item`: the id of the item.\n"
    + PICK
)


class Case(BaseModel):
    id: str
    form: str
    numbers: dict[str, str]
    cause: str
    answer: list[str]
    doubt: bool  # Two or more of our wrong rules give this answer.

    def wrote(self) -> Answer:
        return tuple(Fraction(v) for v in self.answer)


class Rule(BaseModel):
    id: str = ""
    rule: str
    code: str


class RuleList(BaseModel):
    form: str
    correct: str
    rules: list[Rule]


class Choice(BaseModel):
    """What Claude decides for one case, or names after a question."""

    item: str
    choice: str = "name"
    rule: str = OTHER
    cause: str = ""
    predictions: list[str] = []
    causes: list[str] = []
    numbers: dict[str, str] = {}


class Record(BaseModel):
    model: str
    corrected: int = 0
    dropped: list[str] = []
    hidden: dict[str, list[dict[str, str]]]
    cases: list[Case]
    lists: list[RuleList] = []
    choices: dict[str, list[Choice]] = {}
    readings: dict[str, list[Choice]] = {}


def slip(form: Form, correct: Answer, rng: random.Random) -> Answer:
    """One number of the correct answer is a little wrong, or two of its digits change places."""
    parts = list(correct)
    place = rng.randrange(len(parts))
    value = parts[place]
    steps = [value + s for s in (1, -1, 2, -2, 10, -10)]
    if value.denominator > 1 and form.shape == "fraction":
        steps = [value + Fraction(s, value.denominator) for s in (1, -1, 2, -2)]
    elif value.denominator == 1 and abs(value) >= 12:
        tens, ones = divmod(abs(int(value)), 10)
        turned = (tens // 10 * 10 + ones) * 10 + tens % 10
        steps += [Fraction(turned if value > 0 else -turned)] * 2
    good = [s for s in steps if s != value and s != 0 and (s > 0 or form.id in SIGNED)]
    parts[place] = rng.choice(good)
    return tuple(parts)


SIGNED = {"order", "subtract", "equation", "nth_term", "gradient"}  # A negative answer can be correct here.


def hidden_questions(form: Form, rng: random.Random) -> list[Numbers]:
    """Three questions that together tell all our causes apart."""
    for _ in range(20_000):
        found = [draw(form, rng) for _ in range(HIDDEN)]
        answers = [[pupil_answer(form, c, n) for n in found] for c in [SLIP, *form.wrong]]
        if any(a == b for a, b in combinations(found, 2)) or any(None in row for row in answers):
            continue
        if not any(all(map(same, a, b)) for a, b in combinations(answers, 2)):
            return found
    raise ValueError(f"{form.id}: no hidden questions")


def make_cases(seed: int = SEED) -> tuple[list[Case], dict[str, list[dict[str, str]]]]:
    cases, hidden = [], {}
    for form in USED:
        rng = random.Random(f"{seed}-{form.id}")
        chosen = hidden_questions(form, rng)
        hidden[form.id] = [texts(n) for n in chosen]
        seen: list[tuple[Numbers, Answer]] = []
        for doubt in (False, True):
            for n in range(RULE_PUPILS + SLIP_PUPILS):
                slips = n >= RULE_PUPILS
                while True:
                    numbers = draw(form, rng)
                    correct = pupil_answer(form, SLIP, numbers)
                    cause = rng.choice(list(form.wrong))
                    answer = pupil_answer(form, cause, numbers)
                    if slips and not doubt:
                        answer = slip(form, correct, rng)
                    fit = sum(pupil_answer(form, rule, numbers) == answer for rule in form.wrong)
                    right_group = fit >= 2 if doubt else fit == (0 if slips else 1)
                    used = numbers in chosen or any(numbers == old for old, _ in seen)
                    if right_group and not used and answer not in (None, correct, (0,)):
                        break
                seen.append((numbers, answer))
                cases.append(
                    Case(
                        id="",
                        form=form.id,
                        numbers=texts(numbers),
                        cause=SLIP if slips else cause,
                        answer=[str(v) for v in answer],
                        doubt=doubt,
                    )
                )
    random.Random(seed).shuffle(cases)
    return [c.model_copy(update={"id": f"c{n:03}"}) for n, c in enumerate(cases, 1)], hidden


def behaviour(code: str, form: Form, tries: int = 40) -> list[Answer]:
    rng = random.Random(f"behaviour-{form.id}")
    return [run(code, draw(form, rng)) for _ in range(tries)]


def tested_list(written: RuleList) -> tuple[RuleList, list[str], list[str]]:
    """The rules that work, the faults to correct, and the rules that say the same as an earlier one."""
    form = BY_ID[written.form]
    size = 2 if form.shape in ("shares", "n") else 1
    rng = random.Random(f"behaviour-{form.id}")
    correct = [pupil_answer(form, SLIP, draw(form, rng)) for _ in range(40)]
    faults, dropped, kept, seen = [], [], [], [correct]
    if len(written.rules) > MAX_RULES:
        faults.append(f"{form.id}: {len(written.rules)} rules")
    for number, rule in enumerate([Rule(rule=SLIP, code=written.correct), *written.rules]):
        try:
            answers = behaviour(rule.code, form)
        except RuleError as error:
            faults.append(f"{form.id}: {rule.code}: {error}")
            continue
        if any(a is not None and len(a) != size for a in answers):
            faults.append(f"{form.id}: {rule.code}: gives the wrong number of answers")
        elif number == 0:
            if answers != correct:
                faults.append(f"{form.id}: {rule.code}: is not the correct method")
        elif answers in seen:
            dropped.append(f"{form.id}: {rule.code}")
        else:
            seen.append(answers)
            kept.append(rule.model_copy(update={"id": f"r{len(kept) + 1}"}))
    return written.model_copy(update={"rules": kept}), faults, dropped


def fits(rules: RuleList, asked: list[tuple[Numbers, Answer]]) -> list[Rule]:
    return [r for r in rules.rules if all(run(r.code, n) == a for n, a in asked)]


def best_question(form: Form, rules: RuleList, fit: list[Rule], avoid: list[Numbers], seed: str) -> Numbers:
    """Numbers where the rules that fit all give different answers. Then as many other rules as possible."""
    rng = random.Random(seed)
    best, top = None, (-1, -1)
    for _ in range(300):
        numbers = draw(form, rng)
        if numbers in avoid:
            continue
        answers = {r.id: run(r.code, numbers) for r in rules.rules}
        correct = run(rules.correct, numbers)
        score = len({correct, *(answers[r.id] for r in fit)}), len({correct, *answers.values()})
        if score > top:
            best, top = numbers, score
    return best


class Bench:
    """What each part of the test needs to know about a case."""

    def __init__(self, record: Record) -> None:
        self.record = record
        self.cases = {c.id: c for c in record.cases}
        self.lists = {x.form: x for x in record.lists}
        self.choices = {(a, c.item): c for a, found in record.choices.items() for c in found}
        self.chosen: dict[tuple, Numbers] = {}
        self.readings = {(a, c.item): c for a, found in record.readings.items() for c in found}

    def first(self, case: Case) -> tuple[Numbers, Answer]:
        return values(case.numbers), case.wrote()

    def hidden(self, case: Case) -> list[Numbers]:
        return [values(h) for h in self.record.hidden[case.form]]

    def fit(self, case: Case) -> list[Rule]:
        return fits(self.lists[case.form], [self.first(case)])

    def question(self, arm: str, case: Case) -> Numbers:
        """The extra question. Claude wrote it for name or ask, and code chooses it for the others."""
        if arm == CHOOSE:
            return values(self.choices[arm, case.id].numbers)
        avoid = [values(case.numbers), *self.hidden(case)]
        return self.best(self.lists[case.form], self.fit(case), avoid, f"{SEED}-{case.id}")

    def best(self, rules: RuleList, fit: list[Rule], avoid: list[Numbers], seed: str) -> Numbers:
        """Each question is chosen once, because the choice is slow."""
        key = (seed, *(r.id for r in fit))
        if key not in self.chosen:
            self.chosen[key] = best_question(BY_ID[rules.form], rules, fit, avoid, seed)
        return self.chosen[key]

    def both(self, arm: str, case: Case) -> list[tuple[Numbers, Answer]]:
        numbers = self.question(arm, case)
        return [self.first(case), (numbers, pupil_answer(BY_ID[case.form], case.cause, numbers))]

    def by_rule(self, case: Case, rule: str) -> list[Answer]:
        rules = self.lists[case.form]
        code = rules.correct if rule == SLIP else next(r.code for r in rules.rules if r.id == rule)
        return [run(code, h) for h in self.hidden(case)]

    def patient(self, case: Case, limit: int) -> tuple[int, str]:
        """Code alone, but it asks until one cause is left: the number of questions, and the rule it names."""
        rules, form = self.lists[case.form], BY_ID[case.form]
        left = self.fit(case)
        if len(left) < 2:
            return 0, left[0].id if left else SLIP
        slip_left, used = True, [values(case.numbers), *self.hidden(case)]
        for asked in range(1, limit + 1):
            seed = f"{SEED}-{case.id}" + (f"-{asked}" if asked > 1 else "")
            numbers = self.best(rules, left, used, seed)
            answer = pupil_answer(form, case.cause, numbers)
            slip_left = slip_left and answer == run(rules.correct, numbers)
            left = fits(rules.model_copy(update={"rules": left}), [(numbers, answer)])
            used.append(numbers)
            if len(left) + slip_left < 2:
                break
        return asked, SLIP if slip_left or not left else left[0].id

    def is_found(self, case: Case, rule: str) -> bool:
        true = [pupil_answer(BY_ID[case.form], case.cause, h) for h in self.hidden(case)]
        return all(map(same, self.by_rule(case, rule), true))

    def predicted(self, case: Case, said: Choice) -> list[Answer]:
        if said.rule != OTHER:
            return self.by_rule(case, said.rule)
        return [read(BY_ID[case.form], p) for p in said.predictions]

    def alone(self, case: Case) -> tuple[bool, str]:
        """Code decides without Claude: if it asks, and the rule that it names."""
        fit = self.fit(case)
        if len(fit) < 2:
            return False, fit[0].id if fit else SLIP
        both = self.both(ALONE, case)
        if both[1][1] == run(self.lists[case.form].correct, both[1][0]):
            return True, SLIP
        left = fits(self.lists[case.form], both)
        return True, left[0].id if left else SLIP


def pupil_view(case: Case, hidden: list[dict[str, str]]) -> dict:
    form = BY_ID[case.form]
    return {
        "item": case.id,
        "question": write(form, values(case.numbers)),
        "pupil_answer": show(form, case.wrote()),
        "new_questions": [write(form, values(h)) for h in hidden],
        "answer_form": SHAPES[form.shape],
    }


def limits(form: Form) -> dict[str, str]:
    return form.fields | {"together": TOGETHER.get(form.id, "No other limit.")}


def first_jobs(record: Record, jobs: Path) -> None:
    kinds = [
        {
            "form": f.id,
            "question": f.text.replace("_}", "}"),
            "numbers": limits(f),
            "result": RESULTS[f.shape],
        }
        for f in USED
    ]
    for i in range(2):
        job = jobs / f"list-{i + 1}"
        write_job(job, kinds[i::2], LISTING)
        (job / "pupils.json").rename(job / "questions.json")
        shutil.copy(ROOT / "skills" / "write-wrong-rules" / "SKILL.md", job / "SKILL.md")
    for i in range(SETS):
        view = []
        for case in record.cases[i::SETS]:
            form = BY_ID[case.form]
            shown = {k: v.replace("-", "−") for k, v in case.numbers.items()}
            extra = {"form": form.text.replace("_}", "}"), "numbers": shown, "limits": limits(form)}
            view.append(pupil_view(case, record.hidden[case.form]) | extra)
        job = jobs / f"ask-{i + 1}"
        write_job(job, view, START.format(view=VIEWS[ANSWER]) + TASKS[CHOOSE])
        shutil.copy(ROOT / "skills" / "name-or-ask" / "SKILL.md", job / "SKILL.md")


def decide_jobs(bench: Bench, jobs: Path) -> None:
    for i in range(SETS):
        view = []
        for case in bench.record.cases[i::SETS]:
            fit = [{"id": r.id, "rule": r.rule} for r in bench.fit(case)]
            found = {"rules_tested": len(bench.lists[case.form].rules), "rules_that_fit": fit}
            view.append(pupil_view(case, bench.record.hidden[case.form]) | found)
        job = jobs / f"code-{i + 1}"
        write_job(job, view, DECIDE)
        shutil.copy(ROOT / "skills" / "name-or-ask" / "SKILL.md", job / "SKILL.md")


def asked_cases(bench: Bench, arm: str) -> list[Case]:
    return [c for c in bench.record.cases if bench.choices[arm, c.id].choice == "ask"]


def reader_jobs(bench: Bench, jobs: Path, size: int = 20) -> None:
    for arm, name, prompt in (
        (
            CHOOSE,
            "ask",
            READER + FILE.format(file="causes.json") + "- `item`: the id of the item.\n" + NAMING,
        ),
        (CODE, "code", READ_CODE),
    ):
        asked = asked_cases(bench, arm)
        sets = -(-len(asked) // size)
        for i in range(sets):
            view = []
            for case in asked[i::sets]:
                form = BY_ID[case.form]
                numbers, answer = bench.both(arm, case)[1]
                shown = pupil_view(case, bench.record.hidden[case.form])
                first = {k: shown.pop(k) for k in ("question", "pupil_answer")}
                second = {"question": write(form, numbers), "pupil_answer": show(form, answer)}
                shown = {"item": shown.pop("item"), "first": first, "second": second, **shown}
                if arm == CODE:
                    left = fits(bench.lists[case.form], bench.both(arm, case))
                    shown["rules_that_fit"] = [{"id": r.id, "rule": r.rule} for r in left]
                    shown["second_is_correct"] = answer == run(bench.lists[case.form].correct, numbers)
                view.append(shown)
            write_job(jobs / f"{name}-{i + 1}", view, prompt)


def named_faults(bench: Bench, said: Choice) -> list[str]:
    case = bench.cases[said.item]
    if said.rule not in (OTHER, SLIP, *(r.id for r in bench.lists[case.form].rules)):
        return [f"{said.item}: no rule {said.rule!r}"]
    if said.rule == OTHER:
        try:
            [read(BY_ID[case.form], p) for p in said.predictions]
        except (ValueError, ZeroDivisionError) as error:
            return [f"{said.item}: {error}"]
        if len(said.predictions) != HIDDEN:
            return [f"{said.item}: {len(said.predictions)} predictions"]
    return []


def choice_faults(bench: Bench, arm: str, said: Choice) -> list[str]:
    if said.choice == "name":
        return named_faults(bench, said)
    if said.choice != "ask":
        return [f"{said.item}: choice {said.choice!r}"]
    if arm == CODE:
        return []
    case = bench.cases[said.item]
    try:
        numbers = values(said.numbers)
    except ValueError as error:
        return [f"{said.item}: {error}"]
    if not is_valid(BY_ID[case.form], numbers):
        return [f"{said.item}: outside the limits: {said.numbers}"]
    if numbers in [values(case.numbers), *bench.hidden(case)]:
        return [f"{said.item}: not a new question"]
    return []


def collect(jobs: Path, name: str, wanted: list[str]) -> list[Choice]:
    found = [
        c for job in sorted(jobs.glob(f"{name}-*")) for c in load(list[Choice], next(job.glob("c*s.json")))
    ]
    if sorted(c.item for c in found) != sorted(wanted):
        stop_on([f"{name}: the items do not match"])
    return sorted(found, key=lambda c: c.item)


class Result(BaseModel):
    case: str
    arm: str
    asked: bool
    found: bool


def results_of(bench: Bench) -> list[Result]:
    results = []
    for case in bench.record.cases:
        true = [pupil_answer(BY_ID[case.form], case.cause, h) for h in bench.hidden(case)]
        for arm in ARMS:
            if arm == ALONE:
                asked, rule = bench.alone(case)
                said = bench.by_rule(case, rule)
            else:
                asked = bench.choices[arm, case.id].choice == "ask"
                said = bench.predicted(case, (bench.readings if asked else bench.choices)[arm, case.id])
            found = all(same(p, t) for p, t in zip(said, true, strict=True))
            results.append(Result(case=case.id, arm=arm, asked=asked, found=found))
    return results


class Table:
    def __init__(self, results: list[Result]) -> None:
        self.rows = {(r.arm, r.case): r for r in results}
        self.cases = sorted({r.case for r in results})

    def share(self, arm: str, keep, cases: list[str] | None = None) -> float:
        chosen = cases or self.cases
        return sum(keep(self.rows[arm, c]) for c in chosen) / len(chosen)

    def asked(self, arm: str, cases: list[str] | None = None) -> float:
        return self.share(arm, lambda r: r.asked, cases)

    def false(self, arm: str, cases: list[str] | None = None) -> float:
        return self.share(arm, lambda r: not r.found, cases)

    def helped(self, cases: list[str] | None = None, arm: str = CODE) -> float:
        """The false names of name or ask, after it gets as many questions as the other way to work."""
        named = 1 - self.asked(CHOOSE, cases)
        more = max(0.0, self.asked(arm, cases) - self.asked(CHOOSE, cases))
        false_named = self.share(CHOOSE, lambda r: not r.found and not r.asked, cases)
        return self.false(CHOOSE, cases) - (false_named * more / named if named else 0)

    def fewer(self, cases: list[str] | None = None, arm: str = CODE) -> float:
        return self.false(arm, cases) - self.helped(cases, arm)

    def interval(self, value, kinds: dict[str, str] | None = None) -> tuple[float, float]:
        """Draws the cases again, or whole kinds of question if the kind of each case is given."""
        groups: dict[str, list[str]] = {}
        for case in self.cases:
            groups.setdefault(kinds[case] if kinds else case, []).append(case)
        rng, names = random.Random(SEED), list(groups)
        again = sorted(
            value([c for g in rng.choices(names, k=len(names)) for c in groups[g]]) for _ in range(4000)
        )
        return again[100], again[3899]


def coverage(record: Record) -> tuple[int, int]:
    """How many of our wrong rules are in Claude's lists, by what they do."""
    found = total = 0
    for written in record.lists:
        form = BY_ID[written.form]
        claude = [behaviour(r.code, form) for r in written.rules]
        for rule in form.wrong:
            rng = random.Random(f"behaviour-{form.id}")
            ours = [pupil_answer(form, rule, draw(form, rng)) for _ in range(40)]
            total += 1
            found += ours in claude
    return found, total


def exact_points(value: float, interval: tuple[float, float]) -> str:
    low, high = interval
    return f"{100 * value:+.1f} points (95% interval {100 * low:+.1f} to {100 * high:+.1f})"


def later_checks(bench: Bench, table: Table) -> list[str]:
    """Checks that the plan did not name before the run."""
    kinds = {c.id: c.form for c in bench.record.cases}

    def alone(cases: list[str] | None = None) -> float:
        return table.fewer(cases, ALONE)

    rows = []
    for limit in (1, 2, 3):
        found = [
            (asked, bench.is_found(c, rule))
            for c in bench.record.cases
            for asked, rule in [bench.patient(c, limit)]
        ]
        rows.append(
            f"| {limit} | {sum(asked > 0 for asked, _ in found)} | {sum(asked for asked, _ in found)} | "
            f"{sum(not ok for _, ok in found)} |"
        )
    return [
        "## Checks added after the run",
        "",
        f"- Rules as code, if we draw whole kinds of question again: "
        f"{exact_points(table.fewer(), table.interval(table.fewer, kinds))}.",
        f"- Code alone in place of rules as code: {exact_points(alone(), table.interval(alone))}.",
        "",
        "Code alone, if it can ask one pupil more than one question:",
        "",
        "| Questions for each pupil, at most | Pupils asked | Questions | Number of false names |",
        "|---|---|---|---|",
        *rows,
        "",
    ]


def render(record: Record) -> str:
    bench = Bench(record)
    results = results_of(bench)
    table = Table(results)
    doubt = {c.id for c in record.cases if c.doubt}
    groups = {
        "All": table,
        "In doubt": Table([r for r in results if r.case in doubt]),
        "Clear": Table([r for r in results if r.case not in doubt]),
    }
    low, high = table.interval(table.fewer)
    fit = Counter(min(len(bench.fit(c)), 2) for c in record.cases)
    held, ours = coverage(record)
    rows = [
        f"| {name} | {arm} | {percent(t.asked(arm))} | {percent(1 - t.false(arm))} | "
        f"{percent(t.false(arm))} | {sum(not t.rows[arm, c].found for c in t.cases)} |"
        for name, t in groups.items()
        for arm in ARMS
    ]
    slips = sum(c.cause == SLIP for c in record.cases)
    return "\n".join(
        [
            "# Report on wrong rules as code",
            "",
            f"Made by `python -m marking.rules_as_code report`. {record.model} did the work, in one run.",
            f"{len(record.cases)} new wrong answers to {len(USED)} kinds of maths question. {slips} are "
            f"slips. For {len(doubt)}, two or more of our wrong rules give the answer.",
            "Code plays the pupils. A cause is found if it gives all three next answers of the pupil.",
            "",
            f"**Pass rule:** rules as code {'passes' if high < 0 else 'does not pass'}. After name "
            "or ask gets as many questions, the difference",
            f"in false names is {exact_points(table.fewer(), (low, high))}.",
            "",
            "| Cases | Way to work | Pupils asked | Cause found | False name | Number of false names |",
            "|---|---|---|---|---|---|",
            *rows,
            "",
            "With as many questions as rules as code, name or ask has "
            f"{percent(table.helped())} false names over all cases.",
            "",
            "## The lists",
            "",
            f"Claude wrote {sum(len(x.rules) for x in record.lists)} different wrong rules. They hold "
            f"{held} of our {ours} rules. Code removed {len(record.dropped)} that repeat another rule or the "
            "correct method.",
            f"No rule fits {fit[0]} of the wrong answers, one rule fits {fit[1]}, and two or more fit "
            f"{fit[2]}.",
            f"Lines or questions that an agent had to correct: {record.corrected}.",
            "",
            *later_checks(bench, table),
        ]
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["cases", "lists", "answers", "readings", "report"])
    parser.add_argument("--jobs", type=Path)
    parser.add_argument("--new-jobs", type=Path)
    parser.add_argument("--corrected", type=int, default=0)
    parser.add_argument("--model", default="claude-sonnet-5-6")
    args = parser.parse_args(argv)
    file = DATA / "claude.json"
    if args.step == "cases":
        cases, hidden = make_cases()
        record = Record(model=args.model, hidden=hidden, cases=cases)
        first_jobs(record, args.jobs)
    else:
        record = Record.model_validate_json(file.read_bytes())
    record.corrected += args.corrected
    ids = [c.id for c in record.cases]
    if args.step == "lists":
        found = [
            x for job in sorted(args.jobs.glob("list-*")) for x in load(list[RuleList], job / "lists.json")
        ]
        faults = (
            [] if sorted(x.form for x in found) == sorted(f.id for f in USED) else ["the kinds do not match"]
        )
        tested = [tested_list(x) for x in found]
        stop_on(faults + [f for t in tested for f in t[1]])
        record.lists = [t[0] for t in tested]
        record.dropped = [d for t in tested for d in t[2]]
        decide_jobs(Bench(record), args.new_jobs)
    elif args.step == "answers":
        record.choices = {arm: collect(args.jobs, n, ids) for arm, n in ((CHOOSE, "ask"), (CODE, "code"))}
        bench = Bench(record)
        for said in record.choices[CHOOSE]:
            said.rule = OTHER
        stop_on(
            [f for arm, found in record.choices.items() for c in found for f in choice_faults(bench, arm, c)]
        )
        reader_jobs(bench, args.new_jobs)
    elif args.step == "readings":
        bench = Bench(record)
        record.readings = {
            arm: collect(args.jobs, n, [c.id for c in asked_cases(bench, arm)])
            for arm, n in ((CHOOSE, "ask"), (CODE, "code"))
        }
        stop_on([f for found in record.readings.values() for c in found for f in named_faults(bench, c)])
    elif args.step == "report":
        report = render(record)
        (ROOT / "docs" / "rules-as-code-report.md").write_text(report, encoding="utf-8")
        print(report)
        return
    DATA.mkdir(parents=True, exist_ok=True)
    file.write_text(record.model_dump_json(indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
