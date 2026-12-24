"""Collects the AI's check before marking, and tests it on handwriting that it has not seen.

`write` copies the answers of 15 pupils in the class into new hands, five at each of three levels.
`collect` joins the decisions of the check into one file for each set of papers. `report` compares the
decisions with the level of the handwriting. A teacher would send back only level 5.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from pydantic import TypeAdapter

from marking.contracts import Pupil, PupilAnswer, Tidiness, TidinessLevel, Writer
from marking.evals import LIMITS, _table

ROOT = Path(__file__).resolve().parents[2]
LEVELS = {3: "Untidy", 4: "Messy", 5: "Very messy"}
ALL_LEVELS = {1: "Very neat", 2: "Neat", **LEVELS}
NAMES = {
    TidinessLevel.READABLE: "Mark (readable)",
    TidinessLevel.MESSY: "Mark (messy)",
    TidinessLevel.VERY_MESSY: "Send back",
}
SETS = [
    ("hand-back", "New papers, which nobody used to write the check"),
    ("hard", "Hard test, which we used to tune the check"),
    ("class", "Class of 30"),
]
PER_LEVEL = 5
MIN_WRITTEN = 8


def build() -> tuple[list[Pupil], list[PupilAnswer], list[Writer]]:
    source = ROOT / "data" / "class"
    pupils = TypeAdapter(list[Pupil]).validate_json((source / "pupils.json").read_bytes())
    answers = TypeAdapter(list[PupilAnswer]).validate_json((source / "answers.json").read_bytes())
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
    )


def write(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    pupils, answers, writers = build()
    for name, items in [("pupils", pupils), ("answers", answers), ("writers", writers)]:
        (folder / f"{name}.json").write_bytes(TypeAdapter(type(items)).dump_json(items, indent=1) + b"\n")


def collect(jobs: Path, folder: Path, pupils_file: Path | None = None) -> list[Tidiness]:
    """Joins the decisions of the jobs for the pupils of one set."""
    pupils = TypeAdapter(list[Pupil]).validate_json((pupils_file or folder / "pupils.json").read_bytes())
    found = []
    for pupil in pupils:
        decision = Tidiness.model_validate_json((jobs / pupil.id / "tidiness.json").read_bytes())
        if decision.pupil_id != pupil.id:
            raise ValueError(f"The decision for {pupil.id} names {decision.pupil_id}")
        found.append(decision)
    (folder / "tidiness.json").write_bytes(TypeAdapter(list[Tidiness]).dump_json(found, indent=1) + b"\n")
    return found


def report(data: Path) -> str:
    out = [
        "# Tidiness check report",
        "",
        f"**Limit:** {LIMITS} Code draws all the handwriting.",
        "",
        "Before the marking, the AI looks at each paper and chooses a level for the writing. "
        "A teacher would send back only the very messy papers.",
        "",
    ]
    for name, title in SETS:
        folder = data / name
        if not (folder / "tidiness.json").is_file():
            continue
        writers = TypeAdapter(list[Writer]).validate_json((folder / "writers.json").read_bytes())
        checks = TypeAdapter(list[Tidiness]).validate_json((folder / "tidiness.json").read_bytes())
        level = {w.pupil_id: w.legibility for w in writers}
        rows = []
        for number, label in ALL_LEVELS.items():
            mine = [c for c in checks if level[c.pupil_id] == number]
            if mine:
                rows.append([label, len(mine), *(sum(c.level == x for c in mine) for x in TidinessLevel)])
        out += [
            f"## {title}",
            "",
            *_table(["Handwriting", "Papers", "Readable", "Messy", "Very messy: sent back"], rows),
        ]
        out += ["Papers that the AI sends back, or that are very messy:", ""]
        out += _table(
            ["Paper", "Handwriting", "Decision", "Reason"],
            [
                [
                    c.pupil_id,
                    ALL_LEVELS[level[c.pupil_id]],
                    NAMES[c.level],
                    c.reason,
                ]
                for c in checks
                if c.level == TidinessLevel.VERY_MESSY or level[c.pupil_id] == max(ALL_LEVELS)
            ],
        )
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="The check before marking: is the writing tidy enough?")
    parser.add_argument("command", choices=["write", "collect", "report"])
    parser.add_argument("--dir", type=Path, default=ROOT / "data" / "hand-back", help="the set of papers")
    parser.add_argument("--jobs", type=Path, help="collect: the folder with one folder for each pupil")
    parser.add_argument("--pupils", type=Path, help="collect: the pupils, if they are not in the set folder")
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "tidiness-report.md")
    args = parser.parse_args(argv)
    if args.command == "write":
        write(args.dir)
    elif args.command == "collect":
        if not args.jobs:
            parser.error("collect needs --jobs")
        back = [
            t.pupil_id
            for t in collect(args.jobs, args.dir, args.pupils)
            if t.level == TidinessLevel.VERY_MESSY
        ]
        print(f"Sent back: {', '.join(back) or 'none'}")
    else:
        args.out.write_text(report(ROOT / "data") + "\n", encoding="utf-8")
        print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
