import re

import pytest
from pydantic import TypeAdapter

from marking.contracts import AnswerKey, Assignment, FlagReason, Pupil, PupilAnswer, Theme, Writer
from marking.hand import SHAPES, make_hand
from marking.mock_class import ROOT
from marking.pages import paginate
from marking.science_class import CORRECT, DATA, DESIGNED_LONG, ERRORS, LONG, OTHER_LONG, build, wrap

CLASS = ROOT / "data" / "class"
ASSIGNMENT = Assignment.model_validate_json((DATA / "assignment.json").read_bytes())
PUPILS = TypeAdapter(list[Pupil]).validate_json((CLASS / "pupils.json").read_bytes())
WRITERS = TypeAdapter(list[Writer]).validate_json((CLASS / "writers.json").read_bytes())
ANSWERS, KEY = build(PUPILS, WRITERS)
QUESTION = {q.id: q for q in ASSIGNMENT.questions}
LINES = {(a.pupil_id, a.question_id): a for a in ANSWERS}


def numbers(text: str) -> list[float]:
    return [float(n) for n in re.findall(r"\d+(?:\.\d+)?", text)]


def test_the_saved_files_are_the_ones_that_the_code_makes():
    assert TypeAdapter(list[PupilAnswer]).validate_json((DATA / "answers.json").read_bytes()) == ANSWERS
    assert AnswerKey.model_validate_json((DATA / "key.json").read_bytes()) == KEY


@pytest.mark.parametrize(
    ("qid", "solve"),
    [("q5", lambda a, b: b - a), ("q7", lambda a, b: a / b), ("q8", lambda a, b: a - b)],
)
def test_the_calculations_are_right(qid, solve):
    question = QUESTION[qid]
    assert numbers(question.answer)[0] == pytest.approx(solve(*numbers(question.text)[:2]))
    wanted = solve(*numbers(question.practice.text)[:2])
    assert all(numbers(a)[0] == pytest.approx(wanted) for a in question.practice.accepted)
    for lines in CORRECT[qid]:
        assert numbers(question.answer)[0] in numbers(" ".join(lines))


def test_every_pupil_has_every_answer_and_fair_marks():
    assert len(ANSWERS) == len(KEY.entries) == 30 * 9
    for e in KEY.entries:
        full = QUESTION[e.question_id].marks
        assert 0 <= e.expected_marks <= full
        assert (e.expected_marks < full) == (e.theme is not None)
        lines = LINES[e.pupil_id, e.question_id].lines
        assert (e.theme == Theme.BLANK) == (not lines)
        assert e.error_line is None or e.error_line <= len(lines)


def test_long_answers():
    entries = [e for e in KEY.entries if e.question_id == LONG]
    codes = {p.code for p in QUESTION[LONG].scheme}
    for e in entries:
        assert set(e.expected_points) <= codes and len(e.expected_points) == e.expected_marks
    assert {e.expected_marks for e in entries} == set(range(7))
    texts = [x.text for x in [*DESIGNED_LONG.values(), *OTHER_LONG] if x.text]
    assert len(set(texts)) == len(texts)
    assert not any("¦" in line for a in ANSWERS for line in a.lines)


def test_wrap_finds_the_line_of_a_wrong_idea():
    lines, error = wrap("One two three. ¦" + "Four five six seven. " * 9, make_hand("p01", 2))
    assert len(lines) > 2 and error == 1
    assert " ".join(lines).startswith("One two three. Four")


def test_every_character_can_be_written():
    assert {c for a in ANSWERS for line in a.lines for c in line} <= {*SHAPES, " "}


def test_flags_and_patterns():
    flags = {(e.pupil_id, e.question_id): e.expected_flag for e in KEY.entries if e.expected_flag}
    smudged = {i for i, a in LINES.items() if a.smudge_line}
    assert smudged == {i for i, f in flags.items() if f == FlagReason.UNREADABLE}
    assert all(set(p.question_ids) <= set(QUESTION) for p in KEY.patterns)


def test_every_error_is_on_a_real_question():
    assert all(set(table) <= set(CORRECT) for table in ERRORS.values())


def test_three_pages():
    assert [len(p) for p in paginate(ASSIGNMENT.questions)] == [3, 3, 3]
