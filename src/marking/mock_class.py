"""Makes the mock class: what 30 invented pupils write, and a separate answer key.

Each theme is a small error model. A model gives a list of ways to make that mistake on one
question, each with the lines of working, the marks under the mark scheme and the line where the
mistake starts. Designed pupils take the first way. The other pupils pick one with a fixed seed.

Run: uv run python -m marking.mock_class
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import NamedTuple

from pydantic import TypeAdapter

from marking.contracts import (
    AnswerKey,
    Assignment,
    FlagReason,
    KeyEntry,
    PlannedPattern,
    Pupil,
    PupilAnswer,
    Theme,
    Writer,
)

ROOT = Path(__file__).resolve().parents[2]
SEED = 9


class Work(NamedTuple):
    lines: list[str]
    marks: int
    theme: Theme | None = None
    error_line: int | None = None
    flag: FlagReason | None = None
    accepted: tuple[int, ...] = ()
    smudge: int | None = None


def work(marks: int, error_line: int, *lines: str) -> Work:
    """A wrong answer. The theme comes from the table that holds it."""
    return Work(list(lines), marks, None, error_line)


def num(value: float) -> str:
    """A number as a pupil writes it, with a true minus sign."""
    return f"{value:g}".replace("-", "−")


# Valid layouts of correct working. All of them are full marks under the scheme.
CORRECT: dict[str, list[list[str]]] = {
    "q1": [
        ["3 × −2 = −6", "−7 + −6 = −13"],
        ["3 × (−2) = −6", "−7 − 6 = −13"],
        ["−7 + 3 × (−2)", "= −7 + (−6)", "= −13"],
        ["= −7 − 6", "= −13"],
    ],
    "q2": [
        ["84 = 2 × 42", "42 = 2 × 21", "21 = 3 × 7", "2² × 3 × 7"],
        ["84 = 4 × 21", "4 = 2 × 2", "21 = 3 × 7", "2 × 2 × 3 × 7"],
        ["84 = 7 × 12", "12 = 3 × 4", "4 = 2 × 2", "= 2² × 3 × 7"],
        ["84 = 6 × 14", "6 = 2 × 3", "14 = 2 × 7", "2 × 2 × 3 × 7"],
        ["84 = 3 × 28", "28 = 4 × 7", "4 = 2 × 2", "84 = 2² × 3 × 7"],
    ],
    "q3": [
        ["3x − 12 + 2x", "5x − 12"],
        ["3x + 2x − 12", "= 5x − 12"],
        ["3(x − 4) = 3x − 12", "3x − 12 + 2x", "= 5x − 12"],
    ],
    "q4": [
        ["5x + 3 = 2x + 18", "3x + 3 = 18", "3x = 15", "x = 5"],
        ["5x − 2x = 18 − 3", "3x = 15", "x = 5"],
        ["3x + 3 = 18", "3x = 15", "x = 15 ÷ 3", "x = 5"],
        ["5x = 2x + 15", "3x = 15", "x = 5"],
    ],
    "q5": [
        ["2 + 3 = 5", "60 ÷ 5 = 12", "£24 and £36"],
        ["60 ÷ 5 = 12", "12 × 2 = 24", "12 × 3 = 36", "£24 and £36"],
        ["60 ÷ (2 + 3) = 12", "£24 and £36"],
        ["5 parts", "1 part = £12", "£24, £36"],
    ],
    "q6": [
        ["300 ÷ 4 = 75", "75 × 10 = 750 g"],
        ["10 ÷ 4 = 2.5", "300 × 2.5 = 750 g"],
        ["1 person = 300 ÷ 4", "= 75 g", "10 × 75 = 750 g"],
    ],
    "q7": [
        ["15% of 80 = 12", "80 − 12 = 68", "£68"],
        ["10% = 8", "5% = 4", "8 + 4 = 12", "80 − 12 = £68"],
        ["100% − 15% = 85%", "0.85 × 80 = 68", "£68"],
        ["80 × 0.85 = £68"],
    ],
    "q8": [
        ["x + 2x + 3x = 6x", "6x = 180", "x = 30"],
        ["6x = 180", "x = 180 ÷ 6", "x = 30°"],
        ["x + 2x + 3x = 180", "6x = 180", "x = 30"],
    ],
    "q9": [
        ["6² + 8² = 36 + 64", "= 100", "√100 = 10 cm"],
        ["c² = 6² + 8²", "c² = 100", "c = √100", "c = 10 cm"],
        ["6² + 8² = 100", "√100 = 10", "10 cm"],
    ],
    "q10": [
        ["3 + 2m = 5 + 1.5m", "0.5m = 2", "m = 4 miles"],
        ["A = 3 + 2m", "B = 5 + 1.5m", "3 + 2m = 5 + 1.5m", "0.5m = 2", "m = 4"],
        ["2m + 3 = 1.5m + 5", "2m − 1.5m = 5 − 3", "0.5m = 2", "m = 4 miles"],
    ],
}


def sign_errors() -> dict[str, list[Work]]:
    return {
        "q1": [
            work(1, 1, "3 × −2 = 6", "−7 + 6 = −1"),
            work(1, 2, "3 × −2 = −6", "−7 + −6 = 13"),
            work(1, 2, "3 × (−2) = −6", "−7 − 6 = −1"),
        ],
        "q3": [
            work(0, 1, "3x + 12 + 2x", "5x + 12"),
            work(1, 2, "3x − 12 + 2x", "x − 12"),
            work(1, 2, "3x − 12 + 2x", "5x + 12"),
        ],
        "q4": [
            work(1, 2, "5x + 3 = 2x + 18", "7x + 3 = 18", "7x = 15", "x = 15 ÷ 7"),
            work(1, 3, "5x + 3 = 2x + 18", "3x + 3 = 18", "3x = 21", "x = 7"),
            work(1, 2, "5x + 3 = 2x + 18", "3x − 3 = 18", "3x = 21", "x = 7"),
        ],
        "q10": [
            work(2, 2, "3 + 2m = 5 + 1.5m", "3.5m = 8", "m = 8 ÷ 3.5"),
            work(2, 2, "3 + 2m = 5 + 1.5m", "0.5m = 8", "m = 16 miles"),
            work(2, 2, "3 + 2m = 5 + 1.5m", "3.5m = 2", "m = 2 ÷ 3.5"),
        ],
    }


def slips() -> dict[str, list[Work]]:
    """A wrong sum or product. The working after it follows from the wrong number."""
    q1 = [work(1, 2, "3 × −2 = −6", f"−7 + −6 = {num(-13 + d)}") for d in (1, -1, 2, -2)]
    q1 += [work(1, 1, f"3 × −2 = {num(-p)}", f"−7 + {num(-p)} = {num(-7 - p)}") for p in (5, 8)]
    q2 = [work(1, 3, "84 = 2 × 42", "42 = 2 × 21", f"21 = 3 × {n}", f"2² × 3 × {n}") for n in (9, 8, 6)]
    q3 = [work(1, 2, "3x − 12 + 2x", answer) for answer in ("6x − 12", "4x − 12", "5x − 10", "5x − 14")]
    q4 = [work(2, 4, "5x + 3 = 2x + 18", "3x + 3 = 18", "3x = 15", f"x = {x}") for x in (6, 4, 3)]
    q5 = [work(1, 3, "2 + 3 = 5", "60 ÷ 5 = 12", f"£24 and £{b}") for b in (32, 38, 34)]
    q6 = [work(1, 2, "300 ÷ 4 = 75", f"75 × 10 = {n} g") for n in (705, 7500, 850)]
    q7 = [work(1, 2, "15% of 80 = 12", f"80 − 12 = {n}", f"£{n}") for n in (72, 78, 62)]
    q8 = [work(1, 3, "x + 2x + 3x = 6x", "6x = 180", f"x = {x}") for x in (35, 3, 36)]
    q9 = [
        work(1, 2, "6² + 8² = 36 + 64", f"= {n}", f"√{n} = {num(round(math.sqrt(n), 1))} cm")
        for n in (90, 110, 98)
    ]
    q10 = [work(3, 3, "3 + 2m = 5 + 1.5m", "0.5m = 2", f"m = {m} miles") for m in (1, 2, 5)]
    return dict(zip([f"q{i}" for i in range(1, 11)], [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10], strict=True))


ERRORS: dict[Theme, dict[str, list[Work]]] = {
    Theme.SIGN: sign_errors(),
    Theme.SLIP: slips(),
    Theme.ORDER: {
        "q1": [
            work(0, 1, "−7 + 3 = −4", "−4 × −2 = 8"),
            work(0, 1, "−7 + 3 = −10", "−10 × −2 = 20"),
            work(0, 1, "−7 + 3 = 4", "4 × −2 = −8"),
        ],
    },
    Theme.RATIO_PARTS: {
        "q5": [
            work(0, 1, "60 ÷ 2 = 30", "60 ÷ 3 = 20", "£30 and £20"),
            work(0, 1, "60 ÷ 3 = 20", "20 × 2 = 40", "£40 and £20"),
            work(0, 1, "60 ÷ 2 = 30", "60 − 30 = 30", "£30 and £30"),
        ],
    },
    Theme.ADDITIVE: {
        "q5": [work(0, 1, "60 + 2 = 62", "60 + 3 = 63", "£62 and £63")],
        "q6": [
            work(0, 2, "4 + 6 = 10", "300 + 6 = 306 g"),
            work(0, 2, "10 − 4 = 6", "300 + 6 = 306 g"),
        ],
        "q7": [work(0, 1, "80 − 15 = 65", "£65")],
        "q9": [work(0, 1, "6 + 8 = 14", "14 cm"), work(0, 1, "8 + 6", "= 14 cm")],
    },
    Theme.STOPPED_EARLY: {
        "q2": [
            work(1, 3, "84 = 2 × 42", "42 = 2 × 21", "2² × 21"),
            work(0, 2, "84 = 4 × 21", "4 × 21"),
        ],
        "q5": [work(1, 2, "2 + 3 = 5", "60 ÷ 5 = 12")],
        "q6": [work(1, 1, "300 ÷ 4 = 75"), work(1, 2, "300 ÷ 4", "= 75 g")],
        "q7": [work(1, 2, "15% of 80 = 12", "£12")],
        "q8": [work(1, 2, "x + 2x + 3x = 6x", "6x = 180")],
        "q9": [
            work(2, 3, "6² + 8² = 36 + 64", "= 100", "100 cm"),
            work(2, 2, "6² + 8² = 36 + 64", "= 100"),
        ],
        "q10": [
            work(1, 2, "A = 3 + 2m", "B = 5 + 1.5m"),
            work(3, 2, "3 + 2m = 5 + 1.5m", "0.5m = 2"),
        ],
    },
    Theme.ANGLE_FACT: {
        "q8": [
            work(0, 2, "x + 2x + 3x = 6x", "6x = 360", "x = 60"),
            work(0, 1, "6x = 90", "x = 15"),
            work(0, 1, "6x = 270", "x = 45"),
        ],
    },
    Theme.UNLIKE_TERMS: {
        "q10": [
            work(0, 1, "A = 3 + 2 = 5m", "B = 5 + 1.5 = 6.5m", "5m = 6.5m"),
            work(0, 1, "5m = 6.5m", "m = 1.5"),
        ],
    },
    Theme.OTHER: {
        "q2": [work(0, 1, "84 = 80 + 4", "80, 4"), work(0, 1, "1, 2, 3, 4, 6, 7")],
        "q3": [work(0, 1, "3x − 4 + 2x", "5x − 4")],
        "q7": [work(1, 2, "15% of 80 = 12", "80 + 12 = 92", "£92")],
        "q9": [
            work(0, 1, "6 × 2 + 8 × 2 = 28", "√28 = 5.3 cm"),
            work(0, 1, "6 × 8 = 48", "48 cm"),
        ],
        "q10": [work(0, 1, "3 + 2 = 5", "5 + 1.5 = 6.5", "6.5 miles")],
    },
}

# The no working model: the answer with little or nothing before it.
NO_WORKING = {
    "q1": ["−7 + −6 = −13"],
    "q2": ["2² × 3 × 7"],
    "q3": ["5x − 12"],
    "q4": ["x = 5"],
    "q5": ["£24 and £36"],
    "q6": ["75 × 10 = 750 g"],
    "q7": ["£68"],
    "q8": ["x = 30"],
    "q9": ["10 cm"],
    "q10": ["3 + 2m = 5 + 1.5m", "m = 4 miles"],
}
# The other answers above show at least one step.
BARE_ANSWERS = ["q2", "q3", "q4", "q5", "q7", "q8", "q9"]

# Designed pupils: the questions on which each one takes the first way of an error model.
DESIGNED: dict[str, dict[str, Theme]] = {
    "p01": dict.fromkeys(["q1", "q3", "q4", "q10"], Theme.SIGN),
    "p02": dict.fromkeys(["q2", "q4", "q5", "q6"], Theme.SLIP),
    "p03": {},
    "p04": dict.fromkeys(["q9", "q10"], Theme.BLANK),
    "p05": {"q5": Theme.RATIO_PARTS, "q6": Theme.ADDITIVE, "q9": Theme.ADDITIVE},
    "p06": {},
}

PATTERNS = [
    (
        "p01",
        "Sign errors appear in number and in algebra. The methods are correct, so the topic is not the "
        "problem.",
        ["q1", "q3", "q4", "q10"],
    ),
    (
        "p02",
        "Correct methods with small arithmetic slips. Every lost mark comes from a calculation, not from "
        "the method.",
        ["q2", "q4", "q5", "q6"],
    ),
    (
        "p03",
        "Correct answers with little or no working. A wrong answer in a test would get no method marks.",
        BARE_ANSWERS,
    ),
    (
        "p04",
        "Starts well, then leaves the last long questions blank. The earlier algebra shows that the skills "
        "are there.",
        ["q9", "q10"],
    ),
    (
        "p05",
        "Uses adding or simple dividing where a problem needs scaling or a different rule.",
        ["q5", "q6", "q9"],
    ),
    (
        "p06",
        "Finds valid methods that the mark scheme does not list. Look at the reasoning before the format.",
        ["q10"],
    ),
]

# How often a pupil goes wrong on each question, compared with the others.
DIFFICULTY = dict(q1=1.0, q2=0.9, q3=1.0, q4=1.1, q5=0.9, q6=0.8, q7=0.9, q8=0.9, q9=1.2, q10=1.8)


def planned_flags(full: dict[str, int]) -> dict[tuple[str, str], Work]:
    """The answers that the teacher should see. The check signals must find them."""
    return {
        # Borderline: does a bare answer earn the method marks?
        ("p03", "q9"): Work(
            NO_WORKING["q9"], full["q9"], Theme.NO_WORKING, 1, FlagReason.RUNS_DISAGREE, (1,)
        ),
        ("p04", "q7"): Work(CORRECT["q7"][0], full["q7"], flag=FlagReason.UNREADABLE, smudge=1),
        ("p06", "q10"): Work(
            ["B starts £2 more", "A catches up 50p a mile", "2 ÷ 0.5 = 4 miles"],
            full["q10"],
            flag=FlagReason.METHOD_NOT_IN_SCHEME,
        ),
        # Borderline: does a wrong last step spoil a correct answer?
        ("p08", "q3"): Work(
            ["3x − 12 + 2x", "5x − 12", "= −7x"],
            1,
            Theme.UNLIKE_TERMS,
            3,
            FlagReason.RUNS_DISAGREE,
            (2,),
        ),
        ("p16", "q5"): Work(
            ["2 out of 5 = 40%", "40% of 60 = 24", "60 − 24 = 36", "£24 and £36"],
            full["q5"],
            flag=FlagReason.METHOD_NOT_IN_SCHEME,
        ),
        ("p21", "q4"): Work(CORRECT["q4"][0], full["q4"], flag=FlagReason.UNREADABLE, smudge=3),
    }


def random_pupil(rng: random.Random, full: dict[str, int]) -> dict[str, Work]:
    ability = rng.triangular(0.45, 0.97, 0.82)
    habit = rng.choice([Theme.SIGN, Theme.SLIP, Theme.ADDITIVE, Theme.STOPPED_EARLY, Theme.OTHER])
    answers = {}
    for qid, marks in full.items():
        if rng.random() >= (1 - ability) * DIFFICULTY[qid] * 1.4:
            answers[qid] = Work(rng.choice(CORRECT[qid]), marks)
            continue
        weights = {theme: 3 if theme == habit else 1 for theme, table in ERRORS.items() if qid in table}
        weights[Theme.BLANK] = 2 if qid in ("q9", "q10") else 0.3
        theme = rng.choices(list(weights), list(weights.values()))[0]
        if theme == Theme.BLANK:
            answers[qid] = Work([], 0, theme)
        else:
            answers[qid] = rng.choice(ERRORS[theme][qid])._replace(theme=theme)
    return answers


def designed_pupil(pupil_id: str, full: dict[str, int]) -> dict[str, Work]:
    answers = {}
    for qid, marks in full.items():
        theme = DESIGNED[pupil_id].get(qid)
        if pupil_id == "p03":
            bare = qid in BARE_ANSWERS
            answers[qid] = Work(
                NO_WORKING[qid], marks, Theme.NO_WORKING if bare else None, 1 if bare else None
            )
        elif theme is None:
            answers[qid] = Work(CORRECT[qid][0], marks)
        elif theme == Theme.BLANK:
            answers[qid] = Work([], 0, theme)
        else:
            answers[qid] = ERRORS[theme][qid][0]._replace(theme=theme)
    return answers


def build(seed: int = SEED) -> tuple[list[Pupil], list[PupilAnswer], AnswerKey]:
    fixtures = ROOT / "fixtures"
    assignment = Assignment.model_validate_json((fixtures / "assignment.json").read_text())
    pupils = TypeAdapter(list[Pupil]).validate_json((fixtures / "pupils.json").read_text())
    full = {q.id: q.marks for q in assignment.questions}
    flagged = planned_flags(full)

    answers, entries = [], []
    for pupil in pupils:
        if pupil.id in DESIGNED:
            script = designed_pupil(pupil.id, full)
        else:
            script = random_pupil(random.Random(f"{seed}-{pupil.id}"), full)
        for qid in full:
            w = flagged.get((pupil.id, qid), script[qid])
            answers.append(
                PupilAnswer(pupil_id=pupil.id, question_id=qid, lines=w.lines, smudge_line=w.smudge)
            )
            entries.append(
                KeyEntry(
                    pupil_id=pupil.id,
                    question_id=qid,
                    expected_marks=w.marks,
                    theme=w.theme,
                    error_line=w.error_line,
                    expected_flag=w.flag,
                    accepted_marks=list(w.accepted),
                )
            )
    patterns = [PlannedPattern(pupil_id=p, text=t, question_ids=q) for p, t, q in PATTERNS]
    return pupils, answers, AnswerKey(entries=entries, patterns=patterns)


VERY_MESSY = "p13"  # One paper that a teacher would hand back, so that the app can show what happens.


def writers(pupils: list[Pupil], seed: int = SEED) -> list[Writer]:
    """One handwriting for each pupil. Most of a class writes neatly enough, and a few do not."""
    levels = [(1, 2, 2, 3, 1, 2, 3, 2, 4, 2)[i % 10] for i in range(len(pupils))]
    random.Random(f"{seed}-hands").shuffle(levels)
    found = {p.id: n for p, n in zip(pupils, levels, strict=True)}
    if VERY_MESSY in found:
        found[VERY_MESSY] = 5
    return [Writer(pupil_id=i, hand=i, legibility=n) for i, n in found.items()]


def write(out: Path = ROOT / "data" / "class", seed: int = SEED) -> None:
    pupils, answers, key = build(seed)
    out.mkdir(parents=True, exist_ok=True)
    files = {
        "pupils": [p.model_dump(mode="json") for p in pupils],
        "writers": [w.model_dump(mode="json") for w in writers(pupils, seed)],
        "answers": [a.model_dump(mode="json") for a in answers],
        "key": key.model_dump(mode="json"),
    }
    for name, data in files.items():
        (out / f"{name}.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    write()
