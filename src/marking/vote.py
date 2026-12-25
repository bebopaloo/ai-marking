"""Tests if a vote of three readers removes the false ideas and keeps the real ones.

The pupils are those of the last two tests that Claude played. `jobs` makes the jobs of the new readers,
`readings` saves the causes that they name, and `report` scores one reader and the votes. Code compares the
readers and decides. No AI judges another AI.
"""

from __future__ import annotations

import argparse
import math
import random
from collections.abc import Iterable
from functools import cache
from pathlib import Path

from pydantic import BaseModel

from marking import claude_pupils, two_answers
from marking.claude_pupils import (
    ANSWERS,
    CLAUDE,
    HOMEWORK,
    READER_FILE,
    READER_SIZE,
    READER_TASK,
    VIEWS,
    Item,
    Pupil,
    Reading,
    Record,
    agree,
    drawn_again,
    marked,
    reader_view,
    understood,
    wrong_answers,
)
from marking.follow_up import SLIP, load, percent, stop_on
from marking.name_or_ask import write_job
from marking.rules import BY_ID, Answer, Form
from marking.rules_as_code import exact_points
from marking.two_answers import FALSE_LIMIT, FEW, LOSS_LIMIT, share

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "vote"
SEED = 4001
READERS = 3
TESTS = {"mark-38": claude_pupils.DATA, "mark-39": two_answers.DATA}
ONE, TWO, ALL, RULED = "one reader", "two of three", "all three", "one reader, with the rule of two"
WAYS = (ONE, RULED, TWO, ALL)


class Place(BaseModel):
    """One pupil in the set of one reader."""

    id: str
    test: str
    pupil: str
    round: int
    set: int


class Votes(BaseModel):
    model: str
    corrected: int = 0
    places: list[Place]
    readings: list[Reading] = []


@cache
def pupils_of(test: str) -> Record:
    return Record.model_validate_json((TESTS[test] / "claude.json").read_bytes())


def shown(record: Record) -> list[Pupil]:
    """The pupils that Claude plays, with at least one wrong homework answer."""
    return [p for p in record.pupils if p.player == CLAUDE and wrong_answers(record, p)]


def make_places(turns: Iterable[int] = range(1, READERS + 1)) -> list[Place]:
    """Each round divides the pupils of each test again."""
    places, first = [], 0
    for turn in turns:
        for test in TESTS:
            pupils = [p.id for p in shown(pupils_of(test))]
            random.Random(f"{SEED}-{test}-{turn}").shuffle(pupils)
            sets = -(-len(pupils) // READER_SIZE)
            for n, pupil in enumerate(pupils):
                number = first + n % sets + 1
                places.append(Place(id="", test=test, pupil=pupil, round=turn, set=number))
            first += sets
    places.sort(key=lambda p: p.set)
    return [p.model_copy(update={"id": f"i{n:03}"}) for n, p in enumerate(places, 1)]


def reader_jobs(places: list[Place], jobs: Path) -> None:
    """The instructions are those of the last two tests, for the answers only."""
    task = READER_TASK.format(view=VIEWS[ANSWERS]) + READER_FILE
    for number in sorted({p.set for p in places}):
        views = [
            reader_view(pupils_of(p.test), Item(id=p.id, pupil=p.pupil, view=ANSWERS))
            for p in places
            if p.set == number
        ]
        write_job(jobs / f"answers-{number:02}", views, task)


def faults_of(votes: Votes) -> list[str]:
    forms = {p.id: form_of(p.test, p.pupil) for p in votes.places}
    if sorted(r.item for r in votes.readings) != sorted(forms):
        return ["the items do not match"]
    faults = []
    for r in votes.readings:
        if len(r.predictions) != HOMEWORK:
            faults.append(f"{r.item}: {len(r.predictions)} predictions")
        for text in r.predictions:
            try:
                understood(forms[r.item], text)
            except (ValueError, ZeroDivisionError) as error:
                faults.append(f"{r.item}: {error}")
    return faults


def pupil_of(test: str, pupil: str) -> Pupil:
    return next(p for p in pupils_of(test).pupils if p.id == pupil)


def form_of(test: str, pupil: str) -> Form:
    return BY_ID[pupil_of(test, pupil).form]


class Group(BaseModel):
    """The readers of one pupil who predict the same later answers."""

    readers: int
    slip: bool  # They predict the correct answers.
    true: bool  # They predict the answers of the true cause.


def groups_of(form: Form, said: list[list[Answer]], correct: list[Answer], rule: list[Answer]) -> list[Group]:
    """The largest group comes first."""
    groups: list[list[list[Answer]]] = []
    for predictions in said:
        same = [g for g in groups if all(all(agree(form, predictions, other)) for other in g)]
        if same:
            same[0].append(predictions)
        else:
            groups.append([predictions])
    made = [
        Group(readers=len(g), slip=all(agree(form, g[0], correct)), true=all(agree(form, g[0], rule)))
        for g in groups
    ]
    return sorted(made, key=lambda g: -g.readers)


class Case(BaseModel):
    """One pupil, with what the three readers say."""

    test: str
    pupil: str
    careless: bool
    wrong: int
    single: list[bool]  # For each round: does this reader find the cause?
    groups: list[Group]

    def vote(self, needed: int) -> bool:
        """Is the cause found, if an idea needs this number of readers? Without an idea, it is a slip."""
        kept = [g for g in self.groups if g.readers >= needed and not g.slip]
        return kept[0].true if kept else self.careless

    def found(self, way: str) -> float:
        """For one reader, the mean of the three readers."""
        if way == TWO:
            return self.vote(2)
        if way == ALL:
            return self.vote(3)
        if way == RULED and self.wrong == 1:
            return self.careless
        return sum(self.single) / len(self.single)

    def split(self) -> bool:
        return len(self.groups) > 1


def said_by_place(votes: Votes) -> dict[tuple[str, str, int], list[str]]:
    said = {r.item: r.predictions for r in votes.readings}
    return {(p.test, p.pupil, p.round): said[p.id] for p in votes.places}


def judge(said: dict[tuple[str, str, int], list[str]], turns: Iterable[int]) -> list[Case]:
    """The readers of these rounds together. The order of the pupils is always the same."""
    turns, cases = list(turns), []
    for test in TESTS:
        record = pupils_of(test)
        for pupil in shown(record):
            form, work = BY_ID[pupil.form], marked(record, pupil)
            correct, rule = work.correct[HOMEWORK:], work.rule[HOMEWORK:]
            answers = [[understood(form, t) for t in said[test, pupil.id, turn]] for turn in turns]
            cases.append(
                Case(
                    test=test,
                    pupil=pupil.id,
                    careless=pupil.cause == SLIP,
                    wrong=wrong_answers(record, pupil),
                    single=[all(agree(form, a, rule)) for a in answers],
                    groups=groups_of(form, answers, correct, rule),
                )
            )
    return cases


def cases_of(votes: Votes) -> list[Case]:
    return judge(said_by_place(votes), range(1, READERS + 1))


def mean(values: list[float]) -> float:
    return sum(values) / len(values)


def false_ideas(cases: list[Case], way: str) -> list[float]:
    return [1 - c.found(way) for c in cases if c.careless]


def ideas_found(cases: list[Case], way: str) -> list[float]:
    return [float(c.found(way)) for c in cases if not c.careless]


def change(after: list[float], before: list[float]) -> tuple[float, tuple[float, float]]:
    """The change for the same pupils, with a 95% interval."""
    return drawn_again([a - b for a, b in zip(after, before, strict=True)], [0])


def passes(cases: list[Case]) -> tuple[bool, bool, bool]:
    false, ideas = false_ideas(cases, ALL), ideas_found(cases, ALL)
    loss = mean(ideas_found(cases, ONE)) - mean(ideas)
    _, (_, high) = change(false, false_ideas(cases, ONE))
    return mean(false) <= FALSE_LIMIT, loss <= LOSS_LIMIT, high < 0


def amount(values: list[float]) -> str:
    """The mean of three readers is not a whole number of pupils."""
    total = sum(values)
    text = f"{total:.0f}" if abs(total - round(total)) < 1e-9 else f"{total:.1f}"
    return f"{text} of {len(values)} ({percent(mean(values))})"


def score_rows(cases: list[Case]) -> list[str]:
    rows = []
    for way in WAYS:
        cells = [amount(false_ideas(cases, way)), amount(ideas_found(cases, way))]
        rows.append(f"| {way} | " + " | ".join(cells) + " |")
    return rows


def change_rows(cases: list[Case]) -> list[str]:
    rows = []
    for after, before in ((TWO, ONE), (ALL, ONE), (RULED, ONE), (ALL, RULED), (TWO, RULED)):
        cells = [
            exact_points(*change(of(cases, after), of(cases, before))) for of in (false_ideas, ideas_found)
        ]
        rows.append(f"| {after}, against {before} | " + " | ".join(cells) + " |")
    return rows


def round_rows(cases: list[Case]) -> list[str]:
    """How much one reader changes from round to round, next to the old readings."""
    rows = []
    for test in TESTS:
        for view, name in ((ANSWERS, "old readings"), (FEW, "old readings, fewer careless pupils")):
            old = two_answers.readings_of(pupils_of(test), view)
            if old:
                score = two_answers.Score(old)
                rows.append(f"| {test}, {name} | {share(score.false)} | {share(score.ideas)} |")
        here = [c for c in cases if c.test == test]
        for turn in range(READERS):
            false = [not c.single[turn] for c in here if c.careless]
            ideas = [c.single[turn] for c in here if not c.careless]
            rows.append(f"| {test}, round {turn + 1} | {share(false)} | {share(ideas)} |")
    return rows


def expected(cases: list[Case], count: int) -> float:
    """The pupils with this number of false ideas, if each reader made mistakes by chance alone."""
    total = 0.0
    for test in TESTS:
        here = [c for c in cases if c.test == test and c.careless]
        if here:
            rate = mean(false_ideas(here, ONE))
            total += len(here) * math.comb(READERS, count) * rate**count * (1 - rate) ** (READERS - count)
    return total


def shared_rows(cases: list[Case]) -> list[str]:
    careless = [c for c in cases if c.careless]
    return [
        f"| {n} | {sum(c.single.count(False) == n for c in careless)} | {expected(cases, n):.1f} |"
        for n in range(READERS + 1)
    ]


def trust_rows(cases: list[Case]) -> list[str]:
    """How often a named idea is the true one."""
    rows = []
    for count in range(1, READERS + 1):
        named = [(c, g) for c in cases for g in c.groups if g.readers == count and not g.slip]
        true = sum(g.true and not c.careless for c, g in named)
        slips = sum(c.careless for c, _ in named)
        part = percent(true / len(named)) if named else "—"
        rows.append(f"| {count} | {len(named)} | {true} ({part}) | {len(named) - true - slips} | {slips} |")
    return rows


def back_rows(cases: list[Case]) -> list[str]:
    """Do the new readers give false ideas to the same careless pupils as the old readings?"""
    rows = []
    for test in TESTS:
        old = {r.pupil: not r.found for r in two_answers.readings_of(pupils_of(test), ANSWERS)}
        for was, name in ((True, "a false idea"), (False, "no false idea")):
            here = [c for c in cases if c.test == test and c.careless and old[c.pupil] == was]
            counts = [sum(c.single.count(False) == n for c in here) for n in range(READERS + 1)]
            rows.append(f"| {test}, {name} | " + " | ".join(str(n) for n in (len(here), *counts)) + " |")
    return rows


def render(votes: Votes) -> str:
    cases = cases_of(votes)
    low, small, helps = passes(cases)

    def said(ok: bool) -> str:
        return "yes" if ok else "no"

    split = [c for c in cases if c.split()]
    parts = []
    for test in TESTS:
        here = [c for c in cases if c.test == test]
        parts += [f"### {test}", "", "| Way to decide | False ideas | Ideas found |", "|---|---|---|"]
        parts += [*score_rows(here), ""]
    return "\n".join(
        [
            "# Report on a vote of three readers",
            "",
            f"Made by `python -m marking.vote report`. Three new {votes.model} readers named the cause for "
            f"each of {len(cases)} pupils.",
            "The pupils are those of mark-38 and mark-39 that Claude played, with a wrong homework answer.",
            "A vote keeps an idea if enough readers predict the same later answers. If not, it says a slip.",
            "",
            f"**Pass rule:** the vote of all three "
            f"{'passes' if low and small and helps else 'does not pass'}.",
            f"At most {percent(FALSE_LIMIT)} of careless pupils get a false idea: {said(low)}.",
            f"The vote loses at most {100 * LOSS_LIMIT:.0f} points of the ideas: {said(small)}.",
            f"The vote removes false ideas, and the interval does not include zero: {said(helps)}.",
            "",
            "| Way to decide | False ideas | Ideas found |",
            "|---|---|---|",
            *score_rows(cases),
            "",
            "For one reader, each number is the mean of the three readers.",
            "",
            "## The changes",
            "",
            "| Change | False ideas | Ideas found |",
            "|---|---|---|",
            *change_rows(cases),
            "",
            "## Each test",
            "",
            *parts,
            "## Each round of readers",
            "",
            "| Readings | False ideas | Ideas found |",
            "|---|---|---|",
            *round_rows(cases),
            "",
            "## Do the readers share their mistakes?",
            "",
            "The last column is for readers who make mistakes by chance, at the same rate in each test.",
            "",
            "| Readers who give a careless pupil a false idea | Pupils | Expected by chance |",
            "|---|---|---|",
            *shared_rows(cases),
            "",
            "## Do the same pupils get a false idea again? (added after the first score)",
            "",
            "The careless pupils, by what the old reading said, and how many new readers give a false idea.",
            "",
            "| Old reading | Pupils | None | One | Two | Three |",
            "|---|---|---|---|---|---|",
            *back_rows(cases),
            "",
            "## How far can we trust a named idea?",
            "",
            "| Readers who name this idea | Ideas named | True idea | Another idea | Careless pupil |",
            "|---|---|---|---|---|",
            *trust_rows(cases),
            "",
            f"The three readers do not all agree for {len(split)} of {len(cases)} pupils: "
            f"{sum(not c.careless for c in split)} with a wrong idea and {sum(c.careless for c in split)} "
            "careless.",
            f"Readings that an agent had to correct: {votes.corrected}.",
            "",
        ]
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["jobs", "readings", "report"])
    parser.add_argument("--jobs", type=Path)
    parser.add_argument("--corrected", type=int, default=0, help="readings that an agent had to correct")
    parser.add_argument("--model", default="claude-sonnet-5-6")
    args = parser.parse_args(argv)
    file = DATA / "claude.json"
    if args.step == "jobs":
        votes = Votes(model=args.model, places=make_places())
        reader_jobs(votes.places, args.jobs)
    else:
        votes = Votes.model_validate_json(file.read_bytes())
        votes.corrected += args.corrected
    if args.step == "readings":
        jobs = sorted(args.jobs.glob("answers-*"))
        votes.readings = [r for job in jobs for r in load(list[Reading], job / "causes.json")]
        stop_on(faults_of(votes))
    elif args.step == "report":
        report = render(votes)
        (ROOT / "docs" / "vote-report.md").write_text(report, encoding="utf-8")
        print(report)
        return
    DATA.mkdir(parents=True, exist_ok=True)
    file.write_text(votes.model_dump_json(indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
