import io
from pathlib import Path

import pytest
from PIL import Image, ImageChops, ImageDraw
from pydantic import TypeAdapter

from marking.contracts import Assignment, Pupil, PupilAnswer, Writer
from marking.pages import (
    BOLD,
    PRINT,
    crop_answers,
    draw_text,
    paginate,
    render_pages,
    text_width,
)

FIXTURES = Path(__file__).parent.parent / "fixtures"
ASSIGNMENT = Assignment.model_validate_json((FIXTURES / "assignment.json").read_bytes())
PUPILS = TypeAdapter(list[Pupil]).validate_json((FIXTURES / "pupils.json").read_bytes())[:4]
WRITERS = TypeAdapter(list[Writer]).validate_json((FIXTURES / "writers.json").read_bytes())
ANSWERS = TypeAdapter(list[PupilAnswer]).validate_json((FIXTURES / "answers.json").read_bytes())
NEEDED = "0123456789abcxyzABCXYZ+−×÷=√²³£%°().,/π≈"


@pytest.fixture(scope="module")
def rendered(tmp_path_factory):
    out = tmp_path_factory.mktemp("pages")
    boxes = render_pages(ASSIGNMENT, PUPILS, ANSWERS, WRITERS, out)
    return out, boxes


def written(pupil_id, question_id):
    return next(a for a in ANSWERS if (a.pupil_id, a.question_id) == (pupil_id, question_id))


def test_questions_share_pages_in_threes_and_fours():
    assert [len(page) for page in paginate(ASSIGNMENT.questions)] == [4, 3, 3]


def test_each_pupil_gets_pages_and_one_box_for_each_question(rendered):
    out, boxes = rendered
    assert sorted(p.name for p in out.glob("*.png")) == sorted(
        f"{p.id}-{n}.png" for p in PUPILS for n in (1, 2, 3)
    )
    assert len(boxes) == len(PUPILS) * len(ASSIGNMENT.questions)
    with Image.open(out / "p01-1.png") as page:
        assert page.size == (1240, 1754)
        assert not page.info  # No metadata.


def test_each_written_line_has_a_box_inside_its_answer_box(rendered):
    _, boxes = rendered
    assert any(not b.lines for b in boxes)  # The fixtures hold blank answers.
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


def test_a_smudge_changes_pixels_only_near_its_line(rendered, tmp_path):
    out, boxes = rendered
    smudged = next(a for a in ANSWERS if a.smudge_line and a.pupil_id in {p.id for p in PUPILS})
    clean = [a.model_copy(update={"smudge_line": None}) for a in ANSWERS]
    render_pages(ASSIGNMENT, PUPILS, clean, WRITERS, tmp_path)
    b = next(b for b in boxes if (b.pupil_id, b.question_id) == (smudged.pupil_id, smudged.question_id))
    name = f"{b.pupil_id}-{b.page}.png"
    with Image.open(out / name) as with_blot, Image.open(tmp_path / name) as without:
        left, top, right, bottom = ImageChops.difference(with_blot, without).getbbox()
    line = b.lines[smudged.smudge_line - 1]
    x, y = b.box.x + line.x * b.box.w, b.box.y + line.y * b.box.h
    assert left >= x - 6 and top >= y - 6
    assert right <= x + line.w * b.box.w + 16 and bottom <= y + line.h * b.box.h + 8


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


def test_pencil_photo_and_crossing_out_keep_a_box_for_each_line(tmp_path):
    writers = [
        w.model_copy(update=dict(pencil=i == 0, photo=i == 1, legibility=5 if i == 2 else 2))
        for i, w in enumerate(WRITERS[:4])
    ]
    answers = [a.model_copy(update={"crossed_out": [1] if a.lines else []}) for a in ANSWERS]
    boxes = render_pages(ASSIGNMENT, PUPILS, answers, writers, tmp_path)
    for b in boxes:
        assert len(b.lines) == len(written(b.pupil_id, b.question_id).lines)
        for line in b.lines:
            assert min(line.x, line.y) >= 0 and line.x + line.w <= 1.001 and line.y + line.h <= 1.001
