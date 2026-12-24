"""Prepares the jobs of the verifier and the settler, and collects their answers.

`plant` writes the list of planted marks. `prepare` makes one folder for each paper, and `collect` checks and
saves the answers. `disputes` makes one folder for each mark that the verifier calls wrong, and `settle` saves
the decisions.
"""

from __future__ import annotations

import argparse
import json
import random
import shutil
from pathlib import Path

from PIL import Image
from pydantic import TypeAdapter

from marking.contracts import (
    AnswerBox,
    AnswerKey,
    Assignment,
    CheckedPaper,
    Choice,
    HardCase,
    MarkCheck,
    MarkedPaper,
    PlantedMark,
    ProposedMark,
    PupilAnswer,
    Settlement,
    Verdict,
)
from marking.plants import TUNING, place, plant, proposed
from marking.results import load_runs

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
SEED = 2323
# The real set checks the marks of run 1. The planted set checks a copy of run 2 that holds planted marks.
RUN_OF = {"real": 0, "planted": 1}

VERIFY_TASK = """\
Another marker marked some homework papers. Check the marks, one paper at a time.
Here are the job folders. Do them in this order, and finish one folder before you open the next.

{folders}

For each folder:
1. Read its `SKILL.md`. It is the same in every folder, so read it once.
2. Read the 3 page images: `<folder name>-1.png`, `<folder name>-2.png` and `<folder name>-3.png`.
3. Write `reading.json` in the folder. Do this before you open `assignment.json` or `marks.json`.
4. Read `assignment.json` (the same in every folder, so read it once) and `marks.json`.
5. Write `check.json` in the folder. `pupil_id` is the folder's name. `model` is "claude-sonnet-5-6".

Read the pages with the Read tool. Use only the Read and Write tools: no scripts and no other files.
Judge each paper only from its own pages. Reply with one line when all are done.
"""

SETTLE_TASK = """\
Two markers disagree about some answers. Settle each dispute.
Here are the job folders. Do them in this order, and finish one folder before you open the next.

{folders}

Read `{skill}` once, and follow it for each folder:
1. Read `answer.png` first. Then read `dispute.json`.
2. Write `settled.json` in the folder.

Use only the Read and Write tools: no scripts and no other files.
Judge each answer only from its own folder. Reply with one line when all are done.
"""


def _read(kind, path: Path):
    return TypeAdapter(kind).validate_json(path.read_bytes())


def _save(items, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(TypeAdapter(type(items)).dump_json(items, indent=1) + b"\n")


def marks_for(papers: dict[str, MarkedPaper], planted: list[PlantedMark]) -> dict[str, list[ProposedMark]]:
    """The marks that the verifier sees, with the planted marks in their places."""
    wrong = {(p.pupil_id, p.mark.question_id): p.mark for p in planted}
    return {
        pupil: [wrong.get((pupil, a.question_id)) or proposed(a) for a in paper.answers]
        for pupil, paper in papers.items()
    }


def prepare(groups: list[list[str]], marks: dict[str, list[ProposedMark]], pages: Path, jobs: Path) -> None:
    """Makes a folder for each paper, and one task file for each group of papers."""
    if jobs.exists():
        raise ValueError(f"{jobs} exists. Use a new folder.")
    for number, group in enumerate(groups, 1):
        for pupil in group:
            job = jobs / pupil
            job.mkdir(parents=True)
            shutil.copyfile(ROOT / "skills" / "verify-marks" / "SKILL.md", job / "SKILL.md")
            shutil.copyfile(DATA / "assignment.json", job / "assignment.json")
            for page in sorted(pages.glob(f"{pupil}-*.png")):
                shutil.copyfile(page, job / page.name)
            _save(marks[pupil], job / "marks.json")
        folders = "\n".join(f"- {jobs / p}" for p in group)
        (jobs / f"set-{number}.md").write_text(VERIFY_TASK.format(folders=folders), encoding="utf-8")


def group_papers(cases: list[HardCase], size: int, seed: int) -> list[list[str]]:
    """Splits the hard papers into groups. No group holds one script twice."""
    script = {c.pupil_id: c.script for c in cases}
    rng = random.Random(seed)
    while True:
        papers = sorted(script)
        rng.shuffle(papers)
        groups: list[list[str]] = [[] for _ in range(size)]
        for paper in papers:
            free = [g for g in groups if script[paper] not in {script[p] for p in g}]
            if not free:
                break
            min(free, key=len).append(paper)
        else:
            return groups


def collect(jobs: Path, out: Path, assignment: Assignment) -> list[CheckedPaper]:
    questions = {q.id: q for q in assignment.questions}
    papers = []
    for job in sorted(p for p in jobs.iterdir() if p.is_dir()):
        reading = json.loads((job / "reading.json").read_bytes())
        found = json.loads((job / "check.json").read_bytes())
        checks = [MarkCheck(**c, read=reading[c["question_id"]]) for c in found["checks"]]
        paper = CheckedPaper(pupil_id=found["pupil_id"], model=found["model"], checks=checks)
        if paper.pupil_id != job.name or [c.question_id for c in checks] != list(questions):
            raise ValueError(f"{job.name}: the checks do not match the paper")
        given = {m.question_id: m.marks for m in _read(list[ProposedMark], job / "marks.json")}
        for check in checks:
            where = f"{job.name} {check.question_id}"
            if check.marks is not None and not 0 <= check.marks <= questions[check.question_id].marks:
                raise ValueError(f"{where}: {check.marks} is not a possible mark")
            if (check.verdict == Verdict.STANDS) != (check.marks == given[check.question_id]):
                raise ValueError(f"{where}: the verdict is {check.verdict}, but the mark is {check.marks}")
        papers.append(paper)
    for paper in papers:
        out.mkdir(parents=True, exist_ok=True)
        (out / f"{paper.pupil_id}.json").write_text(paper.model_dump_json(indent=1) + "\n", encoding="utf-8")
    return papers


def load_checks(folder: Path) -> dict[tuple[str, str], MarkCheck]:
    papers = [CheckedPaper.model_validate_json(p.read_bytes()) for p in sorted(folder.glob("*.json"))]
    return {(p.pupil_id, c.question_id): c for p in papers for c in p.checks}


def _marker_is_a(name: str) -> bool:
    return random.Random(f"{SEED} {name}").random() < 0.5


def disputes(
    checks: dict[str, dict[tuple[str, str], MarkCheck]],
    marks: dict[str, dict[str, list[ProposedMark]]],
    pages: Path,
    jobs: Path,
    groups: int,
) -> int:
    """Makes a folder for each mark that the verifier calls wrong. The names do not show the set."""
    if jobs.exists():
        raise ValueError(f"{jobs} exists. Use a new folder.")
    jobs.mkdir(parents=True)
    boxes = {(b.pupil_id, b.question_id): b for b in _read(list[AnswerBox], pages / "boxes.json")}
    assignment = Assignment.model_validate_json((DATA / "assignment.json").read_bytes())
    questions = {q.id: q for q in assignment.questions}
    found = [(s, *i) for s, found in checks.items() for i, c in found.items() if c.verdict == Verdict.WRONG]
    random.Random(SEED).shuffle(found)
    index, sets = {}, [[] for _ in range(groups)]
    for number, (name, pupil, question) in enumerate(found, 1):
        job = jobs / f"d{number:03}"
        job.mkdir()
        box = boxes[pupil, question]
        with Image.open(pages / f"{pupil}-{box.page}.png") as page:
            b = box.box
            page.crop((b.x, b.y, b.x + b.w, b.y + b.h)).save(job / "answer.png")
        check = checks[name][pupil, question]
        mark = next(m for m in marks[name][pupil] if m.question_id == question)
        marker = {"reading": mark.transcription, "marks": mark.marks}
        verifier = {"reading": check.read, "marks": check.marks}
        first, second = (marker, verifier) if _marker_is_a(job.name) else (verifier, marker)
        q = questions[question]
        shown = {"question": q.text, "marks": q.marks, "answer": q.answer, "worked": q.worked}
        shown["scheme"] = [p.model_dump() for p in q.scheme]
        text = json.dumps({"question": shown, "A": first, "B": second}, ensure_ascii=False, indent=1)
        (job / "dispute.json").write_text(text, encoding="utf-8")
        index[job.name] = {"set": name, "pupil_id": pupil, "question_id": question}
        # One agent must not see two answers with the same words, so spread each question over the groups.
        min(sets, key=lambda s: (sum(index[j]["question_id"] == question for j in s), len(s))).append(
            job.name
        )
    skill = jobs / "SKILL.md"
    shutil.copyfile(ROOT / "skills" / "settle-dispute" / "SKILL.md", skill)
    for number, names in enumerate(sets, 1):
        folders = "\n".join(f"- {jobs / n}" for n in names)
        (jobs / f"set-{number}.md").write_text(SETTLE_TASK.format(folders=folders, skill=skill), "utf-8")
    # The index names the set of each dispute, so it stays outside the jobs folder.
    jobs.with_name(f"{jobs.name}-index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    return len(found)


def settle(jobs: Path, model: str = "claude-sonnet-5-6") -> list[Settlement]:
    index = json.loads(jobs.with_name(f"{jobs.name}-index.json").read_bytes())
    settled = []
    for name, i in index.items():
        found = json.loads((jobs / name / "settled.json").read_bytes())
        sides = [Choice.MARKER, Choice.VERIFIER]
        names = dict(zip("AB", sides if _marker_is_a(name) else sides[::-1], strict=True))
        choice = names.get(found["choice"], Choice.CANNOT_TELL)
        settled.append(Settlement(**i, model=model, choice=choice, reason=found["reason"]))
    return sorted(settled, key=lambda s: (s.set, s.pupil_id, int(s.question_id[1:])))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Jobs for the verifier and the settler.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("plant")
    for name in ("prepare", "collect"):
        sub = commands.add_parser(name)
        sub.add_argument("--set", choices=[*RUN_OF, "tuning"], required=True)
        sub.add_argument("--jobs", type=Path, required=True)
        sub.add_argument("--groups", type=int, default=5)
        sub.add_argument("--out", type=Path)
    for name in ("disputes", "settle"):
        sub = commands.add_parser(name)
        sub.add_argument("--jobs", type=Path, required=True)
        sub.add_argument("--groups", type=int, default=5)
    args = parser.parse_args(argv)

    hard, verify = DATA / "hard", DATA / "verify"
    assignment = Assignment.model_validate_json((DATA / "assignment.json").read_bytes())
    full = {q.id: q.marks for q in assignment.questions}
    cases = _read(list[HardCase], hard / "cases.json")
    runs = load_runs(hard / "runs")

    def marks_of(name: str) -> dict[str, list[ProposedMark]]:
        planted = _read(list[PlantedMark], verify / "planted.json") if name == "planted" else []
        return marks_for(runs[RUN_OF[name]], planted)

    if args.command == "plant":
        key = AnswerKey.model_validate_json((hard / "key.json").read_bytes())
        answers = _read(list[PupilAnswer], hard / "answers.json")
        planted = place(runs[1], answers, key, cases, full, SEED)
        _save(planted, verify / "planted.json")
        print(f"Planted {len(planted)} wrong marks in {len({p.pupil_id for p in planted})} papers")
    elif args.command == "prepare" and args.set == "tuning":
        run = load_runs(DATA / "runs")[0]
        papers = {p: run[p] for p in sorted({p for p, _ in TUNING})}
        answers = {(p, a.question_id): a for p, paper in papers.items() for a in paper.answers}
        planted = [plant(p, answers[p, q], wrong, full[q]) for (p, q), wrong in TUNING.items()]
        names = list(papers)
        prepare([names[0::2], names[1::2]], marks_for(papers, planted), DATA / "pages", args.jobs)
    elif args.command == "prepare":
        groups = group_papers(cases, args.groups, SEED + RUN_OF[args.set])
        prepare(groups, marks_of(args.set), hard / "pages", args.jobs)
    elif args.command == "collect":
        found = collect(args.jobs, args.out or verify / "checks" / args.set, assignment)
        count = sum(c.verdict != Verdict.STANDS for p in found for c in p.checks)
        print(f"Checked {len(found)} papers. The verifier disputes {count} marks.")
    elif args.command == "disputes":
        checks = {name: load_checks(verify / "checks" / name) for name in RUN_OF}
        marks = {name: marks_of(name) for name in RUN_OF}
        print(f"Made {disputes(checks, marks, hard / 'pages', args.jobs, args.groups)} disputes")
    else:
        settled = settle(args.jobs)
        _save(settled, verify / "settled.json")
        print(f"Settled {len(settled)} disputes")


if __name__ == "__main__":
    main()
