"""Draws the tidy example that a pupil sees when the app asks for a paper again.

The question comes from a topic that is not in the homework, so the example cannot give an answer away.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from PIL import Image

from marking.classes import APP, DATA, dump
from marking.contracts import (
    Assignment,
    Practice,
    Pupil,
    PupilAnswer,
    Question,
    SchemePoint,
    TidyExample,
    Writer,
)
from marking.pages import crop_answers, render_pages

HEIGHT = 300  # The rest of the answer space is empty.
TIPS = [
    "Start each step on a new line.",
    "Leave a gap between numbers, so that each digit is clear.",
    "If you make a mistake, put one line through it and write it again.",
]
EXAMPLE = TidyExample(
    question="A box has a mass of 6 kg. Gravity is 10 N/kg. Find its weight.",
    lines=["weight = mass × gravity", "= 6 × 10", "= 60 N"],
    tips=TIPS,
    image="tidy-EXAMPLE.webp",
)


def draw(out: Path) -> None:
    """Draws the example with the same code as the pupils' pages, in very neat handwriting."""
    question = Question(
        id="q1",
        number=1,
        title="Example",
        text=EXAMPLE.question,
        topic="Example",
        marks=2,
        answer=EXAMPLE.lines[-1],
        worked=EXAMPLE.lines,
        scheme=[SchemePoint(code="M1", marks=2, text="shows the method")],
        practice=Practice(text="None", accepted=[]),
    )
    assignment = Assignment(
        id="tidy", title="Example", class_name="Example", teacher="Example", credit="", questions=[question]
    )
    pupil = Pupil(id="tidy", name="Example")
    answer = PupilAnswer(pupil_id=pupil.id, question_id=question.id, lines=EXAMPLE.lines)
    writer = Writer(pupil_id=pupil.id, hand="tidy", legibility=1)
    with tempfile.TemporaryDirectory() as folder:
        pages = Path(folder)
        render_pages(assignment, [pupil], [answer], [writer], pages)
        crop_answers(pages, pages)
        file = out / EXAMPLE.image
        file.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(next(pages.rglob("*.webp"))) as image:
            image.crop((0, 0, image.width, HEIGHT)).save(file, quality=90)


def main() -> None:
    draw(APP)
    dump(DATA / "tidy-EXAMPLE.json", EXAMPLE.model_dump(mode="json"))


if __name__ == "__main__":
    main()
