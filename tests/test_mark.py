"""What a marker may see, and what the code refuses."""

import copy
import json

import pytest

from marking import classes, mark
from marking.classes import EVERY, HABITS, PRESCRIBED, THEMES, folder
from marking.contracts import Assignment, MarkedPaper, Theme
from marking.results import paper_faults

SKILL = mark.SKILL.read_text(encoding="utf-8")


def test_the_marker_gets_one_list_of_names():
    for kind in {p.kind for p in PRESCRIBED} | {Theme.IDEA, Theme.LANGUAGE}:
        assert f"| `{kind}` |" in SKILL
        assert kind in {t.code for t in THEMES}


def test_the_marker_does_not_see_the_private_names():
    assert not any(f"`{habit}`" in SKILL for habit in HABITS)


@pytest.mark.parametrize("homework", EVERY)
def test_no_job_holds_the_key(tmp_path, homework):
    first = classes.pupils(homework)[0].id
    if not (folder(classes.name_of("maths", homework)) / "pages" / f"{first}-1.png").exists():
        pytest.skip("the pages are not drawn on this computer")
    jobs = mark.prepare(tmp_path / "jobs", (homework,))
    assert len(jobs) == 20
    texts = {"PROMPT.md", "SKILL.md", "TIDY.md", "assignment.json", "schema.json"}
    for job in jobs:
        pages = {p.name for p in job.glob("*.png")}
        assert len(pages) == 12
        assert {p.name for p in job.iterdir()} == pages | texts | {"marked", "tidiness"}
        words = "".join((job / n).read_text() for n in texts)
        names = (*classes.PUPILS, *classes.NEW_PUPILS)
        assert not any(w in words for w in ("prescribed", "expected_marks", "planned", *names))


@pytest.fixture
def paper():
    return json.loads((folder("history") / "runs" / "run-1" / "c01.json").read_text())


def faults(paper, pupil="c01"):
    homework = Assignment.model_validate_json((folder("history") / "assignment.json").read_bytes())
    return paper_faults(MarkedPaper.model_validate(paper), homework, pupil, 1)


def test_a_saved_paper_has_no_fault(paper):
    assert faults(paper) == []


@pytest.mark.parametrize(
    ("change", "words"),
    [
        (lambda p: p["answers"].pop(), "missing questions"),
        (lambda p: p["answers"].append(copy.deepcopy(p["answers"][0])), "more than once"),
        (lambda p: p["answers"][0].update(marks=9), "marks is 9"),
        (lambda p: p["answers"][0].update(awarded=["Z9"]), "codes not in the scheme"),
        (lambda p: p["answers"][0].update(error_line=99), "error_line 99 is outside"),
        (lambda p: p["answers"][0].update(readable=False, unreadable_note=None), "unreadable_note is empty"),
        (lambda p: p.update(pupil_id="c02"), "pupil_id is 'c02'"),
        (lambda p: p["answers"][0].update(question_id="q9"), "unknown questions: q9"),
        (lambda p: p["answers"][0].update(awarded=["A1", "A1"]), "awarded more than once"),
        (lambda p: p["answers"][0].update(evidence=[{"code": "A1", "line": 1}]), "only for a long written"),
        (lambda p: p["answers"][5].update(evidence=[]), "one entry for each awarded point"),
        (lambda p: p["answers"][5]["evidence"][0].update(line=99), "a line that is not in the transcription"),
        (lambda p: p["answers"][0].update(method_in_scheme=False, method_note=None), "method_note is empty"),
        (
            lambda p: p["summary"].update(pattern={"text": "x", "question_ids": ["q1"]}),
            "at least 3 different",
        ),
    ],
)
def test_a_faulty_paper_is_refused(paper, change, words):
    change(paper)
    assert any(words in f for f in faults(paper))
