"""Makes the science homework of the mock class: what each pupil writes, and a separate answer key.

The pupils, their handwriting and their ability come from the maths homework. The short answers come from
small error models, as in `mock_class`. Each long answer is a full text of its own, with the scheme points
that it earns. In a long text, the sign ¦ shows where a wrong idea starts. It never reaches a page.

Run: uv run python -m marking.science_class
"""

from __future__ import annotations

import json
import random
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
from marking.hand import Hand, line_width, make_hand
from marking.mock_class import ROOT, SEED, Work, work

DATA = ROOT / "data" / "science"
LONG = "q9"
LINE = 25.5  # The width of a line of writing in digit heights, so that a long answer fills the page.

CORRECT: dict[str, list[list[str]]] = {
    "q1": [
        ["Cell wall", "It supports the cell and keeps its shape"],
        ["Chloroplasts. They absorb light", "for photosynthesis"],
        ["The cell wall. It makes the cell strong"],
        ["Large vacuole, it is full of cell sap", "and keeps the cell firm"],
        ["chloroplast", "makes food for the plant using light"],
    ],
    "q2": [
        ["The number of water fleas goes up", "because there are less fish to eat them"],
        ["It goes up because fewer fish", "are eating the water fleas"],
        ["More water fleas. Not many fish are", "left to eat them"],
        ["It will increase as hardly any fish", "are eating them now"],
    ],
    "q3": [
        ["sodium chloride and water"],
        ["Water and sodium chloride"],
        ["sodium chloride", "water"],
        ["1. sodium chloride", "2. water"],
    ],
    "q4": [
        [
            "Add water and stir so the salt dissolves",
            "Filter it to get the sand out",
            "Heat it to evaporate the water",
        ],
        [
            "Put the mixture in water and stir it",
            "The salt dissolves but the sand does not",
            "Pour it through filter paper",
            "Leave the salty water to evaporate",
        ],
        [
            "1. Dissolve the salt in hot water",
            "2. Filter out the sand",
            "3. Boil off the water, salt is left",
        ],
    ],
    "q5": [
        ["4.0 − 2.4 = 1.6 g"],
        ["mass of oxygen = 4.0 − 2.4", "= 1.6 g"],
        ["2.4 + oxygen = 4.0", "oxygen = 4.0 − 2.4", "oxygen = 1.6 g"],
    ],
    "q6": [
        [
            "The particles get more energy and move",
            "faster. They escape from the surface",
            "and go into the air as a gas",
        ],
        ["The sun gives the particles energy.", "Some leave the puddle and turn into gas"],
        ["They move faster and faster until they", "leave the water and go in the air", "as water vapour"],
    ],
    "q7": [
        ["speed = distance ÷ time", "240 ÷ 20 = 12", "12 m/s"],
        ["240 ÷ 20 = 12 m/s"],
        ["s = d ÷ t", "= 240 ÷ 20", "= 12 m/s"],
    ],
    "q8": [
        ["500 − 300 = 200 N forwards", "The car speeds up"],
        ["Resultant = 500 − 300", "= 200 N", "It is forwards so the car accelerates"],
        ["200 N forwards. It gets faster"],
    ],
}

ERRORS: dict[Theme, dict[str, list[Work]]] = {
    Theme.IDEA: {
        "q1": [
            work(0, 1, "The nucleus. It controls the cell"),
            work(0, 1, "Cell membrane", "It lets things in and out"),
            work(1, 2, "Chloroplasts", "They hold the plant up"),
        ],
        "q2": [
            work(0, 1, "It goes down because the disease", "kills the water fleas too"),
            work(0, 1, "The number stays the same because", "fleas do not eat fish"),
        ],
        "q3": [
            work(1, 1, "sodium chloride and hydrogen"),
            work(1, 1, "sodium hydrochloride and water"),
            work(0, 1, "hydrogen and oxygen"),
            work(1, 1, "salt and water"),
        ],
        "q4": [
            work(1, 1, "Pick out the sand with a magnet", "Then add water and dissolve the salt"),
            work(0, 1, "Heat it until the salt melts", "and pour the salt off the sand"),
        ],
        "q5": [work(0, 1, "0 g because oxygen is a gas", "and gas has no mass")],
        "q6": [
            work(0, 1, "The particles get smaller and smaller", "until they disappear"),
            work(0, 1, "The water soaks into the ground"),
            work(1, 2, "The particles heat up and move faster", "Then they burst"),
        ],
        "q8": [
            work(2, 2, "500 − 300 = 200 N forwards", "The car stays at the same speed"),
            work(1, 1, "300 N backwards because friction", "always wins. The car speeds up"),
        ],
    },
    Theme.SLIP: {
        "q5": [work(1, 1, f"4.0 − 2.4 = {n} g") for n in ("1.4", "2.6", "1.8")],
        "q7": [
            work(2, 2, "speed = distance ÷ time", f"240 ÷ 20 = {n}", f"{n} m/s") for n in ("14", "120", "11")
        ],
        "q8": [work(2, 1, f"500 − 300 = {n} N forwards", "The car speeds up") for n in ("100", "250")],
    },
    Theme.SIGN: {
        "q5": [work(1, 1, "2.4 − 4.0 = −1.6 g")],
        "q8": [work(2, 1, "500 − 300 = 200 N backwards", "The car speeds up")],
    },
    Theme.ADDITIVE: {
        "q5": [work(0, 1, "2.4 + 4.0 = 6.4 g")],
        "q7": [work(1, 1, "240 − 20 = 220", "220 m/s")],
        "q8": [work(2, 1, "500 + 300 = 800 N forwards", "The car speeds up")],
    },
    Theme.FORMULA: {
        "q7": [
            work(1, 1, "speed = distance × time", "240 × 20 = 4800", "4800 m/s"),
            work(1, 1, "20 ÷ 240 = 0.083", "0.083 m/s"),
        ],
    },
    Theme.UNIT: {
        "q7": [
            work(2, 1, "240 ÷ 20 = 12"),
            work(2, 2, "240 ÷ 20", "= 12 mph"),
            work(2, 2, "speed = 240 ÷ 20", "= 12 s/m"),
        ],
    },
    Theme.NO_REASON: {
        "q2": [Work(["The number of water fleas goes up"], 1), Work(["More water fleas"], 1)],
        "q6": [Work(["The particles go into the air"], 1), Work(["They turn into a gas"], 1, accepted=(0,))],
    },
    Theme.MISSING_IDEA: {
        "q1": [Work(["Cell wall"], 1), Work(["chloroplasts"], 1)],
        "q3": [Work(["sodium chloride"], 1), Work(["water"], 1)],
        "q4": [
            Work(["Filter it to take the sand out", "Then evaporate the water"], 2),
            Work(["Add water and stir to dissolve the salt", "Heat it until the water evaporates"], 2),
        ],
        "q6": [Work(["The particles move faster because", "they are warmer"], 1)],
        "q8": [Work(["500 − 300 = 200 N"], 1), Work(["200 N forwards"], 2)],
    },
    Theme.STOPPED_EARLY: {
        "q4": [work(2, 2, "Add water and stir so the salt dissolves", "Filter out the sand")],
        "q5": [work(1, 1, "4.0 − 2.4")],
        "q7": [work(1, 1, "240 ÷ 20")],
    },
}
HABITS = [Theme.IDEA, Theme.SLIP, Theme.NO_REASON, Theme.MISSING_IDEA, Theme.STOPPED_EARLY]
DIFFICULTY = dict(q1=0.8, q2=0.8, q3=1.1, q4=1.0, q5=0.9, q6=1.3, q7=1.0, q8=1.2)


class Long(NamedTuple):
    points: str  # The numbers of the scheme points: "124" is E1, E2 and E4.
    theme: Theme | None
    text: str
    accepted: tuple[int, ...] = ()


# The designed pupils first, then the others, from the most points to the fewest.
DESIGNED_LONG = {
    "p01": Long(
        "12345",
        Theme.MISSING_IDEA,
        "When she runs her muscles work harder so they need more energy. Respiration releases the energy "
        "from glucose and oxygen. She breathes faster to get more oxygen into her lungs. Her heart beats "
        "faster so the blood takes oxygen to the muscles more quickly.",
    ),
    "p02": Long(
        "123456",
        None,
        "Her muscles need more energy to run. The energy is released by respiration, which uses oxygen "
        "and glucose. Breathing faster gets more oxygen into the blood. The heart beats faster so the "
        "blood gets the oxygen to the muscles sooner. She also breathes out more carbon dioxide.",
    ),
    "p03": Long(
        "1",
        Theme.NO_REASON,
        "Her muscles work harder in the race. Her breathing gets faster and deeper. Her heart beats "
        "faster. She gets hot and she sweats.",
    ),
    "p04": Long("", Theme.BLANK, ""),
    "p05": Long(
        "1245",
        Theme.MISSING_IDEA,
        "Her muscles work harder and need more energy. Respiration releases the energy. She breathes "
        "faster to get more oxygen into her blood. Her heart pumps faster so the oxygen gets to the "
        "muscles sooner.",
    ),
    "p06": Long(
        "123456",
        None,
        "In a race the muscle cells need more energy each second. Respiration releases it when glucose "
        "reacts with oxygen. This makes carbon dioxide faster than normal. Deeper, faster breaths put "
        "more oxygen in the blood and take the carbon dioxide out. A faster heart carries the oxygen to "
        "the muscles sooner.",
    ),
}
OTHER_LONG = [
    Long(
        "123456",
        None,
        "Her muscles contract more, so they need more energy. This energy is released by respiration. "
        "Respiration uses oxygen and glucose and it makes carbon dioxide. She breathes faster to take in "
        "more oxygen and to get rid of the extra carbon dioxide. Her heart pumps faster, so oxygen and "
        "glucose get to the muscles quicker.",
    ),
    Long(  # Very short, with every idea.
        "123456",
        None,
        "Muscles need more energy. Respiration releases it from glucose and oxygen, and makes more carbon "
        "dioxide. Faster breathing takes in more oxygen. A faster heart gets it to the muscles sooner.",
    ),
    Long(
        "12345",
        Theme.MISSING_IDEA,
        "When you run your muscles are working harder and need more energy. The energy is released in "
        "respiration, when glucose reacts with oxygen. So she breathes quicker to get more oxygen into "
        "her blood, and her heart beats quicker to carry the oxygen to her leg muscles faster.",
    ),
    Long(
        "12456",
        Theme.MISSING_IDEA,
        "The muscles in her legs need more energy to run. Respiration releases the energy and it needs "
        "oxygen. Breathing faster gets more oxygen into her lungs. A faster heart rate means the blood "
        "takes the oxygen round to the muscles faster. More carbon dioxide is made too, and she breathes "
        "it out.",
    ),
    Long(
        "23456",
        Theme.MISSING_IDEA,
        "Respiration releases energy in the muscle cells. It needs glucose and oxygen, and it gives out "
        "carbon dioxide. She breathes faster so that more oxygen goes into her blood and more carbon "
        "dioxide goes out. The heart beats faster to pump the oxygen and glucose to the muscles quickly.",
    ),
    Long(
        "1345",
        Theme.IDEA,
        "Her muscles need more energy in the race. ¦Respiration makes energy from glucose and oxygen. She "
        "breathes faster to get more oxygen in her lungs. Her heart beats faster so the oxygen gets to "
        "her muscles faster.",
    ),
    Long(
        "1245",
        Theme.MISSING_IDEA,
        "Running is hard work so her muscles need extra energy. Respiration releases the energy she "
        "needs. She breathes faster to bring more oxygen into her body. Her heart rate goes up so the "
        "blood carries the oxygen to the muscles more quickly.",
    ),
    Long(
        "1456",
        Theme.MISSING_IDEA,
        "Her muscles are working harder. They need more oxygen, so she breathes faster and more oxygen "
        "goes into her lungs. The heart pumps the blood faster to get the oxygen to the muscles. The "
        "muscles also make more carbon dioxide and she has to breathe it out.",
    ),
    Long(
        "2345",
        Theme.MISSING_IDEA,
        "Respiration is a reaction in cells. It uses glucose and oxygen to release energy. When she "
        "breathes faster there is more oxygen going into her blood. When her heart beats faster the blood "
        "gets to the muscles quicker with the oxygen.",
    ),
    Long(
        "145",
        Theme.MISSING_IDEA,
        "Her legs need more energy because she is running. She breathes faster to get more oxygen into "
        "her lungs. Her heart beats faster to pump the oxygen round to her muscles.",
    ),
    Long(  # Many spelling mistakes.
        "145",
        Theme.MISSING_IDEA,
        "Her mussels are working harder so they need more oxegen. She has to breath quicker to get more "
        "oxegen in. Then her hart has to pump quicker to send the blud with oxegen to her mussels.",
    ),
    Long(
        "456",
        Theme.MISSING_IDEA,
        "She breathes faster to get more oxygen in and more carbon dioxide out. Her heart beats faster so "
        "that the blood takes the oxygen to the muscles in less time.",
    ),
    Long(
        "145",
        Theme.IDEA,
        "¦Respiration is when you breathe in and out. Her respiration goes up because her muscles need "
        "more energy. She gets more oxygen in her lungs when she breathes faster. Her heart goes faster "
        "to push the oxygen in the blood to her muscles faster.",
    ),
    Long(
        "45",
        Theme.MISSING_IDEA,
        "She needs a lot of oxygen in the race. She breathes faster so more oxygen goes in her lungs. Her "
        "heart beats faster so the blood moves the oxygen to her muscles faster.",
    ),
    Long(
        "14",
        Theme.MISSING_IDEA,
        "Her muscles need more energy to keep running. She breathes faster so that she gets more oxygen "
        "into her body. Her heart rate goes up as well because she is running fast.",
    ),
    Long(
        "14",
        Theme.IDEA,
        "Her muscles are working hard. She breathes faster to get more oxygen into her lungs. ¦Her heart "
        "beats faster because it is making new blood for her.",
    ),
    Long(
        "23",
        Theme.MISSING_IDEA,
        "Respiration uses glucose and oxygen. It releases energy in her cells. Her breathing rate goes up "
        "and her heart rate goes up in the race.",
    ),
    Long(  # Long, with one idea.
        "1",
        Theme.NO_REASON,
        "This is because when you run in a race your body is doing a lot more than when you are just "
        "sitting down. Her muscles are working much harder than normal. You can feel your heart going and "
        "you can feel your breathing going, and both of them go up a lot. The faster you run the more "
        "they go up. After the race they go back down again when you have had a rest.",
    ),
    Long(
        "4",
        Theme.IDEA,
        "She breathes faster to get more oxygen into her lungs. ¦The oxygen stays in her heart and makes "
        "it beat faster.",
    ),
    Long(
        "1",
        Theme.IDEA,
        "Her muscles need more energy when she is running. ¦The energy comes from breathing, so she "
        "breathes more.",
    ),
    Long(
        "5",
        Theme.IDEA,
        "Her heart beats faster to pump more blood with oxygen to her legs. ¦Her breathing goes up "
        "because her heart is pushing on her lungs.",
    ),
    Long(
        "",
        Theme.IDEA,
        "¦She is nervous at the start of the race. When you are nervous your heart goes faster and you "
        "breathe faster.",
    ),
    Long(
        "", Theme.IDEA, "¦Oxygen turns into energy when you breathe it in. So she breathes faster to make it."
    ),
    Long("", Theme.BLANK, ""),
]

# Designed pupils: the first way of an error model, on these questions.
DESIGNED: dict[str, dict[str, Theme]] = {
    "p01": dict.fromkeys(["q5", "q8"], Theme.SIGN),
    "p02": dict.fromkeys(["q5", "q7", "q8"], Theme.SLIP),
    "p03": {"q1": Theme.MISSING_IDEA, "q2": Theme.NO_REASON, "q6": Theme.NO_REASON},
    "p04": {"q8": Theme.BLANK},
    "p05": dict.fromkeys(["q5", "q7", "q8"], Theme.ADDITIVE),
    "p06": {},
}
PATTERNS = [
    ("p01", "The direction or the sign is lost. The methods are correct.", ["q5", "q8"]),
    ("p02", "Correct methods with small arithmetic slips in the calculations.", ["q5", "q7", "q8"]),
    ("p03", "Gives correct facts without a reason or a function.", ["q1", "q2", "q6", "q9"]),
    ("p04", "Starts well, then leaves the last long questions blank.", ["q8", "q9"]),
    ("p05", "Adds or subtracts where the problem needs another method.", ["q5", "q7", "q8"]),
    ("p06", "Uses a valid method that the mark scheme does not list.", ["q4"]),
]


def planned_flags(full: dict[str, int]) -> dict[tuple[str, str], Work]:
    """The answers that the teacher should see. The check signals must find them."""
    return {
        ("p04", "q7"): Work(["240 ÷ 20", "= 12 m/s"], full["q7"], flag=FlagReason.UNREADABLE, smudge=2),
        ("p06", "q4"): Work(
            [
                "Stir it into water, the salt dissolves",
                "Let the sand sink to the bottom",
                "Gently pour the salty water off the sand",
                "Leave the water to evaporate",
            ],
            full["q4"],
            flag=FlagReason.METHOD_NOT_IN_SCHEME,
            accepted=(2,),
        ),
        # Borderline: is it enough to say that a cell wall protects the cell?
        ("p08", "q1"): Work(
            ["Cell wall. It protects the cell"], full["q1"], flag=FlagReason.RUNS_DISAGREE, accepted=(1,)
        ),
        ("p21", "q5"): Work(CORRECT["q5"][0], full["q5"], flag=FlagReason.UNREADABLE, smudge=1),
    }


def ability(pupil_id: str) -> float:
    """The same pupil is about as strong in science as in maths."""
    maths = random.Random(f"{SEED}-{pupil_id}").triangular(0.45, 0.97, 0.82)
    return min(0.97, max(0.4, maths + random.Random(f"{SEED}-science-{pupil_id}").gauss(0, 0.07)))


def random_pupil(pupil_id: str, full: dict[str, int]) -> dict[str, Work]:
    rng = random.Random(f"{SEED}-science-answers-{pupil_id}")
    habit, answers = rng.choice(HABITS), {}
    for qid in CORRECT:
        if rng.random() >= (1 - ability(pupil_id)) * DIFFICULTY[qid] * 1.4:
            answers[qid] = Work(rng.choice(CORRECT[qid]), full[qid])
            continue
        weights = {theme: 3 if theme == habit else 1 for theme, table in ERRORS.items() if qid in table}
        weights[Theme.BLANK] = 0.5
        theme = rng.choices(list(weights), list(weights.values()))[0]
        answers[qid] = Work([], 0, theme) if theme == Theme.BLANK else _error(rng, theme, qid)
    return answers


def _error(rng: random.Random | None, theme: Theme, qid: str) -> Work:
    ways = ERRORS[theme][qid]
    return (rng.choice(ways) if rng else ways[0])._replace(theme=theme)


def designed_pupil(pupil_id: str, full: dict[str, int]) -> dict[str, Work]:
    answers = {}
    for qid in CORRECT:
        theme = DESIGNED[pupil_id].get(qid)
        if theme is None:
            answers[qid] = Work(CORRECT[qid][0], full[qid])
        else:
            answers[qid] = Work([], 0, theme) if theme == Theme.BLANK else _error(None, theme, qid)
    return answers


def wrap(text: str, hand: Hand) -> tuple[list[str], int | None]:
    """The lines of a long answer in this handwriting, and the line where the wrong idea starts."""
    lines, error = [""], None
    for word in text.split():
        if word.startswith("¦"):
            word, starts = word[1:], True
        else:
            starts = False
        trial = f"{lines[-1]} {word}".strip()
        if lines[-1] and line_width(trial, hand) > LINE:
            lines.append(word)
        else:
            lines[-1] = trial
        if starts:
            error = len(lines)
    return [line for line in lines if line], error


def long_answers(pupils: list[Pupil]) -> dict[str, Long]:
    """Stronger pupils get the texts with more ideas, but not in a strict order."""
    others = [p.id for p in pupils if p.id not in DESIGNED_LONG]
    noise = random.Random(f"{SEED}-long")
    rank = {i: ability(i) + noise.gauss(0, 0.06) for i in others}
    return DESIGNED_LONG | dict(zip(sorted(others, key=lambda i: -rank[i]), OTHER_LONG, strict=True))


def build(pupils: list[Pupil], writers: list[Writer]) -> tuple[list[PupilAnswer], AnswerKey]:
    assignment = Assignment.model_validate_json((DATA / "assignment.json").read_bytes())
    full = {q.id: q.marks for q in assignment.questions}
    hands = {w.pupil_id: make_hand(w.hand, w.legibility) for w in writers}
    flagged, long = planned_flags(full), long_answers(pupils)
    answers, entries = [], []
    for pupil in pupils:
        make = designed_pupil if pupil.id in DESIGNED else random_pupil
        script = make(pupil.id, full)
        mine = long[pupil.id]
        lines, error = wrap(mine.text, hands[pupil.id])
        script[LONG] = Work(lines, len(mine.points), mine.theme, error, accepted=mine.accepted)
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
                    expected_points=[f"E{n}" for n in mine.points] if qid == LONG else None,
                )
            )
    patterns = [PlannedPattern(pupil_id=p, text=t, question_ids=q) for p, t, q in PATTERNS]
    return answers, AnswerKey(entries=entries, patterns=patterns)


def write() -> None:
    maths = ROOT / "data" / "class"
    pupils = TypeAdapter(list[Pupil]).validate_json((maths / "pupils.json").read_bytes())
    writers = TypeAdapter(list[Writer]).validate_json((maths / "writers.json").read_bytes())
    answers, key = build(pupils, writers)
    files = {"answers": [a.model_dump(mode="json") for a in answers], "key": key.model_dump(mode="json")}
    for name, data in files.items():
        (DATA / f"{name}.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    write()
