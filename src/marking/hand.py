"""Handwriting that code draws as pen strokes. Each hand has its own letter shapes, slant, spacing and pen.

A letter is a few strokes. A stroke is a list of points that the pen follows as a smooth curve, and a
star marks a sharp corner. One unit is the height of a digit, and y goes up from the baseline.
Legibility goes from 1 (very neat) to 5 (very messy). A messy writer rushes: corners get round, loops
stay open, letters touch, and the same letter looks different each time.
"""

from __future__ import annotations

import math
import random
import unicodedata
from dataclasses import dataclass, fields, replace
from functools import cache

from PIL import Image, ImageDraw

Point = tuple[float, float]
Box = tuple[int, int, int, int]

LEVELS = range(1, 6)

# Each character has one or more shapes. Strokes are split by ";".
SHAPES: dict[str, list[str]] = {
    "0": [
        ".35,1 .08,.75 .05,.35 .3,0 .58,.25 .6,.7 .36,1.01",
        ".45,.95 .2,.95 .06,.5 .2,.03 .45,.1 .54,.6 .4,.98",
    ],
    "1": [".16,1 .15,.5 .16,0", ".03,.72 .25,1* .25,0", ".03,.75 .28,1* .28,0 ; .04,0 .52,.01"],
    "2": [
        ".05,.75 .25,1 .5,.85 .43,.5 .05,0* .58,.02",
        ".05,.78 .3,1 .52,.8 .35,.4 .08,.04 .16,.16 .36,.04 .62,.06",
    ],
    "3": [
        ".06,.85 .3,1 .52,.8 .42,.58 .22,.53* .5,.45 .55,.2 .3,0 .04,.12",
        ".05,.97 .5,.97* .24,.6* .52,.45 .5,.12 .25,0 .03,.1",
    ],
    "4": [".14,1 .05,.38* .6,.4 ; .44,.74 .42,0", ".46,0 .46,1* .03,.33* .64,.33"],
    "5": [
        ".5,1 .13,.98* .08,.56* .35,.64 .55,.35 .35,.02 .04,.08",
        ".13,.98 .08,.56* .35,.64 .55,.35 .35,.02 .04,.08 ; .13,.98 .56,1",
    ],
    "6": [
        ".48,1 .2,.75 .06,.35 .2,.02 .48,.1 .5,.4 .3,.52 .1,.33",
        ".3,1 .1,.5 .1,.12 .32,0 .5,.2 .36,.42 .1,.28",
    ],
    "7": [
        ".04,.97 .56,.97* .22,0",
        ".04,.97 .56,.97* .22,0 ; .16,.5 .52,.52",
        ".04,.8 .06,.97* .54,.97* .3,.4 .27,0",
    ],
    "8": [
        ".5,.85 .28,1 .08,.8 .3,.55 .55,.25 .3,0 .05,.22 .3,.52 .5,.8 .47,.92",
        ".3,.55 .08,.75 .3,1 .5,.78 .3,.55* .04,.3 .28,0 .56,.25 .31,.55",
    ],
    "9": [
        ".52,.8 .3,1 .07,.75 .25,.5 .5,.72 .53,.95* .5,0",
        ".52,.8 .3,1 .07,.75 .25,.5 .5,.72 .53,.85 .45,.25 .1,.02",
    ],
    "a": [".45,.5 .25,.58 .05,.3 .2,0 .42,.2 .46,.56* .44,.12 .56,.02"],
    "b": [".08,1 .08,.02* .1,.4 .3,.56 .5,.3 .3,0 .08,.1", ".12,1 .06,.15 .25,0 .46,.25 .28,.5 .1,.36"],
    "c": [".44,.48 .25,.58 .05,.3 .22,0 .46,.1"],
    "d": [".45,.42 .25,.57 .05,.28 .2,0 .42,.15 .48,1* .46,.1 .56,.02"],
    "e": [".06,.3 .46,.34 .3,.58 .06,.35 .2,0 .48,.1", ".42,.5 .24,.58 .1,.44 .24,.32* .06,.18 .2,0 .44,.08"],
    "f": [".45,.92 .28,1 .2,.7 .2,0 ; .04,.55 .42,.55"],
    "g": [".45,.5 .25,.58 .05,.32 .2,.05 .42,.25 .47,.56* .45,-.25 .2,-.4 .03,-.25"],
    "h": [".08,1 .08,0* .1,.38 .3,.57 .42,.4 .42,0"],
    "i": [".1,.55 .1,.08 .17,0 ; .11,.78 .12,.81"],
    "j": [".2,.55 .2,-.25 .02,-.35 ; .2,.78 .21,.81"],
    "k": [".08,1 .08,0 ; .42,.55 .1,.25* .45,0"],
    "l": [".1,1 .1,.1 .2,0", ".1,1 .1,0"],
    "m": [".07,.55 .07,0* .1,.4 .24,.56 .33,.4 .33,0* .36,.4 .5,.56 .6,.4 .6,0"],
    "n": [".08,.55 .08,0* .1,.38 .28,.57 .42,.4 .42,0"],
    "o": [".3,.58 .06,.35 .2,0 .48,.2 .42,.52 .27,.58"],
    "p": [".08,.55 .08,-.4* .09,.35 .3,.57 .5,.3 .28,0 .08,.12"],
    "q": [".45,.5 .25,.58 .05,.3 .2,.02 .42,.22 .46,.56* .46,-.4 .58,-.3"],
    "r": [".08,.55 .08,0* .1,.35 .25,.55 .38,.52"],
    "s": [".4,.5 .22,.58 .08,.44 .26,.3 .42,.15 .22,0 .04,.08"],
    "t": [".2,.9 .2,.15 .3,0 .42,.06 ; .03,.58 .4,.6", ".18,.9 .18,0 ; .02,.58 .36,.58"],
    "u": [".07,.56 .08,.15 .24,0 .42,.2 .44,.56* .44,.1 .55,.02"],
    "v": [".04,.56 .22,0* .42,.57"],
    "w": [".04,.56 .16,0* .3,.45* .44,0* .58,.57", ".05,.55 .08,.08 .24,.04 .3,.45* .34,.05 .52,.08 .56,.56"],
    "x": [
        ".05,.56 .42,0 ; .44,.57 .04,0",
        ".04,.5 .18,.55 .25,.28 .2,.02 .04,.06 ; .52,.5 .38,.56 .29,.28 .34,.02 .54,.06",
    ],
    "y": [
        ".06,.56 .1,.2 .3,.12 .42,.3 .44,.56* .42,-.2 .22,-.4 .05,-.28",
        ".05,.56 .24,.08 ; .45,.57 .1,-.4",
    ],
    "z": [".05,.55 .42,.56* .04,0* .46,.02"],
    "A": [".03,0 .3,1* .6,0 ; .13,.36 .48,.36"],
    "B": [".08,1 .08,0 ; .06,1 .42,.92 .42,.6 .1,.53* .52,.45 .5,.08 .06,0"],
    "C": [".55,.82 .35,1 .08,.7 .1,.2 .35,0 .58,.15"],
    "D": [".08,1 .08,0 ; .04,1 .45,.9 .58,.5 .42,.08 .04,0"],
    "E": [".5,1 .08,1* .08,0* .52,0 ; .08,.53 .42,.53"],
    "F": [".5,1 .08,1* .08,0 ; .08,.53 .4,.53"],
    "G": [".55,.85 .32,1 .07,.7 .08,.2 .32,0 .56,.15 .56,.45* .35,.45"],
    "H": [".08,1 .08,0 ; .52,1 .52,0 ; .08,.52 .52,.52"],
    "I": [".12,1 .12,0", ".2,1 .2,0 ; .04,1 .36,1 ; .04,0 .36,0"],
    "J": [".4,1 .4,.2 .22,0 .04,.15"],
    "K": [".08,1 .08,0 ; .52,1 .09,.45* .55,0"],
    "L": [".08,1 .08,0* .5,0"],
    "M": [".05,0 .1,1* .35,.35* .6,1* .66,0"],
    "N": [".07,0 .07,1* .52,0* .52,1"],
    "O": [".35,1 .06,.7 .1,.15 .38,0 .66,.3 .6,.85 .32,1.01"],
    "P": [".08,0 .08,1 ; .05,.98 .45,.95 .48,.6 .1,.5"],
    "Q": [".35,1 .06,.7 .1,.15 .38,0 .66,.3 .6,.85 .32,1.01 ; .4,.25 .68,-.05"],
    "R": [".08,0 .08,1 ; .05,.98 .45,.95 .46,.6 .1,.52* .52,0"],
    "S": [".5,.88 .28,1 .08,.8 .3,.55 .52,.3 .3,0 .04,.12"],
    "T": [".3,1 .3,0 ; .02,.99 .6,1"],
    "U": [".07,1 .08,.25 .3,0 .52,.25 .53,1"],
    "V": [".03,1 .28,0* .55,1"],
    "W": [".03,1 .2,0* .38,.7* .55,0* .75,1"],
    "X": [".04,1 .54,0 ; .55,1 .03,0"],
    "Y": [".04,1 .28,.5 ; .55,1 .2,0"],
    "Z": [".05,.98 .52,1* .04,0* .56,.02"],
    "+": [".28,.74 .28,.18 ; .02,.46 .55,.46"],
    "−": [".04,.46 .52,.46"],
    "-": [".04,.4 .34,.4"],
    "=": [".04,.6 .52,.6 ; .04,.33 .52,.33"],
    "×": [".08,.7 .46,.24 ; .47,.7 .07,.24"],
    "÷": [".04,.46 .54,.46 ; .28,.73 .3,.75 ; .28,.18 .3,.2"],
    "≈": [".04,.55 .18,.68 .36,.54 .54,.66 ; .04,.3 .18,.43 .36,.29 .54,.41"],
    "π": [".05,.55 .58,.57 ; .2,.55 .15,0 ; .42,.55 .42,.1 .52,0"],
    "(": [".28,1.1 .08,.7 .08,.3 .28,-.1"],
    ")": [".05,1.1 .25,.7 .25,.3 .05,-.1"],
    ".": [".11,.01 .14,.04"],
    ",": [".12,.06 .04,-.14"],
    ":": [".08,.5 .1,.52 ; .08,.04 .1,.06"],
    "/": [".42,1.05 .05,-.05"],
    "%": [".5,1 .1,0 ; .15,.98 .03,.82 .15,.66 .26,.82 .16,.98 ; .47,.34 .36,.18 .47,0 .59,.18 .48,.34"],
    "£": [".5,.82 .36,1 .2,.8 .22,.4 .06,.02* .25,.08 .52,.02 ; .05,.48 .42,.48"],
    "°": [".14,1.05 .04,.93 .14,.8 .25,.93 .15,1.05"],
    "√": [".02,.5 .1,.55 .24,.02* .42,1.16* 1.1,1.17"],
    "'": [".08,1 .06,.82"],
    "?": [".06,.8 .28,1 .48,.8 .26,.5 .26,.28 ; .26,.02 .27,.04"],
    "!": [".1,1 .1,.3 ; .1,.02 .11,.04"],
}
# Marks for French, Spanish and code. An accent sits over the small letter, and a dot gives way to it.
SHAPES |= {
    '"': [".08,1 .06,.8 ; .24,1 .22,.8"],
    ";": [".08,.5 .1,.52 ; .12,.06 .04,-.14"],
    "<": [".5,.76 .06,.46* .5,.16"],
    ">": [".06,.76 .5,.46* .06,.16"],
    "[": [".28,1.08 .08,1.08* .08,-.08* .28,-.08"],
    "]": [".05,1.08 .25,1.08* .25,-.08* .05,-.08"],
    "_": [".02,-.04 .5,-.04"],
    "*": [".22,.86 .22,.5 ; .06,.77 .38,.59 ; .38,.77 .06,.59"],
    "#": [".2,.86 .14,.14 ; .42,.86 .36,.14 ; .04,.62 .54,.62 ; .02,.38 .52,.38"],
    "¿": [".5,-.24 .28,-.42 .08,-.2 .3,.08 .3,.3 ; .3,.52 .31,.54"],
    "¡": [".1,-.4 .1,.3 ; .1,.52 .11,.54"],
}
ACCENTS = {
    "acute": ".2,.7 .36,.92",
    "grave": ".1,.92 .28,.7",
    "hat": ".08,.7 .24,.88* .42,.7",
    "two dots": ".13,.76 .14,.78 ; .36,.76 .37,.78",
    "wave": ".06,.72 .16,.82 .3,.72 .42,.82",
    "tail": ".25,.0 .3,-.14 .14,-.2",
}
ACCENTED = {
    "acute": "éáíóú",
    "grave": "èàù",
    "hat": "êâîôû",
    "two dots": "ëïü",
    "wave": "ñ",
    "tail": "ç",
}
for _accent, _letters in ACCENTED.items():
    for _char in _letters:
        _plain = unicodedata.normalize("NFD", _char)[0]
        _body = ".1,.55 .1,.08 .17,0" if _plain == "i" else SHAPES[_plain][0]
        _mark = ACCENTS[_accent]
        if _plain == "i":  # A narrow letter needs its accent further to the left.
            _mark = {"acute": ".08,.7 .22,.92", "hat": "-.04,.7 .1,.86* .24,.7"}.get(
                _accent, ".02,.76 .03,.78 ; .2,.76 .21,.78"
            )
        SHAPES[_char] = [f"{_body} ; {_mark}"]
RAISED = {"²": "2", "³": "3"}
ROOF = "√"  # Its line runs over the next number, so its width is less than its ink.
CLOSED_LOOPS = "0689aobdgpqe%°"

INKS = [(24, 52, 150), (30, 34, 56), (18, 70, 170), (44, 44, 50), (12, 28, 92), (58, 60, 78)]


@dataclass(frozen=True)
class Mess:
    """How much one level of legibility upsets the writing. All lengths are in digit heights."""

    wobble: float  # Each control point moves by this much, each time.
    tilt: float  # Degrees that a letter turns.
    size: float  # The share by which the size of a letter changes.
    baseline: float
    rush: float  # How strongly the pen cuts corners, from 0 to 1.
    gap: float  # How far a closed loop can stay open.
    crowd: float  # How much space between letters goes away.
    drag: float  # The chance that the pen does not lift between two strokes or letters.


MESS = {
    1: Mess(0.008, 0.8, 0.015, 0.008, 0.0, 0.0, 0.0, 0.0),
    2: Mess(0.020, 2.0, 0.04, 0.020, 0.10, 0.02, 0.02, 0.02),
    3: Mess(0.052, 5.5, 0.11, 0.060, 0.45, 0.10, 0.08, 0.17),
    4: Mess(0.082, 8.5, 0.17, 0.095, 0.75, 0.19, 0.12, 0.33),
    5: Mess(0.118, 12.0, 0.24, 0.135, 1.15, 0.30, 0.15, 0.50),
}


@cache
def mess_at(level: float) -> Mess:
    """The mess of a level. A level such as 2.4 is between two rows of the table."""
    below = min(int(level), max(MESS) - 1)
    share = level - below
    low, high = MESS[below], MESS[below + 1]
    return Mess(*(getattr(low, f.name) * (1 - share) + getattr(high, f.name) * share for f in fields(Mess)))


@dataclass(frozen=True)
class Hand:
    """One person's handwriting."""

    seed: str
    level: float
    aspect: float
    slant: float
    spacing: float
    word_space: float
    small: float  # The height of small letters, compared with the usual height.
    pen: float
    taper: float
    climb: float  # Degrees that a line goes up or down.
    habit: float  # How far this person's letters differ from the usual shapes.
    ink: tuple[int, int, int]


@dataclass(frozen=True)
class Line:
    mask: Image.Image  # Mode L. White is ink.
    baseline: int
    chars: list[Box | None]  # The place of each character in the mask, or None for a space.


def make_hand(seed: str, level: float, day: str | None = None) -> Hand:
    """The handwriting of one person. Another day changes it a little, but the shapes of the letters stay."""
    if not min(LEVELS) <= level <= max(LEVELS):
        raise ValueError(f"legibility must be 1 to 5, not {level}")
    rng = random.Random(f"hand:{seed}")
    hand = Hand(
        seed=seed,
        level=level,
        aspect=rng.uniform(0.78, 1.18),
        slant=rng.triangular(-0.18, 0.42, 0.1),
        spacing=rng.uniform(0.13, 0.27),
        word_space=rng.uniform(0.38, 0.62),
        small=rng.uniform(0.86, 1.14),
        pen=rng.uniform(0.075, 0.125),
        taper=rng.uniform(0.0, 0.35),
        climb=rng.uniform(-1.2, 1.2),
        habit=rng.uniform(0.025, 0.05),
        ink=rng.choice(INKS),
    )
    if day is None:
        return hand
    rng = random.Random(f"day:{seed}:{day}")
    return replace(
        hand,
        # A rushed page (level 5) stays rushed.
        level=level if level == max(LEVELS) else min(max(level + rng.uniform(-0.25, 0.25), 1), 4),
        aspect=hand.aspect * rng.uniform(0.97, 1.03),
        slant=hand.slant + rng.uniform(-0.03, 0.03),
        pen=hand.pen * rng.uniform(0.92, 1.08),
        climb=hand.climb + rng.uniform(-0.4, 0.4),
        ink=rng.choice(INKS) if rng.random() < 0.25 else hand.ink,
    )


# Shapes


@cache
def _parse(shape: str) -> tuple[tuple[tuple[Point, bool], ...], ...]:
    strokes = []
    for stroke in shape.split(";"):
        points = []
        for item in stroke.split():
            x, y = item.rstrip("*").split(",")
            points.append(((float(x), float(y)), item.endswith("*")))
        strokes.append(tuple(points))
    return tuple(strokes)


@cache
def _own_shape(seed: str, habit: float, char: str) -> tuple[tuple[tuple[Point, bool], ...], ...]:
    """The way that this person always writes this character."""
    rng = random.Random(f"shape:{seed}:{char}")
    strokes = _parse(rng.choice(SHAPES[char]))
    if char in ".,:'":
        return strokes
    if char in "=−-+":  # A strong habit could turn an equals sign into another sign.
        habit *= 0.4
    # Points that touch stay together, so that a habit never opens a shape.
    moved: dict[Point, Point] = {}
    wide, tall = rng.uniform(0.9, 1.12), rng.uniform(0.94, 1.06)
    out = []
    for stroke in strokes:
        points = []
        for (x, y), corner in stroke:
            near = next((p for p in moved if math.dist(p, (x, y)) < 0.05), None)
            if near is None:
                near = (x, y)
                moved[near] = (rng.gauss(0, habit), rng.gauss(0, habit))
            dx, dy = moved[near]
            points.append(((x * wide + dx, y * tall + dy), corner))
        out.append(tuple(points))
    return tuple(out)


def _curve(points: list[tuple[Point, bool]]) -> list[Point]:
    """A smooth path through the points, with a sharp turn at each corner."""
    parts: list[list[Point]] = [[]]
    for i, (point, corner) in enumerate(points):
        parts[-1].append(point)
        if corner and 0 < i < len(points) - 1:
            parts.append([point])
    path: list[Point] = []
    for part in parts:
        ends = [part[0], *part, part[-1]]
        for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:], strict=False):
            steps = max(2, round(math.dist(b, c) * 22))
            for step in range(steps):
                t = step / steps
                path.append(
                    tuple(
                        0.5
                        * (
                            2 * b[k]
                            + (c[k] - a[k]) * t
                            + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                            + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t**3
                        )
                        for k in (0, 1)
                    )
                )
        path.append(part[-1])
    return path


def _rush(path: list[Point], strength: float) -> list[Point]:
    """Average each point with its neighbours, so that the pen cuts the corners."""
    reach = round(strength * 7)
    if not reach or len(path) < 5:
        return path
    out = []
    for i in range(len(path)):
        near = min(reach, i, len(path) - 1 - i)  # The ends stay where they are.
        window = path[i - near : i + near + 1]
        out.append((sum(p[0] for p in window) / len(window), sum(p[1] for p in window) / len(window)))
    return out


def advance(char: str, hand: Hand) -> float:
    """The width of a character with the space after it, in digit heights."""
    if char == " ":
        return hand.word_space
    if char in RAISED:
        return advance(RAISED[char], hand) * 0.62
    strokes = _own_shape(hand.seed, hand.habit, char)
    right = 0.5 if char == ROOF else max(p[0] for stroke in strokes for p, _ in stroke)
    if char == ".":  # A rushed pen crowds the digits, but the point must stay visible.
        return right * hand.aspect + hand.spacing + 0.05
    return right * hand.aspect + hand.spacing - mess_at(hand.level).crowd


def line_width(text: str, hand: Hand) -> float:
    """The width of a line of writing in digit heights, before the mess moves anything."""
    return sum(advance(char, hand) for char in text)


def _letter(char: str, hand: Hand, rng: random.Random) -> list[list[Point]]:
    """The pen paths for one character, with its lower left corner at the origin."""
    mess = mess_at(hand.level)
    raised = char in RAISED
    char = RAISED.get(char, char)
    turn = math.radians(rng.gauss(0, mess.tilt))
    scale = 1 + rng.gauss(0, mess.size)
    lift = rng.gauss(0, mess.baseline)
    small = hand.small if char.islower() else 1.0
    paths = []
    for stroke in _own_shape(hand.seed, hand.habit, char):
        dot = len(stroke) == 2 and math.dist(stroke[0][0], stroke[1][0]) < 0.06
        moved = []
        for i, ((x, y), corner) in enumerate(stroke):
            wobble = 0 if dot else mess.wobble
            x, y = x + rng.gauss(0, wobble), y + rng.gauss(0, wobble)
            if char in CLOSED_LOOPS and i == len(stroke) - 1:
                x, y = x + rng.uniform(-1, 0.6) * mess.gap, y + rng.uniform(-1, 1) * mess.gap
            moved.append(((x * hand.aspect * small, y * small), corner))
        path = _rush(_curve(moved), mess.rush)
        path = [(x + hand.slant * y, y) for x, y in path]
        path = [
            (
                scale * (x * math.cos(turn) - y * math.sin(turn)),
                scale * (x * math.sin(turn) + y * math.cos(turn)) + lift,
            )
            for x, y in path
        ]
        if raised:
            path = [(x * 0.6, y * 0.6 + 0.62) for x, y in path]
        paths.append(path)
    # A rushed pen does not lift between two strokes of a letter.
    if len(paths) > 1 and char not in '=÷:;ij%?!"¿¡' and char.isascii() and rng.random() < mess.drag:
        paths = [[p for path in paths for p in path]]
    return paths


# Drawing

SCALE = 3  # Draw large and then reduce, so that the edges are smooth.


def write_line(text: str, hand: Hand, height: float, rng: random.Random) -> Line:
    """Write one line. `height` is the height of a digit in pixels."""
    if unknown := sorted(set(text) - set(SHAPES) - set(RAISED) - {" "}):
        raise ValueError(f"no pen strokes for {unknown[0]!r} (U+{ord(unknown[0]):04X})")
    mess = mess_at(hand.level)
    unit = height * SCALE
    pad = round(unit * 0.8)
    width = round(line_width(text, hand) * unit * 1.12 + 2 * pad + abs(hand.slant) * unit)
    tall = round(unit * 3.4)
    baseline = round(unit * 2.0)
    mask = Image.new("L", (width, tall), 0)
    draw = ImageDraw.Draw(mask)
    climb = math.tan(math.radians(hand.climb + rng.gauss(0, 0.25 * hand.level)))
    wave, phase = rng.uniform(0, 0.02 * hand.level), rng.uniform(0, 6.3)

    def dab(x: float, y: float, r: float, ink: int) -> None:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=ink)

    x, boxes, last_end = 0.0, [], None
    for char in text:
        if char == " ":
            x += advance(char, hand) * rng.uniform(0.85, 1.25)
            boxes.append(None)
            last_end = None
            continue
        left = top = math.inf
        right = bottom = -math.inf
        start = None
        for path in _letter(char, hand, rng):
            pressure = hand.pen * rng.uniform(0.92, 1.08)
            total = len(path)
            placed = []
            for i, (px, py) in enumerate(path):
                gx = pad + (x + px) * unit
                gy = baseline - (py + climb * (x + px) + wave * math.sin(phase + (x + px) * 0.8)) * unit
                along = i / max(1, total - 1)
                r = pressure * (1 - hand.taper * along**2) * unit / 2
                placed.append((gx, gy))
                dab(gx, gy, r, 255)
                left, right = min(left, gx - r), max(right, gx + r)
                top, bottom = min(top, gy - r), max(bottom, gy + r)
            for (ax, ay), (bx, by) in zip(placed, placed[1:], strict=False):
                draw.line([ax, ay, bx, by], fill=255, width=max(1, round(pressure * unit * 0.8)))
            start = start or placed[0]
            end = placed[-1]
        # A dragged pen leaves a thin line to the next letter.
        if last_end and char not in ".,=" and rng.random() < mess.drag * 0.5:
            draw.line([*last_end, *start], fill=200, width=max(1, round(hand.pen * unit * 0.4)))
        last_end = end
        boxes.append(tuple(round(v / SCALE) for v in (left, top, right, bottom)))
        x += advance(char, hand) + rng.gauss(0, mess.wobble * 0.5)
    small = mask.resize((round(width / SCALE), round(tall / SCALE)), Image.Resampling.LANCZOS)
    return Line(small, round(baseline / SCALE), boxes)


def strike(line: Line, hand: Hand, height: float, rng: random.Random) -> Line:
    """Cross out a written line, with one or two rough strokes. The writing stays readable under them."""
    inked = [b for b in line.chars if b]
    left, right = min(b[0] for b in inked), max(b[2] for b in inked)
    middle = line.baseline - height * 0.45
    mask = line.mask.copy()
    draw = ImageDraw.Draw(mask)
    for _ in range(rng.choice([1, 1, 2])):
        y0, y1 = (middle + rng.uniform(-0.18, 0.18) * height for _ in range(2))
        points = []
        for i in range(13):
            t = i / 12
            points.append(
                (
                    left - 0.2 * height + t * (right - left + 0.4 * height),
                    y0 + (y1 - y0) * t + rng.uniform(-0.05, 0.05) * height,
                )
            )
        draw.line(points, fill=255, width=max(2, round(hand.pen * height * 1.05)), joint="curve")
    return Line(mask, line.baseline, line.chars)
