import json

from marking.contracts import AnswerKey, CitedCheck, ClaimCheck, Subject
from marking.profile import keep_claims, load_homeworks, load_limit, load_records, load_words
from marking.profile_eval import KEYS, evaluate, render, shuffle, write_check_job

HOMEWORKS, RECORDS, WORDS, LIMIT = load_homeworks(), load_records(), load_words(), load_limit()
CLAIMS = keep_claims(HOMEWORKS, RECORDS, WORDS, LIMIT)
KEY = {s: AnswerKey.model_validate_json(path.read_bytes()) for s, path in KEYS.items()}


def test_a_claim_falls_when_no_answer_shows_the_mistake():
    empty = {code: w.model_copy(deep=True) for code, w in WORDS.items()}
    for written in empty.values():
        for cited in [e for c in written.claims for e in c.evidence]:
            cited.shows = False
    report = evaluate(HOMEWORKS, RECORDS, empty, LIMIT, KEY)
    assert not any(report.planned.values())
    assert report.removed == report.written == sum(len(w.claims) for w in WORDS.values())
    assert (report.ordinary_with_claim.of, report.pairs_with_claim.of) == (23, 756)
    assert report.ordinary_pairs_with_claim.of == 23 * 22


def test_a_shuffle_shows_if_real_pupils_match_more_than_two_pupils_do():
    pupils = [f"p{i}" for i in range(10)]
    # Every pupil makes the same mistake, so a match says nothing about one pupil.
    same = {(a, b) for a in pupils for b in pupils if a != b}
    assert shuffle(set(pupils), same, pupils) == (10, 1)
    # Each pupil matches only themselves, so the habits belong to single pupils.
    mean, at_least = shuffle(set(pupils), set(), pupils)
    assert mean == 1 and at_least < 0.001


def test_the_report_counts_the_separate_check():
    code = next(c for c, claims in CLAIMS.items() if claims)
    seen = [
        CitedCheck(subject=Subject.MATHS, question_id=q, shows=q == "q1", reason="") for q in ("q1", "q2")
    ]
    check = ClaimCheck(record=code, claim=0, evidence=seen, general=True, reason="")
    report = evaluate(HOMEWORKS, RECORDS, WORDS, LIMIT, KEY, [check])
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
