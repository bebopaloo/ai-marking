"""Draw each pupil's homework as worksheet page images, and cut one image for each answer.

The same input always gives the same bytes. The page layout uses only the questions, the pupil and
the handwriting, so nothing from the answer key can reach a page.
"""

from __future__ import annotations

import argparse
import math
import random
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from itertools import repeat
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from pydantic import TypeAdapter

from marking.contracts import AnswerBox, Assignment, Box, Pupil, PupilAnswer, Question, Writer

FONT_DIR = Path(__file__).parents[2] / "assets" / "fonts"
PRINT, BOLD = "atkinson-hyperlegible-400", "atkinson-hyperlegible-700"
DRAWN = "√π≈"  # None of the fonts has these, so the code draws them as pen strokes.
# The handwriting fonts draw ² and ³ very small, so the code raises a normal digit instead.
RAISED = {"²": "2", "³": "3"}
RAISED_SCALE = 0.68

WIDTH, HEIGHT = 1240, 1754
LEFT, RIGHT = 60, 1180  # The left and right edges of each answer box.
TOP, BOTTOM, GAP = 200, 1704, 12
WRITE_LEFT, WRITE_RIGHT = LEFT + 70, RIGHT - 20
MAX_LINE_HEIGHT, MAX_DIGIT_HEIGHT = 74, 32
CROP_WIDTH = 900

PAPER, GRID, MARGIN = (253, 252, 248), (198, 216, 234), (226, 140, 140)
BLACK, GREY = (25, 25, 28), (105, 105, 112)
INKS = [(24, 52, 150), (30, 34, 56), (18, 70, 170), (44, 44, 50)]


# Text


@cache
def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / f"{name}.ttf"), size, layout_engine=ImageFont.Layout.BASIC)


@cache
def charset(name: str) -> frozenset[int]:
    return frozenset(TTFont(FONT_DIR / f"{name}.ttf").getBestCmap())


@cache
def digit_height(name: str) -> float:
    """The height of a digit for each unit of font size. The fonts differ a lot."""
    return -font(name, 200).getbbox("0", anchor="ls")[1] / 200


def runs(text: str, name: str) -> Iterator[tuple[str | None, str]]:
    """Split text into (font name, text) runs. A font name of None means a drawn glyph."""
    current, run = name, ""
    for char in text:
        if char in DRAWN or (char in RAISED and name not in (PRINT, BOLD)):
            use = None
        elif ord(char) in charset(name):
            use = name
        elif ord(char) in charset(PRINT):
            use = PRINT
        else:
            raise ValueError(f"no font can draw {char!r} (U+{ord(char):04X})")
        if run and (use != current or use is None):
            yield current, run
            run = ""
        current, run = use, run + char
    if run:
        yield current, run


def text_width(text: str, name: str, size: int) -> float:
    width = 0.0
    for use, run in runs(text, name):
        if use is not None:
            width += font(use, size).getlength(run)
        elif run in RAISED:
            width += font(name, round(size * RAISED_SCALE)).getlength(RAISED[run])
        else:
            width += digit_height(name) * size * 1.05
    return width


def draw_text(draw: ImageDraw.ImageDraw, x: float, y: float, text: str, name: str, size: int, fill) -> None:
    """Draw text with its baseline at y."""
    for use, run in runs(text, name):
        if use is None and run in RAISED:
            raised = y - digit_height(name) * size * 0.5
            draw.text(
                (x, raised), RAISED[run], font=font(name, round(size * RAISED_SCALE)), fill=fill, anchor="ls"
            )
        elif use is None:
            draw_glyph(draw, x, y, run, digit_height(name) * size, fill)
        else:
            draw.text((x, y), run, font=font(use, size), fill=fill, anchor="ls")
        x += text_width(run, name, size)


def draw_glyph(draw: ImageDraw.ImageDraw, x: float, y: float, char: str, h: float, fill) -> None:
    """Draw √, π or ≈ in a box that is h high, the height of a digit."""
    strokes = {
        "√": [[(0.02, 0.5), (0.2, 0.58), (0.45, 0.0), (0.75, 1.3), (1.05, 1.3)]],
        "π": [
            [(0.08, 0.68), (0.95, 0.68)],
            [(0.36, 0.68), (0.22, 0.0)],
            [(0.68, 0.68), (0.72, 0.1), (0.85, 0.02)],
        ],
        "≈": [
            [(0.1, level), (0.3, level + 0.14), (0.66, level - 0.06), (0.9, level + 0.08)]
            for level in (0.55, 0.25)
        ],
    }
    pen = max(2, round(h / 11))
    for stroke in strokes[char]:
        draw.line([(x + h * a, y - h * b) for a, b in stroke], fill=fill, width=pen, joint="curve")


def wrap(text: str, name: str, size: int, width: float) -> list[str]:
    lines = [""]
    for word in text.split():
        trial = f"{lines[-1]} {word}".strip()
        if lines[-1] and text_width(trial, name, size) > width:
            lines.append(word)
        else:
            lines[-1] = trial
    return lines


# Layout


def paginate(questions: list[Question]) -> list[list[Question]]:
    """Share the questions between pages, three or four to a page where the count allows it."""
    count = math.ceil(len(questions) / 4)
    base, extra = divmod(len(questions), count)
    pages, start = [], 0
    for n in range(count):
        end = start + base + (n < extra)
        pages.append(questions[start:end])
        start = end
    return pages


def printed_lines(question: Question) -> list[str]:
    return wrap(question.text, PRINT, 30, RIGHT - LEFT - 250)


def printed_height(question: Question) -> int:
    return 28 + 40 * len(printed_lines(question))


def blank_page(assignment: Assignment, pupil: Pupil, number: int, total: int) -> Image.Image:
    page = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(page)
    for x in range(20, WIDTH, 38):
        draw.line([(x, 0), (x, HEIGHT)], fill=GRID)
    for y in range(10, HEIGHT, 38):
        draw.line([(0, y), (WIDTH, y)], fill=GRID)
    draw.line([(LEFT + 55, 0), (LEFT + 55, HEIGHT)], fill=MARGIN, width=2)
    draw.rectangle([LEFT, 40, RIGHT, 180], fill="white", outline=BLACK, width=2)
    size = 40
    while text_width(assignment.title, BOLD, size) > RIGHT - LEFT - 260:
        size -= 2
    draw_text(draw, LEFT + 24, 100, assignment.title, BOLD, size, BLACK)
    draw_text(draw, LEFT + 24, 153, f"Name: {pupil.name}", PRINT, 32, BLACK)
    draw_text(draw, RIGHT - 190, 100, assignment.class_name, PRINT, 28, GREY)
    draw_text(draw, RIGHT - 190, 153, f"Page {number} of {total}", PRINT, 28, GREY)
    size = 20
    while text_width(assignment.credit, PRINT, size) > RIGHT - LEFT:
        size -= 1
    draw.rectangle([LEFT - 8, 1716, LEFT + text_width(assignment.credit, PRINT, size) + 8, 1744], fill=PAPER)
    draw_text(draw, LEFT, 1737, assignment.credit, PRINT, size, GREY)
    return page


def print_question(draw: ImageDraw.ImageDraw, question: Question, top: int) -> None:
    bottom = top + printed_height(question)
    draw.rectangle([LEFT + 8, top, RIGHT - 8, bottom], fill="white", outline=GREY, width=2)
    draw_text(draw, LEFT + 24, top + 45, f"{question.number}.", BOLD, 32, BLACK)
    for i, line in enumerate(printed_lines(question)):
        draw_text(draw, LEFT + 80, top + 45 + 40 * i, line, PRINT, 30, BLACK)
    marks = f"[{question.marks} mark{'' if question.marks == 1 else 's'}]"
    draw_text(draw, RIGHT - 28 - text_width(marks, PRINT, 26), top + 45, marks, PRINT, 26, GREY)


# Handwriting


def handwrite(
    text: str, name: str, size: int, slant: float, rng: random.Random, only: int | None = None
) -> Image.Image:
    """An ink mask for one line. With `only`, the mask holds just that character, in the same place."""
    pad = size
    width = round(text_width(text, name, size) * 1.08) + 3 * pad
    mask = Image.new("L", (width, 3 * size), 0)
    draw = ImageDraw.Draw(mask)
    x, baseline, index = float(pad), 2 * size, 0
    for word in text.split(" "):
        y = baseline + rng.uniform(-0.035, 0.035) * size
        if only is None:
            draw_text(draw, x, y, word, name, size, 255)
        elif index <= only < index + len(word):
            before = text_width(word[: only - index], name, size)
            draw_text(draw, x + before, y, word[only - index], name, size, 255)
        x += text_width(word, name, size) + text_width(" ", name, size) * rng.uniform(0.95, 1.3)
        index += len(word) + 1
    # Lean the letters about the baseline, then tilt the whole line a little.
    mask = mask.transform(
        mask.size, Image.Transform.AFFINE, (1, slant, -slant * baseline, 0, 1, 0), Image.Resampling.BICUBIC
    )
    return mask.rotate(rng.uniform(-0.45, 0.45), Image.Resampling.BICUBIC, center=(pad, baseline))


def important_digit(text: str) -> int:
    """The last full-size digit on the line. It is usually part of the result."""
    digits = [i for i, char in enumerate(text) if char in "0123456789"]
    return digits[-1] if digits else len(text.rstrip()) - 1


def smudge(page: Image.Image, digit: tuple[int, int, int, int], limit, ink, rng: random.Random) -> None:
    """Smear a blot over one digit, so that only its edges show. Nothing changes outside `limit`."""
    left, top, right, bottom = digit
    w, h = max(right - left, 10), bottom - top
    cx, cy = (left + right) / 2, top + h * rng.uniform(0.55, 0.64)
    blot = Image.new("L", page.size, 0)
    draw = ImageDraw.Draw(blot)

    def dab(x, y, rx, ry, alpha):
        draw.ellipse([x - rx, y - ry, x + rx, y + ry], fill=alpha)

    for i in range(5):  # The wet drag of a thumb, to the right and down.
        dab(cx + w * 0.13 * i, cy + h * 0.04 * i, w * 0.45, h * 0.24, 110 - 18 * i)
    dab(cx, cy, w * 0.64, h * 0.47, 250)
    for _ in range(6):
        dab(cx + rng.uniform(-0.3, 0.3) * w, cy + rng.uniform(-0.2, 0.2) * h, w * 0.3, h * 0.25, 248)
    blot = blot.filter(ImageFilter.GaussianBlur(2))
    inside = Image.new("L", page.size, 0)
    ImageDraw.Draw(inside).rectangle(limit, fill=255)
    # The blot is ink, so the strokes under it do not show through.
    page.paste(Image.new("RGB", page.size, ink), (0, 0), ImageChops.multiply(blot, inside))


def write_answer(
    page: Image.Image, answer: PupilAnswer, writer: Writer, top: int, bottom: int
) -> list[tuple[int, int, int, int]]:
    """Write the pupil's lines between top and bottom. Return the pixel bounds of each line."""
    if not answer.lines:
        return []
    style = random.Random(writer.hand)
    ink = style.choice(INKS)
    slant = style.uniform(-0.04, 0.14)
    name = f"{style.choice(['caveat', 'patrick-hand', 'kalam'])}-400"
    line_height = min(MAX_LINE_HEIGHT, (bottom - top) / len(answer.lines))
    height = min(MAX_DIGIT_HEIGHT, line_height * 0.5) * style.uniform(0.92, 1.0)
    bounds, smudged = [], None
    for i, text in enumerate(answer.lines):
        seed = f"{writer.hand}:{answer.question_id}:{i}"
        rng = random.Random(seed)
        size = round(height / digit_height(name) * rng.uniform(0.95, 1.05))
        indent = rng.uniform(0, 45)
        while text_width(text, name, size) * 1.08 > WRITE_RIGHT - WRITE_LEFT - indent:
            size -= 1
        lean = slant + rng.uniform(-0.025, 0.025)
        state = rng.getstate()
        mask = handwrite(text, name, size, lean, rng)
        ink_box = mask.point(lambda v: 255 if v > 40 else 0).getbbox()
        if ink_box is None:
            bounds.append((WRITE_LEFT, round(top + i * line_height), WRITE_LEFT + 1, round(top + 1)))
            continue
        baseline = top + (i + 0.72) * line_height
        x = round(WRITE_LEFT + indent - ink_box[0])
        x = min(x, WRITE_RIGHT - ink_box[2])
        y = round(baseline - 2 * size)
        y = max(min(y, bottom - ink_box[3]), top - ink_box[1])
        page.paste(Image.new("RGB", mask.size, ink), (x, y), mask)
        line = (x + ink_box[0], y + ink_box[1], x + ink_box[2], y + ink_box[3])
        bounds.append(line)
        if answer.smudge_line == i + 1:
            rng.setstate(state)
            digit = handwrite(text, name, size, lean, rng, only=important_digit(text)).getbbox()
            if digit:
                smudged = (x + digit[0], y + digit[1], x + digit[2], y + digit[3]), line, seed
    if smudged:  # Last, so that no later line writes over the blot.
        digit, line, seed = smudged
        limit = (line[0] - 4, line[1] - 4, line[2] + 14, line[3] + 6)
        smudge(page, digit, limit, ink, random.Random(f"smudge:{seed}"))
    return bounds


# Pages and crops


def render_pupil(
    assignment: Assignment, pupil: Pupil, answers: dict[str, PupilAnswer], writer: Writer, out_dir: Path
) -> list[AnswerBox]:
    boxes = []
    pages = paginate(assignment.questions)
    for number, questions in enumerate(pages, 1):
        page = blank_page(assignment, pupil, number, len(pages))
        draw = ImageDraw.Draw(page)
        mine = [
            answers.get(q.id) or PupilAnswer(pupil_id=pupil.id, question_id=q.id, lines=[]) for q in questions
        ]
        # A question with more marks, or with more lines of writing, gets more of the page.
        weights = [max(q.marks + 2, len(a.lines) + 1) for q, a in zip(questions, mine, strict=True)]
        spare = BOTTOM - TOP - GAP * (len(questions) - 1) - sum(printed_height(q) + 24 for q in questions)
        top = TOP
        for question, answer, weight in zip(questions, mine, weights, strict=True):
            space = spare * weight // sum(weights)
            height = printed_height(question) + 24 + space
            print_question(draw, question, top + 6)
            write_top = top + 6 + printed_height(question) + 8
            bounds = write_answer(page, answer, writer, write_top, top + height - 6)
            boxes.append(
                AnswerBox(
                    pupil_id=pupil.id,
                    question_id=question.id,
                    page=number,
                    box=Box(x=LEFT, y=top, w=RIGHT - LEFT, h=height),
                    lines=[
                        Box(
                            x=round((x0 - LEFT) / (RIGHT - LEFT), 4),
                            y=round((y0 - top) / height, 4),
                            w=round((x1 - x0) / (RIGHT - LEFT), 4),
                            h=round((y1 - y0) / height, 4),
                        )
                        for x0, y0, x1, y1 in bounds
                    ],
                )
            )
            top += height + GAP
        page.save(out_dir / f"{pupil.id}-{number}.png")
    return boxes


BOXES = TypeAdapter(list[AnswerBox])


def render_pages(
    assignment: Assignment,
    pupils: list[Pupil],
    answers: list[PupilAnswer],
    writers: list[Writer],
    out_dir: Path | str,
) -> list[AnswerBox]:
    """Write <pupil>-<page>.png for every pupil, and boxes.json."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    mine = {p.id: {a.question_id: a for a in answers if a.pupil_id == p.id} for p in pupils}
    hands = {w.pupil_id: w for w in writers}
    with ProcessPoolExecutor() as pool:
        done = pool.map(
            render_pupil,
            repeat(assignment),
            pupils,
            (mine[p.id] for p in pupils),
            (hands[p.id] for p in pupils),
            repeat(out_dir),
        )
        boxes = [box for pupil_boxes in done for box in pupil_boxes]
    (out_dir / "boxes.json").write_bytes(BOXES.dump_json(boxes, indent=1))
    return boxes


def crop_page(page_path: Path, boxes: list[AnswerBox], crops: Path) -> None:
    with Image.open(page_path) as page:
        for b in boxes:
            crop = page.crop((b.box.x, b.box.y, b.box.x + b.box.w, b.box.y + b.box.h))
            size = (CROP_WIDTH, round(crop.height * CROP_WIDTH / crop.width))
            crop = crop.resize(size, Image.Resampling.LANCZOS)
            crop.save(crops / f"{b.pupil_id}-{b.question_id}.webp", quality=88)


def crop_answers(pages_dir: Path | str, out_dir: Path | str) -> None:
    """Write <out_dir>/crops/<pupil>-<question>.webp for every box in <pages_dir>/boxes.json."""
    pages_dir, crops = Path(pages_dir), Path(out_dir) / "crops"
    crops.mkdir(parents=True, exist_ok=True)
    by_page: dict[str, list[AnswerBox]] = {}
    for box in BOXES.validate_json((pages_dir / "boxes.json").read_bytes()):
        by_page.setdefault(f"{box.pupil_id}-{box.page}.png", []).append(box)
    with ProcessPoolExecutor() as pool:
        list(pool.map(crop_page, (pages_dir / n for n in by_page), by_page.values(), repeat(crops)))


def main() -> None:
    parser = argparse.ArgumentParser(description="Draw the worksheet pages.")
    parser.add_argument("--answers", type=Path, required=True)
    parser.add_argument("--assignment", type=Path, required=True)
    parser.add_argument("--pupils", type=Path, required=True)
    parser.add_argument("--writers", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="folder for the pages and boxes.json")
    parser.add_argument("--crops", type=Path, help="also write <dir>/crops/<pupil>-<question>.webp")
    args = parser.parse_args()
    assignment = Assignment.model_validate_json(args.assignment.read_bytes())
    pupils = TypeAdapter(list[Pupil]).validate_json(args.pupils.read_bytes())
    answers = TypeAdapter(list[PupilAnswer]).validate_json(args.answers.read_bytes())
    writers = TypeAdapter(list[Writer]).validate_json(args.writers.read_bytes())
    boxes = render_pages(assignment, pupils, answers, writers, args.out)
    if args.crops:
        crop_answers(args.out, args.crops)
    print(f"{len(pupils)} pupils, {len(boxes)} answers")


if __name__ == "__main__":
    main()
