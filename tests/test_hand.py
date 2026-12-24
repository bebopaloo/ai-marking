import random

import pytest
from PIL import ImageChops, ImageStat

from marking.hand import LEVELS, RAISED, SHAPES, line_width, make_hand, strike, write_line

LINE = "75 × 10 = 705"


def ink(mask):
    return ImageStat.Stat(mask).sum[0]


def test_every_character_leaves_ink_at_every_level():
    for level in LEVELS:
        hand = make_hand("a", level)
        for char in [*SHAPES, *RAISED]:
            assert write_line(char, hand, 30, random.Random(1)).mask.getbbox(), (char, level)


def test_the_same_seed_writes_the_same_line():
    hand = make_hand("a", 4)
    first, second = (write_line(LINE, hand, 30, random.Random(7)) for _ in range(2))
    assert first.mask.tobytes() == second.mask.tobytes()


def test_each_pupil_has_their_own_handwriting():
    # Neat writing and the same random numbers, so that only the hand differs.
    lines = {
        write_line(LINE, make_hand(f"p{i:02d}", 1), 30, random.Random(1)).mask.tobytes() for i in range(30)
    }
    assert len(lines) == 30


def test_a_messier_level_changes_more_from_one_time_to_the_next():
    def change(level):
        hand = make_hand("a", level)
        total = 0
        for seed in range(12):
            a, b = (write_line("8", hand, 40, random.Random(f"{seed}{n}")).mask for n in "ab")
            total += ink(ImageChops.difference(a, b)) / (ink(a) + ink(b))
        return total

    changes = [change(level) for level in LEVELS]
    assert changes == sorted(changes)


def test_character_boxes_hold_the_ink_of_the_line():
    line = write_line(LINE, make_hand("a", 3), 30, random.Random(1))
    assert len(line.chars) == len(LINE)
    assert [box is None for box in line.chars] == [char == " " for char in LINE]
    boxes = [box for box in line.chars if box]
    left, top, right, bottom = line.mask.point(lambda v: 255 if v > 40 else 0).getbbox()
    assert min(b[0] for b in boxes) <= left + 2 and max(b[2] for b in boxes) >= right - 2
    assert min(b[1] for b in boxes) <= top + 2 and max(b[3] for b in boxes) >= bottom - 2


def test_a_struck_line_keeps_its_writing_and_gets_more_ink():
    hand = make_hand("a", 2)
    line = write_line(LINE, hand, 30, random.Random(1))
    struck = strike(line, hand, 30, random.Random(2))
    assert ink(struck.mask) > ink(line.mask)
    assert ink(ImageChops.subtract(line.mask, struck.mask)) == 0


def test_a_longer_line_is_wider():
    hand = make_hand("a", 2)
    assert line_width("84 = 2 × 42", hand) > line_width("84", hand) > 0


def test_wrong_input_is_an_error():
    with pytest.raises(ValueError, match="no pen strokes"):
        write_line("漢", make_hand("a", 1), 30, random.Random(1))
    with pytest.raises(ValueError, match="1 to 5"):
        make_hand("a", 6)


def test_a_decimal_point_does_not_get_crowded():
    for seed in ["a", "b", "c"]:
        widths = [
            line_width("2.5", make_hand(seed, level)) - line_width("25", make_hand(seed, level))
            for level in LEVELS
        ]
        assert widths == pytest.approx([widths[0]] * 5, abs=0.02)
        assert widths[0] > 0.1
