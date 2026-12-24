"""Tests the hand-back rule on handwriting that nobody saw when we chose the rule.

Each paper copies the answers of one pupil in the class, in a new hand. `write` makes the pages' input and
`report` compares the rule with the level of the handwriting. A teacher would send back only level 5.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from pydantic import TypeAdapter

from marking.contracts import AnswerKey, Assignment, Pupil, PupilAnswer, Writer
from marking.evals import LIMITS, _table
from marking.results import build_results, load_runs

ROOT = Path(__file__).resolve().parents[2]
LEVELS = {3: "Untidy", 4: "Messy", 5: "Very messy"}
PER_LEVEL = 5
MIN_WRITTEN = 8


def build() -> tuple[list[Pupil], list[PupilAnswer], list[Writer], AnswerKey]:
    source = ROOT / "data" / "class"
    pupils = TypeAdapter(list[Pupil]).validate_json((source / "pupils.json").read_bytes())
    answers = TypeAdapter(list[PupilAnswer]).validate_json((source / "answers.json").read_bytes())
    key = AnswerKey.model_validate_json((source / "key.json").read_bytes())
    written = {p.id: sum(bool(a.lines) for a in answers if a.pupil_id == p.id) for p in pupils}
    chosen = [p for p in pupils if written[p.id] >= MIN_WRITTEN][: PER_LEVEL * len(LEVELS)]
    new = {p.id: f"v{i:02}" for i, p in enumerate(chosen, 1)}
    levels = list(LEVELS) * PER_LEVEL
    return (
        [Pupil(id=new[p.id], name=p.name) for p in chosen],
        [a.model_copy(update={"pupil_id": new[a.pupil_id]}) for a in answers if a.pupil_id in new],
        [
            Writer(pupil_id=i, hand=f"hand-back-{i}", legibility=n)
            for i, n in zip(new.values(), levels, strict=True)
        ],
        AnswerKey(
            entries=[
                e.model_copy(update={"pupil_id": new[e.pupil_id]}) for e in key.entries if e.pupil_id in new
            ],
            patterns=[],
        ),
    )


def write(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    pupils, answers, writers, key = build()
    for name, items in [("pupils", pupils), ("answers", answers), ("writers", writers)]:
        (folder / f"{name}.json").write_bytes(TypeAdapter(type(items)).dump_json(items, indent=1) + b"\n")
    (folder / "key.json").write_text(key.model_dump_json(indent=1) + "\n", encoding="utf-8")


def report(folder: Path, assignment: Assignment) -> str:
    pupils, _, writers, key = build()
    results = build_results(assignment, pupils, load_runs(folder / "runs"))
    level = {w.pupil_id: w.legibility for w in writers}
    fair = {(e.pupil_id, e.question_id): {e.expected_marks, *e.accepted_marks} for e in key.entries}
    back = {p.pupil.id: p.hand_back for p in results.pupils}
    rows, papers = [], []
    for number, name in LEVELS.items():
        mine = [p for p in results.pupils if level[p.pupil.id] == number]
        marked = [a for a in results.answers if level[a.pupil_id] == number and not back[a.pupil_id]]
        wrong = [a for a in marked if a.suggested_marks not in fair[(a.pupil_id, a.question_id)]]
        rows.append(
            [
                name,
                len(mine),
                sum(p.hand_back is not None for p in mine),
                len(marked),
                sum(a.flag is not None for a in marked),
                sum(a.flag is None for a in wrong),
            ]
        )
    for p in results.pupils:
        mine = [a for a in results.answers if a.pupil_id == p.pupil.id]
        unreadable = sum(bool(a.flag and a.flag.reason == "unreadable") for a in mine)
        papers.append(
            [p.pupil.id, LEVELS[level[p.pupil.id]], unreadable, "Hand back" if p.hand_back else "Mark"]
        )
    return "\n".join(
        [
            "# Hand-back rule report",
            "",
            f"**Limit:** {LIMITS} Code draws all the handwriting.",
            "",
            "The app suggests a hand-back when a run could not read half or more of the written answers. "
            "We chose the rule from the hard test. Then we fixed it and made these papers in new hands.",
            "",
            f"Model: {results.meta.model}. Marking runs: {results.meta.runs}. Papers: {len(pupils)}.",
            "",
            *_table(
                [
                    "Handwriting",
                    "Papers",
                    "Handed back",
                    "Answers marked",
                    "Sent to the teacher",
                    "Missed marks",
                ],
                rows,
            ),
            "## Every paper",
            "",
            *_table(["Paper", "Handwriting", "Unreadable in either run", "Suggestion"], papers),
        ]
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Test the hand-back rule on new handwriting.")
    parser.add_argument("command", choices=["write", "report"])
    parser.add_argument("--dir", type=Path, default=ROOT / "data" / "hand-back")
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "hand-back-report.md")
    args = parser.parse_args(argv)
    if args.command == "write":
        write(args.dir)
    else:
        assignment = Assignment.model_validate_json((ROOT / "data" / "assignment.json").read_bytes())
        args.out.write_text(report(args.dir, assignment) + "\n", encoding="utf-8")
    print("Done")


if __name__ == "__main__":
    main()
