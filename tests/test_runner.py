import json
import shutil
import sys
from pathlib import Path

import pytest
from PIL import Image

from marking import runner
from marking.contracts import Assignment, MarkedPaper
from marking.runner import _faults

FIXTURES = Path(__file__).parent.parent / "fixtures"
PAPER = json.loads((FIXTURES / "marked-paper.json").read_text())


@pytest.fixture
def pages(tmp_path):
    folder = tmp_path / "pages"
    folder.mkdir()
    for name in ("p01-1.png", "p01-2.png", "p02-1.png"):
        Image.new("RGB", (10, 10), "white").save(folder / name)
    (folder / "boxes.json").write_text("[]")
    return folder


def prepare(tmp_path, pages, **kwargs):
    args = {"assignment": FIXTURES / "assignment.json"} | kwargs
    return runner.prepare(1, pages, args.pop("assignment"), tmp_path / "jobs", **args)


def files(folder):
    return sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file())


def test_each_job_holds_only_that_pupils_files(tmp_path, pages):
    prepare(tmp_path, pages)
    run = tmp_path / "jobs" / "run-1"
    assert files(run / "p01") == ["SKILL.md", "assignment.json", "p01-1.png", "p01-2.png", "schema.json"]
    assert files(run / "p02") == ["SKILL.md", "assignment.json", "p02-1.png", "schema.json"]
    assert (tmp_path / "jobs" / "PROMPT.md").is_file()
    prepare(tmp_path, pages)  # A second prepare of unmarked jobs is safe.


@pytest.mark.parametrize("secret", ["key.json", "answers.json"])
def test_prepare_refuses_a_secret_file_as_the_assignment(tmp_path, pages, secret):
    with pytest.raises(runner.PrepareError, match="not a valid assignment"):
        prepare(tmp_path, pages, assignment=FIXTURES / secret)
    assert not (tmp_path / "jobs").exists()


@pytest.mark.parametrize("how", ["link", "rename"])
def test_prepare_refuses_a_disguised_page(tmp_path, pages, how):
    if how == "link":
        (pages / "p02-2.png").symlink_to(FIXTURES / "key.json")
    else:
        shutil.copy(FIXTURES / "key.json", pages / "p02-2.png")
    with pytest.raises(runner.PrepareError):
        prepare(tmp_path, pages)
    assert not (tmp_path / "jobs").exists()


def test_prepare_refuses_other_files_in_the_skill(tmp_path, pages):
    skill = tmp_path / "skill"
    skill.mkdir()
    (skill / "SKILL.md").write_text("Mark it.")
    shutil.copy(FIXTURES / "key.json", skill / "key.json")
    with pytest.raises(runner.PrepareError, match="only Markdown"):
        prepare(tmp_path, pages, skill_dir=skill)
    assert not (tmp_path / "jobs").exists()


@pytest.mark.parametrize("extra", ["key.json", "marked.json"])
def test_prepare_refuses_a_job_folder_with_other_files(tmp_path, pages, extra):
    job = tmp_path / "jobs" / "run-1" / "p02"
    job.mkdir(parents=True)
    (job / extra).write_text("{}")
    with pytest.raises(runner.PrepareError, match=extra):
        prepare(tmp_path, pages)
    assert not (job.parent / "p01").exists()


def collect_one(tmp_path, pages, paper):
    prepare(tmp_path, pages)
    job = tmp_path / "jobs" / "run-1" / "p01"
    if paper is not None:
        (job / "marked.json").write_text(paper if isinstance(paper, str) else json.dumps(paper))
    report = runner.collect(1, tmp_path / "jobs", tmp_path / "runs")
    return report["p01"], tmp_path / "runs" / "run-1" / "p01.json"


def test_collect_writes_a_valid_paper(tmp_path, pages):
    faults, out = collect_one(tmp_path, pages, PAPER)
    assert faults == []
    assert json.loads(out.read_text()) == PAPER


def answer(**changes):
    return lambda paper: paper["answers"][0].update(changes)


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        (lambda p: p["answers"].pop(), "missing questions: q10"),
        (lambda p: p["answers"].append(p["answers"][0]), "more than once: q1"),
        (answer(question_id="q99"), "unknown questions: q99"),
        (answer(awarded=["Z9"]), "codes not in the scheme: Z9"),
        (answer(awarded=["M1", "M1"]), "awarded more than once"),
        (answer(marks=2), "awarded points give 1"),
        (answer(error_line=3), "error_line 3 is outside"),
        (answer(error_line=0), "error_line 0 is outside"),
        (answer(readable=False), "unreadable_note is empty"),
        (answer(method_in_scheme=False), "method_note is empty"),
        (answer(confidence=0.9), "Extra inputs"),
        (lambda p: p.update(pupil_id="p02"), "pupil_id is 'p02'"),
        (lambda p: p.update(run=2), "run is 2"),
        (lambda p: p["summary"]["pattern"].update(question_ids=["q1", "q3"]), "at least 3"),
    ],
)
def test_collect_reports_each_fault_and_writes_nothing(tmp_path, pages, change, expected):
    paper = json.loads(json.dumps(PAPER))
    change(paper)
    faults, out = collect_one(tmp_path, pages, paper)
    assert any(expected in fault for fault in faults), faults
    assert not out.exists()


@pytest.mark.parametrize(("content", "expected"), [(None, "no marked.json"), ("not json", "Invalid JSON")])
def test_collect_reports_a_missing_or_broken_file(tmp_path, pages, content, expected):
    faults, out = collect_one(tmp_path, pages, content)
    assert expected in faults[0]
    assert not out.exists()


FAKE = """
import json, os, pathlib, sys
job = pathlib.Path.cwd()
pathlib.Path(job, "..", job.name + ".args").write_text(json.dumps(sys.argv[1:]))
if job.name == "p02":
    print(json.dumps({"is_error": True, "result": "Login expired"}))
    sys.exit(1)
paper = json.loads(pathlib.Path(sys.argv[1]).read_text())
print(json.dumps({"structured_output": paper, "key": "ANTHROPIC_API_KEY" in os.environ}))
"""


def test_mark_runs_the_command_in_each_job(tmp_path, pages):
    prepare(tmp_path, pages)
    fake = tmp_path / "fake.py"
    fake.write_text(FAKE)
    command = (sys.executable, str(fake), str(FIXTURES / "marked-paper.json"))
    jobs = tmp_path / "jobs"

    report = runner.mark(1, jobs, "test-model", parallel=2, command=command)

    assert report["p01"] == []
    assert "Login expired" in report["p02"][0]
    assert not (jobs / "run-1" / "p02" / "marked.json").exists()
    assert json.loads((jobs / "run-1" / "p01" / "marked.json").read_text())["model"] == "test-model"
    args = json.loads((jobs / "run-1" / "p01.args").read_text())
    assert args[args.index("--tools") + 1] == "Read"
    assert args[args.index("--allowedTools") + 1] == "Read(./**)"
    assert args[args.index("--setting-sources") + 1] == ""
    assert "p01-1.png, p01-2.png" in args[args.index("-p") + 1]
    assert runner.collect(1, jobs, tmp_path / "runs")["p01"] == []
    assert list(runner.mark(1, jobs, "test-model", command=command)) == ["p02"]


def test_mark_reports_a_command_that_is_missing(tmp_path, pages):
    prepare(tmp_path, pages)
    report = runner.mark(1, tmp_path / "jobs", "m", command=(str(tmp_path / "nothing"),))
    assert "did not run" in report["p01"][0]


def test_command_line_prepares_and_collects(tmp_path, pages, capsys):
    jobs = str(tmp_path / "jobs")
    assignment = str(FIXTURES / "assignment.json")
    args = ["--run", "1", "--jobs", jobs]
    assert runner.main(["collect", *args]) == 1
    assert runner.main(["prepare", *args, "--pages", str(pages), "--assignment", assignment]) == 0
    assert runner.main(["collect", *args, "--runs", str(tmp_path / "runs")]) == 1
    assert "p02: no marked.json" in capsys.readouterr().out


def long_paper():
    """A paper whose last question is a long written answer with two scheme points."""
    assignment = json.loads((FIXTURES / "assignment.json").read_text())
    question = assignment["questions"][-1]
    question["marks"] = 6
    question["scheme"] = [{"code": f"E{n}", "marks": 1, "text": f"idea {n}"} for n in range(1, 7)]
    paper = json.loads(json.dumps(PAPER))
    answer = next(a for a in paper["answers"] if a["question_id"] == question["id"])
    answer |= {"transcription": ["one", "two"], "awarded": ["E1", "E4"], "marks": 2, "error_line": None}
    answer["evidence"] = [{"code": "E1", "line": 1}, {"code": "E4", "line": 2}]
    return Assignment.model_validate(assignment), paper, answer


@pytest.mark.parametrize(
    ("evidence", "fault"),
    [
        (None, None),
        ([{"code": "E1", "line": 1}], "one entry for each awarded point"),
        ([{"code": "E1", "line": 1}, {"code": "E4", "line": 3}], "not in the transcription"),
    ],
)
def test_a_long_answer_needs_a_line_for_each_point(evidence, fault):
    assignment, paper, answer = long_paper()
    if evidence is not None:
        answer["evidence"] = evidence
    faults = _faults(MarkedPaper.model_validate(paper), assignment, paper["pupil_id"], paper["run"])
    assert (faults == []) if fault is None else (len(faults) == 1 and fault in faults[0])


def test_a_short_answer_has_no_evidence_lines():
    assignment, paper, _ = long_paper()
    paper["answers"][0]["evidence"] = [{"code": "x", "line": 1}]
    faults = _faults(MarkedPaper.model_validate(paper), assignment, paper["pupil_id"], paper["run"])
    assert any("only for a long written answer" in f for f in faults)
