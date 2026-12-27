"""Two invented classes and their homework in ten subjects. Eight pupils of each class have a planned pattern.

A Claude agent for each subject writes a draft: the homework, its mark scheme, right answers, and wrong
answers of each kind. The agent does not know the pupils or the patterns. Code then gives the answers to the
pupils, so that each pattern has the planned number of examples. It writes the answer key and draws the pages.

Class 9T has three homeworks in each subject. A homework has a name such as `french` (homework 1), `french-2`
or `french-3`. Class 9S has one homework in each subject, with names such as `french-4`. Some patterns of
class 9S have no name in the marker's list.

Run: uv run python -m marking.classes check|build ...
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from pydantic import Field, ValidationError

from marking import pages
from marking.contracts import (
    LONG_MARKS,
    ROOT,
    AnswerKey,
    Assignment,
    KeyEntry,
    Model,
    PlannedPattern,
    Pupil,
    PupilAnswer,
    Theme,
    ThemeInfo,
    Writer,
)
from marking.hand import RAISED, SHAPES, Hand, line_width, make_hand

DATA = ROOT / "data"
APP = ROOT / "web" / "public" / "data"
SEED = 2044
LINE = 25.5  # The width of a line of writing in digit heights, as in the science homework.
ROUNDS = (1, 2, 3)  # The homeworks of the first class.
NEW = 4  # The homework of the second class.
EVERY = (*ROUNDS, NEW)
SECONDS = 12  # Wrong answers with two kinds of mistake that each harder homework needs.

SUBJECTS = {
    "maths": "Maths",
    "physics": "Physics",
    "chemistry": "Chemistry",
    "biology": "Biology",
    "history": "History",
    "geography": "Geography",
    "religious-studies": "Religious studies",
    "french": "French",
    "spanish": "Spanish",
    "computer-science": "Computer science",
}
LANGUAGES = ("french", "spanish")
CREDIT = "The questions are our own. No real pupil wrote these answers."


def name_of(subject: str, homework: int = 1) -> str:
    return subject if homework == 1 else f"{subject}-{homework}"


def split_name(name: str) -> tuple[str, int]:
    """The subject and the number of the homework."""
    subject, _, number = name.rpartition("-")
    return (subject, int(number)) if number.isdigit() else (name, 1)


def names_in(rounds: Iterable[int]) -> list[str]:
    return [name_of(s, n) for n in rounds for s in SUBJECTS]


ACROSS = (Theme.SLIP, Theme.NO_REASON, Theme.BLANK, Theme.HALF_ANSWER, Theme.VAGUE, Theme.SWAP)
WRITTEN = (Theme.SLIP, Theme.SWAP, Theme.NO_REASON, Theme.HALF_ANSWER, Theme.VAGUE)  # In every draft.
NO_LINE = (Theme.BLANK, Theme.NO_REASON, Theme.HALF_ANSWER)
BLANKS = ("q5", "q6")

PUPILS = [
    "Aisha Bello", "Callum Reid", "Daisy Fenn", "Ethan Obi", "Freya Lang", "Gabriel Costa",
    "Holly Marsh", "Isaac Green", "Jaya Patel", "Kieran Walsh", "Lola Nowak", "Marcus Hill",
]  # fmt: skip

NEW_PUPILS = [
    "Nadia Karim", "Owen Price", "Priya Shah", "Quinn Daly", "Ruby Stone", "Samir Haddad",
    "Tessa Moore", "Umar Khan", "Violet Chan", "Will Baxter", "Yara Aziz", "Zach Turner",
]  # fmt: skip

TEACHERS = {
    "maths": "Ms Hart", "physics": "Mr Cole", "chemistry": "Dr Amin", "biology": "Mrs Leigh",
    "history": "Mr Doran", "geography": "Miss Frost", "religious-studies": "Mrs Okoro",
    "french": "Mme Petit", "spanish": "Sr Vega", "computer-science": "Mr Singh",
}  # fmt: skip

THEMES = [
    ThemeInfo(code=code, name=name, plan=plan)
    for code, name, plan in [
        (
            Theme.SLIP,
            "Small slips",
            "Check each number, name and date against the question before you finish.",
        ),
        (Theme.SWAP, "Puts two things the wrong way round", "Say aloud which is which before you write."),
        (Theme.NO_REASON, "Gives no reason", "Add the word 'because' and finish the sentence."),
        (
            Theme.HALF_ANSWER,
            "Answers half of the question",
            "Underline each thing that the question asks for.",
        ),
        (Theme.VAGUE, "Uses vague words", "Change 'it', 'stuff' and 'things' into the exact word."),
        (Theme.BLANK, "Leaves the question blank", "Write one thing you know, even if you cannot finish."),
        (Theme.IDEA, "Has a wrong idea or fact", "Write the correct idea in one sentence, then use it."),
        (Theme.SIGN, "Sign errors", "Write the sign in front of every number before you calculate."),
        (Theme.VERB_FORM, "Wrong verb form", "Find who does the action, then check the ending of the verb."),
        (Theme.LANGUAGE, "Other language errors", "Check the gender, the accents and the spelling."),
        (Theme.NO_WORKING, "Shows no working", "Write one line of working for each step."),
        (Theme.UNIT, "Wrong or missing unit", "Write the unit next to every number in your working."),
        (Theme.OTHER, "Other mistakes", "Check each step against the question."),
    ]
]


class Prescribed(Model):
    """A pattern that we plan for one pupil."""

    pupil_id: str
    kind: Theme
    text: str
    subjects: list[str]
    examples: int
    habit: str | None = Field(None, description="Our own name, for a pattern that the list does not name")

    @property
    def what(self) -> str:
        return self.habit or self.kind.value


PRESCRIBED = [
    Prescribed(pupil_id=f"c{n:02}", kind=kind, text=text, subjects=subjects, examples=examples)
    for n, (kind, text, subjects, examples) in enumerate(
        [
            (Theme.SLIP, "Small slips in work that is right", list(SUBJECTS), 10),
            (Theme.NO_REASON, "Says what, but not why", list(SUBJECTS), 10),
            (Theme.BLANK, "Leaves the last questions blank", list(SUBJECTS), 10),
            (Theme.HALF_ANSWER, "Answers half of the question", list(SUBJECTS), 10),
            (Theme.VAGUE, "Vague words in place of the exact word", list(SUBJECTS), 10),
            (Theme.SWAP, "Puts two things the wrong way round", list(SUBJECTS), 10),
            (Theme.VERB_FORM, "Wrong verb forms in French and Spanish", list(LANGUAGES), 6),
            (Theme.SIGN, "Loses a minus sign in maths", ["maths"], 4),
        ],
        1,
    )
]

NUMBERS = ["maths", "physics", "chemistry", "biology", "geography"]
# The kinds of mistake that the list does not name, and the subjects where they are possible.
HABITS = {
    "example": list(SUBJECTS),
    "echo": list(SUBJECTS),
    "always": list(SUBJECTS),
    "everyday": [s for s in SUBJECTS if s not in LANGUAGES],
    "power_of_ten": [*NUMBERS, "computer-science"],
}
WORKING = ["maths", "physics", "chemistry", "computer-science"]
NEW_PRESCRIBED = [
    Prescribed(pupil_id=f"c{n}", kind=kind, habit=habit, text=text, subjects=subjects, examples=examples)
    for n, (kind, habit, text, subjects, examples) in enumerate(
        [
            (Theme.UNIT, None, "Leaves out the unit, or gives a wrong one", NUMBERS, 8),
            (Theme.NO_WORKING, None, "Gives the answer with no working", WORKING, 8),
            (Theme.LANGUAGE, None, "Wrong gender, agreement or spelling in French and Spanish", LANGUAGES, 6),
            *(
                (Theme.OTHER, habit, text, HABITS[habit], examples)
                for habit, text, examples in [
                    ("example", "Gives an example in place of the meaning or the rule", 10),
                    ("echo", "Says the question again in place of an answer", 10),
                    ("always", "Says 'all', 'always' or 'never' where there is a limit", 10),
                    ("everyday", "Uses the everyday meaning of a subject word", 8),
                    ("power_of_ten", "Is wrong by a power of ten", 8),
                ]
            ),
        ],
        13,
    )
]


def prescribed_in(homework: int = 1) -> list[Prescribed]:
    return NEW_PRESCRIBED if homework == NEW else PRESCRIBED


# Drafts


class Wrong(Model):
    kind: Theme
    habit: str | None = Field(None, description="Our own name, if the list does not name this mistake")
    text: str
    awarded: list[str]
    second: Theme | None = Field(None, description="Another kind of mistake in the same answer")
    also: list[int] = Field(default_factory=list, description="Other marks that a fair marker could give")

    @property
    def what(self) -> str:
        return self.habit or self.kind.value


class Texts(Model):
    correct: list[str]
    wrong: list[Wrong]


class Draft(Model):
    """What one agent writes for one subject. In a wrong text, ¦ shows where the mistake starts."""

    assignment: Assignment
    answers: dict[str, Texts]


def kinds_needed(subject: str, homework: int = 1) -> dict[str, int]:
    """In how many of the six questions each kind of mistake must be possible."""
    if homework == NEW:
        listed = [k.value for k in WRITTEN] + [
            p.what for p in NEW_PRESCRIBED if not p.habit and subject in p.subjects
        ]
        need = dict.fromkeys([*listed, *(h for h, where in HABITS.items() if subject in where)], 2)
        return need | {"idea": 5} | ({"language": 3} if subject in LANGUAGES else {})
    need = dict.fromkeys(WRITTEN, 3) | {Theme.IDEA: 6}
    if subject == "maths":
        need[Theme.SIGN] = 4
    if subject in LANGUAGES:
        need |= {Theme.VERB_FORM: 4, Theme.LANGUAGE: 3}
    return {k.value: n for k, n in need.items()}


def draft_faults(draft: Draft, name: str) -> list[str]:
    faults, (subject, homework) = [], split_name(name)
    questions = draft.assignment.questions
    if [q.id for q in questions] != [f"q{n}" for n in range(1, 7)] or [q.number for q in questions] != list(
        range(1, 7)
    ):
        faults.append("the questions must be q1 to q6, with the numbers 1 to 6")
        return faults
    if set(draft.answers) != {q.id for q in questions}:
        return [*faults, "answers needs one entry for each question"]
    possible: Counter = Counter()
    printable = pages.charset(pages.PRINT)
    for q in questions:
        most = range(5, 7) if q.id == "q6" else range(2, 4)
        if q.marks not in most:
            faults.append(f"{q.id}: {q.marks} marks, but it needs {most[0]} to {most[-1]}")
        if any(p.marks != 1 for p in q.scheme) or len({p.code for p in q.scheme}) != q.marks:
            faults.append(f"{q.id}: the scheme needs one point with its own code for each mark")
        if bad := {c for c in q.text if ord(c) not in printable and c not in pages.DRAWN}:
            faults.append(
                f"{q.id}: the question has characters that we cannot print: {' '.join(sorted(bad))}"
            )
        if len(q.text) > 330:
            faults.append(f"{q.id}: the question has {len(q.text)} characters. The most is 330.")
        texts, codes = draft.answers[q.id], {p.code for p in q.scheme}
        if len(texts.correct) != 4 or len(set(texts.correct)) != 4:
            faults.append(f"{q.id}: needs 4 different correct answers")
        for text in texts.correct + [w.text for w in texts.wrong]:
            letters = set(text) - {" ", "\n", "¦"}
            if bad := {c for c in letters if c not in SHAPES and c not in RAISED}:
                faults.append(f"{q.id}: handwriting cannot write {' '.join(sorted(bad))} in {text[:40]!r}")
            if len(text) > (650 if q.id == "q6" else 260):
                faults.append(f"{q.id}: too long ({len(text)} characters): {text[:40]!r}")
        if any("¦" in t for t in texts.correct):
            faults.append(f"{q.id}: a correct answer has the sign ¦")
        for w in texts.wrong:
            name = f"{q.id} {w.what}"
            if w.habit and (homework != NEW or subject not in HABITS.get(w.habit, [])):
                faults.append(f"{name}: this subject has no such habit")
            if not set(w.awarded) < codes or len(set(w.awarded)) != len(w.awarded):
                faults.append(
                    f"{name}: awarded must hold codes of the scheme, and at least one must be missing"
                )
            if w.text.count("¦") != (0 if w.kind in NO_LINE else 1):
                faults.append(f"{name}: wrong number of ¦ signs in {w.text[:40]!r}")
            if w.second in (w.kind, Theme.BLANK):
                faults.append(f"{name}: second must be another kind, and not blank")
            if w.kind == Theme.BLANK or not w.text.strip():
                faults.append(f"{name}: do not write blank answers")
        possible.update({w.what for w in texts.wrong})
    for kind, least in kinds_needed(subject, homework).items():
        if possible[kind] < least:
            faults.append(f"{kind}: possible in {possible[kind]} questions, but it needs {least}")
    both = sum(w.second is not None for texts in draft.answers.values() for w in texts.wrong)
    if homework in (2, 3) and both < SECONDS:
        faults.append(f"{both} wrong answers have a second kind of mistake, but the homework needs {SECONDS}")
    return faults


def load_draft(name: str) -> Draft:
    return Draft.model_validate_json((DATA / "drafts" / f"{name}.json").read_bytes())


# The class


def pupils(homework: int = 1) -> list[Pupil]:
    names, first = (NEW_PUPILS, len(PUPILS) + 1) if homework == NEW else (PUPILS, 1)
    return [Pupil(id=f"c{n:02}", name=name) for n, name in enumerate(names, first)]


# How messy the writing of each pupil in the first class usually is. 1 is very neat and 5 is very messy.
NEATNESS = {
    "c01": 1.4, "c02": 2.9, "c03": 1.8, "c04": 3.5, "c05": 1.6, "c06": 2.4,
    "c07": 2.0, "c08": 2.3, "c09": 1.3, "c10": 2.7, "c11": 2.2, "c12": 3.4,
}  # fmt: skip
# Two pupils who are usually messy each rushed one paper. The teacher should send it back.
RUSHED = {("physics-2", "c04"), ("geography-3", "c12")}


def writers(name: str) -> list[Writer]:
    """The handwriting in one homework, such as `french-2`. Everybody in the second class is untidy."""
    ids, homework = [p.id for p in pupils(split_name(name)[1])], split_name(name)[1]
    if homework == NEW:
        return [Writer(pupil_id=i, hand=f"ten-{i}", legibility=3) for i in ids]
    return [
        Writer(pupil_id=i, hand=f"ten-{i}", legibility=5 if (name, i) in RUSHED else NEATNESS[i], day=name)
        for i in ids
    ]


Slot = tuple[str, str]  # A subject and a question.


def plan_kinds(drafts: dict[str, Draft], homework: int = 1) -> dict[str, dict[Slot, str]]:
    """Which mistake each pupil makes, and where. Prescribed examples first, then ordinary mistakes."""
    can: dict[Slot, set[str]] = {
        (s, q): {w.what for w in texts.wrong} | ({"blank"} if q in BLANKS else set())
        for s, d in drafts.items()
        for q, texts in d.answers.items()
    }
    prescribed = {p.pupil_id: p for p in prescribed_in(homework)}
    planned: dict[str, dict[Slot, str]] = {}
    for pupil in pupils(homework):
        rng = random.Random(f"{SEED}-{homework}-{pupil.id}")
        mine: dict[Slot, str] = {}
        pattern = prescribed.get(pupil.id)
        if pattern:
            by_subject = {
                s: rng.sample(slots, len(slots))
                for s in pattern.subjects
                if (slots := sorted(k for k, kinds in can.items() if k[0] == s and pattern.what in kinds))
            }
            # Deal the examples to the subjects in turn, so that no homework holds the whole pattern.
            order = rng.sample(sorted(by_subject), len(by_subject))
            while len(mine) < pattern.examples:
                left = [s for s in order if by_subject[s]]
                if not left:
                    raise ValueError(f"{pupil.id}: too few questions allow {pattern.what}")
                for s in left[: pattern.examples - len(mine)]:
                    mine[s, by_subject[s].pop()[1]] = pattern.what
        rate = 0.2 if pattern else 0.3
        for slot, kinds in sorted(can.items()):
            if slot in mine or rng.random() >= rate:
                continue
            usual = {"idea": 2.0, "blank": 0.5} | dict.fromkeys(HABITS, 0.5)
            weights = {k: usual.get(k, 1.0) for k in sorted(kinds)}
            mine[slot] = rng.choices(list(weights), list(weights.values()))[0]
        planned[pupil.id] = mine
    return planned


def is_example(pattern: Prescribed, slot: Slot, what: str | None) -> bool:
    return what == pattern.what and slot[0] in pattern.subjects


def wrap(text: str, hand: Hand) -> tuple[list[str], int | None]:
    """The lines on the page, and the line where the mistake starts."""
    lines: list[str] = []
    error = None
    for part in text.split("\n"):
        lines.append("")
        indent = part[: len(part) - len(part.lstrip(" "))].replace(" ", "  ")
        for i, word in enumerate(part.split()):
            starts, word = "¦" in word, word.replace("¦", "")
            trial = f"{indent}{word}" if i == 0 else f"{lines[-1]} {word}"
            if lines[-1] and line_width(trial, hand) > LINE:
                lines.append(word)
            else:
                lines[-1] = trial
            if starts:
                error = len(lines)
    return lines, error


def build_subject(
    subject: str, draft: Draft, planned: dict[str, dict[Slot, str]], homework: int = 1
) -> tuple[list[PupilAnswer], AnswerKey]:
    hands = {w.pupil_id: make_hand(w.hand, w.legibility, w.day) for w in writers(name_of(subject, homework))}
    answers, entries = [], []
    for q in draft.assignment.questions:
        texts = draft.answers[q.id]
        order = random.Random(f"{SEED}-{name_of(subject, homework)}-{q.id}")
        right = order.sample(texts.correct, len(texts.correct))
        for n, pupil in enumerate(pupils(homework)):
            what = planned[pupil.id].get((subject, q.id))
            kind, habit = Theme.BLANK if what == "blank" else None, None
            lines: list[str] = []
            error, awarded, also, second = None, [], [], None
            if what is None:
                lines, _ = wrap(right[n % len(right)], hands[pupil.id])
                awarded = [p.code for p in q.scheme]
            elif what != "blank":
                wrong = order.choice([w for w in texts.wrong if w.what == what])
                kind, habit = wrong.kind, wrong.habit
                lines, error = wrap(wrong.text, hands[pupil.id])
                awarded, also, second = wrong.awarded, wrong.also, wrong.second
            answers.append(PupilAnswer(pupil_id=pupil.id, question_id=q.id, lines=lines))
            entries.append(
                KeyEntry(
                    pupil_id=pupil.id,
                    question_id=q.id,
                    expected_marks=len(awarded),
                    theme=kind,
                    second=second,
                    habit=habit,
                    error_line=error,
                    accepted_marks=also,
                    expected_points=awarded if q.marks >= LONG_MARKS else None,
                )
            )
    patterns = [
        PlannedPattern(
            pupil_id=p.pupil_id,
            text=p.text,
            question_ids=[
                q for (s, q), what in sorted(planned[p.pupil_id].items())
                if s == subject and is_example(p, (s, q), what)
            ],
        )
        for p in prescribed_in(homework)
        if subject in p.subjects
    ]  # fmt: skip
    return answers, AnswerKey(entries=entries, patterns=patterns)


def dump(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def folder(name: str) -> Path:
    return DATA / name


def assignment_of(subject: str, draft: Draft, homework: int = 1) -> Assignment:
    group = "9S" if homework == NEW else "9T"
    return draft.assignment.model_copy(
        update={
            "id": f"ten-{subject}-{homework}",
            "class_name": f"{group} {SUBJECTS[subject]}" if len(SUBJECTS[subject]) < 10 else group,
            "teacher": TEACHERS[subject],
            "credit": CREDIT,
        }
    )


def build(homework: int = 1) -> None:
    """Writes the homeworks, the answers and the keys, and draws the pages and the crops."""
    drafts = {s: load_draft(name_of(s, homework)) for s in SUBJECTS}
    if faults := [f"{s}: {f}" for s, d in drafts.items() for f in draft_faults(d, name_of(s, homework))]:
        raise ValueError("\n".join(faults))
    planned = plan_kinds(drafts, homework)
    dump(
        DATA / ("pupils-4.json" if homework == NEW else "pupils.json"),
        [p.model_dump(mode="json") for p in pupils(homework)],
    )
    jobs = []
    for subject, draft in drafts.items():
        assignment, name = assignment_of(subject, draft, homework), name_of(subject, homework)
        answers, key = build_subject(subject, draft, planned, homework)
        dump(folder(name) / "assignment.json", assignment.model_dump(mode="json"))
        dump(folder(name) / "answers.json", [a.model_dump(mode="json") for a in answers])
        dump(folder(name) / "key.json", key.model_dump(mode="json"))
        jobs.append((name, assignment, answers, writers(name)))
    with ProcessPoolExecutor(max_workers=6) as pool:
        list(pool.map(draw, jobs))


def draw(job: tuple[str, Assignment, list[PupilAnswer], list[Writer]]) -> None:
    name, assignment, answers, hands = job
    pages.render_pages(assignment, pupils(split_name(name)[1]), answers, hands, folder(name) / "pages")
    pages.crop_answers(folder(name) / "pages", APP / name, width=720, quality=70)


def key_of(name: str) -> dict[tuple[str, str], KeyEntry]:
    key = AnswerKey.model_validate_json((folder(name) / "key.json").read_bytes())
    return {(e.pupil_id, e.question_id): e for e in key.entries}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="check one draft")
    check.add_argument("name", choices=names_in(EVERY))
    check.add_argument("file", type=Path)
    build_parser = commands.add_parser("build", help="make the answers, keys and pages from the drafts")
    build_parser.add_argument("--homework", type=int, nargs="+", choices=EVERY, default=EVERY)
    args = parser.parse_args(argv)
    if args.command == "build":
        for homework in args.homework:
            build(homework)
        return 0
    try:
        faults = draft_faults(Draft.model_validate_json(args.file.read_bytes()), args.name)
    except ValidationError as error:
        faults = [f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in error.errors()]
    print("\n".join(faults) or "The draft is valid.")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
