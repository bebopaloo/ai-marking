"""Measures the verifier and the settler, and writes the report, the app's data and the exercise's images."""

from __future__ import annotations

import argparse
import random
import shutil
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from pydantic import TypeAdapter

from marking.contracts import (
    AnswerBox,
    AnswerKey,
    CatchItem,
    Choice,
    HardCase,
    MarkCheck,
    PlantedMark,
    PlantKind,
    PlantResult,
    ProposedMark,
    PupilAnswer,
    Settlement,
    Tidiness,
    TidinessLevel,
    Verdict,
    VerifyDesign,
    VerifyTest,
)
from marking.evals import LIMITS, _table
from marking.hard_eval import _headline, _share, writing_only
from marking.pages import crop_page
from marking.results import load_runs
from marking.verify import DATA, ROOT, load_checks, marks_for

Id = tuple[str, str]
SEED = 41
KINDS = {
    PlantKind.READS_EXPECTED: (
        "Reads what should be there",
        "The pupil made a mistake, but the AI copied the right answer.",
    ),
    PlantKind.TOO_HIGH: ("Too generous", "The AI read the page well, but gave a point that is not earned."),
    PlantKind.TOO_LOW: ("Too strict", "The AI read the page well, but took away a point that is earned."),
    PlantKind.MISREADS: ("Misreads right work", "The pupil was right, but the AI misread a digit or a sign."),
}
# The rule for the app. We fixed it before the test.
MIN_PLANTS_FOUND = 0.8
MIN_REAL_FOUND = 5
MAX_RIGHT_SENT = 0.05
# We chose the two real mistakes by hand, because a person can read these pages.
# In the first, the pupil wrote 730 g and the AI read 750 g. In the second, the AI read the page well,
# but gave a method point for a wrong equation.
REAL_ITEMS = [("planted", ("h02", "q6")), ("real", ("h29", "q8"))]
PLANTED_ITEMS = [PlantKind.TOO_HIGH, PlantKind.TOO_LOW, PlantKind.MISREADS]
RIGHT_ITEMS = 3


@dataclass
class Test:
    fair: dict[Id, list[int]]
    lines: dict[Id, list[str]]
    level: dict[str, int | None]
    returned: set[str]
    real: dict[Id, ProposedMark]  # run 1
    planted_run: dict[Id, ProposedMark]  # run 2, with the planted marks
    plants: dict[Id, PlantKind]
    second: dict[Id, int]  # the marks of run 2, as they were
    checks: dict[str, dict[Id, MarkCheck]]
    settled: dict[tuple[str, str, str], Choice]
    flagged_by_two: Callable[[Id], bool]

    def wrong(self, i: Id, mark: ProposedMark) -> bool:
        return mark.marks not in self.fair[i]

    def sent(self, name: str, i: Id) -> bool:
        """Whether the answer still goes to the teacher after the settler."""
        verdict = self.checks[name][i].verdict
        if verdict == Verdict.WRONG:
            return self.settled[name, *i] != Choice.MARKER
        return verdict == Verdict.CANNOT_TELL


def flagged(mark: ProposedMark) -> bool:
    return not mark.readable or not mark.method_in_scheme


def load(data: Path = DATA) -> Test:
    hard, verify = data / "hard", data / "verify"

    def read(kind, path: Path):
        return TypeAdapter(kind).validate_json(path.read_bytes())

    key = AnswerKey.model_validate_json((hard / "key.json").read_bytes())
    runs = load_runs(hard / "runs")
    plants = read(list[PlantedMark], verify / "planted.json")
    real, second, copy = (
        {(p, m.question_id): m for p, marks in marks_for(run, planted).items() for m in marks}
        for run, planted in [(runs[0], []), (runs[1], []), (runs[1], plants)]
    )
    return Test(
        fair={(e.pupil_id, e.question_id): [e.expected_marks, *e.accepted_marks] for e in key.entries},
        lines={(a.pupil_id, a.question_id): a.lines for a in read(list[PupilAnswer], hard / "answers.json")},
        level={c.pupil_id: c.level for c in read(list[HardCase], hard / "cases.json")},
        returned={
            t.pupil_id
            for t in read(list[Tidiness], hard / "tidiness.json")
            if t.level == TidinessLevel.VERY_MESSY
        },
        real=real,
        planted_run=copy,
        plants={(p.pupil_id, p.mark.question_id): p.kind for p in plants},
        second={i: m.marks for i, m in second.items()},
        checks={
            name: load_checks(verify / "checks" / name)
            for name in ("real", "planted", "alone-real", "alone-planted")
        },
        settled={
            (s.set, s.pupil_id, s.question_id): s.choice
            for s in read(list[Settlement], verify / "settled.json")
        },
        flagged_by_two=lambda i: flagged(real[i]) or flagged(second[i]) or real[i].marks != second[i].marks,
    )


def real_misses(test: Test) -> list[tuple[str, Id]]:
    """The wrong marks of both runs that have no flag of their own. Very messy papers count here."""
    found = [("real", i) for i, m in test.real.items() if test.wrong(i, m) and not flagged(m)]
    found += [
        ("planted", i)
        for i, m in test.planted_run.items()
        if i not in test.plants and test.wrong(i, m) and not flagged(m)
    ]
    return found


def designs(test: Test) -> list[VerifyDesign]:
    ids = [i for i in test.real if i[0] not in test.returned]
    rows: list[tuple[str, Callable[[Id], bool]]] = [
        ("One run with its own flags", lambda i: flagged(test.real[i])),
        ("Two runs with all the flags", test.flagged_by_two),
        (
            "One run, then the verifier",
            lambda i: flagged(test.real[i]) or test.checks["real"][i].verdict != Verdict.STANDS,
        ),
        (
            "One run, the verifier, then the settler",
            lambda i: flagged(test.real[i]) or test.sent("real", i),
        ),
    ]
    out = []
    for name, goes in rows:
        sent = [i for i in ids if goes(i)]
        wrong = {i for i in ids if test.wrong(i, test.real[i])}
        out.append(
            VerifyDesign(
                name=name,
                marked=len(ids),
                missed=len(wrong - set(sent)),
                sent=len(sent),
                sent_right=len(set(sent) - wrong),
            )
        )
    return out


def plant_results(test: Test) -> list[PlantResult]:
    out = []
    for kind, (name, text) in KINDS.items():
        mine = [i for i, k in test.plants.items() if k == kind]
        found = [i for i in mine if test.checks["planted"][i].verdict != Verdict.STANDS]
        sent = [i for i in mine if test.sent("planted", i)]
        out.append(
            PlantResult(kind=kind, name=name, text=text, planted=len(mine), found=len(found), sent=len(sent))
        )
    return out


def right_marks(test: Test, name: str) -> list[Id]:
    """The right marks with no flag, in the papers that do not go back."""
    marks = test.real if name == "real" else test.planted_run
    return [
        i for i, m in marks.items() if i[0] not in test.returned and not test.wrong(i, m) and not flagged(m)
    ]


def in_use(test: Test) -> bool:
    plants = plant_results(test)
    found = sum(p.found for p in plants) / sum(p.planted for p in plants)
    real = sum(test.checks[name][i].verdict != Verdict.STANDS for name, i in real_misses(test))
    right = right_marks(test, "real")
    alarms = sum(test.checks["real"][i].verdict != Verdict.STANDS for i in right) / len(right)
    return found >= MIN_PLANTS_FOUND and real >= MIN_REAL_FOUND and alarms < MAX_RIGHT_SENT


def choose_items(test: Test) -> list[tuple[str, Id]]:
    """Three planted marks, two real mistakes and three right marks, each on another question and paper."""
    rng = random.Random(SEED)
    clear = {pupil for pupil, level in test.level.items() if level in (2, 3)}  # easy for a person to read
    pools = [[i for i, k in test.plants.items() if k == kind and i[0] in clear] for kind in PLANTED_ITEMS]
    neat = [i for i in right_marks(test, "planted") if i[0] in clear]
    # A right mark for a wrong answer is the hard choice, so at least one must be there.
    lost = [i for i in neat if test.planted_run[i].theme is not None]
    pools += [lost] + [neat] * (RIGHT_ITEMS - 1)
    while True:
        chosen = REAL_ITEMS + [("planted", rng.choice(sorted(pool))) for pool in pools]
        if all(len({i[part] for _, i in chosen}) == len(chosen) for part in (0, 1)):
            break
    rng.shuffle(chosen)
    return chosen


def build(test: Test, pages: Path, images: Path) -> VerifyTest:
    boxes = {
        (b.pupil_id, b.question_id): b
        for b in TypeAdapter(list[AnswerBox]).validate_json((pages / "boxes.json").read_bytes())
    }
    shutil.rmtree(images, ignore_errors=True)
    images.mkdir(parents=True)
    items = []
    for name, i in choose_items(test):
        crop_page(pages / f"{i[0]}-{boxes[i].page}.png", [writing_only(boxes[i])], images)
        mark = (test.real if name == "real" else test.planted_run)[i]
        check = test.checks[name][i]
        items.append(
            CatchItem(
                pupil_id=i[0],
                question_id=i[1],
                crop=f"{images.name}/{i[0]}-{i[1]}.webp",
                lines=test.lines[i],
                read_lines=mark.transcription,
                marks=mark.marks,
                awarded=mark.awarded,
                comment=mark.what_changed,
                fair_marks=test.fair[i],
                planted=test.plants.get(i) if name == "planted" else None,
                verdict=check.verdict,
                verifier_reason=check.reason,
            )
        )
    misses, right = real_misses(test), right_marks(test, "real")
    return VerifyTest(
        model="claude-sonnet-5-6",
        plants=plant_results(test),
        designs=designs(test),
        real_misses=len(misses),
        real_found=sum(test.checks[name][i].verdict != Verdict.STANDS for name, i in misses),
        right_marks=len(right),
        right_disputed=sum(test.checks["real"][i].verdict != Verdict.STANDS for i in right),
        in_use=in_use(test),
        items=items,
    )


def render_report(test: Test, result: VerifyTest) -> str:
    planted, found = sum(p.planted for p in result.plants), sum(p.found for p in result.plants)
    sent = sum(p.sent for p in result.plants)
    out = [
        "# Verifier report",
        "",
        f"**Limit:** {LIMITS} Code planted the wrong marks, so they can be easier to find than real ones.",
        "",
        "## Planted wrong marks",
        "",
        *_table(
            ["Kind", "Planted", "Found by the verifier", "Sent to the teacher after the settler"],
            [[p.name, p.planted, p.found, p.sent] for p in result.plants]
            + [["All", planted, _headline(found, planted), _headline(sent, planted)]],
        ),
        *_table(
            ["Handwriting level", "Planted", "Found"],
            [
                [
                    level,
                    len(mine := [i for i in test.plants if test.level[i[0]] == level]),
                    sum(test.checks["planted"][i].verdict != Verdict.STANDS for i in mine),
                ]
                for level in (1, 2, 3, 4)
            ],
        ),
        "## Real wrong marks with no flag",
        "",
        "Both runs, with the very messy papers. A design with one run misses each of these. "
        "Two of the answers were wrong in both runs, so the nine marks belong to seven answers.",
        "In the test, one agent checked about eight papers. In the extra check, one agent checked one paper.",
        "",
    ]
    rows = []
    for name, i in real_misses(test):
        mark = (test.real if name == "real" else test.planted_run)[i]
        check = test.checks[name][i]
        settled = test.settled.get((name, *i))
        rows.append(
            [
                f"{i[0]} {i[1]}, run {1 if name == 'real' else 2}",
                " / ".join(test.lines[i]),
                " / ".join(mark.transcription),
                mark.marks,
                " or ".join(map(str, test.fair[i])),
                check.verdict,
                settled or "-",
                test.checks[f"alone-{name}"][i].verdict,
            ]
        )
    out += _table(
        ["Answer", "Pupil wrote", "Marker read", "Mark", "Fair", "Verifier", "Settler", "Extra check"], rows
    )
    out += ["## Right marks that the verifier disputes", ""]
    alarm_rows, alarms = [], []
    for name in ("real", "planted"):
        right = right_marks(test, name)
        mine = [i for i in right if test.checks[name][i].verdict != Verdict.STANDS]
        alarms += [(name, i) for i in mine]
        kept = [i for i in mine if test.sent(name, i)]
        label = "Real marks (run 1)" if name == "real" else "Other marks in the planted set (run 2)"
        alarm_rows.append([label, len(right), _share(len(mine), len(right)), _share(len(kept), len(right))])
    out += _table(["Set", "Right marks, no flag", "Disputed", "Sent after the settler"], alarm_rows)
    if alarms:
        out += _table(
            ["Answer", "Pupil wrote", "Mark", "Verifier", "Reason", "Settler"],
            [
                [
                    " ".join(i),
                    " / ".join(test.lines[i]),
                    (test.real if name == "real" else test.planted_run)[i].marks,
                    f"{(c := test.checks[name][i]).verdict} {'' if c.marks is None else c.marks}",
                    c.reason,
                    test.settled.get((name, *i)) or "-",
                ]
                for name, i in alarms
            ],
        )
    out += [
        "## Compare the designs",
        "",
        "Real marks of run 1, without the papers that go back.",
        "",
        *_table(
            ["Design", "Answers marked", "Missed marks", "Sent to the teacher", "Of these, right marks"],
            [[d.name, d.marked, d.missed, _headline(d.sent, d.marked), d.sent_right] for d in result.designs],
        ),
        f"The rule for the app: {'met' if result.in_use else 'not met'}.",
    ]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Measure the verifier.")
    parser.add_argument("--web", type=Path, default=ROOT / "web" / "public" / "data")
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "verifier-report.md")
    args = parser.parse_args(argv)
    test = load()
    result = build(test, DATA / "hard" / "pages", args.web / "catch")
    (args.web / "verify.json").write_text(result.model_dump_json(indent=1) + "\n", encoding="utf-8")
    args.out.write_text(render_report(test, result) + "\n", encoding="utf-8")
    found = sum(p.found for p in result.plants)
    print(
        f"Planted: {found} found. Real misses: {result.real_found} of {result.real_misses}. "
        f"Rule for the app: {'met' if result.in_use else 'not met'}"
    )


if __name__ == "__main__":
    main()
