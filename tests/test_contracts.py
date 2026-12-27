"""The saved files match their contracts."""

import json

import pytest
from pydantic import TypeAdapter, ValidationError

from marking.classes import APP, EVERY, folder, names_in
from marking.contracts import AnswerKey, Assignment, MarkedPaper, PupilAnswer, Question, Results, Tidiness


@pytest.mark.parametrize("name", names_in(EVERY))
def test_the_files_of_a_homework_match_their_contracts(name):
    for file, model in [("assignment", Assignment), ("answers", list[PupilAnswer]), ("key", AnswerKey)]:
        TypeAdapter(model).validate_json((folder(name) / f"{file}.json").read_bytes())
    papers = [MarkedPaper.model_validate_json(p.read_bytes()) for p in folder(name).glob("runs/run-1/*")]
    assert len(papers) == 12
    for path in folder(name).glob("tidiness/*"):
        Tidiness.model_validate_json(path.read_bytes())
    Results.model_validate_json((APP / f"{name}.json").read_bytes())


def test_scheme_points_must_add_up_to_the_marks():
    q = json.loads((folder("maths") / "assignment.json").read_text())["questions"][0]
    q["marks"] += 1
    with pytest.raises(ValidationError, match="add up"):
        Question.model_validate(q)
