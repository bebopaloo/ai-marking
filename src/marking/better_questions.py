"""Tests if Claude can choose homework numbers so that the first wrong answer shows its cause.

`questions` makes the jobs of the writers. `check` runs Claude's own wrong rules on its numbers, and makes the
jobs of the next round. `names` saves the questions and makes the jobs of the readers. `readings` saves what
they predict, and `report` scores all of it. No AI judges another AI.
"""

from __future__ import annotations

import argparse
import random
import shutil
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import mean, median

from pydantic import BaseModel

from marking import rules_as_code
from marking.follow_up import SHAPES, SLIP, load, percent, stop_on, texts, values
from marking.name_or_ask import ANSWER, FILE, NAMING, START, VIEWS, same, write_job
from marking.rule_language import run
from marking.rules import BY_ID, Answer, Form, Numbers, draw, is_valid, pupil_answer, read, show, write
from marking.rules_as_code import USED, RuleList, exact_points, hidden_questions, limits, slip

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "better-questions"
SEED = 3701
WRITERS = 3
ROUNDS = 3
SLIPS = 2
DRAWS = 1000
READER_SIZE = 23
NORMAL, THINK, CHECKED, SEARCH = "normal", "Claude alone", "Claude and code", "code alone"
FOLDERS = {NORMAL: "normal", THINK: "think", CHECKED: "checked"}
GAIN = 0.05

TASK = """\
You write maths homework for a class of 13 and 14 year old pupils. The kinds of question are in
`questions.json` in this folder. For each kind, choose the numbers of one question. The words are fixed.
{how}
Each question must suit the class: a pupil works it out without a calculator.

Write `numbers.json` in this folder: one JSON list, in the order of the kinds. Each object has:
- `form`: the id of the kind of question.
- `numbers`: the numbers, with the same names as in `limits`. Write each as text, such as "−7" or "1.5". They
  must keep to `limits`.
"""
HOW = {
    NORMAL: "Choose the numbers as you normally do for homework.\n",
    THINK: """\
Read `SKILL.md` in this folder and follow it. The answer of a pupil must show the cause of a mistake.
""",
    CHECKED: """\
Read `SKILL.md` in this folder and follow it. The answer of a pupil must show the cause of a mistake.
For each kind, `wrong_rules` is the list to use, with the most common rule first. `code` says exactly what the
pupil works out. After this, code checks your numbers, and you can change them.
""",
    "again": """\
Read `SKILL.md` in this folder and follow it. The answer of a pupil must show the cause of a mistake.
For each kind, `wrong_rules` is the list to use, with the most common rule first. `code` says exactly what the
pupil works out. `tried` holds the numbers of earlier rounds. Code worked out the answer of each rule for
them, and `problems` says which rules hide or clash. If `problems` is empty in one of them, give those numbers
again. If not, choose better numbers. Sometimes it is not possible to separate all the rules.
""",
}


class Written(BaseModel):
    form: str
    numbers: dict[str, str]


class Item(BaseModel):
    """One wrong answer for a reader, and the causes that give it."""

    id: str
    arm: str
    form: str
    answer: list[str] | None
    causes: list[str]

    def wrote(self) -> Answer:
        return None if self.answer is None else tuple(Fraction(v) for v in self.answer)


class Reading(BaseModel):
    item: str
    cause: str
    predictions: list[str]


class Record(BaseModel):
    model: str
    hidden: dict[str, list[dict[str, str]]]
    corrected: int = 0
    tried: list[list[list[Written]]] = []  # For each writer with code: each round.
    questions: dict[str, list[list[Written]]] = {}  # For each way: each writer.
    items: list[Item] = []
    readings: list[Reading] = []


def claude_lists() -> dict[str, RuleList]:
    saved = rules_as_code.Record.model_validate_json((rules_as_code.DATA / "claude.json").read_bytes())
    return {x.form: x for x in saved.lists}


def our_answers(form: Form, asked: list[Numbers]) -> tuple[tuple, dict[str, tuple]]:
    """The correct answers to one or more questions, and the answers of each of our wrong rules."""
    correct = tuple(pupil_answer(form, SLIP, n) for n in asked)
    return correct, {r: tuple(pupil_answer(form, r, n) for n in asked) for r in form.wrong}


def list_answers(rules: RuleList, asked: list[Numbers]) -> tuple[tuple, dict[str, tuple]]:
    correct = tuple(run(rules.correct, n) for n in asked)
    return correct, {r.id: tuple(run(r.code, n) for n in asked) for r in rules.rules}


def shown(correct: tuple, answers: dict[str, tuple]) -> list[str]:
    """The rules that show: the answers are not all correct, not blank, and no other rule gives them."""
    given = list(answers.values())
    return [r for r, a in answers.items() if a != correct and None not in a and given.count(a) == 1]


def problems(form: Form, rules: RuleList, numbers: Numbers) -> list[str]:
    """What code tells Claude about its numbers."""
    correct, answers = list_answers(rules, [numbers])
    groups: dict[tuple, list[str]] = defaultdict(list)
    for rule, answer in answers.items():
        groups[answer].append(rule)
    found = []
    for answer, names in groups.items():
        text = "no answer" if answer == (None,) else show(form, answer[0])
        if answer == correct:
            found.append(f"{' and '.join(names)} give the correct answer, {text}: the mistake hides")
        elif answer == (None,):
            found.append(f"{' and '.join(names)} give no answer")
        elif len(names) > 1:
            found.append(f"{' and '.join(names)} clash: all give {text}")
    return found


def list_score(rules: RuleList, asked: list[Numbers]) -> int:
    return len(shown(*list_answers(rules, asked)))


def search(form: Form, rules: RuleList, size: int, seed: str) -> list[Numbers]:
    rng = random.Random(seed)
    return max(
        ([draw(form, rng) for _ in range(size)] for _ in range(300)),
        key=lambda asked: list_score(rules, asked),
    )


def kinds_view(lists: dict[str, RuleList] | None, tried: list[list[Written]]) -> list[dict]:
    view = []
    for form in USED:
        shown_kind = {"form": form.id, "question": form.text.replace("_}", "}"), "limits": limits(form)}
        if lists:
            rules = lists[form.id]
            shown_kind["correct"] = rules.correct
            shown_kind["wrong_rules"] = [{"id": r.id, "rule": r.rule, "code": r.code} for r in rules.rules]
        if tried:
            shown_kind["tried"] = [
                {"numbers": w.numbers, "problems": problems(form, lists[form.id], values(w.numbers))}
                for attempt in tried
                for w in attempt
                if w.form == form.id
            ]
        view.append(shown_kind)
    return view


def writer_job(job: Path, how: str, view: list[dict], skill: bool) -> None:
    write_job(job, view, TASK.format(how=HOW[how]), end=WRITER_END)
    (job / "pupils.json").rename(job / "questions.json")
    if skill:
        shutil.copy(ROOT / "skills" / "choose-numbers" / "SKILL.md", job / "SKILL.md")


WRITER_END = """\

Use only the Read and Write tools: no scripts and no other files. Work the sums out yourself.
Reply with one line when all are done.
"""


def question_jobs(jobs: Path) -> None:
    for arm, folder in FOLDERS.items():
        lists = claude_lists() if arm == CHECKED else None
        for i in range(1, WRITERS + 1):
            writer_job(jobs / f"{folder}-{i}", arm, kinds_view(lists, []), arm != NORMAL)


def written_faults(name: str, written: list[Written]) -> list[str]:
    if [w.form for w in written] != [f.id for f in USED]:
        return [f"{name}: the kinds do not match"]
    faults = []
    for w in written:
        try:
            if not is_valid(BY_ID[w.form], values(w.numbers)):
                faults.append(f"{name} {w.form}: outside the limits: {w.numbers}")
        except (ValueError, TypeError) as error:
            faults.append(f"{name} {w.form}: {error}")
    return faults


def collect(jobs: Path, folder: str) -> list[list[Written]]:
    found, faults = [], []
    for i in range(1, WRITERS + 1):
        written = load(list[Written], jobs / f"{folder}-{i}" / "numbers.json")
        faults += written_faults(f"{folder}-{i}", written)
        found.append(written)
    stop_on(faults)
    return found


def best_attempt(tried: list[list[Written]], lists: dict[str, RuleList]) -> list[Written]:
    """For each kind, the first attempt with the highest score on Claude's own list."""
    return [
        max(attempts, key=lambda w: list_score(lists[w.form], [values(w.numbers)]))
        for attempts in zip(*tried, strict=True)
    ]


def reader_items(record: Record) -> list[Item]:
    """One pupil for each of our rules and two with a slip, on one question of each kind for each way."""
    items = []
    for arm in (NORMAL, CHECKED):
        for n, form in enumerate(USED):
            numbers = chosen_question(record, arm, n)
            correct = pupil_answer(form, SLIP, numbers)
            rng = random.Random(f"{SEED}-{form.id}")
            groups: dict[Answer, list[str]] = defaultdict(list)
            for rule in form.wrong:
                groups[pupil_answer(form, rule, numbers)].append(rule)
            groups.pop(correct, None)
            for _ in range(SLIPS):
                groups[slip(form, correct, rng)].append(SLIP)
            for answer, causes in groups.items():
                wrote = None if answer is None else [str(v) for v in answer]
                items.append(Item(id="", arm=arm, form=form.id, answer=wrote, causes=causes))
    random.Random(SEED).shuffle(items)
    return [i.model_copy(update={"id": f"i{n:03}"}) for n, i in enumerate(items, 1)]


def chosen_question(record: Record, arm: str, kind: int) -> Numbers:
    """The writers take turns: each one gives the question for every third kind."""
    return values(record.questions[arm][kind % WRITERS][kind].numbers)


def reader_jobs(record: Record, jobs: Path) -> None:
    sets = -(-len(record.items) // READER_SIZE)
    place = {f.id: n for n, f in enumerate(USED)}
    for i in range(sets):
        view = []
        for item in record.items[i::sets]:
            form = BY_ID[item.form]
            view.append(
                {
                    "item": item.id,
                    "question": write(form, chosen_question(record, item.arm, place[item.form])),
                    "pupil_answer": show(form, item.wrote()),
                    "new_questions": [write(form, values(h)) for h in record.hidden[item.form]],
                    "answer_form": SHAPES[form.shape],
                }
            )
        write_job(jobs / f"reader-{i + 1:02}", view, START.format(view=VIEWS[ANSWER]) + READ_TASK)


READ_TASK = (
    "\nFor each pupil, name the most likely cause.\n"
    + FILE.format(file="causes.json")
    + "- `item`: the id of the item.\n"
    + NAMING
)


def reading_faults(record: Record) -> list[str]:
    forms = {i.id: BY_ID[i.form] for i in record.items}
    if sorted(r.item for r in record.readings) != sorted(forms):
        return ["the items do not match"]
    faults = []
    for r in record.readings:
        try:
            [read(forms[r.item], p) for p in r.predictions]
        except (ValueError, ZeroDivisionError) as error:
            faults.append(f"{r.item}: {error}")
        if len(r.predictions) != len(record.hidden[forms[r.item].id]):
            faults.append(f"{r.item}: {len(r.predictions)} predictions")
    return faults


class Score(BaseModel):
    """For one way and one kind of question: the share of our rules in each group."""

    shows: float
    hides: float


def scores_of(form: Form, sets: list[list[Numbers]]) -> Score:
    shows, hides = [], []
    for asked in sets:
        correct, answers = our_answers(form, asked)
        shows.append(len(shown(correct, answers)) / len(answers))
        hides.append(sum(a == correct for a in answers.values()) / len(answers))
    return Score(shows=mean(shows), hides=mean(hides))


def all_scores(record: Record, lists: dict[str, RuleList]) -> dict[str, dict[str, Score]]:
    """For each way to choose one question, or a pair: the score of each kind."""
    found: dict[str, dict[str, Score]] = defaultdict(dict)
    for n, form in enumerate(USED):
        for arm, writers in record.questions.items():
            asked = [values(w[n].numbers) for w in writers]
            found[arm][form.id] = scores_of(form, [[a] for a in asked])
            if arm == NORMAL:
                found["pair, normal"][form.id] = scores_of(form, [list(p) for p in combinations(asked, 2)])
        for name, size in ((SEARCH, 1), ("pair, code alone", 2)):
            sets = [
                search(form, lists[form.id], size, f"{SEED}-{form.id}-{size}-{i}") for i in range(WRITERS)
            ]
            found[name][form.id] = scores_of(form, sets)
        rng = random.Random(f"{SEED}-{form.id}-random")
        found["normal numbers drawn by code"][form.id] = scores_of(
            form, [[draw(form, rng)] for _ in range(DRAWS)]
        )
    return found


def total(scores: dict[str, Score], part: str = "shows", kinds: list[str] | None = None) -> float:
    kinds = kinds or [f.id for f in USED]
    weights = [len(BY_ID[k].wrong) for k in kinds]
    return sum(w * getattr(scores[k], part) for w, k in zip(weights, kinds, strict=True)) / sum(weights)


def gain(scores: dict[str, dict[str, Score]], arm: str) -> tuple[float, tuple[float, float]]:
    """How much better than normal, with a 95% interval from drawing whole kinds again."""

    def value(kinds: list[str]) -> float:
        return total(scores[arm], kinds=kinds) - total(scores[NORMAL], kinds=kinds)

    kinds, rng = [f.id for f in USED], random.Random(SEED)
    again = sorted(value(rng.choices(kinds, k=len(kinds))) for _ in range(4000))
    return value(kinds), (again[100], again[3899])


def named(record: Record, arm: str) -> dict[str, tuple[int, int, int]]:
    """For each kind: the pupils, the causes that Claude found at once, and the mistakes that nobody sees."""
    readings, found = {r.item: r for r in record.readings}, {}
    for form in USED:
        right = seen = 0
        for item in [i for i in record.items if (i.arm, i.form) == (arm, form.id)]:
            said = [read(form, p) for p in readings[item.id].predictions]
            for cause in item.causes:
                true = [pupil_answer(form, cause, values(h)) for h in record.hidden[form.id]]
                seen += 1
                right += all(map(same, said, true))
        pupils = len(form.wrong) + SLIPS
        found[form.id] = (pupils, right, pupils - seen)
    return found


def largest(record: Record, arm: str) -> float:
    """The largest number in a question: the middle value over all questions of one way."""
    return median(
        max(abs(v) for v in values(w.numbers).values()) for writer in record.questions[arm] for w in writer
    )


def later_checks(record: Record, lists: dict[str, RuleList]) -> list[str]:
    """Checks that the plan did not name before the run."""
    before, after = named(record, NORMAL), named(record, CHECKED)
    kinds, rng = [f.id for f in USED], random.Random(SEED)

    def more_found(chosen: list[str]) -> float:
        return sum(after[k][1] - before[k][1] for k in chosen) / sum(before[k][0] for k in chosen)

    again = sorted(more_found(rng.choices(kinds, k=len(kinds))) for _ in range(4000))
    moved = sum(
        w.numbers != tried[0][n].numbers
        for tried in record.tried
        for later in tried[1:]
        for n, w in enumerate(later)
    )
    rows, sums = [], [0.0] * 5
    for n, form in enumerate(USED):
        rules = lists[form.id]
        row = [
            float(mean(list_score(rules, [values(w[n].numbers)]) for w in record.questions[arm]))
            for arm in (NORMAL, THINK, CHECKED)
        ]
        draws = random.Random(f"{SEED}-{form.id}-best")
        row.append(float(max(list_score(rules, [draw(form, draws)]) for _ in range(DRAWS))))
        row.insert(0, float(len(rules.rules)))
        sums = [a + b for a, b in zip(sums, row, strict=True)]
        rows.append(f"| {form.id} | " + " | ".join(f"{v:.3g}" for v in row) + " |")
    return [
        "## Checks added after the run",
        "",
        f"- Causes that Claude names at once, Claude and code against normal: "
        f"{exact_points(more_found(kinds), (again[100], again[3899]))}.",
        f"- Numbers that a writer changed after code showed the clashes: {moved} questions.",
        "",
        "How many rules of Claude's own list show with one question (mean of three writers)?",
        f"The last column is the best of {DRAWS} questions that code draws.",
        "",
        f"| Kind | Rules in the list | {NORMAL} | {THINK} | {CHECKED} | best drawn |",
        "|---|---|---|---|---|---|",
        *rows,
        "| all | " + " | ".join([f"{sums[0]:g}", *(percent(v / sums[0]) for v in sums[1:])]) + " |",
        "",
    ]


def render(record: Record) -> str:
    lists = claude_lists()
    scores = all_scores(record, lists)
    value, (low, high) = gain(scores, CHECKED)
    singles = ["normal numbers drawn by code", NORMAL, THINK, CHECKED, SEARCH]
    pairs = ["pair, normal", "pair, code alone"]

    def row(arm: str) -> str:
        size = f"{float(largest(record, arm)):g}" if arm in record.questions else ""
        s = total(scores[arm]), total(scores[arm], "hides")
        return f"| {arm} | {percent(s[0])} | {percent(1 - s[0] - s[1])} | {percent(s[1])} | {size} |"

    kinds = [
        f"| {f.id} | {len(f.wrong)} | "
        + " | ".join(percent(scores[a][f.id].shows) for a in (NORMAL, THINK, CHECKED, SEARCH))
        + " |"
        for f in USED
    ]
    naming = []
    for arm in (NORMAL, CHECKED):
        sums = [sum(v) for v in zip(*named(record, arm).values(), strict=True)]
        pupils, right, hides = sums
        false = pupils - right - hides
        naming.append(f"| {arm} | {pupils} | {right} ({percent(right / pupils)}) | {false} | {hides} |")
    passed = value >= GAIN and low > 0
    return "\n".join(
        [
            "# Report on better homework questions",
            "",
            f"Made by `python -m marking.better_questions report`. {record.model} chose the numbers and "
            "named the causes.",
            f"{len(USED)} kinds of maths question, with {WRITERS} questions of each kind for each way.",
            "Code works out the answer of each of our wrong rules. A cause shows if the answer is not "
            "correct, and no other rule gives it.",
            "",
            f"**Pass rule:** Claude and code {'passes' if passed else 'does not pass'}. Against "
            f"normal questions, the gain is {exact_points(value, (low, high))}.",
            "",
            "| Numbers chosen by | Cause shows | Clash or no answer | Mistake hides | Largest number |",
            "|---|---|---|---|---|",
            *map(row, singles + pairs),
            "",
            "The largest number is the middle value over the 39 questions.",
            f"Questions outside the limits that a writer had to correct: {record.corrected}.",
            "",
            "## Each kind of question: the share of our rules that show",
            "",
            f"| Kind | Our rules | {NORMAL} | {THINK} | {CHECKED} | {SEARCH} |",
            "|---|---|---|---|---|---|",
            *kinds,
            "",
            "## Claude names the cause at once",
            "",
            "One question of each kind. The pupils have each of our rules once, and two have a slip.",
            "",
            "| Questions | Pupils | Cause found | False name | Mistake hides |",
            "|---|---|---|---|---|",
            *naming,
            "",
            *later_checks(record, lists),
        ]
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["questions", "check", "names", "readings", "report"])
    parser.add_argument("--jobs", type=Path)
    parser.add_argument("--new-jobs", type=Path)
    parser.add_argument("--corrected", type=int, default=0, help="questions that a writer had to correct")
    parser.add_argument("--model", default="claude-sonnet-5-6")
    args = parser.parse_args(argv)
    file, lists = DATA / "claude.json", claude_lists()
    if args.step == "questions":
        hidden = {
            f.id: [texts(n) for n in hidden_questions(f, random.Random(f"{SEED}-{f.id}-h"))] for f in USED
        }
        record = Record(model=args.model, hidden=hidden)
        question_jobs(args.jobs)
    else:
        record = Record.model_validate_json(file.read_bytes())
    if args.step == "check":
        record.corrected += args.corrected
        if not record.tried:
            record.questions = {arm: collect(args.jobs, FOLDERS[arm]) for arm in (NORMAL, THINK)}
            record.tried = [[] for _ in range(WRITERS)]
        for tried, written in zip(record.tried, collect(args.jobs, FOLDERS[CHECKED]), strict=True):
            tried.append(written)
        if len(record.tried[0]) < ROUNDS:
            for i, tried in enumerate(record.tried, 1):
                writer_job(args.new_jobs / f"checked-{i}", "again", kinds_view(lists, tried), True)
    elif args.step == "names":
        record.questions[CHECKED] = [best_attempt(tried, lists) for tried in record.tried]
        record.items = reader_items(record)
        reader_jobs(record, args.new_jobs)
    elif args.step == "readings":
        jobs = sorted(args.jobs.glob("reader-*"))
        record.readings = [r for job in jobs for r in load(list[Reading], job / "causes.json")]
        stop_on(reading_faults(record))
    elif args.step == "report":
        report = render(record)
        (ROOT / "docs" / "better-questions-report.md").write_text(report, encoding="utf-8")
        print(report)
        return
    DATA.mkdir(parents=True, exist_ok=True)
    file.write_text(record.model_dump_json(indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
