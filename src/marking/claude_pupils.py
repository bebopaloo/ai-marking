"""Tests if we still find the cause of a mistake when Claude plays the pupils, and not code.

`trial` makes one job with kinds of question that do not count. `pupils` makes the pupils and the jobs of
the agents that play them. `answers` saves their work and makes the jobs of the readers. `readings` saves the
causes that the readers name, and `report` scores every way. No AI judges another AI.
"""

from __future__ import annotations

import argparse
import math
import random
from fractions import Fraction
from pathlib import Path

from pydantic import BaseModel

from marking.better_questions import claude_lists, search
from marking.follow_up import SHAPES, SLIP, load, percent, stop_on, texts, values
from marking.name_or_ask import FILE, write_job
from marking.rule_language import run
from marking.rules import BY_ID, Answer, Form, Numbers, draw, pupil_answer, read, show, write
from marking.rules_as_code import LEFT_OUT, USED, RuleList, exact_points, hidden_questions, slip

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "claude-pupils"
SEED = 3801
HOMEWORK = 3
CARELESS_PUPILS = 2
ACTORS = 7
READER_SIZE = 23
LOSS = 0.10
CLAUDE, REGULAR = "Claude", "code"  # Who plays the pupil.
ANSWERS, WORKING = "answers only", "answers and working"
STRICT, WEIGHING = "code, strict", "code, weighing"
STEADY, MIXED, UNSURE, CARELESS = "steady", "mixed", "unsure", "careless"
CHARACTERS = {
    STEADY: "This pupil trusts the wrong idea and uses it nearly every time. A small slip is possible.",
    MIXED: "This pupil uses the wrong idea in most questions. In some, the pupil remembers the correct "
    "method.",
    UNSURE: "This pupil is not sure. The pupil uses the wrong idea in about half of the questions. In the "
    "others, the pupil uses the correct method, guesses, or makes another mistake.",
    CARELESS: "This pupil knows the correct method and uses it, but works too fast. In some questions the "
    "pupil makes a slip, and each slip is different.",
}

ACTOR_TASK = """\
You play pupils of 13 and 14 years old who do maths homework. Teachers use your work to test a tool that finds
the cause of a mistake, so each pupil must be like a real pupil in a real class.

Read `pupils.json` in this folder. Each item is a different pupil, with six questions of the same kind.
- `idea`: how this pupil thinks. `example` shows an answer that this idea gives.
- `character`: how often the pupil uses the idea. You decide in which questions.

Do the six questions as this pupil, one after the other. Real pupils are not machines: they use an idea in one
question and forget it in the next one, and they make slips in simple sums.

Write `work.json` in this folder: one JSON list, in the order of the pupils. Each object has:
- `pupil`: the id of the pupil.
- `answers`: a list of six objects, in the order of the questions. Each one has:
  - `working`: a list of the lines that the pupil writes in the exercise book, before the answer. Write short
    sums and steps, as a pupil does. The pupil does not explain the idea and does not know that it is wrong.
    Some pupils write only one line, or nothing.
  - `answer`: the answer as text. Follow `answer_form`. If the pupil leaves it blank, write "".

Use only the Read and Write tools: no scripts and no other files. Work the sums out yourself, as the pupil
does. Reply with one line when all are done.
"""
READER_TASK = """\
Read `pupils.json` in this folder. Each item is a different pupil, who answered three maths questions of the
same kind. {view} At least one answer is wrong.

The cause is one of these:
- a wrong idea about the method. The pupil can use it in every question, or only in some of them. A pupil can
  also make a slip in a sum;
- only slips. Then this pupil knows the method, and works too fast.

For each pupil, name the most likely cause.
"""
VIEWS = {
    ANSWERS: "You see only the answers, because the pupil showed no working.",
    WORKING: "You see the working and the answers.",
}
READER_FILE = (
    FILE.format(file="causes.json")
    + """\
- `item`: the id of the item.
- `cause`: one short sentence that says what the pupil does.
- `predictions`: a list of three texts, the exact answers to `new_questions`, in order. If you name a wrong
  idea, give the answers of a pupil who uses this idea in all three questions. If you name slips, give the
  correct answers. Follow `answer_form`. If a number does not come out exactly, write a fraction such as
  "15/7", or round it to 1 decimal place.
"""
)


class Work(BaseModel):
    working: list[str]
    answer: str


class Played(BaseModel):
    pupil: str
    answers: list[Work]


class Pupil(BaseModel):
    id: str
    form: str
    cause: str
    character: str
    player: str
    work: list[Work] = []  # The homework, then the later questions.


class Reading(BaseModel):
    item: str
    cause: str
    predictions: list[str]


class Item(BaseModel):
    id: str
    pupil: str
    view: str


class Record(BaseModel):
    model: str
    corrected: int = 0
    homework: dict[str, list[dict[str, str]]]
    later: dict[str, list[dict[str, str]]]
    pupils: list[Pupil]
    items: list[Item] = []
    readings: list[Reading] = []


def choose_questions(
    form: Form, rules: RuleList, seed: str = str(SEED)
) -> tuple[list[Numbers], list[Numbers]]:
    """Code chooses the homework with Claude's list. The later questions tell our own rules apart."""
    homework = search(form, rules, HOMEWORK, f"{seed}-{form.id}")
    rng = random.Random(f"{seed}-{form.id}-later")
    while True:
        later = hidden_questions(form, rng)
        if not any(n in homework for n in later):
            return homework, later


def make_pupils(
    forms: list[Form], player: str, seed: int = SEED, careless: int = CARELESS_PUPILS
) -> list[Pupil]:
    """One pupil for each of our rules, and some careless pupils for each kind of question."""
    pupils = []
    causes = [(f.id, r) for f in forms for r in f.wrong]
    order = causes[:]
    random.Random(seed).shuffle(order)
    character = {c: (STEADY, MIXED, UNSURE)[n % 3] for n, c in enumerate(order)}
    for form in forms:
        for cause in [*form.wrong, *[SLIP] * careless]:
            kind = character.get((form.id, cause), CARELESS)
            pupils.append(Pupil(id="", form=form.id, cause=cause, character=kind, player=player))
    random.Random(f"{seed}-{player}").shuffle(pupils)
    letter = "p" if player == CLAUDE else "r"
    return [p.model_copy(update={"id": f"{letter}{n:03}"}) for n, p in enumerate(pupils, 1)]


def play_by_code(pupil: Pupil, asked: list[Numbers]) -> list[Work]:
    """A rule holds every time. A careless pupil makes one slip in the homework."""
    form, rng = BY_ID[pupil.form], random.Random(f"{SEED}-{pupil.id}")
    answers = [pupil_answer(form, pupil.cause, n) for n in asked]
    if pupil.cause == SLIP:
        place = rng.randrange(HOMEWORK)
        answers[place] = slip(form, answers[place], rng)
    return [Work(working=[], answer="" if a is None else show(form, a)) for a in answers]


def example(form: Form, cause: str, avoid: list[Numbers], rng: random.Random) -> dict:
    """One question where this rule gives a wrong answer that no other rule of ours gives."""
    while True:
        numbers = draw(form, rng)
        answer = pupil_answer(form, cause, numbers)
        others = [pupil_answer(form, c, numbers) for c in [SLIP, *form.wrong] if c != cause]
        if numbers not in avoid and answer is not None and answer not in others:
            return {"question": write(form, numbers), "answer": show(form, answer)}


def actor_view(pupil: Pupil, asked: list[Numbers]) -> dict:
    form = BY_ID[pupil.form]
    view = {"pupil": pupil.id}
    if pupil.cause == SLIP:
        view["idea"] = "The pupil knows the correct method."
    else:
        view["idea"] = f"The pupil {form.wrong[pupil.cause][0]}."
        view["example"] = example(form, pupil.cause, asked, random.Random(f"{SEED}-{pupil.id}-example"))
    view["character"] = CHARACTERS[pupil.character]
    view["questions"] = [write(form, n) for n in asked]
    view["answer_form"] = SHAPES[form.shape]
    return view


def asked_of(record: Record, form: str) -> list[Numbers]:
    return [values(n) for n in record.homework[form] + record.later[form]]


def actor_jobs(record: Record, jobs: Path, count: int) -> None:
    played = [p for p in record.pupils if p.player == CLAUDE]
    for i in range(count):
        view = [actor_view(p, asked_of(record, p.form)) for p in played[i::count]]
        write_job(jobs / f"actor-{i + 1}", view, ACTOR_TASK, end="")


def understood(form: Form, text: str) -> Answer:
    return None if not text.strip() else read(form, text)


def work_faults(pupils: list[Pupil], played: list[Played]) -> list[str]:
    forms = {p.id: BY_ID[p.form] for p in pupils}
    if sorted(x.pupil for x in played) != sorted(forms):
        return ["the pupils do not match"]
    faults = []
    for x in played:
        if len(x.answers) != 2 * HOMEWORK:
            faults.append(f"{x.pupil}: {len(x.answers)} answers")
        for work in x.answers:
            try:
                understood(forms[x.pupil], work.answer)
            except (ValueError, ZeroDivisionError) as error:
                faults.append(f"{x.pupil}: {error}")
    return faults


def collect_work(record: Record, jobs: Path) -> None:
    played = [x for job in sorted(jobs.glob("actor-*")) for x in load(list[Played], job / "work.json")]
    wanted = [p for p in record.pupils if p.player == CLAUDE]
    stop_on(work_faults(wanted, played))
    found = {x.pupil: x.answers for x in played}
    for pupil in wanted:
        pupil.work = found[pupil.id]


def equal(form: Form, a: Answer, b: Answer) -> bool:
    """The same answer. If one number does not come out exactly, the other can be a rounded decimal."""
    if a is None or b is None or len(a) != len(b):
        return a is b

    def rounds(x: Fraction, y: Fraction) -> bool:
        if (x * 1000).denominator == 1:
            return False
        return any(y.denominator > 1 and (y * 10**p).denominator == 1 and round(x, p) == y for p in (1, 2))

    if form.shape == "fraction":
        return a == b
    return all(x == y or rounds(x, y) or rounds(y, x) for x, y in zip(a, b, strict=True))


def agree(form: Form, some: list[Answer], others: list[Answer]) -> list[bool]:
    return [equal(form, a, b) for a, b in zip(some, others, strict=True)]


class Marked(BaseModel):
    """The answers of one pupil, next to the correct answers and those of the wrong rule."""

    form: str
    answers: list[Answer]
    correct: list[Answer]
    rule: list[Answer]

    def has_mistake(self) -> bool:
        return not all(agree(BY_ID[self.form], self.answers, self.correct)[:HOMEWORK])


def marked(record: Record, pupil: Pupil) -> Marked:
    form, asked = BY_ID[pupil.form], asked_of(record, pupil.form)
    return Marked(
        form=form.id,
        answers=[understood(form, w.answer) for w in pupil.work],
        correct=[pupil_answer(form, SLIP, n) for n in asked],
        rule=[pupil_answer(form, pupil.cause, n) for n in asked],
    )


def make_items(record: Record) -> list[Item]:
    items = []
    for pupil in record.pupils:
        if marked(record, pupil).has_mistake():
            views = (ANSWERS, WORKING) if pupil.player == CLAUDE else (ANSWERS,)
            items += [Item(id="", pupil=pupil.id, view=v) for v in views]
    random.Random(SEED).shuffle(items)
    return [i.model_copy(update={"id": f"i{n:03}"}) for n, i in enumerate(items, 1)]


def reader_view(record: Record, item: Item) -> dict:
    pupil = next(p for p in record.pupils if p.id == item.pupil)
    form, asked = BY_ID[pupil.form], asked_of(record, pupil.form)
    homework = []
    for numbers, work in list(zip(asked, pupil.work, strict=True))[:HOMEWORK]:
        given = understood(form, work.answer)
        one = {"question": write(form, numbers), "answer": show(form, given) if given else "(left blank)"}
        if item.view == WORKING:
            one["working"] = work.working
        homework.append(one)
    return {
        "item": item.id,
        "homework": homework,
        "new_questions": [write(form, n) for n in asked[HOMEWORK:]],
        "answer_form": SHAPES[form.shape],
    }


def reader_jobs(record: Record, jobs: Path) -> None:
    for name, view in (("answers", ANSWERS), ("working", WORKING)):
        items = [i for i in record.items if i.view == view]
        sets = -(-len(items) // READER_SIZE)
        for i in range(sets):
            shown = [reader_view(record, item) for item in items[i::sets]]
            write_job(jobs / f"{name}-{i + 1:02}", shown, READER_TASK.format(view=VIEWS[view]) + READER_FILE)


def reading_faults(record: Record) -> list[str]:
    pupils = {p.id: p for p in record.pupils}
    forms = {i.id: BY_ID[pupils[i.pupil].form] for i in record.items}
    if sorted(r.item for r in record.readings) != sorted(forms):
        return ["the items do not match"]
    faults = []
    for r in record.readings:
        if len(r.predictions) != HOMEWORK:
            faults.append(f"{r.item}: {len(r.predictions)} predictions")
        for p in r.predictions:
            try:
                understood(forms[r.item], p)
            except (ValueError, ZeroDivisionError) as error:
                faults.append(f"{r.item}: {error}")
    return faults


# Code finds the cause.

FOLLOWS, CORRECT_ANYWAY, ELSE = 0.75, 0.15, 0.10
CARELESS_CORRECT = 0.65
ONE_OF = 20  # One wrong number in particular is one in 20 of all the others.
SLIP_WEIGHT = 0.30


def rule_answers(code: str, asked: list[Numbers]) -> list[Answer]:
    return [run(code, n) for n in asked]


def strict(form: Form, rules: RuleList, homework: list[Numbers], given: list[Answer]) -> str:
    """The code of the first rule that gives every answer, or the correct method."""
    for rule in rules.rules:
        if all(agree(form, rule_answers(rule.code, homework), given)):
            return rule.code
    return rules.correct


def weighing(form: Form, rules: RuleList, homework: list[Numbers], given: list[Answer]) -> str:
    """The code of the most likely rule, or the correct method for a careless pupil."""
    correct = rule_answers(rules.correct, homework)

    def of_rule(code: str) -> float:
        total = math.log((1 - SLIP_WEIGHT) / len(rules.rules))
        for a, r, c in zip(given, rule_answers(code, homework), correct, strict=True):
            chance = (FOLLOWS if equal(form, a, r) else 0) + (CORRECT_ANYWAY if equal(form, a, c) else 0)
            total += math.log(chance or ELSE / ONE_OF)
        return total

    careless = math.log(SLIP_WEIGHT)
    for a, c in zip(given, correct, strict=True):
        careless += math.log(CARELESS_CORRECT if equal(form, a, c) else (1 - CARELESS_CORRECT) / ONE_OF)
    best = max(rules.rules, key=lambda r: of_rule(r.code))
    return best.code if of_rule(best.code) > careless else rules.correct


class Result(BaseModel):
    """What one way says about one pupil."""

    pupil: str
    player: str
    character: str
    way: str
    found: bool
    later: int  # How many of the three later answers it predicts.


def results_of(record: Record) -> list[Result]:
    lists, readings = claude_lists(), {r.item: r for r in record.readings}
    items = {(i.pupil, i.view): i.id for i in record.items}
    results = []
    for pupil in record.pupils:
        work = marked(record, pupil)
        if not work.has_mistake():
            continue
        form, asked = BY_ID[pupil.form], asked_of(record, pupil.form)
        said = {}
        for way, find in ((STRICT, strict), (WEIGHING, weighing)):
            code = find(form, lists[form.id], asked[:HOMEWORK], work.answers[:HOMEWORK])
            said[way] = rule_answers(code, asked[HOMEWORK:])
        for view in (ANSWERS, WORKING):
            if (pupil.id, view) in items:
                texts_said = readings[items[pupil.id, view]].predictions
                said[view] = [understood(form, p) for p in texts_said]
        for way, predictions in said.items():
            results.append(
                Result(
                    pupil=pupil.id,
                    player=pupil.player,
                    character=pupil.character,
                    way=way,
                    found=all(agree(form, predictions, work.rule[HOMEWORK:])),
                    later=sum(agree(form, predictions, work.answers[HOMEWORK:])),
                )
            )
    return results


class Table:
    def __init__(self, record: Record, results: list[Result]):
        self.record, self.results = record, results

    def pick(self, player: str, way: str, characters: tuple[str, ...] = tuple(CHARACTERS)) -> list[Result]:
        return [r for r in self.results if (r.player, r.way) == (player, way) and r.character in characters]

    def found(self, player: str, way: str) -> float:
        rows = self.pick(player, way)
        return sum(r.found for r in rows) / len(rows)

    def loss(self, way: str) -> tuple[float, tuple[float, float]]:
        """How many more causes we find for regular pupils. The interval draws the pupils again."""
        regular = [r.found for r in self.pick(REGULAR, way)]
        played = [r.found for r in self.pick(CLAUDE, way)]
        return drawn_again(regular, played)

    def gain(self, better: str, way: str) -> tuple[float, tuple[float, float]]:
        """How many more causes one way finds than the other, for the same pupils that Claude plays."""
        a = {r.pupil: r.found for r in self.pick(CLAUDE, better)}
        b = {r.pupil: r.found for r in self.pick(CLAUDE, way)}
        return drawn_again([a[p] - b[p] for p in a], [0])


def drawn_again(first: list, second: list) -> tuple[float, tuple[float, float]]:
    """The difference of the means, with a 95% interval."""

    def value(a: list, b: list) -> float:
        return sum(a) / len(a) - sum(b) / len(b)

    rng = random.Random(SEED)
    again = sorted(
        value(rng.choices(first, k=len(first)), rng.choices(second, k=len(second))) for _ in range(4000)
    )
    return value(first, second), (again[100], again[3899])


def play_rows(record: Record) -> list[str]:
    """How often the pupils follow their wrong idea, where it does not give the correct answer."""
    rows = []
    for character in CHARACTERS:
        pupils = [p for p in record.pupils if (p.player, p.character) == (CLAUDE, character)]
        idea = correct = other = 0
        for pupil in pupils:
            work, form = marked(record, pupil), BY_ID[pupil.form]
            for a, c, r in zip(work.answers, work.correct, work.rule, strict=True):
                if pupil.cause != SLIP and equal(form, r, c):
                    continue
                if equal(form, a, c):
                    correct += 1
                elif equal(form, a, r):
                    idea += 1
                else:
                    other += 1
        total = idea + correct + other
        first = "—" if character == CARELESS else percent(idea / total)
        shares = f"{first} | {percent(correct / total)} | {percent(other / total)}"
        none = sum(not marked(record, p).has_mistake() for p in pupils)
        rows.append(f"| {character} | {len(pupils)} | {shares} | {none} |")
    return rows


def wrong_answers(record: Record, pupil: Pupil) -> int:
    work = marked(record, pupil)
    return agree(BY_ID[pupil.form], work.answers, work.correct)[:HOMEWORK].count(False)


def later_checks(record: Record, table: Table) -> list[str]:
    """Checks that the plan did not name before the run."""
    pupils = {p.id: p for p in record.pupils}
    alone = {p.id: wrong_answers(record, p) == 1 for p in record.pupils if p.player == CLAUDE}

    def split(rows: list[Result]) -> str:
        ideas = [r.found for r in rows if r.character != CARELESS]
        slips = [r.found for r in rows if r.character == CARELESS]
        return f"{sum(ideas)} of {len(ideas)} | {len(slips) - sum(slips)} of {len(slips)}"

    rows = []
    for way in (STRICT, WEIGHING, ANSWERS, WORKING):
        now = table.pick(CLAUDE, way)
        careful = [
            r.model_copy(update={"found": pupils[r.pupil].cause == SLIP}) if alone[r.pupil] else r
            for r in now
        ]
        found = sum(r.found for r in careful)
        rows.append(f"| {way} | {split(now)} | {split(careful)} | {percent(found / len(careful))} |")
    played = [marked(record, p) for p in record.pupils if p.player == CLAUDE]
    played = [w for w in played if w.has_mistake()]

    def share(name: str) -> str:
        hits = [sum(agree(BY_ID[w.form], getattr(w, name), w.answers)[HOMEWORK:]) for w in played]
        return percent(sum(hits) / (HOMEWORK * len(hits)))

    return [
        "## Checks added after the run",
        "",
        "For Claude's pupils: the ideas that each way finds, and the careless pupils that get a wrong idea.",
        "The last three columns use one more rule: one wrong answer in three is always a slip.",
        "",
        "| Way | Ideas found | False ideas | Ideas, one more rule | False, one more rule | Cause found |",
        "|---|---|---|---|---|---|",
        *rows,
        "",
        f"Later answers that we predict if we know the true cause: {share('rule')}.",
        f"If we always say the correct answer: {share('correct')}.",
        "",
    ]


def render(record: Record) -> str:
    table = Table(record, results_of(record))
    loss, interval = table.loss(ANSWERS)

    def cell(rows: list[Result]) -> str:
        return (
            f"{sum(r.found for r in rows)} of {len(rows)} ({percent(sum(r.found for r in rows) / len(rows))})"
        )

    def later(rows: list[Result]) -> str:
        return percent(sum(r.later for r in rows) / (HOMEWORK * len(rows)))

    ways = (STRICT, WEIGHING, ANSWERS, WORKING)
    main, characters = [], []
    for way in ways:
        regular, played = table.pick(REGULAR, way), table.pick(CLAUDE, way)
        first = [cell(regular), exact_points(*table.loss(way))] if regular else ["—", "—"]
        main.append(f"| {way} | {first[0]} | {cell(played)} | {first[1]} | {later(played)} |")
        parts = [cell(table.pick(CLAUDE, way, (c,))) for c in CHARACTERS]
        characters.append(f"| {way} | " + " | ".join(parts) + " |")
    count = {p: sum(x.player == p for x in record.pupils) for p in (CLAUDE, REGULAR)}
    return "\n".join(
        [
            "# Report on Claude as pupils",
            "",
            f"Made by `python -m marking.claude_pupils report`. {record.model} played "
            f"{count[CLAUDE]} pupils and named the causes.",
            f"Code played {count[REGULAR]} regular pupils with the same causes and questions.",
            "Each pupil answered three homework questions. Only pupils with at least one wrong answer count.",
            "",
            f"**Pass rule:** Claude with answers only {'passes' if loss <= LOSS else 'does not pass'}. "
            f"The loss against regular pupils is {exact_points(loss, interval)}.",
            f"The limit is {100 * LOSS:.0f} points.",
            "",
            "| Way to find the cause | Regular pupils | Claude's pupils | Loss | Later answers predicted |",
            "|---|---|---|---|---|",
            *main,
            "",
            "The last column is for the pupils that Claude plays.",
            f"With the working, Claude finds more causes than without it: "
            f"{exact_points(*table.gain(WORKING, ANSWERS))}.",
            f"Answers that an agent had to correct: {record.corrected}.",
            "",
            "## Cause found, for each character",
            "",
            "| Way | " + " | ".join(CHARACTERS) + " |",
            "|---" * (len(CHARACTERS) + 1) + "|",
            *characters,
            "",
            "## How the pupils play",
            "",
            "Only answers where the wrong idea does not give the correct answer.",
            "",
            "| Character | Pupils | Follows the idea | Correct | Something else | No wrong homework answer |",
            "|---|---|---|---|---|---|",
            *play_rows(record),
            "",
            *later_checks(record, table),
        ]
    )


def new_record(model: str) -> Record:
    lists, homework, later = claude_lists(), {}, {}
    for form in USED:
        first, second = choose_questions(form, lists[form.id])
        homework[form.id], later[form.id] = [texts(n) for n in first], [texts(n) for n in second]
    pupils = make_pupils(USED, CLAUDE) + make_pupils(USED, REGULAR)
    record = Record(model=model, homework=homework, later=later, pupils=pupils)
    for pupil in record.pupils:
        if pupil.player == REGULAR:
            pupil.work = play_by_code(pupil, asked_of(record, pupil.form))
    return record


def trial_record(model: str) -> Record:
    """Pupils with the kinds of question that do not count."""
    forms, homework, later = [BY_ID[f] for f in sorted(LEFT_OUT)], {}, {}
    for form in forms:
        rng = random.Random(f"{SEED}-{form.id}-trial")
        homework[form.id] = [texts(draw(form, rng)) for _ in range(HOMEWORK)]
        later[form.id] = [texts(draw(form, rng)) for _ in range(HOMEWORK)]
    return Record(model=model, homework=homework, later=later, pupils=make_pupils(forms, CLAUDE))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["trial", "trial-report", "pupils", "answers", "readings", "report"])
    parser.add_argument("--jobs", type=Path)
    parser.add_argument("--new-jobs", type=Path)
    parser.add_argument("--corrected", type=int, default=0, help="answers that an agent had to correct")
    parser.add_argument("--model", default="claude-sonnet-5-6")
    args = parser.parse_args(argv)
    file = DATA / "claude.json"
    if args.step in ("trial", "trial-report"):
        record = trial_record(args.model)
        if args.step == "trial":
            actor_jobs(record, args.jobs, 1)
        else:
            collect_work(record, args.jobs)
            print("\n".join(play_rows(record)))
        return
    if args.step == "pupils":
        record = new_record(args.model)
        actor_jobs(record, args.jobs, ACTORS)
    else:
        record = Record.model_validate_json(file.read_bytes())
        record.corrected += args.corrected
    if args.step == "answers":
        collect_work(record, args.jobs)
        record.items = make_items(record)
        reader_jobs(record, args.new_jobs)
    elif args.step == "readings":
        jobs = sorted([*args.jobs.glob("answers-*"), *args.jobs.glob("working-*")])
        record.readings = [r for job in jobs for r in load(list[Reading], job / "causes.json")]
        stop_on(reading_faults(record))
    elif args.step == "report":
        report = render(record)
        (ROOT / "docs" / "claude-pupils-report.md").write_text(report, encoding="utf-8")
        print(report)
        return
    DATA.mkdir(parents=True, exist_ok=True)
    file.write_text(record.model_dump_json(indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
