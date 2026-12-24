"""The rule that picks the claims of a profile: a pupil against the class, in each subject alone.

It asks how surprising the pupil's mistakes are, if the pupil is like the class. `marking.year_group` tests
this rule on invented year groups, and sets its limit. `marking.profile` applies it to the class that Claude
marked. The app holds the same sum in `web/src/profile/model.ts`.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Callable

from marking.contracts import Subject, Theme

HABITS = (
    Theme.SLIP,
    Theme.BLANK,
    Theme.STOPPED_EARLY,
    Theme.ADDITIVE,
    Theme.SIGN,
)  # Both subjects have these.
MIN_EVIDENCE = 3
MAX_CLAIMS = 2

Counts = list[Counter]  # One counter of mistakes for each homework.
Record = dict[Subject, Counts]
Usual = dict[Subject, Counts]  # The mean number of each mistake for one pupil, in each homework.
Rule = Callable[[Record, Usual, range, Theme], float]


def usual_of(records: list[Record]) -> Usual:
    usual: Usual = {}
    for subject in Subject:
        usual[subject] = []
        for number in range(len(records[0][subject])):
            total: Counter = Counter()
            for record in records:
                total.update(record[subject][number])
            usual[subject].append(Counter({t: n / len(records) for t, n in total.items()}))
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


def score_of(found: dict[Subject, tuple[int, float]]) -> float:
    """The weaker subject decides."""
    return min(surprise(n, e) if n > e else 0.0 for n, e in found.values())


def each_subject(record: Record, usual: Usual, read: range, theme: Theme) -> float:
    return score_of(parts(record, usual, read, theme))


def enough(places: set[tuple[Subject, str]]) -> bool:
    return len(places) >= MIN_EVIDENCE and {s for s, _ in places} == set(Subject)


def score_with_three(found: dict[Subject, tuple[int, float]]) -> float:
    """The rule of the app: the pupil stands out in each subject, and at least three answers show it."""
    return score_of(found) if sum(n for n, _ in found.values()) >= MIN_EVIDENCE else 0.0


def each_with_three(record: Record, usual: Usual, read: range, theme: Theme) -> float:
    return score_with_three(parts(record, usual, read, theme))


def scores_of(rule: Rule, record: Record, usual: Usual, read: range) -> list[tuple[float, Theme]]:
    return sorted(((rule(record, usual, read, t), t) for t in HABITS), reverse=True)


def claims_of(scores: list[tuple[float, Theme]], limit: float) -> list[Theme]:
    return [t for score, t in scores[:MAX_CLAIMS] if score > limit]
