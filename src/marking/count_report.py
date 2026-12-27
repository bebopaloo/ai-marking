"""Scores the rule that counts the habit itself, next to the rule that counts names. Writes the app data.

Run: uv run python -m marking.count_report
"""

from __future__ import annotations

import json
import sys
from collections import Counter

from pydantic import TypeAdapter

from marking import habits, new_class
from marking.class_rule import MIN_EVIDENCE
from marking.count_habits import OUT, Answer, Proposal, check_all, load_shown, read
from marking.habits import Place
from marking.mock_class import ROOT
from marking.ten_subjects import APP, NEW_PRESCRIBED, ROUNDS, Prescribed, dump, prescribed_in, split_name

REPORT = ROOT / "docs" / "count-habits-report.json"
VERSIONS = ("plain", "leave-one")
RULE = "leave-one"  # The version that the app uses. The plan says how we chose it.
FIRST_CLASS = ("run-1", "homework-2", "homework-3", "all")

Keys = dict[str, dict[Place, habits.KeyEntry]]


def count_quality(shown: set[Answer], mistakes: list[Answer], plan: Prescribed, keys: Keys) -> dict[str, int]:
    """The count of a planned pattern against the key, in the whole class."""

    def holds(a: Answer) -> bool:
        entry = keys[a[2]][a[0], a[1]]
        return plan.what in (entry.habit or entry.theme, entry.second)

    true = {a for a in mistakes if holds(a)}
    return {"in_key": len(true), "marked_of_these": len(true & shown), "marked": len(shown)}


def judged(search: str) -> tuple[dict[Proposal, str | None], dict[Proposal, bool]]:
    """For the second class: the pattern that the words say, and if the evidence supports the claim."""
    codes, texts = new_class.coded(new_class.proposed()), new_class.pattern_codes()
    picks = {p.claim: p.pattern for p in TypeAdapter(list[new_class.Pick]).validate_json(
        (new_class.OUT / "words.json").read_bytes())}  # fmt: skip
    checks = {c.claim: c.answers for c in TypeAdapter(list[new_class.ClaimCheck]).validate_json(
        (new_class.OUT / "evidence.json").read_bytes())}  # fmt: skip
    words, genuine = {}, {}
    for code, (where, pupil, n) in codes.items():
        if where == search:
            good = sum(a.shows for a in checks[code])
            words[pupil, n] = texts[picks[code]] if picks[code] else None
            genuine[pupil, n] = good >= MIN_EVIDENCE and 4 * good >= 3 * len(checks[code])
    return words, genuine


def score(search: str) -> dict:
    rounds = habits.SEARCHES[search]
    homeworks, keys, records = (
        habits.load_homeworks(rounds),
        habits.keys_by_pupil(rounds),
        habits.load_records(search),
    )
    new = search in habits.NEW_SEARCHES
    plans = {p.pupil_id: p for p in prescribed_in(split_name(next(iter(homeworks)))[1])}
    words, genuine = judged(search) if new else ({}, {})
    shown, mistakes = load_shown(search), read(homeworks)

    def planned(pupil: str, n: int, habit: habits.Habit) -> bool:
        claim = (habit.title, [(e.subject, e.question_id) for e in habit.evidence])
        fits = pupil in plans and habits.matches(plans[pupil], claim, keys[pupil])
        return fits and (not new or words[pupil, n] == plans[pupil].text)

    out: dict = {}
    versions = {
        "names": habits.check_all(records, homeworks, everywhere=True),
        **{v: check_all(search, homeworks, v == "leave-one") for v in VERSIONS},
    }
    for version, checked in versions.items():
        rows = [
            {
                "pupil": p,
                "title": c.habit.title,
                "kept": not c.faults,
                "planned": planned(p, n, c.habit),
                "supported": genuine[p, n] if new else habits.is_supported(c.habit, keys[p]),
                "seen": c.seen,
                "expected": c.expected,
                "score": c.score,
                "faults": c.faults,
            }
            for p, cs in checked.items()
            for n, c in enumerate(cs)
        ]
        kept = [r for r in rows if r["kept"]]
        out[version] = {
            "found": sorted({r["pupil"] for r in kept if r["planned"]}),
            "claims": len(kept),
            "supported": sum(r["supported"] for r in kept),
            "others_with_claim": sorted({r["pupil"] for r in kept} - set(plans)),
            "rows": rows,
        }
    out["quality"] = {
        p: count_quality(shown[p, n], mistakes, plans[p], keys)
        for p, r in records.items()
        for n, h in enumerate(r.habits)
        if planned(p, n, h)
    }
    return out


def app_rows(scored: dict, searches: tuple[str, ...]) -> tuple[dict, dict]:
    """What `habits.app_data` needs for each search."""
    scores, supports = {}, {}
    for s in searches:
        way = scored[s][RULE]
        planned = {r["pupil"] for r in way["rows"]} - set(way["others_with_claim"])
        extra = sum(r["kept"] and not r["planned"] and r["pupil"] in planned for r in way["rows"])
        scores[s] = habits.WayScore(
            found=way["found"], others_with_claim=way["others_with_claim"], extra=extra
        )
        supports[s] = {"claims": way["claims"], "supported": way["supported"]}
    return scores, supports


def write_app(scored: dict) -> None:
    for name, searches, rounds in (
        ("patterns", FIRST_CLASS, ROUNDS),
        ("patterns-4", ("new-1",), habits.SEARCHES["new-1"]),
    ):
        homeworks, last = habits.load_homeworks(rounds), searches[-1]
        model = next(iter(habits.load_records(last).values())).model
        data = habits.app_data(homeworks, check_all(last, homeworks), *app_rows(scored, searches), model)
        if last == "new-1":
            listed = {p.pupil_id: p.habit is None for p in NEW_PRESCRIBED}
            for p in data["pupils"]:
                p["listed"] = listed.get(p["id"])
        dump(APP / f"{name}.json", data)


def report() -> dict:
    out = {s: score(s) for s in habits.SEARCHES if (OUT / f"{s}.json").exists()}
    dump(REPORT, out)
    write_app(out)
    return out


def main() -> int:
    for search, s in report().items():
        total: Counter = Counter()
        for q in s["quality"].values():
            total.update(q)
        print(search, json.dumps(dict(total)))
        for version in ("names", *VERSIONS):
            print("  ", version, json.dumps({k: v for k, v in s[version].items() if k != "rows"}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
