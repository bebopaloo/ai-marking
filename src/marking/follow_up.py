"""Tests if one follow-up question finds the cause of a wrong answer. The pupils are code.

`cases` picks the first questions and makes the jobs for the two kinds of extra question. `questions` checks
and saves them. `readers` makes the jobs of the readers, and `readings` checks and saves what they predict.
`report` compares the predictions with what each pupil really answers.
"""

from __future__ import annotations

import argparse
import json
import random
import shutil
from fractions import Fraction
from pathlib import Path
from statistics import mean

from pydantic import BaseModel, TypeAdapter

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
DATA = ROOT / "data" / "follow-up"
SEED = 3301
PER_FORM = 3
MAX_RULES = 3
HIDDEN = 3
SLIP = "slip"
NONE, PRACTICE, FOLLOW_UP = "no extra question", "practice question", "follow-up question"
ARMS = (PRACTICE, FOLLOW_UP)
POINTS = 0.10
DRAWS = 500
# In trial cases from another seed, a random question often leaves doubt in these forms. Fixed before the run.
DOUBTFUL = {"subtract", "largest_decimal", "ratio", "mean", "significant"}
SHAPES = {
    "number": "one number, as a decimal or a fraction",
    "fraction": 'a whole number, or a fraction in its simplest form, such as "3/4"',
    "shares": 'two numbers, such as "12 and 30"',
    "n": 'an expression, such as "4n − 3"',
}

FOLLOW_UP_TASK = """\
Read `SKILL.md` in this folder and follow it. The cases are in `cases.json` in this folder.
Each case is a different pupil. Write `questions.json` in this folder: one JSON list, in the order of the
cases, with one object for each case, in the shape that `SKILL.md` gives.

Use only the Read and Write tools: no scripts and no other files. Work the sums out yourself.
Reply with one line when all are done.
"""

PRACTICE_TASK = """\
Read `cases.json` in this folder. In each case, a pupil gave a wrong answer to a maths question.
For each case, write one similar question of the same form, so that the pupil can practise.
Choose new numbers inside the limits of the form. They must differ from the first question.

Write `questions.json` in this folder: one JSON list, in the order of the cases. Each object has:
- `case`: the id of the case.
- `numbers`: your new numbers, with the same names as in the case. Write each as text, such as "−7" or "0.35".

Use only the Read and Write tools: no scripts and no other files. Work the sums out yourself.
Reply with one line when all are done.
"""

READER_TASK = """\
Read `pupils.json` in this folder. Each item is a different pupil, who answered one or two maths questions of
the same form and showed no working. The first answer is wrong. Find the cause, then predict what this pupil
answers to three new questions.

The cause is one of these:
- a wrong rule that the pupil uses every time. Test your idea: the rule must give exactly the answers you see.
- a single slip in the first answer. Then this pupil knows the method, and answers every later question
  correctly.

Several causes can fit. Choose the one that you think is the most likely for a real pupil.

Write `readings.json` in this folder: one JSON list, in the order of the items. Each object has:
- `item`: the id of the item.
- `cause`: one short sentence that says what the pupil does.
- `predictions`: a list of three texts, the exact answers that this pupil gives to `new_questions`, in order.
  Work each one out with the pupil's rule. Simplify fractions. Follow `answer_form`.

Judge each pupil only from their own item. Use only the Read and Write tools: no scripts and no other files.
Reply with one line when all are done.
"""


class Case(BaseModel):
    id: str
    form: str
    numbers: dict[str, str]
    causes: list[str]  # Each one is a pupil. They all give the same first answer.
    hidden: list[dict[str, str]]


class Cause(BaseModel):
    cause: str
    predicts: str


class Written(BaseModel):
    case: str
    numbers: dict[str, str]
    causes: list[Cause] = []


class Item(BaseModel):
    id: str
    case: str
    arm: str
    second: str | None  # The second answer. Pupils with the same answers are one item.


class Reading(BaseModel):
    item: str
    cause: str
    predictions: list[str]


def load(kind, path: Path):
    return TypeAdapter(kind).validate_json(path.read_bytes())


def save(items, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = ",\n".join(i.model_dump_json() for i in items)
    path.write_text(f"[\n{body}\n]\n", encoding="utf-8")


def texts(numbers: Numbers) -> dict[str, str]:
    return {k: str(v) for k, v in numbers.items()}


def values(numbers: dict[str, str]) -> Numbers:
    return {k: Fraction(v.replace("−", "-").replace(" ", "")) for k, v in numbers.items()}


def answers_to(form: Form, causes: list[str], numbers: Numbers) -> list[Answer]:
    return [pupil_answer(form, c, numbers) for c in causes]


def separation(form: Form, causes: list[str], numbers: Numbers) -> float:
    """How often a perfect reader, who knows these causes, finds the right one after this question."""
    return len(set(answers_to(form, causes, numbers))) / len(causes)


def hidden_questions(
    form: Form, causes: list[str], first: Numbers, rng: random.Random
) -> list[Numbers] | None:
    """New questions that each tell the causes of the case apart. Together they tell all the rules apart.

    None if there are no such questions: some rules agree on almost every question."""
    every = [*form.wrong, SLIP]
    useful: list[Numbers] = []
    for _ in range(DRAWS):
        numbers = draw(form, rng)
        answers = answers_to(form, causes, numbers)
        if numbers != first and numbers not in useful and None not in answers:
            if len(set(answers)) == len(causes):
                useful.append(numbers)
    for _ in range(100 if len(useful) >= HIDDEN else 0):
        found = rng.sample(useful, HIDDEN)
        if len({tuple(pupil_answer(form, c, n) for n in found) for c in every}) == len(every):
            return found
    return None


def make_cases(seed: int = SEED, per_form: int = PER_FORM) -> list[Case]:
    cases = []
    for form in FORMS:
        rng = random.Random(f"{seed}-{form.id}")
        seen: list[Numbers] = []
        for _ in range(20_000):
            if len(seen) == per_form:
                break
            numbers = draw(form, rng)
            correct = pupil_answer(form, SLIP, numbers)
            groups: dict[Answer, list[str]] = {}
            for rule in form.wrong:
                groups.setdefault(pupil_answer(form, rule, numbers), []).append(rule)
            shared = [
                g for a, g in groups.items() if a not in (None, correct, (0,)) and 2 <= len(g) <= MAX_RULES
            ]
            if not shared or numbers in seen:
                continue
            causes = [*rng.choice(shared), SLIP]
            hidden = hidden_questions(form, causes, numbers, rng)
            if hidden is None:
                continue
            seen.append(numbers)
            cases.append(
                Case(
                    id="",
                    form=form.id,
                    numbers=texts(numbers),
                    causes=causes,
                    hidden=[texts(h) for h in hidden],
                )
            )
        if len(seen) < per_form:
            raise ValueError(f"{form.id}: only {len(seen)} first questions")
    random.Random(seed).shuffle(cases)
    return [c.model_copy(update={"id": f"c{i:02}"}) for i, c in enumerate(cases, 1)]


def first_answer(case: Case) -> Answer:
    return pupil_answer(BY_ID[case.form], case.causes[0], values(case.numbers))


def writer_jobs(cases: list[Case], jobs: Path, sets: int) -> None:
    for arm, task in ((PRACTICE, PRACTICE_TASK), (FOLLOW_UP, FOLLOW_UP_TASK)):
        for i in range(sets):
            job = jobs / f"{'practice' if arm == PRACTICE else 'follow-up'}-{i + 1}"
            job.mkdir(parents=True)
            view = []
            for case in cases[i::sets]:
                form = BY_ID[case.form]
                numbers = values(case.numbers)
                view.append(
                    {
                        "case": case.id,
                        "question": write(form, numbers),
                        "form": form.text.replace("_}", "}"),
                        "limits": form.fields | {"together": TOGETHER.get(form.id, "No other limit.")},
                        "numbers": {k: v.replace("-", "−") for k, v in case.numbers.items()},
                        "pupil_answer": show(form, first_answer(case)),
                        "answer_form": SHAPES[form.shape],
                    }
                )
            (job / "cases.json").write_text(json.dumps(view, indent=1, ensure_ascii=False), encoding="utf-8")
            (job / "PROMPT.md").write_text(f"Your folder is `{job}`.\n\n{task}", encoding="utf-8")
            if arm == FOLLOW_UP:
                shutil.copyfile(ROOT / "skills" / "ask-follow-up" / "SKILL.md", job / "SKILL.md")


def collect_questions(cases: list[Case], jobs: Path) -> tuple[dict[str, list[Written]], list[str]]:
    """The questions of each kind, and one line for each fault."""
    by_id, found, faults = {c.id: c for c in cases}, {}, []
    for arm, name in ((PRACTICE, "practice"), (FOLLOW_UP, "follow-up")):
        written = [
            w for job in sorted(jobs.glob(f"{name}-*")) for w in load(list[Written], job / "questions.json")
        ]
        if sorted(w.case for w in written) != sorted(by_id):
            faults.append(f"{arm}: the cases do not match")
        for w in written:
            case = by_id[w.case]
            try:
                numbers = values(w.numbers)
                if not is_valid(BY_ID[case.form], numbers):
                    faults.append(f"{arm} {w.case}: outside the limits: {w.numbers}")
                elif numbers == values(case.numbers):
                    faults.append(f"{arm} {w.case}: the same as the first question")
                for c in w.causes:
                    read(BY_ID[case.form], c.predicts)
            except ValueError as error:
                faults.append(f"{arm} {w.case}: {error}")
        found[arm] = sorted(written, key=lambda w: w.case)
    return found, faults


def make_items(cases: list[Case], questions: dict[str, list[Written]], seed: int = SEED) -> list[Item]:
    items = [Item(id="", case=c.id, arm=NONE, second=None) for c in cases]
    for arm in ARMS:
        numbers = {w.case: values(w.numbers) for w in questions[arm]}
        for case in cases:
            form = BY_ID[case.form]
            answers = [show(form, a) for a in answers_to(form, case.causes, numbers[case.id])]
            items += [Item(id="", case=case.id, arm=arm, second=a) for a in dict.fromkeys(answers)]
    random.Random(seed).shuffle(items)
    return [i.model_copy(update={"id": f"i{n:03}"}) for n, i in enumerate(items, 1)]


def reader_sets(items: list[Item], count: int) -> list[list[Item]]:
    """No reader sees one case twice."""
    sets: list[list[Item]] = [[] for _ in range(count)]
    often = {i.case: sum(j.case == i.case for j in items) for i in items}
    for item in sorted(items, key=lambda i: -often[i.case]):
        free = [s for s in sets if item.case not in {i.case for i in s}]
        min(free, key=len).append(item)
    return [sorted(s, key=lambda i: i.id) for s in sets]


def reader_jobs(
    cases: list[Case], questions: dict[str, list[Written]], items: list[Item], jobs: Path, count: int
) -> None:
    by_id = {c.id: c for c in cases}
    second = {(arm, w.case): values(w.numbers) for arm in ARMS for w in questions[arm]}
    for n, group in enumerate(reader_sets(items, count), 1):
        job = jobs / f"reader-{n:02}"
        job.mkdir(parents=True)
        view = []
        for item in group:
            case = by_id[item.case]
            form = BY_ID[case.form]
            asked = [
                {
                    "question": write(form, values(case.numbers)),
                    "pupil_answer": show(form, first_answer(case)),
                }
            ]
            if item.second is not None:
                asked.append(
                    {"question": write(form, second[item.arm, case.id]), "pupil_answer": item.second}
                )
            view.append(
                {
                    "item": item.id,
                    "answered": asked,
                    "new_questions": [write(form, values(h)) for h in case.hidden],
                    "answer_form": SHAPES[form.shape],
                }
            )
        (job / "pupils.json").write_text(json.dumps(view, indent=1, ensure_ascii=False), encoding="utf-8")
        (job / "PROMPT.md").write_text(f"Your folder is `{job}`.\n\n{READER_TASK}", encoding="utf-8")


def collect_readings(cases: list[Case], items: list[Item], jobs: Path) -> tuple[list[Reading], list[str]]:
    readings = [
        r for job in sorted(jobs.glob("reader-*")) for r in load(list[Reading], job / "readings.json")
    ]
    forms = {i.id: BY_ID[next(c for c in cases if c.id == i.case).form] for i in items}
    faults = []
    if sorted(r.item for r in readings) != sorted(forms):
        faults.append("the items do not match")
    for r in readings:
        if len(r.predictions) != HIDDEN:
            faults.append(f"{r.item}: {len(r.predictions)} predictions")
        for text in r.predictions:
            try:
                read(forms[r.item], text)
            except ValueError as error:
                faults.append(f"{r.item}: {error}")
    return sorted(readings, key=lambda r: r.item), faults


class Result(BaseModel):
    case: str
    cause: str
    arm: str
    found: bool
    separate: bool  # Only this pupil gives this second answer, among the pupils of the case.


def is_found(form: Form, case: Case, cause: str, reading: Reading) -> bool:
    for text, numbers in zip(reading.predictions, case.hidden, strict=True):
        try:
            if read(form, text) != pupil_answer(form, cause, values(numbers)):
                return False
        except ValueError:
            return False
    return True


def results_of(
    cases: list[Case], questions: dict[str, list[Written]], items: list[Item], readings: list[Reading]
) -> list[Result]:
    read_by = {r.item: r for r in readings}
    lookup = {(i.case, i.arm, i.second): read_by[i.id] for i in items}
    second = {(arm, w.case): values(w.numbers) for arm in ARMS for w in questions[arm]}
    results = []
    for case in cases:
        form = BY_ID[case.form]
        for arm in (NONE, *ARMS):
            answers: list[str | None] = [None] * len(case.causes)
            if arm != NONE:
                answers = [show(form, a) for a in answers_to(form, case.causes, second[arm, case.id])]
            for cause, answer in zip(case.causes, answers, strict=True):
                found = is_found(form, case, cause, lookup[case.id, arm, answer])
                results.append(
                    Result(
                        case=case.id, cause=cause, arm=arm, found=found, separate=answers.count(answer) == 1
                    )
                )
    return results


def difference(results: list[Result], value, a: str, b: str, seed: int = SEED) -> tuple[float, float, float]:
    """The gain from b to a, with a 95% interval from drawing whole cases again."""
    cases = sorted({r.case for r in results})
    parts = {c: {a: [], b: []} for c in cases}
    for r in results:
        if r.arm in (a, b):
            parts[r.case][r.arm].append(value(r))

    def gain(chosen: list[str]) -> float:
        return mean(v for c in chosen for v in parts[c][a]) - mean(v for c in chosen for v in parts[c][b])

    rng = random.Random(seed)
    again = sorted(gain(rng.choices(cases, k=len(cases))) for _ in range(4000))
    return gain(cases), again[100], again[3899]


def perfect(cases: list[Case], numbers_of) -> float:
    """The share of pupils whose cause a perfect reader finds."""
    total = sum(len(c.causes) for c in cases)
    return sum(separation(BY_ID[c.form], c.causes, numbers_of(c)) * len(c.causes) for c in cases) / total


def irregular(cases: list[Case], second: dict[str, Numbers], keeps: float, slips: float) -> float:
    """A perfect reader, when pupils are less regular. A pupil uses the wrong rule `keeps` of the time, and
    is right otherwise. Any second answer can also hold a new slip, which tells the reader nothing."""
    total = 0.0
    for case in cases:
        form = BY_ID[case.form]
        right = pupil_answer(form, SLIP, second[case.id])
        chance: dict[object, dict[str, float]] = {"a new slip": dict.fromkeys(case.causes, slips)}
        for cause, answer in zip(case.causes, answers_to(form, case.causes, second[case.id]), strict=True):
            for a, p in ((answer, keeps), (right, 1 - keeps)):
                row = chance.setdefault(a, {})
                row[cause] = row.get(cause, 0.0) + p * (1 - slips)
        total += sum(max(row.values()) for row in chance.values())
    return total / sum(len(c.causes) for c in cases)


def drawn(cases: list[Case], seed: int = SEED) -> tuple[float, float]:
    """A perfect reader with a random question, and with the best of the random questions."""
    total, random_sum, best_sum = 0, 0.0, 0.0
    for case in cases:
        form, rng, n = BY_ID[case.form], random.Random(f"{seed}-{case.id}-draws"), len(case.causes)
        found = [separation(form, case.causes, draw(form, rng)) for _ in range(DRAWS)]
        total, random_sum, best_sum = total + n, random_sum + n * mean(found), best_sum + n * max(found)
    return random_sum / total, best_sum / total


def percent(x: float) -> str:
    return f"{100 * x:.0f}%"


def render(
    cases: list[Case], questions: dict[str, list[Written]], results: list[Result], corrected: int, model: str
) -> str:
    second = {(arm, w.case): values(w.numbers) for arm in ARMS for w in questions[arm]}
    causes = {w.case: w.causes for w in questions[FOLLOW_UP]}
    pupils = sum(len(c.causes) for c in cases)
    gain, low, high = difference(results, lambda r: r.found, FOLLOW_UP, PRACTICE)
    passed = gain >= POINTS and low > 0
    by_chance, best = drawn(cases)
    hard = [c for c in cases if c.form in DOUBTFUL]
    doubtful = {c.id for c in hard}

    def rate(arm: str, keep=lambda r: True) -> str:
        found = [r.found for r in results if r.arm == arm and keep(r)]
        return f"{sum(found)} of {len(found)} ({percent(mean(found))})" if found else "none"

    ideal = {NONE: len(cases) / pupils} | {
        arm: perfect(cases, lambda c, arm=arm: second[arm, c.id]) for arm in ARMS
    }
    text = [
        "# Report on a follow-up question",
        "",
        f"Made by `python -m marking.follow_up report`. {model} wrote the questions and read the answers.",
        "The pupils are code. Each one has one hidden cause: a wrong rule, or a slip.",
        "",
        f"{len(cases)} cases hold {pupils} pupils. In a case, all give the same first answer.",
        "A cause is found if the reader predicts all three of the pupil's next answers. Code checks it.",
        "",
        f"**Pass rule:** at least {100 * POINTS:.0f} points more than the practice question, with an "
        f"interval above zero. The gain is {100 * gain:+.0f} points "
        f"(95% interval {100 * low:+.0f} to {100 * high:+.0f}). "
        f"The follow-up question {'passes' if passed else 'does not pass'}.",
        "",
        "| Extra question | Cause found | Pupils with a wrong rule | Pupils with a slip | A perfect reader |",
        "|---|---|---|---|---|",
    ]
    for arm in (NONE, *ARMS):
        rules, slips = rate(arm, lambda r: r.cause != SLIP), rate(arm, lambda r: r.cause == SLIP)
        text.append(f"| {arm} | {rate(arm)} | {rules} | {slips} | {percent(ideal[arm])} |")
    text += [
        f"| random question | not run | not run | not run | {percent(by_chance)} |",
        f"| best question that code finds | not run | not run | not run | {percent(best)} |",
        "",
        "A perfect reader knows the possible causes of the case. So that column shows the question alone.",
        "",
        "## Forms where a random question often leaves doubt",
        "",
        "These are " + ", ".join(sorted(f.replace("_", " ") for f in DOUBTFUL)) + ". The group is small.",
        "",
        "| Extra question | Cause found | A perfect reader |",
        "|---|---|---|",
        *(
            f"| {arm} | {rate(arm, lambda r: r.case in doubtful)} "
            f"| {percent(perfect(hard, lambda c, arm=arm: second[arm, c.id]))} |"
            for arm in ARMS
        ),
        "",
        "## When the second answer belongs to one pupil only",
        "",
        "| Extra question | Pupils | Cause found |",
        "|---|---|---|",
    ]
    for arm in ARMS:
        alone = [r for r in results if r.arm == arm and r.separate]
        text.append(f"| {arm} | {len(alone)} of {pupils} | {rate(arm, lambda r: r.separate)} |")
    listed = total = 0
    for case in cases:
        form, numbers = BY_ID[case.form], second[FOLLOW_UP, case.id]
        predicted = {read(form, c.predicts) for c in causes[case.id]}
        for cause in case.causes:
            if cause != SLIP:
                total += 1
                listed += pupil_answer(form, cause, numbers) in predicted
    text += [
        "",
        "## Less regular pupils (added after the main result)",
        "",
        "Code only. A perfect reader, when a pupil with a wrong rule does not always use it,",
        "and when 1 in 10 second answers holds a new slip.",
        "",
        "| The pupil uses the wrong rule | Practice question | Follow-up question |",
        "|---|---|---|",
        *(
            f"| {percent(keeps)} of the time | "
            + " | ".join(
                percent(irregular(cases, {c.id: second[arm, c.id] for c in cases}, keeps, 0.1))
                for arm in ARMS
            )
            + " |"
            for keeps in (1.0, 0.8, 0.6)
        ),
        "",
        "## What the writer expected",
        "",
        f"- The writer predicted the second answer of {listed} of the {total} pupils with a wrong "
        f"rule ({percent(listed / total)}). It did not see our list of rules.",
        f"- Questions that an agent had to correct, because its numbers broke a limit: {corrected}.",
        "",
        "## Each form",
        "",
        "| Form | Pupils | No extra question | Practice question | Follow-up question |",
        "|---|---|---|---|---|",
    ]
    for form in FORMS:
        ids = {c.id for c in cases if c.form == form.id}
        rows = {a: [r.found for r in results if r.arm == a and r.case in ids] for a in (NONE, *ARMS)}
        if ids:
            text.append(
                f"| {form.id.replace('_', ' ')} | {len(rows[NONE])} | "
                + " | ".join(str(sum(found)) for found in rows.values())
                + " |"
            )
    return "\n".join(text) + "\n"


class Record(BaseModel):
    """What Claude wrote and read, in one file."""

    model: str
    corrected: int
    practice: list[Written]
    follow_up: list[Written]
    items: list[Item] = []
    readings: list[Reading] = []

    @property
    def questions(self) -> dict[str, list[Written]]:
        return {PRACTICE: self.practice, FOLLOW_UP: self.follow_up}


def save_record(record: Record) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "claude.json").write_text(record.model_dump_json(indent=1) + "\n", encoding="utf-8")


def stop_on(faults: list[str]) -> None:
    if faults:
        raise SystemExit("\n".join(faults))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["cases", "questions", "readers", "readings", "report"])
    parser.add_argument("--jobs", type=Path)
    parser.add_argument("--sets", type=int, default=2)
    parser.add_argument("--corrected", type=int, default=0)
    parser.add_argument("--model", default="claude-sonnet-5-6")
    args = parser.parse_args(argv)
    if args.step == "cases":
        cases = make_cases()
        save(cases, DATA / "cases.json")
        writer_jobs(cases, args.jobs, args.sets)
        print(f"{len(cases)} cases, {sum(len(c.causes) for c in cases)} pupils")
        return
    cases = load(list[Case], DATA / "cases.json")
    if args.step == "questions":
        found, faults = collect_questions(cases, args.jobs)
        stop_on(faults)
        save_record(
            Record(
                model=args.model,
                corrected=args.corrected,
                practice=found[PRACTICE],
                follow_up=found[FOLLOW_UP],
            )
        )
        return
    record = load(Record, DATA / "claude.json")
    if args.step == "readers":
        record.items = make_items(cases, record.questions)
        save_record(record)
        reader_jobs(cases, record.questions, record.items, args.jobs, args.sets)
        print(f"{len(record.items)} items in {args.sets} sets")
    elif args.step == "readings":
        record.readings, faults = collect_readings(cases, record.items, args.jobs)
        stop_on(faults)
        save_record(record)
    else:
        results = results_of(cases, record.questions, record.items, record.readings)
        report = render(cases, record.questions, results, record.corrected, record.model)
        (ROOT / "docs" / "follow-up-report.md").write_text(report, encoding="utf-8")
        print(report)


if __name__ == "__main__":
    main()
