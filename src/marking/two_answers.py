"""Tests a rule with new pupils: a wrong idea needs at least two wrong answers in three.

`pupils` makes the new pupils and the jobs of the agents that play them. `answers` saves their work and
makes the jobs of the readers. `readings` saves the causes that the readers name, and `report` scores them
with and without the rule. Code applies the rule. No AI judges another AI.
"""

from __future__ import annotations

import argparse
import random
from collections import defaultdict
from pathlib import Path

from pydantic import BaseModel

from marking.better_questions import claude_lists, list_answers, our_answers
from marking.claude_pupils import (
    ANSWERS,
    CLAUDE,
    HOMEWORK,
    READER_FILE,
    READER_SIZE,
    READER_TASK,
    VIEWS,
    WEIGHING,
    WORKING,
    Item,
    Reading,
    Record,
    actor_jobs,
    agree,
    asked_of,
    choose_questions,
    collect_work,
    drawn_again,
    equal,
    make_pupils,
    marked,
    play_rows,
    reader_view,
    reading_faults,
    rule_answers,
    understood,
    weighing,
    wrong_answers,
)
from marking.claude_pupils import DATA as OLD_DATA
from marking.follow_up import SLIP, load, percent, stop_on, texts
from marking.name_or_ask import write_job
from marking.rules import BY_ID, Numbers, write
from marking.rules_as_code import USED, exact_points

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "two-answers"
SEED = 3901
CARELESS_PUPILS = 4
ACTORS = 9
FALSE_LIMIT, LOSS_LIMIT = 0.05, 0.10
TOLD = "told to see it twice"
MORE = """
Name a wrong idea only if at least two of the three answers show this same idea. If not, the cause is only
slips.
"""
FOLDERS = {ANSWERS: "answers", WORKING: "working", TOLD: "told"}
WAYS = (WEIGHING, ANSWERS, WORKING, TOLD)

# The check of the mix, added after the first score.
FEW = "answers only, few careless pupils"
FEW_SETS = 9


def new_questions(old: Record) -> tuple[dict, dict]:
    """The homework and the later questions. No question from the last test comes back."""
    lists, homework, later = claude_lists(), {}, {}
    for form in USED:
        seen: list[Numbers] = asked_of(old, form.id)
        tries = 0
        while True:
            first, second = choose_questions(form, lists[form.id], f"{SEED}-{tries}")
            if not any(n in seen for n in first + second):
                break
            tries += 1
        homework[form.id], later[form.id] = [texts(n) for n in first], [texts(n) for n in second]
    return homework, later


def new_record(model: str) -> Record:
    old = Record.model_validate_json((OLD_DATA / "claude.json").read_bytes())
    homework, later = new_questions(old)
    pupils = make_pupils(USED, CLAUDE, SEED, CARELESS_PUPILS)
    return Record(model=model, homework=homework, later=later, pupils=pupils)


def make_items(record: Record) -> list[Item]:
    items = [
        Item(id="", pupil=p.id, view=v) for p in record.pupils if wrong_answers(record, p) for v in FOLDERS
    ]
    random.Random(SEED).shuffle(items)
    return [i.model_copy(update={"id": f"i{n:03}"}) for n, i in enumerate(items, 1)]


def reader_jobs(record: Record, jobs: Path) -> None:
    for way, folder in FOLDERS.items():
        items = [i for i in record.items if i.view == way]
        sets = -(-len(items) // READER_SIZE)
        task = READER_TASK.format(view=VIEWS.get(way, VIEWS[ANSWERS])) + (MORE if way == TOLD else "")
        for i in range(sets):
            shown = [reader_view(record, item) for item in items[i::sets]]
            write_job(jobs / f"{folder}-{i + 1:02}", shown, task + READER_FILE)


def few_sets(record: Record) -> list[list[Item]]:
    """Sets with 29% careless pupils: each careless pupil once, and each pupil with an idea twice."""
    shown = [p for p in record.pupils if wrong_answers(record, p)]
    careless = [p.id for p in shown if p.cause == SLIP]
    ideas = [p.id for p in shown if p.cause != SLIP]
    rng = random.Random(f"{SEED}-few")
    while True:
        twice = rng.sample(ideas, len(ideas)) + rng.sample(ideas, len(ideas))
        size = len(twice) // FEW_SETS
        sets = [twice[i * size : (i + 1) * size] for i in range(FEW_SETS)]
        if all(len(set(one)) == size for one in sets):
            break
    rng.shuffle(careless)
    made: list[list[Item]] = []
    for i, one in enumerate(sets):
        mixed = one + careless[i::FEW_SETS]
        rng.shuffle(mixed)
        made.append([Item(id=f"f{i + 1}{n:02}", pupil=p, view=FEW) for n, p in enumerate(mixed, 1)])
    return made


def few_jobs(record: Record, jobs: Path) -> None:
    """The readers of the check. They get the same instructions as the readers of the answers only."""
    task = READER_TASK.format(view=VIEWS[ANSWERS]) + READER_FILE
    for i, one in enumerate(few_sets(record), 1):
        write_job(jobs / f"few-{i:02}", [reader_view(record, item) for item in one], task)


class Result(BaseModel):
    """What one way says about one pupil."""

    pupil: str
    careless: bool
    way: str
    wrong: int  # The number of wrong homework answers.
    found: bool

    def with_rule(self) -> Result:
        """With one wrong answer, the rule says a slip."""
        return self.model_copy(update={"found": self.careless}) if self.wrong == 1 else self


def results_of(record: Record) -> list[Result]:
    lists, readings = claude_lists(), {r.item: r for r in record.readings}
    items = {(i.pupil, i.view): i.id for i in record.items}
    results = []
    for pupil in record.pupils:
        wrong = wrong_answers(record, pupil)
        if not wrong:
            continue
        form, asked, work = BY_ID[pupil.form], asked_of(record, pupil.form), marked(record, pupil)
        code = weighing(form, lists[form.id], asked[:HOMEWORK], work.answers[:HOMEWORK])
        said = {WEIGHING: rule_answers(code, asked[HOMEWORK:])}
        for way in FOLDERS:
            said[way] = [understood(form, p) for p in readings[items[pupil.id, way]].predictions]
        for way, predictions in said.items():
            found = all(agree(form, predictions, work.rule[HOMEWORK:]))
            careless = pupil.cause == SLIP
            results.append(Result(pupil=pupil.id, careless=careless, way=way, wrong=wrong, found=found))
    return results


class Score:
    """One way to work, for the pupils with an idea and for the careless pupils."""

    def __init__(self, results: list[Result]):
        self.ideas = [r.found for r in results if not r.careless]
        self.false = [not r.found for r in results if r.careless]
        self.all = [r.found for r in results]


def share(hits: list[bool]) -> str:
    return f"{sum(hits)} of {len(hits)} ({percent(sum(hits) / len(hits))})"


def change(after: list[bool], before: list[bool]) -> tuple[float, tuple[float, float]]:
    """The change for the same pupils, with a 95% interval."""
    return drawn_again([a - b for a, b in zip(after, before, strict=True)], [0])


def passes(before: Score, after: Score) -> tuple[bool, bool]:
    false = sum(after.false) / len(after.false)
    loss = (sum(before.ideas) - sum(after.ideas)) / len(before.ideas)
    return false <= FALSE_LIMIT, loss <= LOSS_LIMIT


def readings_of(record: Record, view: str) -> list[Result]:
    """One result for each reading of Claude's pupils. In the check, a pupil with an idea has two."""
    pupils, readings = {p.id: p for p in record.pupils}, {r.item: r for r in record.readings}
    results = []
    for item in record.items:
        pupil = pupils[item.pupil]
        if item.view != view or pupil.player != CLAUDE:
            continue
        form = BY_ID[pupil.form]
        said = [understood(form, p) for p in readings[item.id].predictions]
        found = all(agree(form, said, marked(record, pupil).rule[HOMEWORK:]))
        wrong, careless = wrong_answers(record, pupil), pupil.cause == SLIP
        results.append(Result(pupil=pupil.id, careless=careless, way=view, wrong=wrong, found=found))
    return results


def looks_like_an_idea(record: Record) -> set[str]:
    """The careless pupils whose slips are exactly the answers of a known wrong idea."""
    lists, pupils = claude_lists(), set()
    for pupil in record.pupils:
        if pupil.cause != SLIP or pupil.player != CLAUDE or not wrong_answers(record, pupil):
            continue
        form, asked = BY_ID[pupil.form], asked_of(record, pupil.form)[:HOMEWORK]
        work = marked(record, pupil)
        slips = [i for i, right in enumerate(agree(form, work.answers, work.correct)[:HOMEWORK]) if not right]
        known = [*our_answers(form, asked)[1].values(), *list_answers(lists[form.id], asked)[1].values()]
        if any(all(a[i] is not None and equal(form, a[i], work.answers[i]) for i in slips) for a in known):
            pupils.add(pupil.id)
    return pupils


def by_pupil(results: list[Result]) -> dict[str, float]:
    """How often we find the cause of each pupil."""
    found: dict[str, list[bool]] = defaultdict(list)
    for r in results:
        found[r.pupil].append(r.found)
    return {p: sum(f) / len(f) for p, f in found.items()}


def mix_check(record: Record, results: list[Result]) -> list[str]:
    """What changes when the readers see fewer careless pupils."""
    many, few = [r for r in results if r.way == ANSWERS], readings_of(record, FEW)
    if not few:
        return []
    ruled = [r.with_rule() for r in few]
    names = ("Sets with 45% careless pupils", "Sets with 29% careless pupils", "The same, with the rule")
    old = Record.model_validate_json((OLD_DATA / "claude.json").read_bytes())
    before = readings_of(old, ANSWERS)
    sets = [("Mark-38, 28% careless pupils", before, looks_like_an_idea(old))]
    known = looks_like_an_idea(record)
    sets += [(name, rows, known) for name, rows in zip(names, (many, few, ruled), strict=True)]
    lines = []
    for name, rows, slips in sets:
        s, exact = Score(rows), [not r.found for r in rows if r.pupil in slips]
        lines.append(f"| {name} | {share(s.false)} | {share(exact)} | {share(s.ideas)} |")

    def moved(after: list[Result], before: list[Result], careless: bool) -> str:
        first, second = (by_pupil([r for r in x if r.careless == careless]) for x in (after, before))
        sign = -1 if careless else 1
        return exact_points(*change([sign * first[p] for p in first], [sign * second[p] for p in first]))

    return [
        "## The mix of pupils that a reader sees (added after the first score)",
        "",
        "The same answers and the same instructions, in sets with fewer careless pupils.",
        "Each pupil with an idea has two readings here. An exact slip is exactly the answer of a known idea.",
        "",
        "| Answers only | False ideas | False ideas, exact slips | Ideas found |",
        "|---|---|---|---|",
        *lines,
        "",
        f"- Fewer careless pupils change the false ideas by {moved(few, many, True)}, "
        f"and the ideas found by {moved(few, many, False)}.",
        f"- In these sets, the rule changes the false ideas by {moved(ruled, few, True)}, "
        f"and the ideas found by {moved(ruled, few, False)}.",
        "",
    ]


def lost(record: Record, results: list[Result], way: str) -> list[str]:
    pupils = {p.id: p for p in record.pupils}
    found = []
    for r in results:
        if r.way == way and not r.careless and r.found and not r.with_rule().found:
            pupil = pupils[r.pupil]
            form = BY_ID[pupil.form]
            work = marked(record, pupil)
            right = agree(form, work.answers, work.correct)[:HOMEWORK]
            place = right.index(False)
            question = write(form, asked_of(record, pupil.form)[place])
            answer = pupil.work[place].answer or "(left blank)"
            found.append(f"| {pupil.character} | {form.wrong[pupil.cause][0]} | {question} | {answer} |")
    return found


def render(record: Record) -> str:
    results = results_of(record)
    by_way = {w: [r for r in results if r.way == w] for w in WAYS}
    before = {w: Score(rows) for w, rows in by_way.items()}
    after = {w: Score([r.with_rule() for r in rows]) for w, rows in by_way.items()}
    main, moves = [], []
    for way in WAYS:
        kinds = [("", before[way])] if way == TOLD else [("", before[way]), (", with the rule", after[way])]
        main += [f"| {way}{n} | {share(s.false)} | {share(s.ideas)} | {share(s.all)} |" for n, s in kinds]
        if way != TOLD:
            changes = [
                change(getattr(after[way], k), getattr(before[way], k)) for k in ("false", "ideas", "all")
            ]
            moves.append(f"| {way} | " + " | ".join(exact_points(*c) for c in changes) + " |")
    few, small = passes(before[ANSWERS], after[ANSWERS])
    seen = by_way[ANSWERS]
    counts = [
        f"| {name} | " + " | ".join(str(sum(r.wrong == n for r in rows)) for n in (1, 2, 3)) + " |"
        for name, rows in (
            ("Pupils with a wrong idea", [r for r in seen if not r.careless]),
            ("Careless pupils", [r for r in seen if r.careless]),
        )
    ]
    return "\n".join(
        [
            "# Report on the rule about two wrong answers",
            "",
            f"Made by `python -m marking.two_answers report`. {record.model} played "
            f"{len(record.pupils)} new pupils and named the causes.",
            "The rule: a wrong idea needs at least two wrong answers in three. With one, code says a slip.",
            "Only pupils with at least one wrong homework answer count.",
            "",
            f"**Pass rule:** the rule {'passes' if few and small else 'does not pass'} for answers only.",
            f"At most {percent(FALSE_LIMIT)} of careless pupils get a false idea: {'yes' if few else 'no'}.",
            f"The rule loses at most {100 * LOSS_LIMIT:.0f} points of the ideas: {'yes' if small else 'no'}.",
            "",
            "| Way to find the cause | False ideas | Ideas found | Cause found, all pupils |",
            "|---|---|---|---|",
            *main,
            "",
            "## What the rule changes",
            "",
            "| Way | False ideas | Ideas found | Cause found, all pupils |",
            "|---|---|---|---|",
            *moves,
            "",
            "## How many of the three homework answers are wrong",
            "",
            "| Pupils | One | Two | Three |",
            "|---|---|---|---|",
            *counts,
            "",
            "## The ideas that the rule loses, for answers only",
            "",
            "| Character | Wrong idea | The one wrong answer | The pupil wrote |",
            "|---|---|---|---|",
            *lost(record, results, ANSWERS),
            "",
            *mix_check(record, results),
            "## How the pupils play",
            "",
            "Only answers where the wrong idea does not give the correct answer.",
            "",
            "| Character | Pupils | Follows the idea | Correct | Something else | No wrong homework answer |",
            "|---|---|---|---|---|---|",
            *play_rows(record),
            "",
            f"Answers that an agent had to correct: {record.corrected}.",
            "",
        ]
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["pupils", "answers", "readings", "few", "few-readings", "report"])
    parser.add_argument("--jobs", type=Path)
    parser.add_argument("--new-jobs", type=Path)
    parser.add_argument("--corrected", type=int, default=0, help="answers that an agent had to correct")
    parser.add_argument("--model", default="claude-sonnet-5-6")
    args = parser.parse_args(argv)
    file = DATA / "claude.json"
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
        jobs = sorted(job for folder in FOLDERS.values() for job in args.jobs.glob(f"{folder}-*"))
        record.readings = [r for job in jobs for r in load(list[Reading], job / "causes.json")]
        stop_on(reading_faults(record))
    elif args.step == "few":
        few_jobs(record, args.new_jobs)
        return
    elif args.step == "few-readings":
        record.items = [i for i in record.items if i.view != FEW] + [
            i for one in few_sets(record) for i in one
        ]
        found = [
            r for job in sorted(args.jobs.glob("few-*")) for r in load(list[Reading], job / "causes.json")
        ]
        record.readings = [r for r in record.readings if not r.item.startswith("f")] + found
        stop_on(reading_faults(record))
    elif args.step == "report":
        report = render(record)
        (ROOT / "docs" / "two-answers-report.md").write_text(report, encoding="utf-8")
        print(report)
        return
    DATA.mkdir(parents=True, exist_ok=True)
    file.write_text(record.model_dump_json(indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
