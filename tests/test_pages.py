import io

import pytest
from PIL import Image, ImageDraw
from pydantic import TypeAdapter

from marking.classes import folder, pupils
from marking.contracts import Assignment, PupilAnswer, Writer
from marking.pages import (
    BOLD,
    PRINT,
    crop_answers,
    draw_text,
    paginate,
    render_pages,
    text_width,
)

NAME = "maths-2"
ASSIGNMENT = Assignment.model_validate_json((folder(NAME) / "assignment.json").read_bytes())
PUPILS = pupils()[:4]
WRITERS = [Writer(pupil_id=p.id, hand=p.id, legibility=n) for n, p in enumerate(PUPILS, 1)]
ANSWERS = TypeAdapter(list[PupilAnswer]).validate_json((folder(NAME) / "answers.json").read_bytes())
NEEDED = "0123456789abcxyzABCXYZ+−×÷=√²³£%°().,/π≈"


@pytest.fixture(scope="module")
def rendered(tmp_path_factory):
    out = tmp_path_factory.mktemp("pages")
    boxes = render_pages(ASSIGNMENT, PUPILS, ANSWERS, WRITERS, out)
    return out, boxes


def written(pupil_id, question_id):
    return next(a for a in ANSWERS if (a.pupil_id, a.question_id) == (pupil_id, question_id))


def test_six_questions_share_two_pages():
    assert [len(page) for page in paginate(ASSIGNMENT.questions)] == [3, 3]


def test_each_pupil_gets_pages_and_one_box_for_each_question(rendered):
    out, boxes = rendered
    assert sorted(p.name for p in out.glob("*.png")) == sorted(
        f"{p.id}-{n}.png" for p in PUPILS for n in (1, 2)
    )
    assert len(boxes) == len(PUPILS) * len(ASSIGNMENT.questions)
    with Image.open(out / "c01-1.png") as page:
        assert page.size == (1240, 1754)
        assert not page.info  # No metadata.


def test_each_written_line_has_a_box_inside_its_answer_box(rendered):
    _, boxes = rendered
    for b in boxes:
        assert len(b.lines) == len(written(b.pupil_id, b.question_id).lines)
        for line in b.lines:
            assert line.x >= 0 and line.y >= 0 and line.w > 0 and line.h > 0
            assert line.x + line.w <= 1 and line.y + line.h <= 1


def test_the_same_input_gives_the_same_bytes(rendered, tmp_path):
    out, _ = rendered
    render_pages(ASSIGNMENT, PUPILS, ANSWERS, WRITERS, tmp_path)
    for path in out.iterdir():
        assert (tmp_path / path.name).read_bytes() == path.read_bytes(), path.name


def test_crops_are_900_wide_and_named_for_the_answer(rendered, tmp_path):
    out, boxes = rendered
    crop_answers(out, tmp_path)
    crops = sorted((tmp_path / "crops").iterdir())
    assert [c.name for c in crops] == sorted(f"{b.pupil_id}-{b.question_id}.webp" for b in boxes)
    with Image.open(io.BytesIO(crops[0].read_bytes())) as crop:
        assert crop.width == 900


@pytest.mark.parametrize("name", [PRINT, BOLD])
def test_every_maths_character_leaves_ink(name):
    for char in NEEDED:
        image = Image.new("L", (120, 120), 0)
        draw_text(ImageDraw.Draw(image), 20, 80, char, name, 48, 255)
        assert image.getbbox(), char
        assert text_width(char, name, 48) > 0


def test_a_character_that_no_font_has_is_an_error():
    with pytest.raises(ValueError, match="no font"):
        text_width("漢", PRINT, 40)
