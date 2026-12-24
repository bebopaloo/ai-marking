"""Can a rule find a pupil's strengths across both subjects? A test in code only.

A strength is a kind of question that a pupil gets fully right more often than the class, for how the pupil
does on the other questions. Code invents year groups of 300 pupils, so it knows which strengths are real.
The method is the same as in `marking.year_group`, which tests the rule for habits. The app does not use this.
"""

from __future__ import annotations

import json
import math
import os
import random
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from enum import StrEnum
from functools import cache, partial

from pydantic import BaseModel

from marking.class_rule import MIN_EVIDENCE
from marking.contracts import AnswerKey, ProfileRecord, Subject
from marking.profile import (
    ROOT,
    Homeworks,
    answers_of,
    full_marks,
    load_homeworks,
    marked_pupils,
    mixed_pairs,
    own_record,
)
from marking.profile_eval import DESIGNED, KEYS
from marking.year_group import CHANCE, FOUND, limit_for, share

SEED = 2030
GROUPS = 20
HIDDEN = 2
REMOVES = {"weak": 0.30, "medium": 0.60, "strong": 0.90}  # The share of the mistakes that a strength removes.
APP_TRUE = 0.80


class Skill(StrEnum):
    LONG = "long questions"
    WORDS = "calculations from words"


QUESTIONS = {
    Skill.LONG: {Subject.MATHS: {"q4", "q9", "q10"}, Subject.SCIENCE: {"q4", "q7", "q8", "q9"}},
    Skill.WORDS: {Subject.MATHS: {"q5", "q6", "q7", "q9", "q10"}, Subject.SCIENCE: {"q5", "q7", "q8"}},
}


@dataclass(frozen=True)
class World:
    """The conditions of a test."""

    name: str = "main"
    read: tuple[int, ...] = (1, 2, 3, 4)
    one_better: bool = False  # Each pupil has another level in each subject.
    uneven: bool = False  # Each pupil has a natural mix of good and bad kinds of question in each subject.
    known_truth: bool = False  # The pupils with no strength set the limits. A school cannot do this.
    planned: bool = True  # Fixed before the first run.

    @property
    def homeworks(self) -> int:
        return max(self.read) + HIDDEN


MAIN = World()
WORLDS = [
    MAIN,
    World("more homeworks", read=(6, 9, 12)),
    World("pupils are better in one subject", one_better=True),
    World("pupils have a natural mix in each subject", uneven=True),
    World("the limits come from pupils with no strength", known_truth=True, planned=False),
    World("more homeworks, limits from pupils with no strength", (6, 9, 12), known_truth=True, planned=False),
]


@dataclass(frozen=True)
class Answer:
    """One answer, as a rule sees it."""

    full: bool
    misses: float  # The share of the class without full marks on this question.
    skills: frozenset[Skill]


Record = dict[Subject, list[list[Answer]]]  # The answers in each homework.


@dataclass
class Learner:
    ability: float
    skill: Skill | None = None
    strength: str | None = None
    subjects: tuple[Subject, ...] = ()
    lasts: bool = True
    record: Record = field(default_factory=dict)

    def true_skill(self) -> Skill | None:
        return self.skill if len(self.subjects) == 2 else None


def skills_of(subject: Subject, question_id: str) -> frozenset[Skill]:
    return frozenset(k for k in Skill if question_id in QUESTIONS[k][subject])


@cache
def templates(subject: Subject) -> list[tuple[float, frozenset[Skill]]]:
    """For each real question: how often an ordinary pupil misses full marks, and the kind of question."""
    key = AnswerKey.model_validate_json(KEYS[subject].read_bytes())
    full = full_marks(load_homeworks())
    missed: dict[str, list[bool]] = {}
    for e in key.entries:
        if e.pupil_id not in DESIGNED:
            missed.setdefault(e.question_id, []).append(e.expected_marks < full[subject, e.question_id])
    return [(sum(m) / len(m), skills_of(subject, q)) for q, m in missed.items()]


def make_learners(rng: random.Random) -> list[Learner]:
    def learner(**strength) -> Learner:
        return Learner(ability=min(2.2, max(0.2, rng.gauss(1, 0.45))), **strength)

    both, kinds = tuple(Subject), tuple(Skill)
    learners = [
        learner(skill=kinds[i % 2], strength=s, subjects=both, lasts=i >= 10)
        for s in REMOVES
        for i in range(50)
    ]
    learners += [learner(skill=kinds[i % 2], strength="strong", subjects=(both[i // 15],)) for i in range(30)]
    return learners + [learner() for _ in range(120)]


def make_year(rng: random.Random, world: World) -> list[Learner]:
    learners = make_learners(rng)
    for subject in Subject:
        source = templates(subject)
        level = [one.ability * (rng.lognormvariate(0, 0.4) if world.one_better else 1) for one in learners]
        taste = [{k: rng.lognormvariate(0, 0.4) if world.uneven else 1.0 for k in Skill} for _ in learners]
        for one in learners:
            one.record[subject] = []
        for number in range(world.homeworks):
            rows: list[list[bool]] = []
            questions = []
            for _ in source:
                rate, skills = rng.choice(source)
                rate *= rng.lognormvariate(0, 0.4)
                questions.append(skills)
                row = []
                for i, one in enumerate(learners):
                    miss = rate * level[i] * math.prod(taste[i][k] for k in skills)
                    active = subject in one.subjects and (one.lasts or number < world.homeworks // 2)
                    if active and one.skill in skills:
                        miss *= 1 - REMOVES[one.strength]
                    row.append(rng.random() >= min(0.95, miss))
                rows.append(row)
            misses = [1 - sum(row) / len(row) for row in rows]
            for i, one in enumerate(learners):
                one.record[subject].append(
                    [Answer(row[i], m, k) for row, m, k in zip(rows, misses, questions, strict=True)]
                )
    return learners


# The rules


def chances(record: Record, subject: Subject, read: range, skill: Skill) -> tuple[int, list[float]]:
    """For the questions of this kind: the full marks of the pupil, and the chance of full marks on each.

    The chance is that of the class, changed by how the pupil does on the other questions of this subject."""
    answers = [a for h in read for a in record[subject][h]]
    others = [a for a in answers if skill not in a.skills]
    level = (sum(not a.full for a in others) + 3) / (sum(a.misses for a in others) + 3)
    mine = [a for a in answers if skill in a.skills]
    return sum(a.full for a in mine), [1 - min(0.95, level * a.misses) for a in mine]


def surprise(full: int, chance: list[float]) -> float:
    """Minus the log of the chance to get this many full marks or more."""
    if full <= sum(chance):
        return 0.0
    exact = [1.0]
    for p in chance:
        exact = [
            (exact[k] * (1 - p) if k < len(exact) else 0) + (exact[k - 1] * p if k else 0)
            for k in range(len(exact) + 1)
        ]
    return -math.log(max(1e-12, sum(exact[full:])))


def three_full_marks(record: Record, read: range, skill: Skill) -> float:
    counts = [sum(a.full and skill in a.skills for h in read for a in record[s][h]) for s in Subject]
    return sum(counts) if all(counts) else 0.0


def together(record: Record, read: range, skill: Skill) -> float:
    if three_full_marks(record, read, skill) < MIN_EVIDENCE:
        return 0.0
    found = [chances(record, s, read, skill) for s in Subject]
    return surprise(sum(n for n, _ in found), [p for _, chance in found for p in chance])


def each_subject(record: Record, read: range, skill: Skill) -> float:
    if three_full_marks(record, read, skill) < MIN_EVIDENCE:
        return 0.0
    return min(surprise(*chances(record, s, read, skill)) for s in Subject)


Rule = Callable[[Record, range, Skill], float]
RULES: dict[str, Rule] = {
    "Three full marks": three_full_marks,
    "Class, together": together,
    "Class, each subject": each_subject,
}
FIXED = {"Three full marks": float(MIN_EVIDENCE - 1)}


def best(rule: Rule, record: Record, read: range) -> tuple[float, Skill]:
    return max((rule(record, read, k), k) for k in Skill)


def claim_of(rule: Rule, record: Record, read: range, limit: float) -> Skill | None:
    score, skill = best(rule, record, read)
    return skill if score > limit else None


def mix(rng: random.Random, learners: list[Learner]) -> list[Record]:
    """The maths of each pupil with the science of a different pupil."""
    order = rng.sample(learners, len(learners))
    pairs = zip(order, order[1:] + order[:1], strict=True)
    return [
        {Subject.MATHS: a.record[Subject.MATHS], Subject.SCIENCE: b.record[Subject.SCIENCE]} for a, b in pairs
    ]


# The test

Case = tuple[str, int]


class Tally(BaseModel):
    """Counts for one rule and one number of homeworks. A group is the kind of pupil: [with a claim, all]."""

    groups: dict[str, list[int]] = {}
    claims: int = 0
    true_claims: int = 0
    hidden_misses: float = 0
    hidden_expected: float = 0

    def count(self, group: str, hit: bool) -> None:
        pair = self.groups.setdefault(group, [0, 0])
        pair[0] += hit
        pair[1] += 1

    def add(self, other: Tally) -> None:
        for group, (hit, total) in other.groups.items():
            pair = self.groups.setdefault(group, [0, 0])
            pair[0] += hit
            pair[1] += total
        for name in ("claims", "true_claims", "hidden_misses", "hidden_expected"):
            setattr(self, name, getattr(self, name) + getattr(other, name))


def limit_scores(world: World, seed: str) -> dict[Case, list[float]]:
    """The best score of each record that sets the limits: the mixed records of one year group."""
    rng = random.Random(seed)
    learners = make_year(rng, world)
    records = [one.record for one in learners if not one.skill] if world.known_truth else mix(rng, learners)
    return {
        (name, n): [best(rule, r, range(n))[0] for r in records]
        for name, rule in RULES.items()
        if name not in FIXED
        for n in world.read
    }


def test_group(world: World, limits: dict[Case, float], seed: str) -> dict[Case, Tally]:
    rng = random.Random(seed)
    learners = make_year(rng, world)
    mixed, hidden = mix(rng, learners), range(world.homeworks - HIDDEN, world.homeworks)
    result = {}
    for (name, n), limit in limits.items():
        t, claim = Tally(), partial(claim_of, RULES[name], read=range(n), limit=limit)
        for record in mixed:
            t.count("mixed", claim(record) is not None)
        for one in learners:
            found, skill = claim(one.record), one.true_skill()
            if skill:
                t.count(one.strength, found == skill)
            else:
                t.count("one_subject" if one.subjects else "none", found is not None)
            if found:
                t.claims += 1
                t.true_claims += found == skill
                for s in Subject:
                    full, chance = chances(one.record, s, hidden, found)
                    t.hidden_misses += len(chance) - full
                    t.hidden_expected += len(chance) - sum(chance)
        result[name, n] = t
    return result


class Row(BaseModel):
    world: str
    rule: str
    homeworks: int
    limit: float
    mixed: float
    none: float
    one_subject: float
    weak: float
    medium: float
    strong: float
    true_claims: float
    hidden_misses: float
    passes: bool
    good_for_app: bool


def run_world(world: World, groups: int = GROUPS, pool: ProcessPoolExecutor | None = None) -> list[Row]:
    each = pool.map if pool else map
    pooled: dict[Case, list[float]] = {}
    for found in each(
        partial(limit_scores, world), [f"{SEED}-{world.name}-limit-{i}" for i in range(groups)]
    ):
        for case, scores in found.items():
            pooled.setdefault(case, []).extend(scores)
    limits = {(name, n): limit for name, limit in FIXED.items() for n in world.read}
    limits |= {case: limit_for(scores) for case, scores in pooled.items()}
    total = {case: Tally() for case in limits}
    for found in each(
        partial(test_group, world, limits), [f"{SEED}-{world.name}-test-{i}" for i in range(groups)]
    ):
        for case, tally in found.items():
            total[case].add(tally)
    rows = []
    for (name, n), t in total.items():
        rates = {group: share(*pair) for group, pair in t.groups.items()}
        true_claims = share(t.true_claims, t.claims)
        # The limits come from other groups, so allow half a point for rounding.
        few = rates["mixed"] <= CHANCE + 0.005
        rows.append(
            Row(
                world=world.name,
                rule=name,
                homeworks=n,
                limit=round(limits[name, n], 3),
                **rates,
                true_claims=true_claims,
                hidden_misses=share(t.hidden_misses, t.hidden_expected),
                passes=few and rates["medium"] >= FOUND,
                good_for_app=few and true_claims >= APP_TRUE,
            )
        )
    return rows


HEAD = (
    "| Rule | Homeworks in each subject | Mixed records with a claim | No strength | "
    "Strength in one subject | Weak found | Medium found | Strong found | True claims | "
    "Mistakes in hidden homeworks | Passes |\n"
    "|---|---|---|---|---|---|---|---|---|---|---|"
)


def render(rows: list[Row], real: list[str]) -> str:
    text = [
        "# Report on a rule for strengths",
        "",
        "Made by `python -m marking.strengths`. Code only: no AI made or read these records.",
        "",
        f"Each result covers {GROUPS} invented year groups of 300 pupils. Other groups set the limits.",
        "A rule passes if at most 5% of the mixed records get a claim, "
        "and it finds at least 80% of the medium strengths.",
        '"No strength" and "Strength in one subject" show pupils who should get no claim.',
        '"Mistakes in hidden homeworks" compares the pupil with the class, on the claimed kind of question.',
        "Chance gives 1.0, and a real strength gives less.",
    ]
    late = {w.name for w in WORLDS if not w.planned}
    for world in dict.fromkeys(r.world for r in rows):
        note = ["", "We added this check after we saw the main result."] if world in late else []
        text += ["", f"## Conditions: {world}", *note, "", HEAD]
        for r in (r for r in rows if r.world == world):
            rates = (r.mixed, r.none, r.one_subject, r.weak, r.medium, r.strong, r.true_claims)
            text.append(
                f"| {r.rule} | {r.homeworks} | "
                + " | ".join(f"{100 * x:.0f}%" for x in rates)
                + f" | {r.hidden_misses:.2f} | {'yes' if r.passes else 'no'} |"
            )
    return "\n".join([*text, "", "## The class that Claude marked", "", *real]) + "\n"


# The class that Claude marked


def real_record(homeworks: Homeworks, record: ProfileRecord, misses: dict) -> Record:
    """One homework in each subject. An answer with an open flag does not count."""
    full = full_marks(homeworks)
    found: Record = {s: [[]] for s in Subject}
    for (s, q), a in answers_of(homeworks, record).items():
        if a.flag is None:
            found[s][0].append(Answer(a.suggested_marks == full[s, q], misses[s, q], skills_of(s, q)))
    return found


def real_class(rows: list[Row]) -> list[str]:
    """What each rule says about the marked class. Nobody planned a strength there, so we cannot score it."""
    homeworks = load_homeworks()
    full, pupils = full_marks(homeworks), marked_pupils(homeworks)[0]
    settled: dict = {}
    for p in pupils:
        for where, a in answers_of(homeworks, own_record(p)).items():
            if a.flag is None:
                settled.setdefault(where, []).append(a.suggested_marks < full[where])
    misses = {where: sum(m) / len(m) for where, m in settled.items()}
    own = {p: real_record(homeworks, own_record(p), misses) for p in pupils}
    pairs = [real_record(homeworks, r, misses) for r in mixed_pairs(homeworks)]
    text = ["| Rule | Pupils with a claim | Mixed pairs with a claim | Claims |", "|---|---|---|---|"]
    for r in rows:
        if r.world == MAIN.name and r.homeworks == 1:
            claim = partial(claim_of, RULES[r.rule], read=range(1), limit=r.limit)
            found = {p: k for p, record in own.items() if (k := claim(record))}
            hits = sum(claim(record) is not None for record in pairs)
            names = (
                ", ".join(f"{p}: {k}" for p, k in found.items()) if len(found) <= 6 else "too many to list"
            )
            text.append(
                f"| {r.rule} | {len(found)} of {len(own)} | {hits} of {len(pairs)} "
                f"({100 * hits / len(pairs):.0f}%) | {names or 'none'} |"
            )
    return text


def main() -> None:
    with ProcessPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) // 2)) as pool:
        rows = [row for world in WORLDS for row in run_world(world, GROUPS, pool)]
    report = render(rows, real_class(rows))
    (ROOT / "docs/strengths-report.md").write_text(report, encoding="utf-8")
    body = ",\n".join(json.dumps(r.model_dump()) for r in rows)
    (ROOT / "docs/strengths-report.json").write_text(f"[\n{body}\n]\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
