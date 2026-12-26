"""Tests if three different Claude models share their mistakes about the cause.

The pupils and the Sonnet readings are those of `vote`. `jobs` makes the jobs of the Haiku and Opus readers,
`readings` saves the causes that they name, and `report` scores each model alone, the vote of three Sonnet
readers and the vote of three models. Code compares the readers and decides.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from marking.claude_pupils import (
    ANSWERS,
    CLAUDE,
    HOMEWORK,
    WORKING,
    Reading,
    Record,
    agree,
    marked,
    understood,
)
from marking.follow_up import SLIP, load, percent, stop_on
from marking.rules import BY_ID
from marking.rules_as_code import exact_points
from marking.two_answers import FALSE_LIMIT, FEW, LOSS_LIMIT, TOLD
from marking.vote import (
    ALL,
    ONE,
    READERS,
    RULED,
    TESTS,
    TWO,
    Case,
    Votes,
    amount,
    change,
    faults_of,
    judge,
    make_places,
    mean,
    pupils_of,
    reader_jobs,
    said_by_place,
)
from marking.vote import DATA as SONNET_DATA

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "mixed-vote"
HAIKU, SONNET, OPUS = "Haiku", "Sonnet", "Opus"
MODELS = {HAIKU: "claude-haiku-5-5", OPUS: "claude-opus-5-6"}
TURNS = {HAIKU: 4, OPUS: 5}  # Rounds 1 to 3 are the Sonnet readers.
SONNETS = tuple(range(1, READERS + 1))
SAME = "three Sonnet readers, all agree"
MIXED_TWO, MIXED = "three models, two agree", "three models, all agree"
WITH_RULE = {m: f"{m} alone, with the rule of two" for m in (HAIKU, SONNET, OPUS)}
ALONE = {m: f"{m} alone" for m in (HAIKU, SONNET, OPUS)}
WAYS = (*ALONE.values(), *WITH_RULE.values(), SAME, MIXED_TWO, MIXED)
# We read every cause of a careless pupil that has none of these words and predicts the correct answers.
SLIP_WORDS = re.compile(r"slip|knows (the (correct )?method|how to)|method is known|too fast|careless", re.I)
PAIRS = ((SONNET, SONNET), (HAIKU, SONNET), (OPUS, SONNET), (HAIKU, OPUS))


class Bench:
    """All the readings of all the pupils, in one order."""

    def __init__(self, mixed: Votes, sonnet: Votes):
        self.said = said_by_place(sonnet) | said_by_place(mixed)
        self.causes: dict[tuple[str, str, int], str] = {}
        for votes in (mixed, sonnet):  # The two files use the same item numbers.
            causes = {r.item: r.cause for r in votes.readings}
            self.causes |= {(p.test, p.pupil, p.round): causes[p.id] for p in votes.places}
        self.sonnets = judge(self.said, SONNETS)
        self.alone = {
            HAIKU: judge(self.said, [TURNS[HAIKU]]),
            SONNET: self.sonnets,
            OPUS: judge(self.said, [TURNS[OPUS]]),
        }
        # One vote with each Sonnet round.
        self.mixes = [judge(self.said, [TURNS[HAIKU], turn, TURNS[OPUS]]) for turn in SONNETS]
        self.careless = [c.careless for c in self.sonnets]
        self.tests = [c.test for c in self.sonnets]
        self.found = {ALONE[m]: [c.found(ONE) for c in cases] for m, cases in self.alone.items()}
        self.found |= {WITH_RULE[m]: [c.found(RULED) for c in cases] for m, cases in self.alone.items()}
        self.found[SAME] = [c.found(ALL) for c in self.sonnets]
        for name, way in ((MIXED_TWO, TWO), (MIXED, ALL)):
            self.found[name] = [mean([c.found(way) for c in one]) for one in zip(*self.mixes, strict=True)]

    def false(self, way: str, test: str | None = None) -> list[float]:
        return [
            1 - f
            for f, careless, t in zip(self.found[way], self.careless, self.tests, strict=True)
            if careless and test in (None, t)
        ]

    def ideas(self, way: str, test: str | None = None) -> list[float]:
        return [
            float(f)
            for f, careless, t in zip(self.found[way], self.careless, self.tests, strict=True)
            if not careless and test in (None, t)
        ]


def passes(bench: Bench) -> tuple[bool, bool, bool]:
    loss = mean(bench.ideas(ALONE[SONNET])) - mean(bench.ideas(MIXED))
    _, (_, high) = change(bench.false(MIXED), bench.false(ALONE[SONNET]))
    return mean(bench.false(MIXED)) <= FALSE_LIMIT, loss <= LOSS_LIMIT, high < 0


def mixing_helps(bench: Bench) -> bool:
    _, (_, high) = change(bench.false(MIXED), bench.false(SAME))
    return high < 0


def as_good_alone(bench: Bench) -> list[str]:
    """The single models with as few false ideas as the mixed vote, and as many ideas found."""
    false, ideas = sum(bench.false(MIXED)), sum(bench.ideas(MIXED))
    near = 1e-9
    return [
        way
        for way in ALONE.values()
        if sum(bench.false(way)) <= false + near and sum(bench.ideas(way)) >= ideas - near
    ]


def score_rows(bench: Bench, test: str | None = None) -> list[str]:
    return [f"| {w} | {amount(bench.false(w, test))} | {amount(bench.ideas(w, test))} |" for w in WAYS]


def change_rows(bench: Bench) -> list[str]:
    pairs = [
        (MIXED, ALONE[SONNET]),
        (MIXED, SAME),
        (MIXED, ALONE[OPUS]),
        (MIXED, WITH_RULE[SONNET]),
        (MIXED, ALONE[HAIKU]),
        (MIXED_TWO, ALONE[SONNET]),
        (WITH_RULE[OPUS], WITH_RULE[SONNET]),
        (WITH_RULE[OPUS], ALONE[HAIKU]),
        (ALONE[HAIKU], ALONE[SONNET]),
        (ALONE[OPUS], ALONE[SONNET]),
    ]
    return [
        f"| {after}, against {before} | "
        + " | ".join(exact_points(*change(of(after), of(before))) for of in (bench.false, bench.ideas))
        + " |"
        for after, before in pairs
    ]


def turns_of(first: str, second: str) -> list[tuple[int, int]]:
    """The pairs of rounds that compare two models."""
    if first == second:
        return [(a, b) for a in SONNETS for b in SONNETS if a < b]
    one = SONNETS if first == SONNET else (TURNS[first],)
    two = SONNETS if second == SONNET else (TURNS[second],)
    return [(a, b) for a in one for b in two]


def shared(bench: Bench, first: str, second: str) -> tuple[float, float, float]:
    """Careless pupils with a false idea from both readers, with the same one, and as expected by chance."""
    both, same, chance = [], [], []
    for turns in turns_of(first, second):
        careless = [c for c in judge(bench.said, turns) if c.careless]
        both.append(sum(not any(c.single) for c in careless))
        same.append(sum(not any(c.single) and c.groups[0].readers == 2 for c in careless))
        total = 0.0
        for test in TESTS:
            here = [c.single for c in careless if c.test == test]
            total += sum(not a for a, _ in here) * sum(not b for _, b in here) / len(here)
        chance.append(total)
    return mean(both), mean(same), mean(chance)


def pair_rows(bench: Bench) -> list[str]:
    rows = []
    for first, second in PAIRS:
        both, same, chance = shared(bench, first, second)
        rows.append(f"| {first} and {second} | {both:.1f} | {same:.1f} | {chance:.1f} |")
    return rows


def repair_rows(bench: Bench) -> list[str]:
    """What the other models say about the careless pupils that Sonnet gets wrong."""
    rows = []
    for count in range(READERS + 1):
        places = [n for n, c in enumerate(bench.sonnets) if c.careless and c.single.count(False) == count]
        haiku, opus = ([not bench.alone[m][n].single[0] for n in places] for m in (HAIKU, OPUS))
        both = sum(h and o for h, o in zip(haiku, opus, strict=True))
        rows.append(f"| {count} | {len(places)} | {sum(haiku)} | {sum(opus)} | {both} |")
    return rows


def names_idea(cause: str) -> bool:
    """Does the cause name a wrong idea in words?"""
    return bool(cause) and not SLIP_WORDS.search(cause)


def named_at_all(bench: Bench, turn: int) -> list[bool]:
    """The careless pupils with a false idea in the predictions, or only in the words."""
    return [
        not c.single[0] or names_idea(bench.causes[c.test, c.pupil, turn])
        for c in judge(bench.said, [turn])
        if c.careless
    ]


def word_rows(bench: Bench) -> list[str]:
    """The later questions do not show every false idea. So count the words too."""
    named = {turn: named_at_all(bench, turn) for turn in (*SONNETS, *TURNS.values())}
    trios = [(TURNS[HAIKU], turn, TURNS[OPUS]) for turn in SONNETS]

    def together(turns: tuple[int, ...], needed: int) -> list[bool]:
        return [sum(one) >= needed for one in zip(*(named[t] for t in turns), strict=True)]

    def over(votes: list[list[bool]]) -> list[float]:
        return [mean([float(v) for v in one]) for one in zip(*votes, strict=True)]

    counts = {
        ALONE[HAIKU]: [float(n) for n in named[TURNS[HAIKU]]],
        ALONE[SONNET]: over([named[t] for t in SONNETS]),
        ALONE[OPUS]: [float(n) for n in named[TURNS[OPUS]]],
        SAME: [float(n) for n in together(SONNETS, 3)],
        MIXED_TWO: over([together(t, 2) for t in trios]),
        MIXED: over([together(t, 3) for t in trios]),
    }
    return [f"| {way} | {amount(bench.false(way))} | {amount(c)} |" for way, c in counts.items()]


def round_word_rows(bench: Bench) -> list[str]:
    """The same count for each Sonnet round and each test."""
    rows = []
    careless = [c for c in bench.sonnets if c.careless]
    for test in TESTS:
        for turn in SONNETS:
            named = named_at_all(bench, turn)
            pairs = [(c, n) for c, n in zip(careless, named, strict=True) if c.test == test]
            before = [float(not c.single[turn - 1]) for c, _ in pairs]
            after = [float(n) for _, n in pairs]
            rows.append(f"| {test}, Sonnet round {turn} | {amount(before)} | {amount(after)} |")
    return rows


def false_ideas(record: Record, view: str) -> dict[str, tuple[bool, bool]]:
    """The careless pupils with a false idea in the later answers, and in the later answers or the words."""
    pupils, readings = {p.id: p for p in record.pupils}, {r.item: r for r in record.readings}
    found = {}
    for item in record.items:
        pupil = pupils[item.pupil]
        if item.view != view or (pupil.player, pupil.cause) != (CLAUDE, SLIP):
            continue
        form, reading = BY_ID[pupil.form], readings[item.id]
        said = [understood(form, text) for text in reading.predictions]
        false = not all(agree(form, said, marked(record, pupil).rule[HOMEWORK:]))
        found[pupil.id] = (false, false or names_idea(reading.cause))
    return found


def old_word_rows() -> list[str]:
    """The same count for the readings of the last two tests."""
    rows = []
    for test, views in (("mark-38", (ANSWERS, WORKING)), ("mark-39", (ANSWERS, WORKING, TOLD, FEW))):
        for view in views:
            counts = zip(*false_ideas(pupils_of(test), view).values(), strict=True)
            before, after = ([float(f) for f in one] for one in counts)
            rows.append(f"| {test}, {view} | {amount(before)} | {amount(after)} |")
    return rows


def one_wrong_rows(bench: Bench) -> list[str]:
    """What each model says after only one wrong answer."""
    rows = []
    for model, cases in bench.alone.items():
        one = [c for c in cases if c.wrong == 1]
        ideas = [c.found(ONE) for c in one if not c.careless]
        careless = [1 - c.found(ONE) for c in one if c.careless]
        rows.append(f"| {model} | {amount(careless)} | {amount(ideas)} |")
    return rows


def true_if_all_agree(cases: list[Case]) -> str:
    named = [(c, g) for c in cases for g in c.groups if g.readers == READERS and not g.slip]
    return percent(sum(g.true and not c.careless for c, g in named) / len(named)) if named else "—"


def render(mixed: Votes, sonnet: Votes) -> str:
    bench = Bench(mixed, sonnet)
    low, small, removes = passes(bench)
    alone = as_good_alone(bench)

    def said(ok: bool) -> str:
        return "yes" if ok else "no"

    parts = []
    for test in TESTS:
        parts += [f"### {test}", "", "| Way to decide | False ideas | Ideas found |", "|---|---|---|"]
        parts += [*score_rows(bench, test), ""]
    return "\n".join(
        [
            "# Report on a vote of three models",
            "",
            f"Made by `python -m marking.mixed_vote report`. New readers: {mixed.model}. "
            f"Each read all {len(bench.careless)} pupils once.",
            f"The three rounds of {sonnet.model} are those of the vote of three readers.",
            "The mixed vote has one reader of each model. Its numbers are the mean over the Sonnet rounds.",
            "",
            f"**Pass rule:** the mixed vote of all three "
            f"{'passes' if low and small and removes else 'does not pass'}.",
            f"At most {percent(FALSE_LIMIT)} of careless pupils get a false idea: {said(low)}.",
            f"The vote loses at most {100 * LOSS_LIMIT:.0f} points of the ideas: {said(small)}.",
            f"The vote removes false ideas, and the interval does not include zero: {said(removes)}.",
            "",
            f"Mixing helps, against three Sonnet readers: {said(mixing_helps(bench))}.",
            f"Single models that do as well as the mixed vote: {', '.join(alone) or 'none'}.",
            "",
            "| Way to decide | False ideas | Ideas found |",
            "|---|---|---|",
            *score_rows(bench),
            "",
            "## The changes",
            "",
            "| Change | False ideas | Ideas found |",
            "|---|---|---|",
            *change_rows(bench),
            "",
            "## Each test",
            "",
            *parts,
            "## Do two readers share a false idea?",
            "",
            "The number of careless pupils. The last column is for readers who make mistakes by chance.",
            "",
            "| Two readers | Both give a false idea | Both give the same one | Expected by chance |",
            "|---|---|---|---|",
            *pair_rows(bench),
            "",
            "## The careless pupils that Sonnet gets wrong",
            "",
            "| Sonnet readers who give a false idea | Pupils | Haiku also | Opus also | Both also |",
            "|---|---|---|---|---|",
            *repair_rows(bench),
            "",
            f"If all three Sonnet readers name the same idea, it is true in "
            f"{true_if_all_agree(bench.sonnets)} of the cases.",
            f"If all three models name the same idea, it is true in "
            f"{true_if_all_agree([c for one in bench.mixes for c in one])}.",
            f"Readings that an agent had to correct: {mixed.corrected}.",
            "",
            "## False ideas in the words (added after the first score)",
            "",
            "Our score reads only the predictions. Some false ideas give three correct later answers.",
            "This count adds the careless pupils whose cause names an idea in words. For a vote, each reader",
            "must name an idea. We do not check that it is the same one, so the numbers can be too high.",
            "",
            "| Way to decide | False ideas, by prediction | By prediction or in words |",
            "|---|---|---|",
            *word_rows(bench),
            *round_word_rows(bench),
            *old_word_rows(),
            "",
            "## After only one wrong answer (added after the first score)",
            "",
            "| Model | False ideas | Ideas found |",
            "|---|---|---|",
            *one_wrong_rows(bench),
            "",
        ]
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["jobs", "readings", "report"])
    parser.add_argument("--jobs", type=Path)
    parser.add_argument("--corrected", type=int, default=0, help="readings that an agent had to correct")
    args = parser.parse_args(argv)
    file = DATA / "claude.json"
    if args.step == "jobs":
        votes = Votes(model=" and ".join(MODELS.values()), places=make_places(TURNS.values()))
        for model, turn in TURNS.items():
            reader_jobs([p for p in votes.places if p.round == turn], args.jobs / model.lower())
    else:
        votes = Votes.model_validate_json(file.read_bytes())
        votes.corrected += args.corrected
    if args.step == "readings":
        jobs = sorted(args.jobs.glob("*/answers-*"))
        votes.readings = [r for job in jobs for r in load(list[Reading], job / "causes.json")]
        stop_on(faults_of(votes))
    elif args.step == "report":
        report = render(votes, Votes.model_validate_json((SONNET_DATA / "claude.json").read_bytes()))
        (ROOT / "docs" / "mixed-vote-report.md").write_text(report, encoding="utf-8")
        print(report)
        return
    DATA.mkdir(parents=True, exist_ok=True)
    file.write_text(votes.model_dump_json(indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
