"""Gives each pattern a second text, in words for the pupil.

The first text is for the teacher. The pupil sees the second text only after the teacher shares the pattern.
The teacher can change the words first.

Run: uv run python -m marking.pupil_words prepare|collect --jobs <folder>
"""

from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

from pydantic import Field, TypeAdapter, ValidationError

from marking.classes import DATA, SEED, dump
from marking.contracts import Model
from marking.count_habits import check_all
from marking.habits import CLASSES, LABELS, Habit, load_homeworks

OUT = DATA / "habits" / "pupil-words.json"
MOST = 45  # Words in one text.

PROMPT = """\
You write to a pupil of 13 or 14 years about a pattern in their schoolwork.

1. This folder is your job folder. Read only files in it. Do not list or read any other folder. Write no file
   outside it.
2. Read `patterns.json`. Each pattern has a `code`, the `title`, the `text` for the teacher, the `subjects`
   and the `try_next` for the teacher.
3. For each pattern, write two short texts to the pupil:
   - `text`: one or two sentences. Say what happens in the work, and why it costs marks. Start with something
     true and kind if the pattern shows it, such as "Your method is often right".
   - `try_next`: one or two sentences. One small thing that the pupil can do alone, before they hand in the
     next homework.
   Use "you" and "your". Use plain words and short sentences, at most {most} words for each text. Write about
   the work, never about the person. Do not give the answer to a homework question.
4. Write one JSON list to `words.json`, with one object for each pattern, in the same order:
   `{{"code": "w01", "text": "...", "try_next": "..."}}`. Write no other file.

When the file is there, reply with one line: the number of patterns.
"""


class Words(Model):
    code: str
    text: str
    try_next: str


class PupilWords(Model):
    group: str
    pupil: str
    habit: int = Field(description="The place of the habit in the record of the pupil")
    text: str
    try_next: str


Key = tuple[str, str, int]


def kept() -> dict[Key, tuple[Habit, list[str]]]:
    """Every claim that the app shows."""
    return {
        (group, pupil, n): (c.habit, c.subjects)
        for group in CLASSES
        for pupil, checked in check_all(group, load_homeworks(group)).items()
        for n, c in enumerate(checked)
        if not c.faults
    }


def coded(keys: list[Key]) -> dict[str, Key]:
    mixed = random.Random(f"{SEED}-pupil-words").sample(sorted(keys), len(keys))
    return {f"w{n:02}": k for n, k in enumerate(mixed, 1)}


def prepare(jobs: Path) -> int:
    if jobs.exists() and any(jobs.iterdir()):
        raise ValueError(f"{jobs} is not empty")
    jobs.mkdir(parents=True, exist_ok=True)
    claims = kept()
    rows = []
    for code, key in coded(list(claims)).items():
        habit, subjects = claims[key]
        rows.append(
            {"code": code, **habit.model_dump(include={"title", "text", "try_next"}), "subjects": subjects}
        )
    dump(jobs / "patterns.json", rows)
    (jobs / "PROMPT.md").write_text(PROMPT.format(most=MOST), encoding="utf-8")
    return len(rows)


def collect(jobs: Path) -> list[str]:
    codes = coded(list(kept()))
    try:
        rows = TypeAdapter(list[Words]).validate_json((jobs / "words.json").read_bytes())
    except (FileNotFoundError, ValidationError) as error:
        return [str(error)]
    faults = [] if sorted(r.code for r in rows) == sorted(codes) else ["the codes do not match"]
    for r in rows:
        for text in (r.text, r.try_next):
            if len(text.split()) > MOST:
                faults.append(f"{r.code}: more than {MOST} words")
            if label := LABELS.search(text):
                faults.append(f"{r.code}: has a word about the person: {label.group()}")
    if not faults:
        found = {codes[r.code]: r for r in rows}
        dump(
            OUT,
            [
                {
                    "group": g,
                    "pupil": p,
                    "habit": n,
                    "text": found[g, p, n].text,
                    "try_next": found[g, p, n].try_next,
                }
                for g, p, n in sorted(found)
            ],
        )
    return faults


def load() -> dict[Key, PupilWords]:
    rows = TypeAdapter(list[PupilWords]).validate_json(OUT.read_bytes())
    return {(r.group, r.pupil, r.habit): r for r in rows}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("command", choices=("prepare", "collect"))
    parser.add_argument("--jobs", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "prepare":
        print(f"{prepare(args.jobs)} patterns")
        return 0
    faults = collect(args.jobs)
    print("\n".join(faults) or "Saved the words for the pupils")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
