import json
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from marking.contracts import AnswerKey, Assignment, MarkedPaper, Pupil, PupilAnswer, Question, Results

FIXTURES = Path(__file__).parent.parent / "fixtures"


@pytest.mark.parametrize(
    ("name", "model"),
    [
        ("assignment", Assignment),
        ("pupils", list[Pupil]),
        ("answers", list[PupilAnswer]),
        ("key", AnswerKey),
        ("results", Results),
        ("marked-paper", MarkedPaper),
    ],
)
def test_fixture_matches_its_contract(name, model):
    TypeAdapter(model).validate_json((FIXTURES / f"{name}.json").read_text())


def test_scheme_points_must_add_up_to_the_marks():
    q = json.loads((FIXTURES / "assignment.json").read_text())["questions"][0]
    q["marks"] += 1
    with pytest.raises(ValidationError, match="add up"):
        Question.model_validate(q)
