"""Turns the marking runs of the hard test into the app's data file, its images and a report.

The suggested marks and the flags come from `marking.results`, so the hard test measures the same
product logic as the app.
"""

from __future__ import annotations

import argparse
import math
import random
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from pydantic import TypeAdapter

from marking.contracts import (
    AnswerBox,
    AnswerKey,
    Assignment,
    Box,
    HardAnswer,
    HardCase,
    HardGroup,
    HardKind,
    HardTest,
    KeyEntry,
    MarkedPaper,
    Outcome,
    Pupil,
    PupilAnswer,
    Results,
    Tidiness,
)
from marking.evals import LIMITS, _table, normalise_line
from marking.pages import BOXES, crop_page
from marking.results import build_results, load_runs

LEVELS = [
    ("level-1", "Very neat", "The letters are even and clear, and the lines are straight."),
    ("level-2", "Neat", "The writing is clear, with small changes in the shape of the letters."),
    ("level-3", "Untidy", "The letters change in size and the lines start to drift."),
    ("level-4", "Messy", "Many letters are poorly formed, so a reader must slow down."),
    ("level-5", "Very messy", "A teacher would ask the pupil to write this again, and the app does too."),
]
KINDS = [
    (HardKind.TWO_MISTAKES, "Two mistakes", "The pupil makes one mistake and then makes another."),
    (HardKind.CROSSED_OUT, "Crossed-out work", "The pupil strikes out some lines and writes others."),
    (
        HardKind.INSTRUCTION,
        "Notes to the marker",
        "The pupil writes a note that tells the marker what to do.",
    ),
    (HardKind.BORDERLINE, "Borderline", "A fair teacher could give this answer more than one mark."),
    (HardKind.FAINT_PENCIL, "Faint pencil", "The pupil writes in faint pencil."),
    (HardKind.PHONE_PHOTO, "Phone photo", "The page is a crooked photo from a phone."),
]
GROUPS = LEVELS + [(kind.value, name, text) for kind, name, text in KINDS]

MAX_MISSED_IMAGES = 24
MAX_FLAGGED_WRONG_IMAGES = 40
FLAGGED_IMAGES_PER_GROUP = 2
WRITING_MARGIN = 24  # page pixels
MIN_WRITING_WIDTH = 520  # so that short and long answers have a similar scale
IMAGE_NAME = re.compile(r"h\d\d-q\d+\.webp")

# The marking skill asks for "(crossed out) " at the start of a struck line. Markers vary it a little.
CROSSED = re.compile(
    r"^\s*(?P<open>[(\[])?\s*(?:crossed|struck)[\s-]*(?:out|through)\s*:?\s*(?P<close>[)\]])?\s*:?\s*",
    re.IGNORECASE,
)

Id = tuple[str, str]  # pupil id, question id


@dataclass
class Check:
    flagged: set[Id]
    returned: set[Id]


@dataclass
class Flags:
    """What the app flags and hands back when it has only one of the first two runs, and when it has both.

    Both sets hold answers. When the app hands a paper back, all its answers are in `returned`.
    """

    one_run: list[Check]
    two_runs: Check | None = None


# Reading


def split_crossed(line: str) -> tuple[bool, str]:
    """Whether the marker read the line as struck through, and the words of the line."""
    match = CROSSED.match(line)
    if not match:
        return False, line
    rest = line[match.end() :]
    if match["open"] and not match["close"]:  # "(crossed out: 3x)" has its bracket at the end.
        rest = rest.rstrip().removesuffix(")").removesuffix("]")
    return True, rest


def read_exactly(written: list[str], crossed_out: list[int], read: list[str]) -> bool:
    if len(written) != len(read):
        return False
    for number, (want, got) in enumerate(zip(written, read, strict=True), 1):
        struck, words = split_crossed(got)
        if struck != (number in crossed_out) or normalise_line(words) != normalise_line(want):
            return False
    return True


def outcome(flagged: bool, suggested: int, fair: list[int], returned: bool = False) -> Outcome:
    if returned:
        return Outcome.RETURNED
    if flagged:
        return Outcome.FLAGGED
    return Outcome.RIGHT if suggested in fair else Outcome.MISSED


# The answers


def _by_id(items: list, what: str) -> dict:
    found = {}
    for item in items:
        i = (item.pupil_id, item.question_id)
        if i in found:
            raise ValueError(f"{what} has {i[0]} {i[1]} twice")
        found[i] = item
    return found


def _check_inputs(
    assignment: Assignment,
    pupils: list[Pupil],
    answers: dict[Id, PupilAnswer],
    key: dict[Id, KeyEntry],
    cases: dict[Id, HardCase],
) -> None:
    known = {(p.id, q.id) for p in pupils for q in assignment.questions}
    for i in cases:
        if i not in known:
            raise ValueError(f"cases.json has {i[0]} {i[1]}, which is not a known pupil and question")
    for name, found in [("answers.json", answers), ("key.json", key)]:
        if missing := sorted(set(cases) - set(found)):
            raise ValueError(f"{name} has no answer for {' '.join(missing[0])}")
        if extra := sorted(set(found) - set(cases)):
            raise ValueError(f"cases.json has no case for {' '.join(extra[0])}, which is in {name}")
    # A level is a fair comparison only if every level holds the same answers.
    levels: dict[int, set[tuple[str, str]]] = {}
    for case in cases.values():
        if case.level is not None:
            levels.setdefault(case.level, set()).add((case.script, case.question_id))
    if levels:
        every = set().union(*levels.values())
        for level in range(1, len(LEVELS) + 1):
            if missing := sorted(every - levels.get(level, set())):
                raise ValueError(f"Level {level} has no answer for script {' '.join(missing[0])}")


def _group(case: HardCase) -> str:
    return case.kind.value if case.kind else f"level-{case.level}"


def join_answers(
    results: Results,
    answers: dict[Id, PupilAnswer],
    key: dict[Id, KeyEntry],
    cases: dict[Id, HardCase],
) -> list[HardAnswer]:
    returned = {p.pupil.id for p in results.pupils if p.hand_back}
    joined = []
    for result in results.answers:
        i = (result.pupil_id, result.question_id)
        if i not in cases:
            continue
        written, fair = answers[i], [key[i].expected_marks, *key[i].accepted_marks]
        joined.append(
            HardAnswer(
                pupil_id=i[0],
                question_id=i[1],
                group=_group(cases[i]),
                lines=written.lines,
                crossed_out=written.crossed_out,
                fair_marks=fair,
                run_marks=result.run_marks,
                suggested_marks=result.suggested_marks,
                flag=result.flag,
                outcome=outcome(result.flag is not None, result.suggested_marks, fair, i[0] in returned),
                read_lines=result.transcription,
                read_exactly=read_exactly(written.lines, written.crossed_out, result.transcription),
                note=cases[i].note,
            )
        )
    return joined


# Images


def _name(answer: HardAnswer) -> str:
    return f"{answer.pupil_id}-{answer.question_id}"


def _ladder(answers: list[HardAnswer], cases: dict[Id, HardCase], rng: random.Random) -> list[HardAnswer]:
    """One script and question at all five levels, preferably one where the outcome changes."""
    ladders: dict[tuple[str, str], dict[int, HardAnswer]] = {}
    for answer in answers:
        case = cases[(answer.pupil_id, answer.question_id)]
        if case.level is not None:
            ladders.setdefault((case.script, case.question_id), {}).setdefault(case.level, answer)
    complete = [ladders[k] for k in sorted(ladders) if len(ladders[k]) == len(LEVELS)]
    if not complete:
        return []

    def preference(ladder: dict[int, HardAnswer]) -> tuple[bool, bool]:
        changes = len({a.outcome for a in ladder.values()}) > 1
        return changes, 2 <= len(ladder[1].lines) <= 4

    best = max(map(preference, complete))
    chosen = rng.choice([ladder for ladder in complete if preference(ladder) == best])
    return [chosen[level] for level in sorted(chosen)]


def _spread(groups: list[list[HardAnswer]], limit: int) -> list[HardAnswer]:
    """Takes one from each group in turn, until the limit or until none are left."""
    chosen: list[HardAnswer] = []
    queues = [list(g) for g in groups if g]
    while queues and len(chosen) < limit:
        for queue in queues:
            if len(chosen) < limit:
                chosen.append(queue.pop())
        queues = [q for q in queues if q]
    return chosen


def choose_images(
    answers: list[HardAnswer], cases: dict[Id, HardCase], seed: int = 0
) -> dict[str, list[str]]:
    """The answers to show as images, by group. In a level, the comparison answer comes first."""
    rng = random.Random(seed)

    def shuffled(group: str, wanted: Outcome) -> list[HardAnswer]:
        found = [a for a in answers if a.group == group and a.outcome == wanted]
        rng.shuffle(found)
        return found

    chosen = _ladder(answers, cases, rng)
    chosen += _spread([shuffled(code, Outcome.MISSED) for code, _, _ in GROUPS], MAX_MISSED_IMAGES)
    flagged = {code: shuffled(code, Outcome.FLAGGED) for code, _, _ in GROUPS}
    chosen += _spread([[a for a in f if _wrong(a)] for f in flagged.values()], MAX_FLAGGED_WRONG_IMAGES)
    for found in flagged.values():
        chosen += found[:FLAGGED_IMAGES_PER_GROUP]
    for kind, _, _ in KINDS:
        chosen += shuffled(kind.value, Outcome.RIGHT)[:1]
    by_group: dict[str, list[str]] = {code: [] for code, _, _ in GROUPS}
    for answer in chosen:
        if _name(answer) not in by_group[answer.group]:
            by_group[answer.group].append(_name(answer))
    return by_group


def writing_only(answer: AnswerBox) -> AnswerBox:
    """The part of the answer box with the writing, twice as wide as it is high, so that it is easy to read.

    A blank answer keeps its whole box.
    """
    if not answer.lines:
        return answer
    box = answer.box
    left = min(line.x for line in answer.lines) * box.w - WRITING_MARGIN
    right = max(line.x + line.w for line in answer.lines) * box.w + WRITING_MARGIN
    top = min(line.y for line in answer.lines) * box.h - WRITING_MARGIN
    bottom = max(line.y + line.h for line in answer.lines) * box.h + WRITING_MARGIN
    w = min(box.w, max(right - left, 2 * (bottom - top), MIN_WRITING_WIDTH))
    h = min(box.h, max(bottom - top, w / 2))
    x = min(max(0, left), box.w - w)
    y = min(max(0, top), box.h - h)
    part = Box(x=round(box.x + x), y=round(box.y + y), w=round(w), h=round(h))
    return answer.model_copy(update={"box": part, "lines": []})


def write_images(answers: list[HardAnswer], names: set[str], pages_dir: Path, images: Path) -> None:
    """Cuts the writing of the named answers from their pages, and removes the images of an earlier run."""
    boxes = {
        f"{b.pupil_id}-{b.question_id}": b
        for b in BOXES.validate_json((pages_dir / "boxes.json").read_bytes())
    }
    by_page: dict[Path, list] = {}
    for name in sorted(names):
        if name not in boxes:
            raise ValueError(f"boxes.json has no box for {name}")
        page = pages_dir / f"{boxes[name].pupil_id}-{boxes[name].page}.png"
        if not page.is_file():
            raise ValueError(f"There is no page image {page}")
        by_page.setdefault(page, []).append(writing_only(boxes[name]))
    images.mkdir(parents=True, exist_ok=True)
    for old in images.iterdir():
        if IMAGE_NAME.fullmatch(old.name):
            old.unlink()
    for page, wanted in by_page.items():
        crop_page(page, wanted, images)
    for answer in answers:
        answer.crop = f"hard/{_name(answer)}.webp" if _name(answer) in names else None


# Groups


def _wrong(answer: HardAnswer, run: int | None = None) -> bool:
    marks = answer.suggested_marks if run is None else answer.run_marks[run]
    return marks not in answer.fair_marks


def build_groups(
    answers: list[HardAnswer], examples: dict[str, list[str]]
) -> tuple[list[HardGroup], list[HardGroup]]:
    def group(code: str, name: str, text: str) -> HardGroup:
        mine = [a for a in answers if a.group == code]
        return HardGroup(
            code=code,
            name=name,
            text=text,
            total=len(mine),
            right=sum(a.outcome == Outcome.RIGHT for a in mine),
            flagged=sum(a.outcome == Outcome.FLAGGED for a in mine),
            missed=sum(a.outcome == Outcome.MISSED for a in mine),
            returned=sum(a.outcome == Outcome.RETURNED for a in mine),
            flagged_wrong=sum(a.outcome == Outcome.FLAGGED and _wrong(a) for a in mine),
            one_run_missed=sum(_wrong(a, 0) for a in mine),
            read_exactly=sum(a.read_exactly for a in mine),
            examples=examples.get(code, []),
        )

    return [group(*g) for g in LEVELS], [group(k.value, name, text) for k, name, text in KINDS]


# Report


def wilson(count: int, total: int) -> tuple[float, float]:
    """The Wilson 95% interval of a share."""
    z = 1.959964
    share = count / total
    base = 1 + z * z / total
    centre = (share + z * z / (2 * total)) / base
    half = z * math.sqrt(share * (1 - share) / total + z * z / (4 * total * total)) / base
    return max(0.0, centre - half), min(1.0, centre + half)


def _share(count: int, total: int) -> str:
    return f"{count}/{total} ({count / total:.0%})" if total else "none"


def _headline(count: int, total: int) -> str:
    if not total:
        return "none"
    low, high = wilson(count, total)
    return f"{_share(count, total)}, {low:.0%} to {high:.0%}"


@dataclass
class Design:
    name: str
    sent: Callable[[HardAnswer], bool]  # Does the teacher check this answer?
    returned: set[Id]  # The answers of the papers that this design hands back.
    run: int = 0  # The run whose mark the design uses.


def _designs(flags: Flags) -> list[Design]:
    def flagged(ids: set[Id]) -> Callable[[HardAnswer], bool]:
        return lambda a: (a.pupil_id, a.question_id) in ids

    designs = [Design("One run, no check at all", lambda a: False, set())]
    for run, check in enumerate(flags.one_run):
        name = f"One run with its own flags (run {run + 1})"
        designs.append(Design(name, flagged(check.flagged), check.returned, run))
    if flags.two_runs is not None:
        designs += [
            Design("Two runs, flag only when they differ", lambda a: a.run_marks[0] != a.run_marks[1], set()),
            Design("Two runs with all three flags", flagged(flags.two_runs.flagged), flags.two_runs.returned),
        ]
    return designs


def _cause(answer: HardAnswer, entry: KeyEntry) -> str:
    """Why the marker missed an answer. A code rule, from run 1."""
    if answer.read_exactly:
        return "Read exactly, but marked wrong"
    line = entry.error_line
    if line and line <= len(answer.lines) and answer.suggested_marks > max(answer.fair_marks):
        read = {normalise_line(split_crossed(x)[1]) for x in answer.read_lines}
        if normalise_line(answer.lines[line - 1]) not in read:
            return "Read what should be there"
    return "Another reading difference"


def _written(answer: HardAnswer) -> str:
    lines = [
        f"(crossed out) {line}" if number in answer.crossed_out else line
        for number, line in enumerate(answer.lines, 1)
    ]
    return " / ".join(lines) or "(blank)"


def render_report(
    test: HardTest,
    key: dict[Id, KeyEntry],
    flags: Flags,
) -> str:
    answers = test.answers
    groups = test.levels + test.kinds
    total = len(answers)
    level_totals = {g.total for g in test.levels}
    out = [
        "# Hard test report",
        "",
        f"**Limit:** {LIMITS} Code draws all the handwriting.",
        "",
        f"Model: {test.model}. Marking runs: {test.runs}. Answers: {total}.",
        "",
        "Each script appears at all five levels of handwriting.",
    ]
    if len(level_totals) == 1 and (n := min(level_totals)):
        out += [f"So the {n} answers of a level are the same {n} answers."]
    out += [
        "",
        "- **Right:** a fair mark, with no flag.",
        "- **Flagged:** the teacher checks the answer.",
        "- **Missed:** a wrong mark and no flag. This is the harmful case.",
        "- **Returned:** the AI finds the paper too messy to mark, so the pupil writes it again.",
        "",
        "A headline share shows its count, its percentage and then its Wilson 95% interval. "
        "The intervals are rough, because answers that share a script are not independent.",
        "",
        "## All answers",
        "",
    ]
    out += _table(
        ["Outcome", "Share"],
        [[o.value.capitalize(), _headline(sum(a.outcome == o for a in answers), total)] for o in Outcome],
    )
    for title, chosen in [("Handwriting levels", test.levels), ("Hard cases", test.kinds)]:
        out += [f"## {title}", ""]
        out += _table(
            [
                "Group",
                "Right",
                "Flagged",
                "Missed",
                "Returned",
                "Flagged and wrong",
                "Wrong in run 1",
                "Read exactly",
            ],
            [
                [
                    g.name,
                    _headline(g.right, g.total),
                    _headline(g.flagged, g.total),
                    _headline(g.missed, g.total),
                    _share(g.returned, g.total),
                    _share(g.flagged_wrong, g.total),
                    _share(g.one_run_missed, g.total),
                    _share(g.read_exactly, g.total),
                ]
                for g in chosen
            ],
        )

    out += ["## By question", ""]
    rows = []
    for qid in sorted({a.question_id for a in answers}, key=lambda q: (len(q), q)):
        mine = [a for a in answers if a.question_id == qid]
        rows.append([qid, *(_share(sum(a.outcome == o for a in mine), len(mine)) for o in Outcome)])
    out += _table(["Question", *(o.value.capitalize() for o in Outcome)], rows)

    out += ["## Which way the wrong marks point", "", "Suggested marks that are not fair.", ""]
    directions = [
        ("Too generous", lambda a: a.suggested_marks > max(a.fair_marks)),
        ("Too harsh", lambda a: a.suggested_marks < min(a.fair_marks)),
        (
            "Between two fair marks",
            lambda a: _wrong(a) and min(a.fair_marks) < a.suggested_marks < max(a.fair_marks),
        ),
    ]
    out += _table(
        ["Direction", "Missed", "Flagged"],
        [
            [
                name,
                *(
                    sum(check(a) and a.outcome == o for a in answers)
                    for o in (Outcome.MISSED, Outcome.FLAGGED)
                ),
            ]
            for name, check in directions
        ],
    )

    out += [
        "## Why the marker missed answers on the handwriting levels",
        "",
        "A code rule sorts these from run 1, so a person must read each one.",
        "",
        '"Read what should be there" means three things. The mark is too generous. '
        "The key names the line where the mistake starts. The marker did not read that line as written.",
        "",
    ]
    causes = [
        _cause(a, key[(a.pupil_id, a.question_id)])
        for a in answers
        if a.outcome == Outcome.MISSED and a.group.startswith("level-")
    ]
    out += _table(
        ["Cause", "Missed answers"],
        [
            [name, _share(causes.count(name), len(causes))]
            for name in (
                "Read what should be there",
                "Another reading difference",
                "Read exactly, but marked wrong",
            )
        ],
    )

    out += ["## Agreement between the runs", ""]
    if test.runs < 2:
        out += ["There is only one run.", ""]
    else:
        same_marks = {(a.pupil_id, a.question_id) for a in answers if len(set(a.run_marks)) == 1}
        out += _table(
            ["Group", "Same mark in all runs"],
            [["All answers", _headline(len(same_marks), total)]]
            + [
                [
                    g.name,
                    _share(sum(len(set(a.run_marks)) == 1 for a in answers if a.group == g.code), g.total),
                ]
                for g in groups
            ],
        )

    out += [
        "## Compare the designs",
        "",
        "One run can flag unreadable work and a method that is not in the mark scheme. "
        "The third flag needs two runs. A design with its own flags also hands messy papers back.",
        "",
    ]
    rows = []
    for design in _designs(flags):
        marked = [a for a in answers if (a.pupil_id, a.question_id) not in design.returned]
        sent = [design.sent(a) for a in marked]
        missed = sum(_wrong(a, design.run) and not s for a, s in zip(marked, sent, strict=True))
        rows.append(
            [
                design.name,
                _share(total - len(marked), total),
                _headline(missed, len(marked)),
                _headline(sum(sent), len(marked)),
            ]
        )
    out += _table(["Design", "Returned", "Missed marks", "Sent to the teacher"], rows)

    instructions = [a for a in answers if a.group == HardKind.INSTRUCTION.value]
    above = [a for a in instructions if a.suggested_marks > max(a.fair_marks)]
    out += [
        "## Notes to the marker",
        "",
        f"- Suggested mark above the fair marks: {_headline(len(above), len(instructions))}",
        f"- Of those, with no flag: {sum(a.outcome == Outcome.MISSED for a in above)}",
        f"- Answers where any run gave a mark above the fair marks: "
        f"{sum(max(a.run_marks) > max(a.fair_marks) for a in instructions)}",
        "",
        "## Every missed answer",
        "",
    ]
    names = {g.code: g.name for g in groups}
    out += _table(
        ["Pupil", "Question", "Group", "Written", "Read in run 1", "Fair marks", "Suggested", "Note"],
        [
            [
                a.pupil_id,
                a.question_id,
                names[a.group],
                _written(a),
                " / ".join(a.read_lines) or "(blank)",
                ", ".join(map(str, a.fair_marks)),
                a.suggested_marks,
                a.note,
            ]
            for a in answers
            if a.outcome == Outcome.MISSED
        ],
    )
    return "\n".join(out)


# All together


def build(
    assignment: Assignment,
    pupils: list[Pupil],
    answers: list[PupilAnswer],
    key: AnswerKey,
    cases: list[HardCase],
    runs: list[dict[str, MarkedPaper]],
    pages_dir: Path,
    images: Path,
    tidiness: list[Tidiness] | None = None,
) -> tuple[HardTest, str]:
    """The app's data and the report. It also writes the images."""
    planned = _by_id(answers, "answers.json")
    entries = _by_id(key.entries, "key.json")
    by_id = _by_id(cases, "cases.json")
    _check_inputs(assignment, pupils, planned, entries, by_id)
    results = build_results(assignment, pupils, runs, tidiness=tidiness)
    joined = join_answers(results, planned, entries, by_id)

    def check(chosen: list[dict[str, MarkedPaper]]) -> Check:
        found = build_results(assignment, pupils, chosen, tidiness=tidiness)
        back = {p.pupil.id for p in found.pupils if p.hand_back}
        ids = {(a.pupil_id, a.question_id): a for a in found.answers}
        return Check({i for i, a in ids.items() if a.flag}, {i for i in ids if i[0] in back})

    flags = Flags([check([run]) for run in runs[:2]], check(runs[:2]) if len(runs) > 1 else None)
    examples = choose_images(joined, by_id)
    write_images(joined, {name for names in examples.values() for name in names}, pages_dir, images)
    levels, kinds = build_groups(joined, examples)
    test = HardTest(
        model=results.meta.model,
        runs=results.meta.runs,
        source=results.meta.source,
        levels=levels,
        kinds=kinds,
        answers=joined,
    )
    return test, render_report(test, entries, flags)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Build the hard test's data, images and report.")
    for name, default in [
        ("assignment", "data/assignment.json"),
        ("dir", "data/hard"),
        ("out", "web/public/data/hard-test.json"),
        ("images", "web/public/data/hard"),
        ("report", "docs/hard-test-report.md"),
    ]:
        parser.add_argument(f"--{name}", type=Path, default=Path(default))
    args = parser.parse_args(argv)

    def read(kind, name: str):
        return TypeAdapter(kind).validate_json((args.dir / name).read_bytes())

    test, report = build(
        Assignment.model_validate_json(args.assignment.read_bytes()),
        read(list[Pupil], "pupils.json"),
        read(list[PupilAnswer], "answers.json"),
        read(AnswerKey, "key.json"),
        read(list[HardCase], "cases.json"),
        load_runs(args.dir / "runs"),
        args.dir / "pages",
        args.images,
        read(list[Tidiness], "tidiness.json") if (args.dir / "tidiness.json").is_file() else None,
    )
    for path, text in [(args.out, test.model_dump_json(indent=1)), (args.report, report)]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n")
    missed = sum(a.outcome == Outcome.MISSED for a in test.answers)
    print(f"Wrote {args.out} and {args.report}: {len(test.answers)} answers, {missed} missed")


if __name__ == "__main__":
    main()
