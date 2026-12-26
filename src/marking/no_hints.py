"""Repeats the readings of the rule about two wrong answers, with readers that receive no hints.

The first readers could see a message that stated the rule. `jobs` makes the same 24 jobs again, for readers
that can only read. `readings` saves what they say, and `report` compares the runs. The pupils, the sets and
the instructions do not change. Code decides. No AI judges another AI.

The first new readers still saw a message that names the test. This is the run with a weak hint, and it does
not count. Only the clean run, where no reader sees a word about the test, answers the four questions.
"""

from __future__ import annotations

import argparse
import json
import random
import tempfile
from pathlib import Path

from pydantic import BaseModel

from marking.claude_pupils import ANSWERS, HOMEWORK, WORKING, Reading, Record, agree, asked_of, marked
from marking.follow_up import SLIP, load, percent, stop_on
from marking.harder_slips import BLIND_END, GIVE_LIST, WRITE_LIST
from marking.mixed_vote import DATA as MIXED_DATA
from marking.mixed_vote import Bench, false_ideas, round_word_rows
from marking.name_or_ask import END, write_job
from marking.rules import BY_ID, write
from marking.rules_as_code import exact_points
from marking.two_answers import (
    DATA,
    FALSE_LIMIT,
    FEW,
    LOSS_LIMIT,
    TOLD,
    Result,
    Score,
    by_pupil,
    change,
    few_jobs,
    looks_like_an_idea,
    passes,
    reader_jobs,
    reading_faults,
    readings_of,
    share,
)
from marking.vote import DATA as SONNET_DATA
from marking.vote import Votes, pupils_of

ROOT = Path(__file__).resolve().parents[2]
FILE = DATA / "no-hints.json"
SEED = 4301
OLD, WEAK, CLEAN = "the rule as a hint", "a weak hint", "no hints"
VIEWS = {
    ANSWERS: "answers only",
    WORKING: "answers and working",
    TOLD: "told to see it twice",
    FEW: "answers only, 29% careless pupils",
}


class Repeat(BaseModel):
    model: str
    corrected: int = 0
    runs: dict[str, list[Reading]]  # The run with a weak hint, and the clean run.


def blind_prompt(prompt: str) -> str:
    """The same instructions, for a reader that cannot write a file."""
    start, task = prompt.split("\n\n", 1)
    assert start.startswith("Your folder is") and task.count(WRITE_LIST) == 1 and task.endswith(END)
    return task.replace(WRITE_LIST, GIVE_LIST).removesuffix(END)


def blind_jobs(record: Record, jobs: Path) -> None:
    """The 24 jobs of the first run, in folders with neutral names and a mixed order."""
    with tempfile.TemporaryDirectory() as folder:
        reader_jobs(record, Path(folder))
        few_jobs(record, Path(folder))
        old = sorted(Path(folder).iterdir())
        random.Random(SEED).shuffle(old)
        for n, job in enumerate(old, 1):
            views = json.loads((job / "pupils.json").read_text(encoding="utf-8"))
            prompt = blind_prompt((job / "PROMPT.md").read_text(encoding="utf-8"))
            write_job(jobs / f"{n:02}", views, prompt, end=BLIND_END)


def again(record: Record, readings: list[Reading]) -> Record:
    """The same pupils, with the readings of the new readers."""
    return record.model_copy(update={"readings": readings})


def ruled(record: Record, false: dict[str, bool]) -> dict[str, bool]:
    """The rule of two removes each idea for a pupil with only one wrong answer."""
    wrong = {r.pupil: r.wrong for r in readings_of(record, ANSWERS)}
    return {p: f and wrong[p] >= 2 for p, f in false.items()}


class Run:
    """One run of the 24 readers."""

    def __init__(self, record: Record):
        self.record = record
        self.results = {view: readings_of(record, view) for view in VIEWS}
        counts = {view: false_ideas(record, view) for view in VIEWS}
        self.later = {v: {p: f[0] for p, f in one.items()} for v, one in counts.items()}
        self.words = {v: {p: f[1] for p, f in one.items()} for v, one in counts.items()}

    def ideas(self, view: str, rule: bool = False) -> list[Result]:
        rows = [r for r in self.results[view] if not r.careless]
        return [r.with_rule() for r in rows] if rule else rows

    def score(self, view: str, rule: bool = False) -> Score:
        rows = self.results[view]
        return Score([r.with_rule() for r in rows] if rule else rows)


def difference(after: dict, before: dict) -> tuple[float, tuple[float, float]]:
    """The change for the same pupils, with a 95% interval."""
    assert set(after) == set(before)
    return change([float(after[p]) for p in after], [float(before[p]) for p in after])


def ideas_moved(after: list[Result], before: list[Result]) -> str:
    return exact_points(*difference(by_pupil(after), by_pupil(before)))


class Verdict(BaseModel):
    few: bool  # Question 1: few false ideas with the rule.
    small: bool  # Question 1: a small loss of real ideas.
    careful: bool  # Question 2: the first readers were too careful.
    helps: bool  # Question 3: the rule removes false ideas.
    mix: bool  # Question 4: the mix of pupils matters.


def verdict(new: Run, old: Run) -> Verdict:
    few, small = passes(new.score(ANSWERS), new.score(ANSWERS, rule=True))
    words = new.words[ANSWERS]
    _, (low, _) = difference(words, old.words[ANSWERS])
    _, (_, high) = difference(ruled(new.record, words), words)
    _, (left, right) = difference(new.later[FEW], new.later[ANSWERS])
    return Verdict(few=few, small=small, careful=low > 0, helps=high < 0, mix=left > 0 or right < 0)


def score_rows(runs: dict[str, Run]) -> list[str]:
    rows = []
    for view, name in VIEWS.items():
        for rule in (False, True):
            for hint, run in runs.items():
                words = run.words[view]
                cells = [
                    f"{name}{', with the rule' if rule else ''}",
                    hint,
                    share(run.score(view, rule).false),
                    share(list((ruled(run.record, words) if rule else words).values())),
                    share([r.found for r in run.ideas(view, rule)]),
                ]
                rows.append("| " + " | ".join(cells) + " |")
    return rows


def hint_rows(runs: dict[str, Run]) -> list[str]:
    """Each run, minus the run before it."""
    names = list(runs)
    return [
        f"| {name} | {after}, against {before} | "
        f"{exact_points(*difference(runs[after].later[view], runs[before].later[view]))} | "
        f"{exact_points(*difference(runs[after].words[view], runs[before].words[view]))} | "
        f"{ideas_moved(runs[after].ideas(view), runs[before].ideas(view))} |"
        for view, name in VIEWS.items()
        for n, after in enumerate(names)
        for before in names[:n]
    ]


def rule_rows(new: Run) -> list[str]:
    """What the rule of two changes in the new run."""
    rows = []
    for view, name in VIEWS.items():
        words = new.words[view]
        false = exact_points(*difference(ruled(new.record, words), words))
        rows.append(f"| {name} | {false} | {ideas_moved(new.ideas(view, rule=True), new.ideas(view))} |")
    return rows


def slip_rows(runs: dict[str, Run]) -> list[str]:
    """The careless pupils whose slip is exactly the answer of a known idea, and the others."""
    rows = []
    for hint, run in runs.items():
        exact = looks_like_an_idea(run.record)
        cells = [
            share([f for p, f in run.words[view].items() if (p in exact) == inside])
            for view in (ANSWERS, FEW)
            for inside in (True, False)
        ]
        rows.append(f"| {hint} | " + " | ".join(cells) + " |")
    return rows


def false_rows(new: Run) -> list[str]:
    """Each false idea of the new run, so that a person can judge it."""
    record, rows = new.record, []
    readings = {r.item: r for r in record.readings}
    items = {(i.pupil, i.view): i.id for i in record.items}
    for pupil in record.pupils:
        for view, name in VIEWS.items():
            if pupil.cause != SLIP or not new.words[view].get(pupil.id):
                continue
            form, work = BY_ID[pupil.form], marked(record, pupil)
            right = agree(form, work.answers, work.correct)[:HOMEWORK]
            wrong = "; ".join(
                f"{write(form, n)} → {w.answer or '(left blank)'}"
                for n, w, r in zip(asked_of(record, pupil.form), pupil.work, right, strict=False)
                if not r
            )
            where = "later answers" if new.later[view][pupil.id] else "words only"
            rows.append(f"| {name} | {wrong} | {readings[items[pupil.id, view]].cause} | {where} |")
    return rows


def answers(runs: dict[str, Run]) -> list[str]:
    """The four questions. Only the clean run can answer them."""
    if CLEAN not in runs:
        return ["**The four questions have no answer yet.** Only a run without hints can answer them."]
    v = verdict(runs[CLEAN], runs[OLD])

    def said(ok: bool) -> str:
        return "yes" if ok else "no"

    return [
        f"**1. The pass rule still holds:** {said(v.few and v.small)}. "
        f"At most {percent(FALSE_LIMIT)} false ideas: {said(v.few)}. "
        f"A loss of at most {100 * LOSS_LIMIT:.0f} points: {said(v.small)}.",
        f"**2. The first readers were too careful:** {said(v.careful)}.",
        f"**3. The rule of two removes false ideas:** {said(v.helps)}.",
        f"**4. The mix of pupils matters:** {said(v.mix)}.",
    ]


def details(hint: str, new: Run) -> list[str]:
    return [
        f"## The run with {hint}",
        "",
        "What the rule of two changes:",
        "",
        "| Way | False ideas, words | Ideas found |",
        "|---|---|---|",
        *rule_rows(new),
        "",
        "The mix: sets with 29% careless pupils, against sets with 45%.",
        "",
        f"- False ideas, later: {exact_points(*difference(new.later[FEW], new.later[ANSWERS]))}.",
        f"- False ideas, words: {exact_points(*difference(new.words[FEW], new.words[ANSWERS]))}.",
        f"- Ideas found: {ideas_moved(new.ideas(FEW), new.ideas(ANSWERS))}.",
        "",
        "Each false idea:",
        "",
        "| Way | The wrong answers | The cause that it names | Seen in |",
        "|---|---|---|---|",
        *false_rows(new),
        "",
    ]


def render(record: Record, repeat: Repeat) -> str:
    new = {hint: Run(again(record, repeat.runs[hint])) for hint in (WEAK, CLEAN) if hint in repeat.runs}
    runs = {OLD: Run(record), **new}
    votes = [Votes.model_validate_json((d / "claude.json").read_bytes()) for d in (MIXED_DATA, SONNET_DATA)]
    rounds = [row for row in round_word_rows(Bench(*votes)) if row.startswith("| mark-39")]
    return "\n".join(
        [
            "# Report on the rule about two wrong answers, without hints",
            "",
            f"Made by `python -m marking.no_hints report`. New readers ({repeat.model}) read the same pupils "
            "in the same 24 sets, with the same instructions.",
            "",
            *answers(runs),
            "",
            f"- *{OLD}*: the first readers saw a message that stated the rule. For the sets with 29% "
            "careless pupils, they saw only the branch name and the last commits.",
            f"- *{WEAK}*: the readers saw a message that names the test, but not the rule.",
            f"- *{CLEAN}*: the readers received their job, and one message without a word about the test.",
            "",
            "Two counts of false ideas: *later* reads the predicted later answers. *Words* also counts a "
            "wrong idea that the cause names only in words.",
            "",
            "| Way | The readers saw | False ideas, later | False ideas, words | Ideas found |",
            "|---|---|---|---|---|",
            *score_rows(runs),
            "",
            "## What changes between the runs",
            "",
            "A plus sign means that the number is larger in the first of the two runs.",
            "",
            "| Way | Runs | False ideas, later | False ideas, words | Ideas found |",
            "|---|---|---|---|---|",
            *hint_rows(runs),
            "",
            "## Slips that look like an idea",
            "",
            "False ideas in words. A slip can be exactly the answer of a known idea, or not.",
            "",
            "| The readers saw | 45% careless, like an idea | the others | 29% careless, like an idea "
            "| the others |",
            "|---|---|---|---|---|",
            *slip_rows(runs),
            "",
            "## The other readings of these careless pupils",
            "",
            "The three rounds of the vote, from the answers only. Those readers saw other hints.",
            "",
            "| Round | False ideas, later | False ideas, words |",
            "|---|---|---|",
            *rounds,
            "",
            *(line for hint, run in new.items() for line in details(hint, run)),
            f"Work that an agent had to correct: {repeat.corrected}.",
            "",
        ]
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["jobs", "readings", "report"])
    parser.add_argument("--jobs", type=Path)
    parser.add_argument("--hint", choices=[WEAK, CLEAN], default=CLEAN, help="what the readers saw")
    parser.add_argument("--corrected", type=int, default=0, help="work that an agent had to correct")
    parser.add_argument("--model", default="claude-sonnet-5-6")
    args = parser.parse_args(argv)
    record = pupils_of("mark-39")
    if args.step == "jobs":
        blind_jobs(record, args.jobs)
    elif args.step == "readings":
        jobs = sorted(args.jobs.glob("[0-9][0-9]"))
        readings = [r for job in jobs for r in load(list[Reading], job / "causes.json")]
        stop_on(reading_faults(again(record, readings)))
        old = Repeat.model_validate_json(FILE.read_bytes()) if FILE.exists() else Repeat(model="", runs={})
        repeat = Repeat(
            model=args.model,
            corrected=old.corrected + args.corrected,
            runs=old.runs | {args.hint: readings},
        )
        FILE.write_text(repeat.model_dump_json(indent=1) + "\n", encoding="utf-8")
    else:
        report = render(record, Repeat.model_validate_json(FILE.read_bytes()))
        (ROOT / "docs" / "no-hints-report.md").write_text(report, encoding="utf-8")
        print(report)


if __name__ == "__main__":
    main()
