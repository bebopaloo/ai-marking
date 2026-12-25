"""Tests a new limit for the rule that picks the claims of a profile. Code only.

Two pupils can make the same kind of mistake, so a claim about a mixed record is not an error. The old limit
counted it as one. The new limit is the lowest one where real pupils get a claim clearly more often than
shuffled pairs do. A school can set it from its own marks, because it needs no knowledge of the true habits.
"""

from __future__ import annotations

import os
import random
from concurrent.futures import ProcessPoolExecutor
from functools import partial

from pydantic import BaseModel

from marking.class_rule import claims_of, each_with_three, scores_of, usual_of
from marking.profile import (
    ONE,
    ROOT,
    answers_of,
    class_usual,
    counts_of,
    load_homeworks,
    load_limit,
    marked_pupils,
    mixed_pairs,
    own_record,
)
from marking.year_group import (
    GROUPS,
    PUPILS,
    STRENGTHS,
    Tally,
    World,
    limit_for,
    make_year,
    mix,
    share,
    tally_of,
)

SEED = 2031
SHUFFLES = 5
TIMES = (1.5, 2.0, 3.0)
MAIN_TIMES = 2.0
OLD = "old, 5% of mixed records"
NONE = float("inf")  # No limit is good enough, so there are no claims.
TRUE = 0.80
WORLDS = [
    World(),
    World("more homeworks", read=(6, 9, 12)),
    World("twice as many wrong names", wrong_names=2.0),
    World("each pupil has their own mix of mistakes", own_mix=True),
    World("half as many habits", each=25),
    World("no habits at all", each=0),
]

Scores = tuple[list[float], list[float]]  # The best score of each real pupil, and of each shuffled pair.
Case = tuple[int, str, str]  # The homeworks in each subject, the limit, and its source.


def name_of(times: float) -> str:
    return f"new, {times:g} times"


def limit_from(real: list[float], shuffled: list[float], times: float) -> float:
    """The lowest limit where real pupils get a claim this many times as often as shuffled pairs."""
    rounds = len(shuffled) / len(real)
    for limit in sorted({0.0, *real}):
        # One extra claim for the shuffled pairs, so that one lucky pupil cannot set a limit.
        chance = sum(s > limit for s in shuffled) / rounds + 1
        if sum(s > limit for s in real) >= times * chance:
            return limit
    return NONE


def limits_of(real: list[float], shuffled: list[float]) -> dict[str, float]:
    return {OLD: limit_for(shuffled)} | {name_of(t): limit_from(real, shuffled, t) for t in TIMES}


def best_scores(world: World, seed: str) -> dict[int, Scores]:
    rng = random.Random(seed)
    learners = make_year(rng, world)
    usual = usual_of([one.counts for one in learners])
    pairs = [r for _ in range(SHUFFLES) for r in mix(rng, learners)]

    def best(record, n: int) -> float:
        return scores_of(each_with_three, record, usual, range(n))[0][0]

    return {n: ([best(x.counts, n) for x in learners], [best(r, n) for r in pairs]) for n in world.read}


def test_group(world: World, others: dict[int, dict[str, float]], seed: str) -> dict[Case, Tally]:
    rng = random.Random(seed)
    learners = make_year(rng, world)
    usual = usual_of([one.counts for one in learners])
    pairs = [r for _ in range(SHUFFLES) for r in mix(rng, learners)]
    result = {}
    for n in world.read:
        read = range(n)
        real = [scores_of(each_with_three, one.counts, usual, read) for one in learners]
        mixed = [scores_of(each_with_three, r, usual, read)[0][0] for r in pairs]
        own = limits_of([s[0][0] for s in real], mixed)
        for source, limits in {"other year groups": others[n], "own year group": own}.items():
            for name, limit in limits.items():
                claims = [claims_of(s, limit) for s in real]
                result[n, name, source] = tally_of(learners, usual, read, claims, [m > limit for m in mixed])
    return result


class Row(BaseModel):
    world: str
    homeworks: int
    limit: str
    source: str
    value: float | None  # From the other year groups. Null if there is none, or if each has its own.
    claims: float  # For a year group of 300 pupils.
    true_claims: float
    no_habit: float
    one_subject: float
    weak: float
    medium: float
    strong: float
    mixed: float
    comes_back: float


def run_world(world: World, groups: int = GROUPS, pool: ProcessPoolExecutor | None = None) -> list[Row]:
    each = pool.map if pool else map
    pooled: dict[int, Scores] = {n: ([], []) for n in world.read}
    for found in each(partial(best_scores, world), [f"{SEED}-{world.name}-limit-{i}" for i in range(groups)]):
        for n, scores in found.items():
            for mine, more in zip(pooled[n], scores, strict=True):
                mine.extend(more)
    others = {n: limits_of(*scores) for n, scores in pooled.items()}
    total: dict[Case, Tally] = {}
    seeds = [f"{SEED}-{world.name}-test-{i}" for i in range(groups)]
    for found in each(partial(test_group, world, others), seeds):
        for case, tally in found.items():
            total.setdefault(case, Tally()).add(tally)
    rows = []
    for (n, name, source), t in total.items():
        value = others[n][name]
        rows.append(
            Row(
                world=world.name,
                homeworks=n,
                limit=name,
                source=source,
                value=round(value, 3) if source == "other year groups" and value < NONE else None,
                claims=round(t.claims / groups, 1),
                true_claims=share(t.true_claims, t.claims),
                no_habit=share(t.no_habit_claimed, t.no_habit),
                one_subject=share(t.one_subject_claimed, t.one_subject),
                **{s: share(t.found.get(s, 0), t.habits.get(s, 0)) for s in STRENGTHS},
                mixed=share(t.mixed_claimed, t.mixed),
                comes_back=share(t.back_seen, t.back_expected),
            )
        )
    return rows


def decision(rows: list[Row]) -> str:
    """The rule for the app. It was fixed before the first run."""
    case = {
        r.limit: r for r in rows if r.world == "main" and r.homeworks == 1 and r.source == "other year groups"
    }
    old, new = case[OLD], case[name_of(MAIN_TIMES)]
    good = new.true_claims >= TRUE and new.medium > old.medium
    return (
        f"The new limit has {100 * new.true_claims:.0f}% true claims and finds {100 * new.medium:.0f}% "
        f"of the medium habits. The old limit has {100 * old.true_claims:.0f}% and {100 * old.medium:.0f}%. "
        f"So the new limit {'meets' if good else 'does not meet'} the rule for the app."
    )


HEAD = (
    "| Homeworks in each subject | Limit | Set from | Claims for 300 pupils | True claims | No habit | "
    "Habit in one subject | Weak found | Medium found | Strong found | Mixed records with a claim | "
    "Comes back |\n"
    "|---|---|---|---|---|---|---|---|---|---|---|---|"
)


def render(rows: list[Row], real: list[str]) -> str:
    text = [
        "# Report on a limit from shuffled pairs",
        "",
        "Made by `python -m marking.shuffled_limit`. Code only: no AI made or read these records.",
        "",
        f"Each result covers {GROUPS} invented year groups of {PUPILS} pupils. The rule stays the same:",
        "more than the class in each subject, and three answers. Only the limit changes.",
        "The new limits are the lowest ones where real pupils get a claim 1.5, 2 or 3 times as often",
        "as shuffled pairs. The main one is 2.",
        '"No habit" and "Habit in one subject" show pupils who should get no claim.',
        "",
        f"**The rule for the app** needs at least {100 * TRUE:.0f}% true claims and more medium habits "
        f"found, with one homework in each subject. {decision(rows)}",
    ]
    for world in dict.fromkeys(r.world for r in rows):
        text += ["", f"## Conditions: {world}", "", HEAD]
        for r in (r for r in rows if r.world == world):
            rates = (r.true_claims, r.no_habit, r.one_subject, r.weak, r.medium, r.strong, r.mixed)
            text.append(
                f"| {r.homeworks} | {r.limit} | {r.source} | {r.claims:.1f} | "
                + " | ".join(f"{100 * x:.0f}%" for x in rates)
                + f" | {r.comes_back:.1f} |"
            )
    return "\n".join([*text, "", "## The class that Claude marked", "", *real]) + "\n"


def real_class(rows: list[Row]) -> list[str]:
    """What each limit does to the marked class, with one homework in each subject."""
    homeworks = load_homeworks()
    usual, pupils = class_usual(homeworks), marked_pupils(homeworks)[0]

    def scores(record):
        return scores_of(each_with_three, counts_of(answers_of(homeworks, record)), usual, ONE)

    own = {p: scores(own_record(p)) for p in pupils}
    pairs = [scores(r)[0][0] for r in mixed_pairs(homeworks)]
    limits = {"in the app now": load_limit()} | {
        f"{r.limit}, from year groups": r.value if r.value is not None else NONE
        for r in rows
        if r.world == "main" and r.homeworks == 1 and r.source == "other year groups" and r.limit != OLD
    }
    limits |= {
        f"{name_of(t)}, from this class": limit_from([s[0][0] for s in own.values()], pairs, t) for t in TIMES
    }
    text = ["| Limit | Value | Pupils with a claim | Mixed pairs with a claim |", "|---|---|---|---|"]
    for name, limit in limits.items():
        found = {p: claims for p, s in own.items() if (claims := claims_of(s, limit))}
        names = ", ".join(f"{p} ({', '.join(claims)})" for p, claims in found.items()) or "none"
        hits = sum(s > limit for s in pairs)
        value = f"{limit:.2f}" if limit < NONE else "no limit is good enough"
        text.append(f"| {name} | {value} | {names} | {hits} of {len(pairs)} |")
    return text


def main() -> None:
    with ProcessPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) // 2)) as pool:
        rows = [row for world in WORLDS for row in run_world(world, GROUPS, pool)]
    report = render(rows, real_class(rows))
    (ROOT / "docs/shuffled-limit-report.md").write_text(report, encoding="utf-8")
    body = ",\n".join(r.model_dump_json() for r in rows)
    (ROOT / "docs/shuffled-limit-report.json").write_text(f"[\n{body}\n]\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
