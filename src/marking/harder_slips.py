"""Tests if careless pupils who make two or three slips break the rule about two wrong answers.

`trial` makes one job for the player with kinds of question that do not count, and `trial-report` checks it.
`pupils` makes the jobs of the players, `answers` saves their work and makes the jobs of the Haiku and Opus
readers, `readings` saves what they say, and `report` scores the rules. Code decides. No AI judges another AI.

The first readers could see hints about the test. So `blind` makes the same jobs again for readers that receive
no hints and that can only read, and `blind-readings` saves what they say. Only these readings count.
"""

from __future__ import annotations

import argparse
import random
from collections import Counter
from pathlib import Path

from pydantic import BaseModel

from marking.better_questions import claude_lists, list_answers, our_answers
from marking.claude_pupils import (
    ACTOR_TASK,
    ANSWERS,
    CLAUDE,
    HOMEWORK,
    READER_SIZE,
    READER_TASK,
    VIEWS,
    Item,
    Pupil,
    Record,
    agree,
    asked_of,
    collect_work,
    equal,
    marked,
    reader_view,
    trial_record,
    understood,
    wrong_answers,
)
from marking.follow_up import SHAPES, SLIP, load, percent, stop_on
from marking.name_or_ask import FILE, write_job
from marking.rules import BY_ID, Form, write
from marking.rules_as_code import USED, exact_points
from marking.two_answers import FALSE_LIMIT, LOSS_LIMIT, share
from marking.vote import change, mean, pupils_of, shown

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "harder-slips"
SEED = 4201
ACTORS = 4
EACH = 2  # Pupils with two slips for each kind of question, and the same number with three.
NEW = "mark-42"
HAIKU, OPUS = "Haiku", "Opus"
MODELS = {HAIKU: "claude-haiku-5-5", OPUS: "claude-opus-5-6"}
ALONE, RULED, PROVED = "alone", "with the rule of two", "with the proof rule"
WAYS = (ALONE, RULED, PROVED)
SLIPS = {"two slips": 2, "three slips": 3}
CHARACTER = (
    "This pupil knows the correct method and uses it, but works much too fast. In the first three questions, "
    "the pupil makes a slip in {places}, so {count} are wrong. In the last three questions, a slip is "
    "possible. A slip is one that a real pupil of this age makes in a hurry. If you ask the pupil to check, "
    "the pupil finds it."
)
PLACES = {
    2: ("exactly two of them. You decide which two", "two answers"),
    3: ("each one", "all three answers"),
}
READER_FILE = (
    FILE.format(file="causes.json")
    + """\
- `item`: the id of the item.
- `choice`: "idea" if you name a wrong idea, or "slips" if you name only slips.
- `cause`: one short sentence that says what the pupil does.
- `homework_answers`: a list of three texts, the exact answers that this cause gives to the three homework
  questions, in order. If you name a wrong idea, give the answers of a pupil who uses this idea in all three
  questions, also where the real pupil wrote something else. If you name slips, give the correct answers.
- `predictions`: a list of three texts, the exact answers to `new_questions`, in order. If you name a wrong
  idea, give the answers of a pupil who uses this idea in all three questions. If you name slips, give the
  correct answers.

For the last two fields, follow `answer_form`. If a number does not come out exactly, write a fraction such as
"15/7", or round it to 1 decimal place.
"""
)
WRITE_LIST = "Write `causes.json` in this folder: one JSON list"
GIVE_LIST = "Your answer is only one JSON list, with no other text: one object for each item"
BLIND_END = """
Judge each pupil only from their own item. Use only the Read tool, and read no other files. Work the sums out
yourself.
"""
STEPS = ["trial", "trial-report", "pupils", "answers", "readings", "blind", "blind-readings", "report"]


class Seat(BaseModel):
    """One pupil in the set of one reader."""

    id: str
    model: str
    test: str
    pupil: str
    set: int


class Said(BaseModel):
    item: str
    choice: str
    cause: str
    homework_answers: list[str]
    predictions: list[str]


class Trial(BaseModel):
    player: str
    corrected: int = 0
    record: Record
    seats: list[Seat] = []
    said: list[Said] = []  # The readers without hints.
    hinted: list[Said] = []  # The first readers, who could see hints about the test.


def careless_pupils(forms: list[Form], seed: str) -> list[Pupil]:
    pupils = [
        Pupil(id="", form=f.id, cause=SLIP, character=name, player=CLAUDE)
        for f in forms
        for name in SLIPS
        for _ in range(EACH)
    ]
    random.Random(seed).shuffle(pupils)
    return [p.model_copy(update={"id": f"s{n:03}"}) for n, p in enumerate(pupils, 1)]


def new_trial(model: str) -> Trial:
    """The new pupils get the questions of mark-39."""
    old = pupils_of("mark-39")
    pupils = careless_pupils(USED, str(SEED))
    return Trial(
        player=model, record=Record(model=model, homework=old.homework, later=old.later, pupils=pupils)
    )


def first_trial(model: str) -> Record:
    record = trial_record(model)
    record.pupils = careless_pupils([BY_ID[f] for f in sorted(record.homework)], f"{SEED}-trial")
    return record


def player_view(record: Record, pupil: Pupil) -> dict:
    places, count = PLACES[SLIPS[pupil.character]]
    return {
        "pupil": pupil.id,
        "idea": "The pupil knows the correct method.",
        "character": CHARACTER.format(places=places, count=count),
        "questions": [write(BY_ID[pupil.form], n) for n in asked_of(record, pupil.form)],
        "answer_form": SHAPES[BY_ID[pupil.form].shape],
    }


def player_jobs(record: Record, jobs: Path, count: int) -> None:
    for i in range(count):
        views = [player_view(record, p) for p in record.pupils[i::count]]
        write_job(jobs / f"actor-{i + 1}", views, ACTOR_TASK, end="")


def record_of(trial: Trial, test: str) -> Record:
    return trial.record if test == NEW else pupils_of(test)


def all_pupils(trial: Trial) -> list[tuple[str, Pupil]]:
    """The new pupils, the pupils with a wrong idea, and the pupils of mark-38 with one slip."""
    old = [("mark-38", p) for p in shown(pupils_of("mark-38"))]
    old += [("mark-39", p) for p in shown(pupils_of("mark-39")) if p.cause != SLIP]
    return [(NEW, p) for p in shown(trial.record)] + old


def make_seats(trial: Trial) -> list[Seat]:
    seats, first = [], 0
    for model in MODELS:
        pupils = [(test, p.id) for test, p in all_pupils(trial)]
        random.Random(f"{SEED}-{model}").shuffle(pupils)
        sets = -(-len(pupils) // READER_SIZE)
        for n, (test, pupil) in enumerate(pupils):
            seats.append(Seat(id="", model=model, test=test, pupil=pupil, set=first + n % sets + 1))
        first += sets
    seats.sort(key=lambda s: s.set)
    return [s.model_copy(update={"id": f"i{n:03}"}) for n, s in enumerate(seats, 1)]


def reader_jobs(trial: Trial, jobs: Path, blind: bool = False) -> None:
    """A blind reader can only read, so it gives the list as its answer. Its folder has a neutral name."""
    task = READER_TASK.format(view=VIEWS[ANSWERS]) + READER_FILE
    if blind:
        assert task.count(WRITE_LIST) == 1
        task = task.replace(WRITE_LIST, GIVE_LIST)
    for number in sorted({s.set for s in trial.seats}):
        here = [s for s in trial.seats if s.set == number]
        views = [
            reader_view(record_of(trial, s.test), Item(id=s.id, pupil=s.pupil, view=ANSWERS)) for s in here
        ]
        if blind:
            write_job(jobs / f"{number:02}", views, task, end=BLIND_END)
        else:
            write_job(jobs / here[0].model.lower() / f"answers-{number:02}", views, task)


def pupil_of(trial: Trial, test: str, pupil: str) -> Pupil:
    return next(p for p in record_of(trial, test).pupils if p.id == pupil)


def faults_of(trial: Trial) -> list[str]:
    forms = {s.id: BY_ID[pupil_of(trial, s.test, s.pupil).form] for s in trial.seats}
    if sorted(s.item for s in trial.said) != sorted(forms):
        return ["the items do not match"]
    faults = []
    for said in trial.said:
        if said.choice not in ("idea", "slips"):
            faults.append(f"{said.item}: choice {said.choice!r}")
        for name in ("homework_answers", "predictions"):
            answers = getattr(said, name)
            if len(answers) != HOMEWORK:
                faults.append(f"{said.item}: {len(answers)} {name}")
            for text in answers:
                try:
                    understood(forms[said.item], text)
                except (ValueError, ZeroDivisionError) as error:
                    faults.append(f"{said.item}: {error}")
    return faults


def with_hints(trial: Trial) -> Trial:
    """The same test, with the readings of the first readers."""
    return trial.model_copy(update={"said": trial.hinted})


class Case(BaseModel):
    """What one model says about one pupil."""

    model: str
    test: str
    pupil: str
    careless: bool
    wrong: int
    idea: bool  # The reader chooses "idea".
    correct_predictions: bool  # The three predictions are those of the correct method.
    true: bool  # The three predictions are those of the true cause.
    explains: int  # The wrong answers of the pupil that the named cause gives exactly.
    cause: str

    def named(self, way: str) -> bool:
        """Is there still an idea after this rule?"""
        enough = {ALONE: True, RULED: self.wrong >= 2, PROVED: self.explains >= 2}
        return self.idea and enough[way]


def cases_of(trial: Trial) -> list[Case]:
    said = {s.item: s for s in trial.said}
    cases = []
    for seat in sorted(trial.seats, key=lambda s: (s.model, s.test, s.pupil)):
        record, reading = record_of(trial, seat.test), said[seat.id]
        pupil = pupil_of(trial, seat.test, seat.pupil)
        form, work = BY_ID[pupil.form], marked(record, pupil)
        right = agree(form, work.answers, work.correct)[:HOMEWORK]
        given = [understood(form, t) for t in reading.homework_answers]
        fits = agree(form, given, work.answers[:HOMEWORK])
        predictions = [understood(form, t) for t in reading.predictions]
        cases.append(
            Case(
                model=seat.model,
                test=seat.test,
                pupil=seat.pupil,
                careless=pupil.cause == SLIP,
                wrong=wrong_answers(record, pupil),
                idea=reading.choice == "idea",
                correct_predictions=all(agree(form, predictions, work.correct[HOMEWORK:])),
                true=all(agree(form, predictions, work.rule[HOMEWORK:])),
                explains=sum(f and not r for f, r in zip(fits, right, strict=True)),
                cause=reading.cause,
            )
        )
    return cases


def like_an_idea(record: Record, pupil: Pupil) -> int:
    """The largest number of wrong homework answers that one known idea gives exactly."""
    form, asked = BY_ID[pupil.form], asked_of(record, pupil.form)[:HOMEWORK]
    work = marked(record, pupil)
    right = agree(form, work.answers, work.correct)[:HOMEWORK]
    known = [*our_answers(form, asked)[1].values(), *list_answers(claude_lists()[form.id], asked)[1].values()]
    return max(
        sum(a[i] is not None and equal(form, a[i], work.answers[i]) for i in range(HOMEWORK) if not right[i])
        for a in known
    )


class Scores:
    def __init__(self, trial: Trial):
        self.trial, self.cases = trial, cases_of(trial)
        self.fit = {p.id: like_an_idea(trial.record, p) for p in shown(trial.record)}

    def pick(self, model: str, careless: bool, wrong: tuple[int, ...] = (1, 2, 3)) -> list[Case]:
        return [c for c in self.cases if (c.model, c.careless) == (model, careless) and c.wrong in wrong]

    def false(self, model: str, way: str, wrong: tuple[int, ...] = (2, 3)) -> list[bool]:
        return [c.named(way) for c in self.pick(model, True, wrong)]

    def ideas(self, model: str, way: str) -> list[bool]:
        return [c.named(way) and c.true for c in self.pick(model, False)]

    def low(self, model: str, way: str) -> bool:
        return mean([float(f) for f in self.false(model, way)]) <= FALSE_LIMIT

    def small_loss(self) -> bool:
        before, after = self.ideas(OPUS, ALONE), self.ideas(OPUS, PROVED)
        return (sum(before) - sum(after)) / len(before) <= LOSS_LIMIT


def moved(after: list[bool], before: list[bool]) -> str:
    return exact_points(*change([float(a) for a in after], [float(b) for b in before]))


def score_rows(scores: Scores) -> list[str]:
    rows = []
    for model in MODELS:
        for way in WAYS:
            cells = [
                share(scores.false(model, way)),
                share(scores.false(model, way, (1,))),
                share(scores.ideas(model, way)),
            ]
            rows.append(f"| {model} {way} | " + " | ".join(cells) + " |")
    return rows


def change_rows(scores: Scores) -> list[str]:
    pairs = [((m, PROVED), (m, way)) for m in MODELS for way in (ALONE, RULED)]
    pairs += [((HAIKU, way), (OPUS, way)) for way in WAYS]
    return [
        f"| {' '.join(a)}, against {' '.join(b)} | {moved(scores.false(*a), scores.false(*b))} | "
        f"{moved(scores.ideas(*a), scores.ideas(*b))} |"
        for a, b in pairs
    ]


def hint_rows(blind: Scores, hinted: Scores) -> list[str]:
    """What the hints change: with hints, minus without hints."""
    rows = []
    for model in MODELS:
        for way in WAYS:
            false, ideas = hinted.false(model, way), hinted.ideas(model, way)
            cells = [
                share(false),
                moved(false, blind.false(model, way)),
                share(ideas),
                moved(ideas, blind.ideas(model, way)),
            ]
            rows.append(f"| {model} {way} | " + " | ".join(cells) + " |")
    return rows


def group_rows(scores: Scores) -> list[str]:
    """The careless pupils with two or three wrong answers, in groups."""
    groups = {
        "two wrong answers": lambda c: c.wrong == 2,
        "three wrong answers": lambda c: c.wrong == 3,
        "two or more fit one known idea": lambda c: scores.fit.get(c.pupil, 0) >= 2,
        "the others": lambda c: scores.fit.get(c.pupil, 0) < 2,
    }
    rows = []
    for name, inside in groups.items():
        cells = []
        for model in MODELS:
            here = [c for c in scores.pick(model, True, (2, 3)) if inside(c)]
            cells += [share([c.named(w) for c in here]) if here else "—" for w in (ALONE, PROVED)]
        rows.append(f"| {name} | " + " | ".join(cells) + " |")
    return rows


def false_rows(scores: Scores) -> list[str]:
    """Each harder pupil with a false idea, so that a person can judge it."""
    record, rows = scores.trial.record, []
    for pupil in shown(record):
        here = [c for c in scores.cases if (c.test, c.pupil) == (NEW, pupil.id) and c.idea]
        if not here or wrong_answers(record, pupil) < 2:
            continue
        form = BY_ID[pupil.form]
        work = marked(record, pupil)
        right = agree(form, work.answers, work.correct)[:HOMEWORK]
        wrong = "; ".join(
            f"{write(form, n)} → {w.answer or '(left blank)'}"
            for n, w, r in zip(asked_of(record, pupil.form), pupil.work, right, strict=False)
            if not r
        )
        for c in here:
            kept = "yes" if c.named(PROVED) else "no"
            rows.append(f"| {c.model} | {wrong} | {c.cause} | {c.explains} | {kept} |")
    return rows


def play_lines(record: Record) -> list[str]:
    lines = []
    for name in SLIPS:
        pupils = [p for p in record.pupils if p.character == name]
        counts = Counter(wrong_answers(record, p) for p in pupils)
        later = [
            hit
            for p in pupils
            for hit in agree(BY_ID[p.form], marked(record, p).answers, marked(record, p).correct)[HOMEWORK:]
        ]
        cells = " | ".join(str(counts[n]) for n in range(HOMEWORK + 1))
        lines.append(f"| {name} | {len(pupils)} | {cells} | {percent(sum(later) / len(later))} |")
    return lines


PLAY = [
    "| Pupils | Number | None wrong | One | Two | Three | Later answers correct |",
    "|---|---|---|---|---|---|---|",
]


def render(trial: Trial) -> str:
    scores = Scores(trial)

    def said(ok: bool) -> str:
        return "yes" if ok else "no"

    odd = [c for c in scores.cases if c.careless and c.idea and c.correct_predictions]
    return "\n".join(
        [
            "# Report on harder slips",
            "",
            f"Made by `python -m marking.harder_slips report`. {trial.player} played "
            f"{len(trial.record.pupils)} new careless pupils with two or three slips.",
            f"{' and '.join(MODELS.values())} read them, together with the pupils of mark-38 and mark-39 "
            "with a wrong idea, and the pupils of mark-38 with one slip.",
            "",
            f"**The rule of two holds for harder slips (Opus):** {said(scores.low(OPUS, RULED))}.",
            f"**Haiku is careful enough alone:** {said(scores.low(HAIKU, ALONE))}.",
            f"**The proof rule works (Opus):** {said(scores.low(OPUS, PROVED) and scores.small_loss())}. "
            f"Few false ideas: {said(scores.low(OPUS, PROVED))}. Small loss: {said(scores.small_loss())}.",
            f"The limits are {percent(FALSE_LIMIT)} false ideas and a loss of {100 * LOSS_LIMIT:.0f} points.",
            "",
            "| Way to decide | False ideas, two or three wrong | False ideas, one wrong | Ideas found |",
            "|---|---|---|---|",
            *score_rows(scores),
            "",
            "- Rule of two: an idea needs at least two wrong answers.",
            "- Proof rule: the idea must give exactly the pupil's answer for at least two wrong answers.",
            "",
            "## The changes",
            "",
            "False ideas are for the careless pupils with two or three wrong answers.",
            "",
            "| Change | False ideas | Ideas found |",
            "|---|---|---|",
            *change_rows(scores),
            "",
            "## The first run, with hints",
            "",
            "The first readers could see hints about the test, so their readings do not count. A plus sign means "
            "that the number is larger with hints.",
            "",
            "| Way to decide | False ideas | Change by the hints | Ideas found | Change by the hints |",
            "|---|---|---|---|---|",
            *hint_rows(scores, Scores(with_hints(trial))),
            "",
            "## False ideas in each group of harder slips",
            "",
            "| Group | Haiku alone | Haiku, proof rule | Opus alone | Opus, proof rule |",
            "|---|---|---|---|---|",
            *group_rows(scores),
            "",
            "## Each false idea",
            "",
            "| Model | The wrong answers | The cause that it names | Explains | Kept by the proof rule |",
            "|---|---|---|---|---|",
            *false_rows(scores),
            "",
            f"False ideas with three correct predictions, which the old score did not count: {len(odd)}.",
            "",
            "## How the new pupils play",
            "",
            *PLAY,
            *play_lines(trial.record),
            "",
            f"Work that an agent had to correct: {trial.corrected}.",
            "",
        ]
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=STEPS)
    parser.add_argument("--jobs", type=Path)
    parser.add_argument("--new-jobs", type=Path)
    parser.add_argument("--corrected", type=int, default=0, help="work that an agent had to correct")
    parser.add_argument("--model", default="claude-sonnet-5-6")
    args = parser.parse_args(argv)
    if args.step in ("trial", "trial-report"):
        record = first_trial(args.model)
        if args.step == "trial":
            player_jobs(record, args.jobs, 1)
        else:
            collect_work(record, args.jobs)
            print("\n".join([*PLAY, *play_lines(record)]))
        return
    file = DATA / "claude.json"
    if args.step == "pupils":
        trial = new_trial(args.model)
        player_jobs(trial.record, args.jobs, ACTORS)
    else:
        trial = Trial.model_validate_json(file.read_bytes())
        trial.corrected += args.corrected
    if args.step == "answers":
        collect_work(trial.record, args.jobs)
        trial.seats = make_seats(trial)
        reader_jobs(trial, args.new_jobs)
        print("\n".join([*PLAY, *play_lines(trial.record)]))
    elif args.step == "readings":
        jobs = sorted(args.jobs.glob("*/answers-*"))
        trial.hinted = [s for job in jobs for s in load(list[Said], job / "causes.json")]
        stop_on(faults_of(with_hints(trial)))
    elif args.step == "blind":
        reader_jobs(trial, args.new_jobs, blind=True)
        return
    elif args.step == "blind-readings":
        jobs = sorted(args.jobs.glob("[0-9][0-9]"))
        trial.said = [s for job in jobs for s in load(list[Said], job / "causes.json")]
        stop_on(faults_of(trial))
    elif args.step == "report":
        report = render(trial)
        (ROOT / "docs" / "harder-slips-report.md").write_text(report, encoding="utf-8")
        print(report)
        return
    DATA.mkdir(parents=True, exist_ok=True)
    file.write_text(trial.model_dump_json(indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
