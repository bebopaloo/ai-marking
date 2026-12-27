"""The jobs of the markers: what the code saves, what it refuses, and the check of the key."""

import json
import shutil

import pytest

from marking import classes, mark
from marking.classes import dump, folder
from marking.contracts import ROOT


def bring_papers(desk, name):
    """Copies the marked papers of one homework to the desk."""
    for part in ("runs", "tidiness"):
        if (ROOT / "data" / name / part).exists():  # The second class has no check of the tidiness.
            shutil.copytree(ROOT / "data" / name / part, desk / "data" / name / part)


@pytest.fixture
def job(desk, tmp_path):
    """A finished job with two papers of the saved run. The desk no longer holds these papers."""
    bring_papers(desk, "maths")
    job = tmp_path / "jobs" / "set-01"
    dump(job / "assignment.json", json.loads((folder("maths") / "assignment.json").read_text()))
    for pupil in ("c01", "c02"):
        (job / f"{pupil}-1.png").touch()
        for source, target in (("runs/run-1", "marked"), ("tidiness", "tidiness")):
            (job / target).mkdir(exist_ok=True)
            (folder("maths") / source / f"{pupil}.json").rename(job / target / f"{pupil}.json")
    return job


def test_a_good_paper_is_saved_as_it_is(job, same, capsys):
    assert mark.main(["collect", "--jobs", str(job.parent)]) == 0
    assert "Saved 2 of 2 papers" in capsys.readouterr().out
    same(*(f"data/maths/{f}/{p}.json" for f in ("runs/run-1", "tidiness") for p in ("c01", "c02")))


def change(path, **fields):
    path.write_text(json.dumps(json.loads(path.read_text()) | fields))


@pytest.mark.parametrize(
    ("spoil", "words"),
    [
        (lambda job: (job / "marked" / "c01.json").unlink(), "no file"),
        (lambda job: change(job / "marked" / "c01.json", answers="none"), "answers: "),
        (lambda job: change(job / "marked" / "c01.json", run=2), "run is 2, expected 1"),
        (lambda job: (job / "tidiness" / "c01.json").unlink(), "tidiness: "),
        (lambda job: change(job / "tidiness" / "c01.json", pupil_id="c02"), "the tidiness names c02"),
    ],
)
def test_a_faulty_paper_is_not_saved(job, capsys, spoil, words):
    spoil(job)
    assert mark.main(["collect", "--jobs", str(job.parent)]) == 1
    out = capsys.readouterr().out
    assert words in out and "Saved 1 of 2 papers" in out
    assert not (folder("maths") / "runs" / "run-1" / "c01.json").exists()
    assert (folder("maths") / "runs" / "run-1" / "c02.json").exists()


@pytest.fixture
def key_check(desk, tmp_path, monkeypatch):
    """The second marker agrees with the key of one homework."""
    monkeypatch.setattr(mark, "names_in", lambda rounds: ["maths"])
    jobs = tmp_path / "jobs"
    assert mark.main(["prepare-key-check", "--jobs", str(jobs), "--homework", "1"]) == 0
    scheme = {q.id: [p.code for p in q.scheme] for q in classes.load_draft("maths").assignment.questions}
    dump(
        jobs / "set-01" / "marks.json",
        [
            {
                "code": code,
                "awarded": scheme[entry.question_id][: entry.expected_marks],
                "theme": entry.theme,
                "note": "",
            }
            for code, (entry, _) in mark.typed_answers("maths").items()
        ],
    )
    return jobs


def compared(jobs, capsys):
    assert mark.main(["compare-key", "--jobs", str(jobs), "--homework", "1"]) == 0
    text = capsys.readouterr().out
    marks, rest = text.removeprefix("MARKS").split("\nNAMES")
    names, counts = rest.split("\nCOUNTS\n")
    return marks.strip(), names.strip(), counts.strip()


def test_the_second_marker_does_not_see_the_key(key_check):
    job = key_check / "set-01"
    typed = json.loads((job / "answers.json").read_text())
    assert len(typed) > 10 and all(set(t) == {"code", "question_id", "lines"} for t in typed)
    assert "expected_marks" not in "".join(p.read_text() for p in job.iterdir())


def test_the_check_of_the_key_lists_each_difference(key_check, capsys):
    path = key_check / "set-01" / "marks.json"
    marks = json.loads(path.read_text())
    n = len(marks)
    assert compared(key_check, capsys) == (
        "",
        "",
        f"maths: {n} answers, {n} fair marks, {n} with the name too",
    )

    typed = mark.typed_answers("maths")
    lost = [m for m in marks if typed[m["code"]][0].theme == "idea"]
    lost[0]["theme"] = "blank"
    lost[1]["awarded"] = ["X1", "X2", "X3", "X4", "X5"]
    dump(path, marks)
    wrong_marks, wrong_names, counts = compared(key_check, capsys)
    assert wrong_marks.startswith(f"maths {lost[1]['code']} ") and wrong_marks.count("checker") == 1
    assert wrong_names.startswith(f"maths {lost[0]['code']} ") and wrong_names.count("checker") == 1
    assert counts == f"maths: {n} answers, {n - 1} fair marks, {n - 2} with the name too"

    dump(path, marks[1:])
    assert compared(key_check, capsys) == ("", "", "maths: the codes do not match")


@pytest.mark.parametrize("command", ["prepare", "prepare-key-check"])
def test_a_job_folder_must_be_empty(tmp_path, command):
    (tmp_path / "old.txt").touch()
    with pytest.raises(ValueError, match="is not empty"):
        mark.main([command, "--jobs", str(tmp_path), "--homework", "1"])


def test_the_files_of_the_app_come_from_the_saved_runs(desk, same):
    names = classes.names_in(classes.EVERY)
    for name in names:
        bring_papers(desk, name)
        crops = desk / "web/public/data" / name / "crops"
        crops.mkdir(parents=True, exist_ok=True)
        for pupil in classes.pupils(classes.split_name(name)[1]):
            for n in range(1, 7):
                (crops / f"{pupil.id}-q{n}.webp").touch()
        (desk / "web/public/data" / f"{name}.json").unlink()
    assert mark.main(["results"]) == 0
    same(*(f"web/public/data/{name}.json" for name in names))
