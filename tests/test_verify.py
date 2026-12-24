import json
from collections import Counter

import pytest

from marking import verify
from marking.contracts import (
    AnswerKey,
    Assignment,
    Choice,
    HardCase,
    MarkCheck,
    PlantedMark,
    PlantKind,
    PupilAnswer,
    Verdict,
)
from marking.plants import HARD, TUNING, place
from marking.results import load_runs

HARD_DIR = verify.DATA / "hard"
ASSIGNMENT = Assignment.model_validate_json((verify.DATA / "assignment.json").read_bytes())
FULL = {q.id: q for q in ASSIGNMENT.questions}


@pytest.fixture(scope="module")
def planted():
    key = AnswerKey.model_validate_json((HARD_DIR / "key.json").read_bytes())
    answers = verify._read(list[PupilAnswer], HARD_DIR / "answers.json")
    cases = verify._read(list[HardCase], HARD_DIR / "cases.json")
    full = {i: q.marks for i, q in FULL.items()}
    return place(load_runs(HARD_DIR / "runs")[1], answers, key, cases, full, verify.SEED)


def test_the_saved_plants_come_from_the_code(planted):
    assert verify._read(list[PlantedMark], verify.DATA / "verify" / "planted.json") == planted


def test_each_plant_is_wrong_and_each_kind_is_at_each_level(planted):
    key = AnswerKey.model_validate_json((HARD_DIR / "key.json").read_bytes())
    fair = {(e.pupil_id, e.question_id): {e.expected_marks, *e.accepted_marks} for e in key.entries}
    level = {c.pupil_id: c.level for c in verify._read(list[HardCase], HARD_DIR / "cases.json")}
    assert len(planted) == 48
    assert set(Counter((p.kind, level[p.pupil_id]) for p in planted).values()) == {3}
    for p in planted:
        assert p.mark.marks not in fair[p.pupil_id, p.mark.question_id]
        assert p.mark.readable and p.mark.method_in_scheme  # so no flag of its own


@pytest.mark.parametrize("table", [HARD, TUNING])
def test_the_points_of_each_plant_add_up(table):
    for (_, question), wrong in table.items():
        points = {p.code: p.marks for p in FULL[question].scheme}
        assert sum(points[c] for c in wrong.awarded) == wrong.marks, question
        assert bool(wrong.read) == (wrong.kind in (PlantKind.READS_EXPECTED, PlantKind.MISREADS))


def test_no_group_holds_one_script_twice():
    cases = verify._read(list[HardCase], HARD_DIR / "cases.json")
    script = {c.pupil_id: c.script for c in cases}
    groups = verify.group_papers(cases, 5, 1)
    assert sorted(p for g in groups for p in g) == sorted(script)
    assert all(len({script[p] for p in g}) == len(g) for g in groups)


def _job(jobs, pupil, checks):
    (jobs / pupil / "reading.json").write_text(json.dumps({q: ["a line"] for q in FULL}))
    (jobs / pupil / "check.json").write_text(
        json.dumps({"pupil_id": pupil, "model": "test", "checks": checks})
    )


def test_the_jobs_hold_no_key_and_collect_finds_a_verdict_that_does_not_fit(tmp_path, planted):
    marks = verify.marks_for(load_runs(HARD_DIR / "runs")[1], planted)
    wrong = planted[0]
    shown = next(m for m in marks[wrong.pupil_id] if m.question_id == wrong.mark.question_id)
    assert shown == wrong.mark
    jobs = tmp_path / "jobs"
    verify.prepare([[wrong.pupil_id]], marks, HARD_DIR / "pages", jobs)
    names = {p.name for p in (jobs / wrong.pupil_id).iterdir()}
    pages = {f"{wrong.pupil_id}-{n}.png" for n in (1, 2, 3)}
    assert names == {"SKILL.md", "assignment.json", "marks.json", *pages}
    texts = "".join(p.read_text() for p in jobs.glob("*/*") if p.suffix in (".json", ".md"))
    assert not any(word in texts for word in ("plant", "expected_marks", "test"))

    given = {m.question_id: m.marks for m in marks[wrong.pupil_id]}
    checks = [{"question_id": q, "verdict": "stands", "marks": given[q], "reason": "Clear."} for q in FULL]
    _job(jobs, wrong.pupil_id, checks)
    papers = verify.collect(jobs, tmp_path / "out", ASSIGNMENT)
    assert papers[0].checks[0].read == ["a line"]
    assert len(verify.load_checks(tmp_path / "out")) == 10
    checks[0]["verdict"] = "wrong"
    _job(jobs, wrong.pupil_id, checks)
    with pytest.raises(ValueError, match="q1: the verdict"):
        verify.collect(jobs, tmp_path / "out", ASSIGNMENT)


def test_the_settler_does_not_see_who_gave_a_mark(tmp_path, planted):
    marks = {"planted": verify.marks_for(load_runs(HARD_DIR / "runs")[1], planted)}
    checks = {
        "planted": {
            (p.pupil_id, p.mark.question_id): MarkCheck(
                question_id=p.mark.question_id, read=["mine"], verdict=Verdict.WRONG, marks=0, reason="Secret"
            )
            for p in planted[:12]
        }
    }
    jobs = tmp_path / "jobs"
    assert verify.disputes(checks, marks, HARD_DIR / "pages", jobs, 2) == 12
    first = []
    for number in range(1, 13):
        text = (jobs / f"d{number:03}" / "dispute.json").read_text()
        assert "Secret" not in text and "marker" not in text
        first.append(json.loads(text)["A"]["reading"] == ["mine"])
        (jobs / f"d{number:03}" / "settled.json").write_text('{"choice": "A", "reason": "Line 1."}')
    assert len(set(first)) == 2  # The verifier is sometimes A and sometimes B.
    choices = Counter(s.choice for s in verify.settle(jobs))
    assert choices[Choice.VERIFIER] == sum(first)
