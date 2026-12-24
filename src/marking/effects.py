"""Make a worksheet page look like real pupil work: light pencil, and a phone photo on a desk.

The same input and seed always give the same result.
"""

from __future__ import annotations

import io
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from marking.contracts import AnswerBox, Box

Point = tuple[float, float]
Rect = tuple[float, float, float, float]  # left, top, right, bottom

MARGIN = 14  # The least distance from a page corner to the edge of the photo.
DESKS = [(128, 92, 62), (72, 70, 72), (164, 146, 120), (88, 102, 116), (112, 74, 52)]


def _noise(size: tuple[int, int], rng: random.Random, low: float, high: float) -> Image.Image:
    """Random grey levels from low to high."""
    raw = Image.frombytes("L", size, rng.randbytes(size[0] * size[1]))
    return raw.point([round(low + (high - low) * v / 255) for v in range(256)])


def _patches(
    size: tuple[int, int], cells: tuple[int, int], rng: random.Random, low: float, high: float
) -> Image.Image:
    """Noise that changes slowly across the image."""
    return _noise(cells, rng, low, high).resize(size, Image.Resampling.BICUBIC)


# Pencil


def pencil_ink(seed: str) -> tuple[int, int, int]:
    """A light grey pencil colour on white paper."""
    rng = random.Random(f"pencil-ink:{seed}")
    grey = rng.randint(128, 144)
    return grey, grey + 1, grey + rng.randint(4, 9)  # Graphite is a little blue.


def pencil_texture(mask: Image.Image, seed: str) -> Image.Image:
    """Make an ink mask (mode L) look like light pencil: uneven, grainy and thinner, with no lost strokes."""
    rng = random.Random(f"pencil:{seed}")
    w, h = mask.size
    # The edges of each stroke fade. A very thin stroke has no core, so it stays at this strength.
    thin = ImageChops.lighter(mask.filter(ImageFilter.MinFilter(3)), mask.point(lambda v: v * 7 // 10))
    grain = _noise((w // 2 + 1, h // 2 + 1), rng, 150, 300).resize((w, h), Image.Resampling.BILINEAR)
    pressure = _patches((w, h), (w // 40 + 2, h // 40 + 2), rng, 205, 280)
    return ImageChops.multiply(ImageChops.multiply(thin, grain), pressure)


# Photo


def _solve(rows: list[list[float]]) -> list[float]:
    """Gaussian elimination on an augmented matrix."""
    n = len(rows)
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(rows[r][col]))
        rows[col], rows[pivot] = rows[pivot], rows[col]
        for r in range(n):
            if r != col:
                factor = rows[r][col] / rows[col][col]
                rows[r] = [a - factor * b for a, b in zip(rows[r], rows[col], strict=True)]
    return [rows[i][n] / rows[i][i] for i in range(n)]


def _homography(source: list[Point], target: list[Point]) -> list[float]:
    """The 8 coefficients that map each source point to its target point."""
    rows = []
    for (x, y), (u, v) in zip(source, target, strict=True):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y, u])
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y, v])
    return _solve(rows)


def _project(c: list[float], x: float, y: float) -> Point:
    d = c[6] * x + c[7] * y + 1
    return (c[0] * x + c[1] * y + c[2]) / d, (c[3] * x + c[4] * y + c[5]) / d


def _corners(rect: Rect) -> list[Point]:
    left, top, right, bottom = rect
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


def _page_corners(width: int, height: int, rng: random.Random) -> list[Point]:
    """Where the four page corners are in the photo: moved, turned, and all inside it."""
    angle = math.radians(rng.uniform(2, 5) * rng.choice([-1, 1]))
    cos, sin = math.cos(angle), math.sin(angle)
    points = []
    for x, y in _corners((0, 0, width, height)):
        x += rng.uniform(-0.06, 0.06) * width - width / 2
        y += rng.uniform(-0.04, 0.04) * width - height / 2
        points.append((x * cos - y * sin, x * sin + y * cos))
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    span_x, span_y = max(xs) - min(xs), max(ys) - min(ys)
    scale = min((width - 2 * MARGIN) / span_x, (height - 2 * MARGIN) / span_y)
    # The page is rarely in the middle of the photo.
    dx = MARGIN + rng.random() * (width - 2 * MARGIN - span_x * scale) - min(xs) * scale
    dy = MARGIN + rng.random() * (height - 2 * MARGIN - span_y * scale) - min(ys) * scale
    return [(x * scale + dx, y * scale + dy) for x, y in points]


def _desk(size: tuple[int, int], rng: random.Random) -> Image.Image:
    w, h = size
    desk = Image.new("RGB", size, rng.choice(DESKS))
    streaks = _patches(size, (rng.randint(5, 9), 260), rng, 215, 255)
    grain = _noise((w // 3, h // 3), rng, 225, 255).resize(size, Image.Resampling.BILINEAR)
    shade = ImageChops.multiply(streaks, grain)
    return ImageChops.multiply(desk, Image.merge("RGB", (shade, shade, shade)))


def _shadow(size: tuple[int, int], rng: random.Random) -> Image.Image:
    """The soft shape of a phone or a hand that comes in from one side, as a mask."""
    w, h = size[0] // 4, size[1] // 4
    shape = Image.new("L", (w * 2, h * 2), 0)
    draw = ImageDraw.Draw(shape)
    cx, cy = w, h  # The middle of the drawing.
    if rng.random() < 0.5:  # A phone.
        draw.rounded_rectangle([cx - 0.27 * w, cy - 0.3 * h, cx + 0.27 * w, cy + h], 30, fill=255)
    else:  # A hand: a palm, four fingers, a thumb and the arm.
        r = 0.21 * w
        draw.ellipse([cx - r * 1.3, cy - r, cx + r * 1.3, cy + r * 1.6], fill=255)
        for i, length in enumerate([1.8, 2.3, 2.1, 1.5]):
            x = cx + (i - 1.5) * r * 0.62
            end = (x + (i - 1.5) * r * 0.14, cy - r * length)
            draw.line([(x, cy), end], fill=255, width=round(r * 0.6))
            tip = r * 0.3
            draw.ellipse([end[0] - tip, end[1] - tip, end[0] + tip, end[1] + tip], fill=255)
        draw.line([(cx - r, cy + r), (cx - 2.3 * r, cy - 0.5 * r)], fill=255, width=round(r * 0.6))
        draw.line([(cx, cy + r), (cx + r, cy + h)], fill=255, width=round(r * 1.9))
    # The arm end of the shape points at the nearest edge, so the shadow enters from outside.
    turn, x, y = rng.choice(
        [
            (0, rng.uniform(0.2, 0.8) * w, 0.82 * h),
            (90, 0.82 * w, rng.uniform(0.3, 0.8) * h),
            (-90, 0.18 * w, rng.uniform(0.3, 0.8) * h),
        ]
    )
    shape = shape.rotate(turn + rng.uniform(-25, 25), Image.Resampling.BILINEAR)
    left, top = round(cx - x), round(cy - y)
    shape = shape.crop((left, top, left + w, top + h))
    return shape.filter(ImageFilter.GaussianBlur(rng.uniform(7, 12))).resize(size, Image.Resampling.BILINEAR)


def _gradient(size: tuple[int, int], angle: float, low: float, high: float) -> Image.Image:
    """A grey ramp from low to high in the direction of the angle."""
    cos, sin = math.cos(angle), math.sin(angle)
    reach = abs(cos) + abs(sin)
    ramp = (((x / 31 - 0.5) * cos + (y / 31 - 0.5) * sin) / reach + 0.5 for y in range(32) for x in range(32))
    # A low value below 0 keeps that part of the ramp flat at 0.
    levels = bytes(max(round(low + (high - low) * v), 0) for v in ramp)
    return Image.frombytes("L", (32, 32), levels).resize(size, Image.Resampling.BILINEAR)


def _light(photo: Image.Image, rng: random.Random) -> Image.Image:
    """Warm light that falls off to one side, and a shadow over part of the page."""
    ramp = _gradient(photo.size, rng.uniform(0, math.tau), rng.uniform(190, 215), 255)
    warm = (1.0, rng.uniform(0.94, 0.97), rng.uniform(0.84, 0.90))
    light = Image.merge("RGB", [ramp.point([round(v * k) for v in range(256)]) for k in warm])
    photo = ImageChops.multiply(photo, light)
    strength = rng.uniform(0.26, 0.36)
    shade = _shadow(photo.size, rng)
    # A shadow takes away more of the warm light than of the blue.
    keep = [shade.point([round(255 - strength * k * v) for v in range(256)]) for k in (1.06, 1.0, 0.86)]
    return ImageChops.multiply(photo, Image.merge("RGB", keep))


def _camera(photo: Image.Image, rng: random.Random) -> Image.Image:
    """Soft focus, sensor noise and JPEG artefacts."""
    soft = photo.filter(ImageFilter.GaussianBlur(0.8))
    softer = photo.filter(ImageFilter.GaussianBlur(1.6))
    side = _gradient(photo.size, rng.uniform(0, math.tau), -200, 255)
    photo = Image.composite(softer, soft, side)
    shared = _noise(photo.size, rng, 117, 139)
    noise = [ImageChops.add(shared, _noise(photo.size, rng, 124, 132), offset=-128) for _ in range(3)]
    photo = ImageChops.add(photo, Image.merge("RGB", noise), offset=-128)
    jpeg = io.BytesIO()
    photo.save(jpeg, "JPEG", quality=rng.randint(45, 60))
    return Image.open(jpeg).convert("RGB")


def _bounds(c: list[float], rect: Rect, size: tuple[int, int]) -> Rect:
    """The upright rectangle around the moved rectangle, clipped to the photo."""
    xs, ys = zip(*(_project(c, x, y) for x, y in _corners(rect)), strict=True)
    return max(min(xs), 0), max(min(ys), 0), min(max(xs), size[0]), min(max(ys), size[1])


def _move_box(c: list[float], answer: AnswerBox, size: tuple[int, int]) -> AnswerBox:
    old = answer.box
    left, top, right, bottom = _bounds(c, (old.x, old.y, old.x + old.w, old.y + old.h), size)
    left, top, right, bottom = math.floor(left), math.floor(top), math.ceil(right), math.ceil(bottom)
    w, h = right - left, bottom - top
    lines = []
    for line in answer.lines:
        x, y = old.x + line.x * old.w, old.y + line.y * old.h
        x0, y0, x1, y1 = _bounds(c, (x, y, x + line.w * old.w, y + line.h * old.h), size)
        fx0, fx1 = (round(min(max((v - left) / w, 0), 1), 4) for v in (x0, x1))
        fy0, fy1 = (round(min(max((v - top) / h, 0), 1), 4) for v in (y0, y1))
        lines.append(Box(x=fx0, y=fy0, w=fx1 - fx0, h=fy1 - fy0))
    return answer.model_copy(update={"box": Box(x=left, y=top, w=w, h=h), "lines": lines})


def photograph(page: Image.Image, boxes: list[AnswerBox], seed: str) -> tuple[Image.Image, list[AnswerBox]]:
    """Make a flat page look like a phone photo on a desk. Return the photo and the boxes moved with it."""
    rng = random.Random(f"photo:{seed}")
    size = width, height = page.size
    flat = _corners((0, 0, width, height))
    quad = _page_corners(width, height, rng)
    # Pillow asks where each output pixel comes from, so its mapping goes from the photo to the page.
    back = _homography(quad, flat)
    warp = (size, Image.Transform.PERSPECTIVE, back)
    sheet = page.convert("RGB").transform(*warp, Image.Resampling.BICUBIC)
    mask = Image.new("L", size, 255).transform(*warp, Image.Resampling.BILINEAR)
    desk = _desk(size, rng)
    # The sheet lies a little above the desk, so it has a thin shadow of its own.
    lift = ImageChops.offset(mask, 6, 9).filter(ImageFilter.GaussianBlur(7))
    desk.paste((20, 16, 14), (0, 0), lift.point(lambda v: v * 6 // 10))
    desk.paste(sheet, (0, 0), mask)
    photo = _camera(_light(desk, rng), rng)
    forward = _homography(flat, quad)
    return photo, [_move_box(forward, b, size) for b in boxes]
