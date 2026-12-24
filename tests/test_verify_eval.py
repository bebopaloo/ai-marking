from pathlib import Path

import pytest

from marking import verify_eval
from marking.contracts import PlantKind, Verdict, VerifyTest
from marking.verify_eval import ROOT


@pytest.fixture(scope="module")
def test():
    return verify_eval.load()


@pytest.fixture(scope="module")
def saved():
    return VerifyTest.model_validate_json((ROOT / "web/public/data/verify.json").read_bytes())


def test_the_app_and_the_report_hold_the_measured_results(test, saved, tmp_path: Path):
    built = verify_eval.build(test, verify_eval.DATA / "hard" / "pages", tmp_path / "catch")
    assert built == saved
    report = (ROOT / "docs" / "verifier-report.md").read_text(encoding="utf-8")
    assert report == verify_eval.render_report(test, built) + "\n"
    crops = {p.name for p in (ROOT / "web/public/data/catch").iterdir()}
    assert crops == {Path(i.crop).name for i in saved.items}


def test_the_exercise_holds_each_sort_of_mark(saved):
    wrong = [i for i in saved.items if i.marks not in i.fair_marks]
    planted = [i for i in wrong if i.planted]
    assert (len(saved.items), len(planted), len(wrong) - len(planted)) == (8, 3, 2)
    assert {i.planted for i in planted} == {PlantKind.TOO_HIGH, PlantKind.TOO_LOW, PlantKind.MISREADS}
    assert len({i.question_id for i in saved.items}) == len({i.pupil_id for i in saved.items}) == 8


def test_the_counts_agree_with_each_other(test, saved):
    assert sum(p.planted for p in saved.plants) == len(test.plants)
    assert len(verify_eval.real_misses(test)) == saved.real_misses
    # The verifier adds answers for the teacher and never takes a flag away.
    one, _, checked, settled = saved.designs
    assert one.sent <= settled.sent <= checked.sent
    assert one.missed >= settled.missed >= checked.missed


def test_the_rule_needs_all_three_results(test, monkeypatch):
    find_all = {
        i: c.model_copy(update={"verdict": Verdict.CANNOT_TELL}) for i, c in test.checks["planted"].items()
    }
    real = dict(test.checks["real"])
    for name, i in verify_eval.real_misses(test):
        if name == "real":
            real[i] = real[i].model_copy(update={"verdict": Verdict.CANNOT_TELL})
    monkeypatch.setitem(test.checks, "planted", find_all)
    assert verify_eval.in_use(test) is True
    monkeypatch.setitem(test.checks, "real", real)
    assert verify_eval.in_use(test) is True
    everything = {i: c.model_copy(update={"verdict": Verdict.CANNOT_TELL}) for i, c in real.items()}
    monkeypatch.setitem(test.checks, "real", everything)
    assert verify_eval.in_use(test) is False  # too many right marks go to the teacher
