"""The jobs that find, count and judge the patterns. Each test gives the saved work of the agents again."""

import json

import pytest

from marking import count_habits, habits, judges, pupil_words, report
from marking.classes import dump
from marking.contracts import ROOT


def read(path):
    return json.loads(path.read_text())


@pytest.fixture
def jobs(desk, tmp_path):
    return tmp_path / "jobs"


@pytest.mark.parametrize("module", [habits, count_habits, judges, pupil_words])
def test_a_job_folder_must_be_empty(module, tmp_path):
    (tmp_path / "old.txt").touch()
    group = [] if module in (judges, pupil_words) else ["--class", "9T"]
    with pytest.raises(ValueError, match="is not empty"):
        module.main(["prepare", "--jobs", str(tmp_path), *group])


# The habits


@pytest.fixture
def found(desk, jobs):
    """The records of class 9S, back in the job folders. The desk no longer holds them."""
    assert habits.main(["prepare", "--jobs", str(jobs), "--class", "9S"]) == 0
    codes = {c: p for p, c in habits.codes("9S").items()}
    for path in sorted(jobs.glob("set-*/records/*.json")):
        (desk / "data/habits/9S" / f"{codes[path.stem]}.json").rename(path.parents[1] / "habits" / path.name)
    return jobs


def test_the_records_are_saved_for_the_right_pupils(found, same):
    assert habits.main(["collect", "--jobs", str(found), "--class", "9S"]) == 0
    same(*(f"data/habits/9S/{p}.json" for p in habits.pupils_of("9S")))


def test_a_faulty_record_is_refused(found, desk, capsys):
    first, second, third, *_ = sorted(found.glob("set-*/habits/*.json"))
    first.unlink()
    second.write_text(json.dumps(read(second) | {"habits": "none"}))
    third.write_text(json.dumps(read(third) | {"record": "r000"}))
    assert habits.main(["collect", "--jobs", str(found), "--class", "9S"]) == 1
    out = capsys.readouterr().out
    assert f"{first.stem}: no file" in out
    assert f"{second.stem}: habits: " in out
    assert f"{third.stem}: the file names record r000" in out
    assert len(list((desk / "data/habits/9S").glob("*.json"))) == 9


def test_a_claim_needs_three_different_mistakes_and_no_word_about_the_person():
    homeworks = habits.load_homeworks("9T")
    good = habits.load_records("9T")["c01"].habits[0]
    answers = habits.answers_of(homeworks, "c01")
    assert habits.faults_of(good, answers) == []
    cited = good.evidence[0]
    for change, words in (
        ({"evidence": [*good.evidence, cited]}, "cites an answer twice"),
        ({"evidence": good.evidence[:2]}, "fewer than three"),
        ({"evidence": [*good.evidence, cited.model_copy(update={"question_id": "q9"})]}, "no such answer"),
        ({"text": "This pupil is lazy."}, "a word about the person: lazy"),
    ):
        assert any(words in f for f in habits.faults_of(good.model_copy(update=change), answers))


# The counts


@pytest.fixture
def counted(desk, jobs):
    assert count_habits.main(["prepare", "--jobs", str(jobs), "--class", "9S"]) == 0
    saved = desk / "data/habits/counts/9S.json"
    known = {v: k for k, v in count_habits.habit_codes(habits.load_records("9S"), "9S").items()}
    shows = {}
    for row in read(saved):
        for answer in row["shown"]:
            shows.setdefault(tuple(answer), []).append(known[row["pupil"], row["habit"]])
    answers = count_habits.answer_codes(habits.load_homeworks("9S"), "9S")
    for job in jobs.glob("set-*"):
        asked = [a["answer"] for g in read(job / "answers.json") for a in g["answers"]]
        dump(job / "shows.json", [{"answer": a, "shows": shows.get(answers[a], [])} for a in asked])
    saved.unlink()
    return jobs


def test_the_counts_are_saved(counted):
    assert count_habits.main(["collect", "--jobs", str(counted), "--class", "9S"]) == 0
    real = json.loads((ROOT / "data/habits/counts/9S.json").read_text())
    made = json.loads((count_habits.OUT / "9S.json").read_text())
    assert sorted(made, key=str) == sorted(real, key=str)  # The order of the rows says nothing.


def test_faulty_counts_are_refused(counted, desk, capsys):
    first, second, third, *_ = sorted(counted.glob("set-*"))
    (first / "shows.json").unlink()
    dump(second / "shows.json", read(second / "shows.json")[1:])
    rows = read(third / "shows.json")
    rows[0]["shows"] = ["h99"]
    dump(third / "shows.json", rows)
    assert count_habits.main(["collect", "--jobs", str(counted), "--class", "9S"]) == 1
    out = capsys.readouterr().out
    assert f"{first.name}: " in out and "No such file" in out
    assert f"{second.name}: the answers do not match" in out
    assert f"{third.name}: {rows[0]['answer']}: no habit h99" in out
    assert not (desk / "data/habits/counts/9S.json").exists()


def test_a_lost_job_folder_is_a_fault(counted, capsys):
    next(counted.glob("set-*")).rename(counted / "lost")
    assert count_habits.main(["collect", "--jobs", str(counted), "--class", "9S"]) == 1
    assert "an answer is missing" in capsys.readouterr().out


# The judges


@pytest.fixture
def judged(desk, jobs):
    assert judges.main(["prepare", "--jobs", str(jobs)]) == 0
    saved = desk / "data/habits/judges"
    checks = {c["claim"]: c for c in read(saved / "evidence.json")}
    dump(jobs / "words" / "picks.json", read(saved / "words.json"))
    for job in jobs.glob("set-*"):
        dump(job / "checks.json", [checks[c["claim"]] for c in read(job / "claims.json")])
    for path in saved.iterdir():
        path.unlink()
    return jobs


def test_the_work_of_the_judges_is_saved(judged, same):
    assert judges.main(["collect", "--jobs", str(judged)]) == 0
    same("data/habits/judges/words.json", "data/habits/judges/evidence.json")


def change_first(path, change):
    rows = read(path)
    change(rows)
    dump(path, rows)


@pytest.mark.parametrize(
    ("spoil", "words"),
    [
        (lambda jobs: (jobs / "set-1" / "checks.json").unlink(), "No such file"),
        (lambda jobs: change_first(jobs / "words" / "picks.json", list.pop), "the claims do not match"),
        (
            lambda jobs: change_first(
                jobs / "words" / "picks.json", lambda rows: rows[0].update(pattern="p99")
            ),
            "no such pattern p99",
        ),
        (
            lambda jobs: change_first(jobs / "set-1" / "checks.json", lambda rows: rows[0]["answers"].pop()),
            "the answers do not match",
        ),
    ],
)
def test_faulty_work_of_a_judge_is_refused(judged, desk, capsys, spoil, words):
    spoil(judged)
    assert judges.main(["collect", "--jobs", str(judged)]) == 1
    assert words in capsys.readouterr().out
    assert not list((desk / "data/habits/judges").iterdir())


# The words for the pupils


@pytest.fixture
def written(desk, jobs):
    assert pupil_words.main(["prepare", "--jobs", str(jobs)]) == 0
    saved = pupil_words.load()
    codes = pupil_words.coded(list(pupil_words.kept()))
    dump(
        jobs / "words.json",
        [{"code": c, **saved[k].model_dump(include={"text", "try_next"})} for c, k in codes.items()],
    )
    (desk / "data/habits/pupil-words.json").unlink()
    return jobs


def test_the_writer_sees_no_pupil(written):
    rows = read(written / "patterns.json")
    assert rows and all(set(r) == {"code", "title", "text", "try_next", "subjects"} for r in rows)


def test_the_words_for_the_pupils_are_saved(written, same):
    assert pupil_words.main(["collect", "--jobs", str(written)]) == 0
    same("data/habits/pupil-words.json")


@pytest.mark.parametrize(
    ("spoil", "words"),
    [
        (lambda path: path.unlink(), "No such file"),
        (lambda path: change_first(path, list.pop), "the codes do not match"),
        (lambda path: change_first(path, lambda r: r[0].update(text="word " * 46)), "more than 45 words"),
        (
            lambda path: change_first(path, lambda r: r[0].update(try_next="Do not be lazy.")),
            "a word about the person: lazy",
        ),
    ],
)
def test_faulty_words_for_a_pupil_are_refused(written, desk, capsys, spoil, words):
    spoil(written / "words.json")
    assert pupil_words.main(["collect", "--jobs", str(written)]) == 1
    assert words in capsys.readouterr().out
    assert not (desk / "data/habits/pupil-words.json").exists()


# The report


def test_the_report_and_the_class_files_come_from_the_saved_runs(desk, same):
    made = ["docs/report.json", "web/public/data/class-9T.json", "web/public/data/class-9S.json"]
    for name in made:
        (desk / name).unlink()
    assert report.main() == 0
    same(*made)
