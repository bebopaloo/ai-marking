"""How much homework does a profile need? A test of the claim rules, in code only.

Code invents year groups of 300 pupils, so it knows which habits are real. Each rule reads the first homeworks
and makes claims. The later homeworks stay hidden, and then show if the claimed mistake comes back.
The mistake rates come from the answer keys of the two real homeworks.
"""

from __future__ import annotations

import argparse
import math
import os
import random
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from functools import cache, partial

from pydantic import BaseModel

from marking import mock_class, science_class
from marking.contracts import AnswerKey, Subject, Theme
from marking.profile import MAX_CLAIMS, MIN_EVIDENCE, ROOT, ClaimKind, load_homeworks, marked_pupils
from marking.profile_eval import KEYS

SEED = 2029
HIDDEN = 2  # The last homeworks of each subject.
HABITS = (Theme.SLIP, Theme.BLANK, Theme.STOPPED_EARLY, Theme.ADDITIVE, Theme.SIGN)
STRENGTHS = {"weak": 0.10, "medium": 0.20, "strong": 0.35}
WRONG_NAME = {Subject.MATHS: 0.05, Subject.SCIENCE: 0.23}
CHANCE = 0.05
FOUND = 0.80
GROUPS = 20
MOST = MAX_CLAIMS[ClaimKind.NEED]
DESIGNED = {f"p0{i}" for i in range(1, 7)}

Rates = dict[Theme, float]
Counts = list[Counter]  # One counter of mistakes for each homework.


@dataclass(frozen=True)
class World:
    """The conditions of a test."""

    name: str = "main"
    wrong_names: float = 1.0
    own_mix: bool = False  # Each pupil has their own mix of mistakes in each subject.
    read: tuple[int, ...] = (1, 2, 3, 4)
    known_truth: bool = False  # The pupils with no habit set the limits. A school cannot do this.
    planned: bool = True  # Fixed before the first run.

    @property
    def homeworks(self) -> int:
        return max(self.read) + HIDDEN


MAIN = World()
WORLDS = [
    MAIN,
    World("twice as many wrong names", wrong_names=2.0),
    World("each pupil has their own mix of mistakes", own_mix=True),
    World("the limits come from pupils with no habit", known_truth=True, planned=False),
    World("more homeworks", read=(6, 9, 12), planned=False),
    World(
        "more homeworks, limits from pupils with no habit", read=(6, 9, 12), known_truth=True, planned=False
    ),
]


@dataclass
class Learner:
    ability: float
    habit: Theme | None = None
    strength: str | None = None
    subjects: tuple[Subject, ...] = ()
    lasts: bool = True
    counts: dict[Subject, Counts] = field(default_factory=dict)

    def true_habit(self) -> Theme | None:
        """The habit that a profile across both subjects should find."""
        return self.habit if len(self.subjects) == 2 else None


@cache
def templates(subject: Subject) -> list[tuple[Rates, frozenset[Theme]]]:
    """For each real question: how often each mistake happens, and which mistakes are possible."""
    key = AnswerKey.model_validate_json(KEYS[subject].read_bytes())
    errors = (mock_class if subject == Subject.MATHS else science_class).ERRORS
    found: dict[str, list[Theme | None]] = {}
    for e in key.entries:
        if e.pupil_id not in DESIGNED:
            found.setdefault(e.question_id, []).append(e.theme)
    result = []
    for question_id, themes in found.items():
        rates = {t: n / len(themes) for t, n in Counter(themes).items() if t}
        possible = {t for t, table in errors.items() if question_id in table} | {Theme.BLANK} | set(rates)
        result.append((rates, frozenset(possible)))
    return result


def make_homework(rng: random.Random, subject: Subject) -> list[tuple[Rates, frozenset[Theme]]]:
    source = templates(subject)
    questions = []
    for _ in source:
        rates, possible = rng.choice(source)
        questions.append(({t: r * rng.lognormvariate(0, 0.4) for t, r in rates.items()}, possible))
    return questions


def make_learners(rng: random.Random) -> list[Learner]:
    def learner(**habit) -> Learner:
        return Learner(ability=min(2.2, max(0.2, rng.gauss(1, 0.45))), **habit)

    both = tuple(Subject)
    learners = [
        learner(habit=HABITS[i % 5], strength=s, subjects=both, lasts=i >= 10)
        for s in STRENGTHS
        for i in range(50)
    ]
    learners += [learner(habit=HABITS[i % 5], strength="strong", subjects=(both[i % 2],)) for i in range(30)]
    return learners + [learner() for _ in range(120)]


def make_year(rng: random.Random, world: World) -> list[Learner]:
    learners = make_learners(rng)
    for subject in Subject:
        homeworks = [make_homework(rng, subject) for _ in range(world.homeworks)]
        usual: Counter = Counter()
        for homework in homeworks:
            for rates, _ in homework:
                usual.update(rates)
        names = [t for t in usual if t != Theme.BLANK]
        weights = [usual[t] for t in names]
        wrong = WRONG_NAME[subject] * world.wrong_names
        for one in learners:
            taste = {t: rng.gammavariate(3, 1 / 3) if world.own_mix else 1.0 for t in usual}
            one.counts[subject] = []
            for number, homework in enumerate(homeworks):
                active = subject in one.subjects and (one.lasts or number < world.homeworks // 2)
                seen: Counter = Counter()
                for rates, possible in homework:
                    theme = None
                    mine = {t: r * taste[t] for t, r in rates.items()}
                    if rng.random() < min(0.95, one.ability * sum(mine.values())):
                        theme = rng.choices(list(mine), list(mine.values()))[0]
                    if active and one.habit in possible and rng.random() < STRENGTHS[one.strength]:
                        theme = one.habit
                    if theme and theme != Theme.BLANK and rng.random() < wrong:
                        theme = rng.choices(names, weights)[0]
                    if theme:
                        seen[theme] += 1
                one.counts[subject].append(seen)
    return learners


# The rules. Each gives a score for one mistake, and a claim needs a score above the limit of the rule.

Record = dict[Subject, Counts]
Usual = dict[Subject, Counts]  # The mean number of each mistake for one pupil, in each homework.


def usual_of(learners: list[Learner]) -> Usual:
    usual: Usual = {}
    for subject in Subject:
        usual[subject] = []
        for number in range(len(learners[0].counts[subject])):
            total: Counter = Counter()
            for one in learners:
                total.update(one.counts[subject][number])
            usual[subject].append(Counter({t: n / len(learners) for t, n in total.items()}))
    return usual


def level(record: Record, usual: Usual, subject: Subject, read: range, theme: Theme) -> float:
    """How many mistakes of other kinds the pupil makes, against the class. Near 1 with few answers."""
    mine = sum(n for h in read for t, n in record[subject][h].items() if t != theme)
    theirs = sum(n for h in read for t, n in usual[subject][h].items() if t != theme)
    return (mine + 3) / (theirs + 3)


def surprise(seen: int, expected: float) -> float:
    """Minus the log of the chance to see this many or more, if the pupil is like the class."""
    if seen == 0 or expected <= 0:
        return 0.0
    below = sum(math.exp(-expected) * expected**k / math.factorial(k) for k in range(seen))
    return -math.log(max(1e-12, 1 - below))


def parts(record: Record, usual: Usual, read: range, theme: Theme) -> dict[Subject, tuple[int, float]]:
    """In each subject: the number seen, and the number expected for this pupil."""
    return {
        s: (
            sum(record[s][h][theme] for h in read),
            level(record, usual, s, read, theme) * sum(usual[s][h][theme] for h in read),
        )
        for s in Subject
    }


def three_answers(record: Record, usual: Usual, read: range, theme: Theme) -> float:
    seen = [n for n, _ in parts(record, usual, read, theme).values()]
    return sum(seen) if all(seen) else 0.0


def together(record: Record, usual: Usual, read: range, theme: Theme) -> float:
    found = parts(record, usual, read, theme).values()
    if any(n <= expected for n, expected in found):
        return 0.0
    return surprise(sum(n for n, _ in found), sum(e for _, e in found))


def each_subject(record: Record, usual: Usual, read: range, theme: Theme) -> float:
    return min(surprise(n, e) if n > e else 0.0 for n, e in parts(record, usual, read, theme).values())


def seen_again(record: Record, usual: Usual, read: range, theme: Theme) -> float:
    if len(read) < 2 or not together(record, usual, read, theme):
        return 0.0
    middle = len(read) // 2
    scores = []
    for half in (read[:middle], read[middle:]):
        found = parts(record, usual, half, theme).values()
        scores.append(surprise(sum(n for n, _ in found), sum(e for _, e in found)))
    return min(scores)


Rule = Callable[[Record, Usual, range, Theme], float]
RULES: dict[str, Rule] = {
    "Three answers": three_answers,
    "Class, together": together,
    "Class, each subject": each_subject,
    "Class, seen again": seen_again,
}


BEST = "Class, each subject"  # It finds the most medium habits in the main run.


def scores_of(rule: Rule, record: Record, usual: Usual, read: range) -> list[tuple[float, Theme]]:
    return sorted(((rule(record, usual, read, t), t) for t in HABITS), reverse=True)


def claims_of(scores: list[tuple[float, Theme]], limit: float) -> list[Theme]:
    return [t for score, t in scores[:MOST] if score > limit]


def mix(rng: random.Random, learners: list[Learner]) -> list[Record]:
    """The maths of each pupil with the science of a different pupil."""
    order = rng.sample(learners, len(learners))
    pairs = zip(order, order[1:] + order[:1], strict=True)
    return [
        {Subject.MATHS: a.counts[Subject.MATHS], Subject.SCIENCE: b.counts[Subject.SCIENCE]} for a, b in pairs
    ]


# The test


class Tally(BaseModel):
    """Counts for one rule and one number of homeworks, over all the test groups."""

    mixed: int = 0
    mixed_claimed: int = 0
    no_habit: int = 0
    no_habit_claimed: int = 0
    one_subject: int = 0
    one_subject_claimed: int = 0
    habits: dict[str, int] = {}
    found: dict[str, int] = {}
    kinds: dict[str, int] = {}  # The medium and strong habits, by the kind of mistake.
    kinds_found: dict[str, int] = {}
    claims: int = 0
    true_claims: int = 0
    back_seen: float = 0
    back_expected: float = 0
    false_back_seen: float = 0
    false_back_expected: float = 0

    def add(self, other: Tally) -> None:
        for name in type(self).model_fields:
            mine, theirs = getattr(self, name), getattr(other, name)
            setattr(
                self, name, dict(Counter(mine) + Counter(theirs)) if isinstance(mine, dict) else mine + theirs
            )


def limit_scores(world: World, seed: str) -> dict[tuple[str, int], list[float]]:
    """The best score of each record that sets the limits: the mixed records of one year group."""
    rng = random.Random(seed)
    learners = make_year(rng, world)
    usual, records = usual_of(learners), mix(rng, learners)
    if world.known_truth:
        records = [one.counts for one in learners if not one.habit]
    return {
        (name, n): [scores_of(rule, r, usual, range(n))[0][0] for r in records]
        for name, rule in RULES.items()
        for n in world.read
    }


def test_group(world: World, limits: dict[tuple[str, int], float], seed: str) -> dict[tuple[str, int], Tally]:
    rng = random.Random(seed)
    learners = make_year(rng, world)
    usual, records = usual_of(learners), mix(rng, learners)
    result, hidden = {}, range(world.homeworks - HIDDEN, world.homeworks)
    for (name, n), limit in limits.items():
        rule, read, t = RULES[name], range(n), Tally(habits=dict.fromkeys(STRENGTHS, 0), found={})
        t.mixed = len(records)
        t.mixed_claimed = sum(bool(claims_of(scores_of(rule, r, usual, read), limit)) for r in records)
        for one in learners:
            claims, habit = claims_of(scores_of(rule, one.counts, usual, read), limit), one.true_habit()
            if habit:
                t.habits[one.strength] += 1
                t.found[one.strength] = t.found.get(one.strength, 0) + (habit in claims)
                if one.strength != "weak":
                    t.kinds[habit] = t.kinds.get(habit, 0) + 1
                    t.kinds_found[habit] = t.kinds_found.get(habit, 0) + (habit in claims)
            elif one.subjects:
                t.one_subject += 1
                t.one_subject_claimed += bool(claims)
            else:
                t.no_habit += 1
                t.no_habit_claimed += bool(claims)
            for claim in claims:
                t.claims += 1
                t.true_claims += claim == habit
                for s in Subject:
                    seen = sum(one.counts[s][h][claim] for h in hidden)
                    expected = level(one.counts, usual, s, read, claim) * sum(
                        usual[s][h][claim] for h in hidden
                    )
                    t.back_seen += seen
                    t.back_expected += expected
                    if claim != habit:
                        t.false_back_seen += seen
                        t.false_back_expected += expected
        result[name, n] = t
    return result


def limit_for(scores: list[float]) -> float:
    """The lowest limit that lets at most 5% of the mixed records through."""
    return sorted(scores)[math.ceil((1 - CHANCE) * len(scores)) - 1]


class Row(BaseModel):
    world: str
    rule: str
    homeworks: int
    limit: float
    mixed: float
    no_habit: float
    one_subject: float
    weak: float
    medium: float
    strong: float
    true_claims: float
    comes_back: float
    false_comes_back: float
    kinds: dict[str, float]
    passes: bool


def share(a: float, b: float) -> float:
    return round(a / b, 4) if b else 0.0


def run_world(world: World, groups: int = GROUPS, pool: ProcessPoolExecutor | None = None) -> list[Row]:
    each = pool.map if pool else map
    pooled: dict[tuple[str, int], list[float]] = {}
    for found in each(
        partial(limit_scores, world), [f"{SEED}-{world.name}-limit-{i}" for i in range(groups)]
    ):
        for case, scores in found.items():
            pooled.setdefault(case, []).extend(scores)
    limits = {
        case: float(MIN_EVIDENCE - 1) if case[0] == "Three answers" else limit_for(scores)
        for case, scores in pooled.items()
    }
    total: dict[tuple[str, int], Tally] = {case: Tally() for case in limits}
    for found in each(
        partial(test_group, world, limits), [f"{SEED}-{world.name}-test-{i}" for i in range(groups)]
    ):
        for case, tally in found.items():
            total[case].add(tally)
    rows = []
    for (name, n), t in total.items():
        if name == "Class, seen again" and n == 1:
            continue
        found = {s: share(t.found.get(s, 0), t.habits[s]) for s in STRENGTHS}
        mixed = share(t.mixed_claimed, t.mixed)
        rows.append(
            Row(
                world=world.name,
                rule=name,
                homeworks=n,
                limit=round(limits[name, n], 3),
                mixed=mixed,
                no_habit=share(t.no_habit_claimed, t.no_habit),
                one_subject=share(t.one_subject_claimed, t.one_subject),
                **found,
                true_claims=share(t.true_claims, t.claims),
                comes_back=share(t.back_seen, t.back_expected),
                false_comes_back=share(t.false_back_seen, t.false_back_expected),
                kinds={h: share(t.kinds_found.get(h, 0), t.kinds[h]) for h in HABITS},
                # The limits come from other groups, so allow half a point for rounding.
                passes=mixed <= CHANCE + 0.005 and found["medium"] >= FOUND,
            )
        )
    return rows


HEAD = (
    "| Rule | Homeworks in each subject | Mixed records with a claim | No habit | Habit in one subject | "
    "Weak found | Medium found | Strong found | True claims | Comes back | "
    "Comes back, false claims | Passes |\n"
    "|---|---|---|---|---|---|---|---|---|---|---|---|"
)


def render(rows: list[Row]) -> str:
    text = [
        "# Report on the rules for a profile",
        "",
        "Made by `python -m marking.year_group`. Code only: no AI made or read these records.",
        "",
        f"Each result covers {GROUPS} invented year groups of 300 pupils. Other groups set the limits.",
        "The rule passes if at most 5% of the mixed records get a claim, "
        "and it finds at least 80% of the medium habits.",
        '"No habit" and "Habit in one subject" show pupils who should get no claim.',
        '"Comes back" compares the claimed mistake in the hidden homeworks with the class. Chance gives 1.0.',
    ]
    planned = {w.name for w in WORLDS if w.planned}
    for world in dict.fromkeys(r.world for r in rows):
        late = [] if world in planned else ["", "We added this check after we saw the main result."]
        text += ["", f"## Conditions: {world}", *late, "", HEAD]
        for r in (r for r in rows if r.world == world):
            rates = (r.mixed, r.no_habit, r.one_subject, r.weak, r.medium, r.strong, r.true_claims)
            text.append(
                f"| {r.rule} | {r.homeworks} | "
                + " | ".join(f"{100 * x:.0f}%" for x in rates)
                + f" | {r.comes_back:.1f} | {r.false_comes_back:.1f} | {'yes' if r.passes else 'no'} |"
            )
    text += ["", "## Medium and strong habits found, by the kind of mistake", ""]
    text += [
        "| Conditions | Rule | Homeworks | " + " | ".join(HABITS) + " |",
        "|---" * (3 + len(HABITS)) + "|",
    ]
    for r in rows:
        if r.rule == BEST:
            text.append(
                f"| {r.world} | {r.rule} | {r.homeworks} | "
                + " | ".join(f"{100 * r.kinds[h]:.0f}%" for h in HABITS)
                + " |"
            )
    return "\n".join(text) + "\n"


def real_class(limit: float) -> dict[str, list[Theme]]:
    """What the best rule says about the class that Claude marked, with one homework in each subject."""
    homeworks = load_homeworks()
    learners = {
        p: Learner(
            1.0,
            counts={
                s: [Counter(a.theme for a in r.answers if a.pupil_id == p and a.theme and not a.flag)]
                for s, r in homeworks.items()
            },
        )
        for p in marked_pupils(homeworks)[0]
    }
    usual, rule = usual_of(list(learners.values())), RULES[BEST]
    found = {p: claims_of(scores_of(rule, x.counts, usual, range(1)), limit) for p, x in learners.items()}
    return {p: claims for p, claims in found.items() if claims}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m marking.year_group", description=__doc__)
    parser.add_argument(
        "--main-only", action="store_true", help="skip the harder conditions, and write no report"
    )
    args = parser.parse_args(argv)
    with ProcessPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) // 2)) as pool:
        rows = [
            row for world in WORLDS[: 1 if args.main_only else None] for row in run_world(world, GROUPS, pool)
        ]
    if not args.main_only:
        (ROOT / "docs/year-group-report.md").write_text(render(rows), encoding="utf-8")
        body = ",\n".join(r.model_dump_json() for r in rows)
        (ROOT / "docs/year-group-report.json").write_text(f"[\n{body}\n]\n", encoding="utf-8")
    print(render(rows))
    first = next(r for r in rows if r.rule == BEST and r.homeworks == 1)
    print("The class that Claude marked:", {p: [*map(str, c)] for p, c in real_class(first.limit).items()})


if __name__ == "__main__":
    main()
