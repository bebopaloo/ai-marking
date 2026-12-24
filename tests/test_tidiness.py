import pytest

from marking import tidiness
from marking.contracts import Tidiness


def test_the_new_papers_copy_the_class_into_new_hands():
    pupils, answers, writers = tidiness.build()
    assert len(pupils) == 15 and len(answers) == 150
    assert sorted(w.legibility for w in writers) == [3] * 5 + [4] * 5 + [5] * 5
    assert all(w.hand.startswith("hand-back-") for w in writers)


def test_collect_checks_the_name_and_report_counts_by_level(tmp_path):
    folder = tmp_path / "hand-back"
    tidiness.write(folder)
    pupils, _, writers = tidiness.build()
    level = {w.pupil_id: w.legibility for w in writers}
    for p in pupils:
        job = tmp_path / "jobs" / p.id
        job.mkdir(parents=True)
        check = Tidiness(
            pupil_id=p.id,
            model="test",
            level="very_messy" if level[p.id] == 5 else "messy",
            reason="The 1 looks like a 7.",
        )
        (job / "tidiness.json").write_text(check.model_dump_json())
    assert sum(t.level == "very_messy" for t in tidiness.collect(tmp_path / "jobs", folder)) == 5
    text = tidiness.report(tmp_path)
    assert "| Messy | 5 | 0 | 5 | 0 |" in text and "| Very messy | 5 | 0 | 0 | 5 |" in text
    (tmp_path / "jobs" / "v01" / "tidiness.json").write_text(check.model_dump_json())
    with pytest.raises(ValueError, match="v01"):
        tidiness.collect(tmp_path / "jobs", folder)
