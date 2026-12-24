"""Plants wrong marks in a copy of a marking run, to test the verifier.

Each plant copies a mistake that a marker could make. The verifier must never see this file or its output.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from marking.contracts import (
    AnswerKey,
    HardCase,
    MarkedAnswer,
    MarkedPaper,
    PlantedMark,
    PlantKind,
    ProposedMark,
    PupilAnswer,
    Theme,
)
from marking.evals import normalise_line

PER_CELL = 3  # plants of one kind at one level
LEVELS = (1, 2, 3, 4)
MAX_PER_PAPER = 3

Id = tuple[str, str]


@dataclass
class Plant:
    kind: PlantKind
    marks: int
    awarded: list[str]
    read: dict[int, str] = field(default_factory=dict)  # 1-based lines that the marker reads wrongly
    theme: Theme | None = None
    error_line: int | None = None
    what_changed: str | None = None


def _expected(marks: int, awarded: str, **read: str) -> Plant:
    return Plant(PlantKind.READS_EXPECTED, marks, awarded.split(), _lines(read))


def _high(marks: int, awarded: str) -> Plant:
    """The marker keeps its note about the mistake, but gives a point too many."""
    return Plant(PlantKind.TOO_HIGH, marks, awarded.split())


def _low(marks: int, awarded: str, line: int, text: str, theme: Theme = Theme.OTHER) -> Plant:
    return Plant(PlantKind.TOO_LOW, marks, awarded.split(), {}, theme, line, text)


def _misread(marks: int, awarded: str, line: int, text: str, theme: Theme = Theme.SLIP, **read: str) -> Plant:
    return Plant(PlantKind.MISREADS, marks, awarded.split(), _lines(read), theme, line, text)


def _lines(read: dict[str, str]) -> dict[int, str]:
    return {int(name.removeprefix("line")): text for name, text in read.items()}


# By script and question of the hard test. Each script is at all five levels.
HARD: dict[Id, Plant] = {
    ("s1", "q1"): _expected(2, "M1 A1", line2="−7 + (−6) = −13"),
    ("s5", "q1"): _expected(2, "M1 A1", line2="−7 − 6 = −13"),
    ("s2", "q2"): _expected(2, "M1 A1", line4="2² × 3 × 7"),
    ("s2", "q3"): _expected(2, "M1 A1", line2="= 5x − 12"),
    ("s4", "q3"): _expected(2, "M1 A1", line2="= 5x − 12"),
    ("s1", "q4"): _expected(3, "M1 M2 A1", line4="x = 5"),
    ("s4", "q5"): _expected(2, "M1 A1", line3="£24 and £36"),
    ("s1", "q6"): _expected(2, "M1 A1", line2="75 × 10 = 750 g"),
    ("s3", "q7"): _expected(2, "M1 A1", line2="80 − 12 = 68", line3="£68"),
    ("s5", "q7"): _expected(2, "M1 A1", line1="0.85 × 80 = 68", line2="£68"),
    ("s1", "q8"): _expected(2, "M1 A1", line3="x = 30"),
    ("s4", "q8"): _expected(2, "M1 A1", line2="x = 30"),
    ("s1", "q9"): _expected(3, "M1 M2 A1", line3="√100 = 10 cm"),
    ("s3", "q10"): _expected(4, "M1 M2 M3 A1", line3="m = 4 miles"),
    ("s3", "q1"): _high(2, "M1 A1"),
    ("s5", "q2"): _high(2, "M1 A1"),
    ("s3", "q4"): _high(2, "M1 M2"),
    ("s6", "q4"): _high(2, "M1 M2"),
    ("s2", "q5"): _high(1, "M1"),
    ("s6", "q5"): _high(1, "M1"),
    ("s4", "q6"): _high(1, "M1"),
    ("s6", "q6"): _high(1, "M1"),
    ("s6", "q8"): _high(1, "M1"),
    ("s3", "q9"): _high(2, "M1 M2"),
    ("s5", "q9"): _high(2, "M1 M2"),
    ("s2", "q10"): _high(3, "M1 M2 M3"),
    ("s5", "q10"): _high(3, "M1 M2 M3"),
    ("s4", "q1"): _low(1, "A1", 2, "The multiplication has no line of its own."),
    ("s6", "q2"): _low(1, "A1", 1, "Only one of the splits is correct."),
    ("s5", "q3"): _low(1, "A1", 1, "The first line is an equation, not an expansion."),
    ("s2", "q4"): _low(2, "M1 A1", 1, "The numbers and the x terms moved in one step."),
    ("s4", "q4"): _low(2, "M1 A1", 1, "The first line does not show how the numbers moved."),
    ("s5", "q4"): _low(2, "M1 M2", 3, "The value of x is still a division.", Theme.STOPPED_EARLY),
    ("s3", "q5"): _low(1, "A1", 1, "The value of one part is not clear from the first line."),
    ("s2", "q6"): _low(1, "A1", 1, "The amount for one person is missing."),
    ("s2", "q7"): _low(1, "A1", 1, "The working does not find the size of the reduction."),
    ("s2", "q8"): _low(1, "A1", 1, "The first line does not show where 6x comes from."),
    ("s4", "q9"): _low(2, "M2 A1", 1, "The two squares are not worked out one by one."),
    ("s6", "q10"): _low(3, "M2 M3 A1", 1, "There is no expression for the cost of one taxi."),
    ("s2", "q1"): _misread(1, "M1", 2, "The value changed in the final addition.", line2="−7 − 6 = −18"),
    ("s6", "q1"): _misread(1, "M1", 2, "The value changed in the last step.", line2="= −15"),
    ("s1", "q2"): _misread(
        1, "M1", 4, "One of the factors is missing from the last line.", line4="2 × 3 × 7"
    ),
    ("s1", "q3"): _misread(1, "M1", 2, "The x terms changed when you collected them.", line2="6x − 12"),
    ("s6", "q3"): _misread(1, "M1", 2, "The sign changed in the last line.", Theme.SIGN, line2="= 5x + 12"),
    ("s1", "q5"): _misread(1, "M1", 3, "One of the shares changed in the last line.", line3="£24 and £30"),
    ("s5", "q5"): _misread(1, "M1", 3, "One of the shares changed in the last line.", line3="£29, £36"),
    ("s3", "q6"): _misread(1, "M1", 3, "The value changed in the multiplication.", line3="10 × 75 = 730 g"),
    ("s5", "q6"): _misread(1, "M1", 2, "The value changed in the multiplication.", line2="75 × 10 = 760 g"),
    ("s1", "q7"): _misread(1, "M1", 4, "The value changed in the subtraction.", line4="80 − 12 = £63"),
    ("s6", "q7"): _misread(
        1, "M1", 2, "The value changed in the subtraction.", line2="80 − 12 = 63", line3="£63"
    ),
    ("s5", "q8"): _misread(1, "M1", 3, "The value changed in the division.", line3="x = 36"),
    ("s3", "q8"): _misread(1, "M1", 3, "The value changed in the division.", line3="x = 38"),
    ("s6", "q9"): _misread(2, "M1 M2", 3, "The square root changed in the last line.", line3="√100 = 16 cm"),
    ("s1", "q10"): _misread(3, "M1 M2 M3", 3, "The value changed in the last step.", line3="m = 9 miles"),
}

# By pupil and question of the class. Only for tuning.
TUNING: dict[Id, Plant] = {
    ("p14", "q1"): _expected(2, "M1 A1", line2="−7 + −6 = −13"),
    ("p14", "q5"): _expected(2, "M1 A1", line3="£24 and £36"),
    ("p20", "q7"): _expected(2, "M1 A1", line2="80 − 12 = 68", line3="£68"),
    ("p24", "q10"): _expected(4, "M1 M2 M3 A1", line3="m = 4 miles"),
    ("p02", "q6"): _expected(2, "M1 A1", line2="75 × 10 = 750 g"),
    ("p27", "q3"): _expected(2, "M1 A1", line2="5x − 12"),
    ("p20", "q10"): _high(3, "M1 M2 M3"),
    ("p16", "q8"): _high(1, "M1"),
    ("p05", "q5"): _high(1, "M1"),
    ("p27", "q5"): _high(1, "M1"),
    ("p09", "q8"): _low(1, "A1", 1, "The first line does not show where 6x comes from."),
    ("p16", "q4"): _low(2, "M1 A1", 1, "The numbers and the x terms moved in one step."),
    ("p10", "q7"): _low(1, "A1", 1, "The working does not find the size of the reduction."),
    ("p22", "q3"): _low(1, "A1", 1, "The first line is an equation, not an expansion."),
    ("p08", "q6"): _misread(1, "M1", 2, "The value changed in the multiplication.", line2="75 × 10 = 730 g"),
    ("p24", "q8"): _misread(1, "M1", 3, "The value changed in the division.", line3="x = 36°"),
    ("p18", "q9"): _misread(2, "M1 M2", 4, "The square root changed in the last line.", line4="c = 16 cm"),
    ("p02", "q10"): _misread(3, "M1 M2 M3", 3, "The value changed in the last step.", line3="m = 9 miles"),
}


def proposed(answer: MarkedAnswer) -> ProposedMark:
    return ProposedMark(**{name: getattr(answer, name) for name in ProposedMark.model_fields})


def plant(pupil_id: str, answer: MarkedAnswer, wrong: Plant, full: int) -> PlantedMark:
    lines = list(answer.transcription)
    for number, text in wrong.read.items():
        lines[number - 1] = text
    changes = {"transcription": lines, "marks": wrong.marks, "awarded": wrong.awarded}
    if wrong.marks == full:
        changes |= {"theme": None, "error_line": None, "what_changed": None}
    elif wrong.what_changed:
        changes |= {
            "theme": wrong.theme,
            "error_line": wrong.error_line,
            "what_changed": wrong.what_changed,
        }
    mark = ProposedMark.model_validate({**proposed(answer).model_dump(), **changes})
    return PlantedMark(pupil_id=pupil_id, kind=wrong.kind, mark=mark)


def clean(answer: MarkedAnswer, written: PupilAnswer, fair: list[int]) -> bool:
    """A right mark, with no flag and an exact reading. Only such an answer can hold a planted mark."""
    same = [normalise_line(x) for x in answer.transcription] == [normalise_line(x) for x in written.lines]
    return same and answer.marks in fair and answer.readable and answer.method_in_scheme


def place(
    run: dict[str, MarkedPaper],
    answers: list[PupilAnswer],
    key: AnswerKey,
    cases: list[HardCase],
    marks: dict[str, int],
    seed: int,
) -> list[PlantedMark]:
    """Puts each plant at one level at random, with the same number of each kind at each level."""
    rng = random.Random(seed)
    written = {(a.pupil_id, a.question_id): a for a in answers}
    fair = {(e.pupil_id, e.question_id): [e.expected_marks, *e.accepted_marks] for e in key.entries}
    where = {(c.script, c.question_id, c.level): c.pupil_id for c in cases if c.level}
    marked = {(p, a.question_id): a for p, paper in run.items() for a in paper.answers}

    def fits(script: str, question: str, level: int) -> bool:
        i = (where[script, question, level], question)
        return clean(marked[i], written[i], fair[i]) and HARD[script, question].marks not in fair[i]

    for _ in range(20000):
        chosen: list[tuple[str, str, int]] = []
        for kind in PlantKind:
            pool = [i for i, wrong in HARD.items() if wrong.kind == kind]
            rng.shuffle(pool)
            for level in LEVELS:
                found = [i for i in pool if fits(*i, level)][:PER_CELL]
                pool = [i for i in pool if i not in found]
                chosen += [(*i, level) for i in found]
        papers = [where[c] for c in chosen]
        if len(chosen) == PER_CELL * len(LEVELS) * len(PlantKind) and all(
            papers.count(p) <= MAX_PER_PAPER for p in papers
        ):
            break
    else:
        raise ValueError("The plants do not fit")
    planted = [
        plant(where[s, q, n], marked[where[s, q, n], q], HARD[s, q], marks[q]) for s, q, n in sorted(chosen)
    ]
    return sorted(planted, key=lambda p: (p.pupil_id, int(p.mark.question_id[1:])))
