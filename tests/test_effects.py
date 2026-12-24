import io
import itertools

import pytest
from PIL import Image, ImageChops, ImageDraw

from marking.contracts import AnswerBox, Box
from marking.effects import pencil_ink, pencil_texture, photograph

SIZE = (1240, 1754)
PAPER = (253, 252, 248)
SEEDS = [f"seed-{n}" for n in range(6)]
# Red, green and blue marks stay apart from each other and from the desk after the light changes.
COLOURS = [(230, 0, 0), (0, 170, 0), (0, 0, 230)]


def png(image: Image.Image) -> bytes:
    out = io.BytesIO()
    image.save(out, "PNG")
    return out.getvalue()


def answer_box(x, y, w, h, lines=()) -> AnswerBox:
    return AnswerBox(pupil_id="p01", question_id="q1", page=1, box=Box(x=x, y=y, w=w, h=h), lines=list(lines))


def coloured(photo: Image.Image, colour) -> Image.Image:
    """A mask of the pixels where the colour's own channel is far above the other two."""
    bands = photo.split()
    main = colour.index(max(colour))
    others = ImageChops.lighter(*(band for i, band in enumerate(bands) if i != main))
    return ImageChops.subtract(bands[main], others).point(lambda v: 255 if v > 60 else 0)


def pixels(box: Box) -> tuple[int, int, int, int]:
    return round(box.x), round(box.y), round(box.x + box.w), round(box.y + box.h)


def test_the_same_seed_gives_the_same_bytes_and_other_seeds_differ():
    page = Image.new("RGB", SIZE, PAPER)
    first, _ = photograph(page, [], "a")
    assert first.size == SIZE and first.mode == "RGB"
    assert png(first) == png(photograph(page, [], "a")[0])
    assert png(first) != png(photograph(page, [], "b")[0])


@pytest.mark.parametrize("seed", SEEDS)
def test_moved_boxes_contain_their_marks(seed):
    page = Image.new("RGB", SIZE, PAPER)
    draw = ImageDraw.Draw(page)
    boxes = []
    for i, (colour, top) in enumerate(zip(COLOURS, [200, 700, 1200], strict=True)):
        box = (60, top, 1120, 480)
        line = Box(x=0.1 + 0.2 * i, y=0.3, w=0.3, h=0.15)
        x, y = box[0] + line.x * box[2], box[1] + line.y * box[3]
        draw.rectangle([x, y, x + line.w * box[2] - 1, y + line.h * box[3] - 1], fill=colour)
        boxes.append(answer_box(*box, [line]))
    photo, moved = photograph(page, boxes, seed)
    for colour, new in zip(COLOURS, moved, strict=True):
        left, top, right, bottom = coloured(photo, colour).getbbox()
        line = new.lines[0]
        assert 0 <= line.x and line.x + line.w <= 1 + 1e-9
        assert 0 <= line.y and line.y + line.h <= 1 + 1e-9
        x0, y0 = new.box.x + line.x * new.box.w, new.box.y + line.y * new.box.h
        x1, y1 = x0 + line.w * new.box.w, y0 + line.h * new.box.h
        assert x0 - 3 <= left and right <= x1 + 3
        assert y0 - 3 <= top and bottom <= y1 + 3
        # The line box is close to the mark, not merely large.
        assert right - left > 0.9 * (x1 - x0) and bottom - top > 0.9 * (y1 - y0)


@pytest.mark.parametrize("seed", SEEDS)
def test_the_whole_page_stays_inside_the_photo(seed):
    page = Image.new("RGB", SIZE, PAPER)
    draw = ImageDraw.Draw(page)
    corners = [(x, y) for y in (0, SIZE[1] - 60) for x in (0, SIZE[0] - 60)]
    for (x, y), colour in zip(corners, [*COLOURS, COLOURS[0]], strict=True):
        draw.rectangle([x, y, x + 59, y + 59], fill=colour)
    boxes = [answer_box(x, y, 60, 60) for x, y in corners]
    photo, moved = photograph(page, boxes, seed)
    for new, colour in zip(moved, [*COLOURS, COLOURS[0]], strict=True):
        left, top, right, bottom = pixels(new.box)
        assert 0 <= left < right <= SIZE[0] and 0 <= top < bottom <= SIZE[1]
        # A clipped or lost corner would leave much less colour than a whole 60 pixel square.
        found = coloured(photo.crop((left, top, right, bottom)), colour).histogram()[255]
        assert found > 0.8 * 60 * 60 * 0.7


def contrast(a, b) -> float:
    def luminance(rgb):
        linear = [v / 255 / 12.92 if v <= 10 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in rgb]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    high, low = sorted([luminance(a), luminance(b)], reverse=True)
    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize("seed", SEEDS)
def test_pencil_is_light_but_still_visible(seed):
    ink = pencil_ink(seed)
    assert min(ink) > 100  # Light, not black.
    assert contrast(ink, PAPER) >= 2.2


@pytest.mark.parametrize("width", [1, 3, 6])
def test_pencil_texture_keeps_every_stroke_and_adds_no_ink(width):
    mask = Image.new("L", (600, 200), 0)
    draw = ImageDraw.Draw(mask)
    draw.line([(20, 50), (580, 60)], fill=255, width=width)
    draw.line([(20, 180), (300, 90), (580, 170)], fill=255, width=width)
    draw.ellipse([100, 100, 160, 160], outline=255, width=width)
    out = pencil_texture(mask, "p01")
    assert out.mode == "L" and out.size == mask.size
    # No pixel gains ink.
    assert ImageChops.subtract(out, mask).getbbox() is None
    # Each short piece of each stroke keeps a good share of its ink.
    for x, y in itertools.product(range(0, 600, 20), range(0, 200, 20)):
        region = (x, y, x + 20, y + 20)
        before = sum(mask.crop(region).tobytes())
        if before > 5 * 255:
            assert sum(out.crop(region).tobytes()) > 0.3 * before
    assert sum(out.tobytes()) < 0.9 * sum(mask.tobytes())
    assert out.tobytes() == pencil_texture(mask, "p01").tobytes()
    assert out.tobytes() != pencil_texture(mask, "p02").tobytes()
