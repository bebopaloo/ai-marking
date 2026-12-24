"""Draws the tidy example that a pupil sees when the app asks for a paper again.

The question comes from a topic that is not in the homework, so the example cannot give an answer away.
"""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from PIL import Image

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

ROOT = Path(__file__).resolve().parents[2]
IMAGE = "tidy-example.webp"
HEIGHT = 300  # The rest of the answer space is empty.
EXAMPLE = TidyExample(
    question="A train travels 180 miles in 3 hours. Work out its average speed.",
    lines=["speed = distance ÷ time", "= 180 ÷ 3", "= 60 mph"],
    tips=[
        "Start each step on a new line.",
        "Leave a gap between numbers, so that each digit is clear.",
        "If you make a mistake, put one line through it and write it again.",
    ],
    image=IMAGE,
)


def draw(out: Path) -> None:
    """Draws the example with the same code as the pupils' pages, in very neat handwriting."""
    question = Question(
        id="q1",
        number=1,
        title="Average speed",
        text=EXAMPLE.question,
        topic="Example",
        marks=2,
        answer="60 mph",
        worked=EXAMPLE.lines,
        scheme=[SchemePoint(code="M1", marks=2, text="divides distance by time")],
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
        out.mkdir(parents=True, exist_ok=True)
        with Image.open(next(pages.rglob("*.webp"))) as image:
            image.crop((0, 0, image.width, HEIGHT)).save(out / IMAGE, quality=90)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Draw the tidy example.")
    parser.add_argument("--data", type=Path, default=ROOT / "data" / "tidy-example.json")
    parser.add_argument("--images", type=Path, default=ROOT / "web" / "public" / "data")
    args = parser.parse_args(argv)
    draw(args.images)
    args.data.write_text(EXAMPLE.model_dump_json(indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {args.data} and {args.images / IMAGE}")


if __name__ == "__main__":
    main()
