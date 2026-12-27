"""Scores the marks and the patterns against the key and the plan, and writes the class files for the app.

This is the only part that reads the key after the marking. It writes `docs/report.json` for the whitepaper,
and `class-9T.json` and `class-9S.json` for the app.

Run: uv run python -m marking.report
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from collections.abc import Iterable

from marking import judges, pupil_words
from marking.classes import (
    APP,
    RUSHED,
    SUBJECTS,
    TEACHERS,
    THEMES,
    Prescribed,
    dump,
    key_of,
    names_in,
    prescribed_in,
    pupils,
)
from marking.contracts import ROOT, KeyEntry, Results
from marking.count_habits import Answer, Checked, check_all, load_shown, read
from marking.habits import (
    CLASSES,
    MIN_EVIDENCE,
    Habit,
    Homeworks,
    Place,
    load_homeworks,
    load_records,
    pupils_of,
    scope_of,
    subject_of,
)

REPORT = ROOT / "docs" / "report.json"
MANY = 3  # A pattern of all the subjects must show in this many.

Key = dict[Place, KeyEntry]  # The key for one pupil.


def keys_of(group: str) -> dict[str, Key]:
    out: dict[str, Key] = {p: {} for p in pupils_of(group)}
    for name in names_in(CLASSES[group]):
        for (pupil, question), entry in key_of(name).items():
            out[pupil][name, question] = entry
    return out


# The marks


def mark_row(name: str, r: Results) -> dict[str, int]:
    key, row = key_of(name), Counter()
    for a in r.answers:
        e = key[a.pupil_id, a.question_id]
        fair = a.suggested_marks in {e.expected_marks, *e.accepted_marks}
        row["answers"] += 1
        row["agree"] += fair
        row["flagged"] += a.flag is not None
        row["wrong_with_no_flag"] += not fair and a.flag is None
        row["mistakes"] += e.theme is not None
        row["named"] += e.theme is not None and a.theme in (e.theme, e.second)
    return dict(row)


def total(rows: Iterable[dict[str, int]]) -> dict[str, int]:
    out: Counter = Counter()
    for row in rows:
        out.update(row)
    return dict(out)


def sent_back(group: str) -> list[tuple[str, str]]:
    """The homework and the pupil of each paper that the tidiness check sends back."""
    return [
        (name, p.pupil.id)
        for name in names_in(CLASSES[group])
        for p in Results.model_validate_json((APP / f"{name}.json").read_bytes()).pupils
        if p.hand_back
    ]


# The patterns


def is_planned(plan: Prescribed, name: str, entry: KeyEntry) -> bool:
    return subject_of(name) in plan.subjects and plan.what in (entry.habit or entry.theme, entry.second)


def matches(plan: Prescribed, habit: Habit, key: Key) -> bool:
    """At least three cited answers, and at least half of them, are planned examples of the pattern. The
    claim must also name the right subjects."""
    places = [(c.subject, c.question_id) for c in habit.evidence]
    hits = [p for p in places if is_planned(plan, p[0], key[p])]
    subjects = scope_of(places)
    right_place = len(subjects) >= MANY if len(plan.subjects) > MANY else set(subjects) <= set(plan.subjects)
    return len(hits) >= MIN_EVIDENCE and 2 * len(hits) >= len(places) and right_place


def is_supported(habit: Habit, key: Key) -> bool:
    """The pupil's work holds the habit, planned or not. By the key, three quarters of the cited answers
    have a mistake that the claim names, and at least three do."""
    entries = [key[c.subject, c.question_id] for c in habit.evidence]
    good = sum(bool({e.theme, e.second} & set(habit.mistakes)) for e in entries)
    return good >= MIN_EVIDENCE and 4 * good >= 3 * len(entries)


def count_quality(shown: set[Answer], mistakes: list[Answer], plan: Prescribed, keys: dict[str, Key]) -> dict:
    """The count of a planned pattern against the key, in the whole class."""

    def holds(a: Answer) -> bool:
        entry = keys[a[2]][a[0], a[1]]
        return plan.what in (entry.habit or entry.theme, entry.second)

    true = {a for a in mistakes if holds(a)}
    return {"in_key": len(true), "marked_of_these": len(true & shown), "marked": len(shown)}


def score(group: str) -> dict:
    homeworks, keys, records = load_homeworks(group), keys_of(group), load_records(group)
    plans = {p.pupil_id: p for p in prescribed_in(CLASSES[group][0])}
    words, supported = judges.judged() if group == "9S" else ({}, {})
    shown, mistakes = load_shown(group), read(homeworks)

    def planned(pupil: str, n: int, habit: Habit) -> bool:
        fits = pupil in plans and matches(plans[pupil], habit, keys[pupil])
        return fits and (group == "9T" or words[pupil, n] == plans[pupil].text)

    rows = [
        {
            "pupil": p,
            "title": c.habit.title,
            "kept": not c.faults,
            "planned": planned(p, n, c.habit),
            "supported": supported[p, n] if group == "9S" else is_supported(c.habit, keys[p]),
            **c.model_dump(include={"subjects", "seen", "expected", "score", "faults"}),
        }
        for p, checked in check_all(group, homeworks).items()
        for n, c in enumerate(checked)
    ]
    kept = [r for r in rows if r["kept"]]
    marks = {name: mark_row(name, r) for name, r in homeworks.items()}
    quality = [
        count_quality(shown[p, n], mistakes, plans[p], keys)
        for p, r in records.items()
        for n, h in enumerate(r.habits)
        if planned(p, n, h)
    ]
    back = sent_back(group)
    return {
        "marks": total(marks.values()),
        "sent_back": back,
        "rushed": sorted(RUSHED) if group == "9T" else [],
        "patterns_planned": len(plans),
        "patterns_found": sorted({r["pupil"] for r in kept if r["planned"]}),
        "claims": len(kept),
        "claims_with_support": sum(r["supported"] for r in kept),
        "pupils_with_no_plan": len(pupils_of(group)) - len(plans),
        "of_these_with_a_claim": sorted({r["pupil"] for r in kept} - set(plans)),
        "count": total(quality),
        "claim_rows": rows,
        "marks_by_homework": marks,
    }


# The app


# The order in the app puts the sciences together. SUBJECTS keeps its order: the saved jobs depend on it.
IN_APP = ["maths", "physics", "chemistry", "biology", "computer-science", "history", "geography"]
IN_APP += [s for s in SUBJECTS if s not in IN_APP]


def app_data(group: str, homeworks: Homeworks, checked: dict[str, list[Checked]]) -> dict:
    """What the app needs about the class in all the subjects. It holds no plan and no key."""
    words = pupil_words.load()
    full = {n: Results.model_validate_json((APP / f"{n}.json").read_bytes()) for n in homeworks}

    def claim(pupil: str, n: int, c: Checked) -> dict:
        for_pupil = words[group, pupil, n].model_dump(include={"text", "try_next"})
        found = {
            "subjects": sorted(c.subjects, key=IN_APP.index),
            "seen": c.seen,
            "expected": round(c.expected, 1),
        }
        return {"id": f"{pupil}-{n}", **c.habit.model_dump(mode="json"), **found, "for_pupil": for_pupil}

    def paper(r: Results, pupil: str) -> dict:
        whole = next(p for p in r.pupils if p.pupil.id == pupil)
        return {
            "sent_back": whole.hand_back is not None,
            "did_well": whole.summary.did_well,
            "work_on": whole.summary.work_on,
            "pattern": whole.summary.pattern.text if whole.summary.pattern else None,
            "answers": [
                {"marks": a.suggested_marks, "theme": a.theme, "flagged": a.flag is not None}
                for a in r.answers
                if a.pupil_id == pupil
            ],
        }

    return {
        "class_name": group,
        "themes": {t.code: t.name for t in THEMES},
        "subjects": [
            {
                "id": s,
                "name": name,
                "teacher": TEACHERS[s],
                "homeworks": [
                    {
                        "id": h,
                        "title": r.assignment.title,
                        "questions": [
                            {"id": q.id, "marks": q.marks, "title": q.title} for q in r.assignment.questions
                        ],
                    }
                    for h, r in full.items()
                    if subject_of(h) == s
                ],
            }
            for s, name in ((s, SUBJECTS[s]) for s in IN_APP)
        ],
        "pupils": [
            {
                "id": p.id,
                "name": p.name,
                "claims": [claim(p.id, n, c) for n, c in enumerate(checked[p.id]) if not c.faults],
                "papers": {h: paper(r, p.id) for h, r in full.items()},
            }
            for p in pupils(CLASSES[group][0])
        ],
    }


def main() -> int:
    out = {}
    for group in CLASSES:
        out[group] = score(group)
        homeworks = load_homeworks(group)
        dump(APP / f"class-{group}.json", app_data(group, homeworks, check_all(group, homeworks)))
        print(
            group,
            json.dumps({k: v for k, v in out[group].items() if k not in ("claim_rows", "marks_by_homework")}),
        )
    dump(REPORT, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
