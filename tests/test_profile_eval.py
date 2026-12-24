import json

from marking.contracts import AnswerKey, CitedCheck, ClaimCheck, Subject
from marking.profile import DATA, keep_claims, load_homeworks, load_profiles, load_records
from marking.profile_eval import KEYS, evaluate, render, write_check_job

HOMEWORKS, RECORDS, RUNS = load_homeworks(), load_records(), load_profiles(DATA / "runs")
CLAIMS = keep_claims(HOMEWORKS, RECORDS, RUNS)
KEY = {s: AnswerKey.model_validate_json(path.read_bytes()) for s, path in KEYS.items()}


def test_without_claims_nothing_is_found():
    empty = {code: p.model_copy(update={"claims": []}) for code, p in RUNS[0].items()}
    report = evaluate(HOMEWORKS, RECORDS, [empty, empty], KEY)
    assert not any(report.planned.values())
    assert (report.mixed_with_need.hit, report.mixed_with_need.of) == (0, 28)
    assert report.ordinary_with_need.of == 23
    assert report.mixed_ordinary_with_need.of == 19


def test_the_report_counts_the_separate_check():
    code = next(c for c, claims in CLAIMS.items() if claims)
    seen = [
        CitedCheck(subject=Subject.MATHS, question_id=q, shows=q == "q1", reason="") for q in ("q1", "q2")
    ]
    check = ClaimCheck(record=code, claim=0, evidence=seen, general=True, reason="")
    report = evaluate(HOMEWORKS, RECORDS, RUNS, KEY, [check])
    assert report.checked_evidence.hit + report.checked_evidence_mixed.hit == 1
    assert report.checked_evidence.of + report.checked_evidence_mixed.of == 2
    assert "1 of 1 (100%)" in render(report)


def test_the_check_job_does_not_say_which_records_are_mixed(tmp_path):
    count = write_check_job(HOMEWORKS, CLAIMS, {r.code: r for r in RECORDS}, tmp_path / "job")
    claims = json.loads((tmp_path / "job" / "claims.json").read_text())
    assert len(claims) == count == sum(map(len, CLAIMS.values()))
    text = "".join(p.read_text() for p in (tmp_path / "job").iterdir())
    assert "mixed record" not in text and '"mixed"' not in text and '"p0' not in text
    assert set(claims[0]["evidence"][0]) == {"subject", "question_id", "lines"}
