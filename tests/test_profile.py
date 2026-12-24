import random
from itertools import pairwise

import pytest

from marking.class_rule import HABITS, score_with_three
from marking.contracts import CheckedAnswer, Cited, ClaimWords, Subject, Theme, WrittenProfile
from marking.profile import (
    ProfileError,
    against,
    answers_of,
    build,
    class_usual,
    collect,
    finish,
    keep_claims,
    load_homeworks,
    load_limit,
    make_records,
    make_sets,
    marked_pupils,
    mixed_pairs,
    own_record,
    pick_all,
    picks,
    prepare,
    view,
)

HOMEWORKS = load_homeworks()
PUPILS, WITHOUT = marked_pupils(HOMEWORKS)
RECORDS = make_records(PUPILS)
USUAL, LIMIT = class_usual(HOMEWORKS), load_limit()
CHOSEN = pick_all(HOMEWORKS, RECORDS, LIMIT)
M, S = Subject.MATHS, Subject.SCIENCE
BLANKS = [(M, "q9"), (M, "q10"), (S, "q8"), (S, "q9")]  # p04
ANSWERS = answers_of(HOMEWORKS, own_record("p04"))


def record(pupil):
    return next(r for r in RECORDS if r.maths == pupil and not r.mixed)


def words(r, hidden=(), **text):
    """Words for every claim of a record. `hidden` holds the answers that do not show the mistake."""
    answers = answers_of(HOMEWORKS, r)
    base = {"title": "Leaves blanks", "text": "The last answers are blank.", "try_next": "Ask."} | text
    claims = [
        ClaimWords(
            mistake=t,
            evidence=[
                CheckedAnswer(subject=s, question_id=q, note="Blank.", shows=(s, q) not in hidden)
                for s, q in places
            ],
            against=[
                Cited(subject=s, question_id=q, note="An answer.") for s, q in against(HOMEWORKS, answers, t)
            ],
            **base,
        )
        for t, places in CHOSEN[r.code].items()
    ]
    return WrittenProfile(record=r.code, model="sample", claims=claims)


ALL_WORDS = {r.code: words(r) for r in RECORDS if CHOSEN[r.code]}


def test_a_paper_without_marks_gives_no_record():
    assert WITHOUT == ["p01", "p13"]
    assert not {"p01", "p13"} & {p for r in RECORDS for p in (r.maths, r.science)}


def test_each_pupil_has_one_real_and_one_mixed_record():
    assert sorted(r.maths for r in RECORDS if not r.mixed) == PUPILS
    assert (
        sorted(r.maths for r in RECORDS if r.mixed) == sorted(r.science for r in RECORDS if r.mixed) == PUPILS
    )
    assert len({r.code for r in RECORDS}) == len(RECORDS) == 56
    assert len(mixed_pairs(HOMEWORKS)) == 28 * 27


def test_no_set_holds_a_homework_twice():
    sets = make_sets(RECORDS, 4, random.Random(1))
    assert sorted(r.code for s in sets for r in s) == [r.code for r in RECORDS]
    for group in sets:
        assert len({r.maths for r in group}) == len({r.science for r in group}) == len(group)


def test_code_picks_the_blanks_that_no_single_homework_shows():
    assert picks(ANSWERS, USUAL, LIMIT) == {Theme.BLANK: BLANKS}


def test_a_claim_needs_three_answers_and_both_subjects():
    assert score_with_three({M: (1, 0.1), S: (1, 0.1)}) == 0
    assert score_with_three({M: (4, 0.1), S: (0, 0.1)}) == 0
    assert score_with_three({M: (3, 4.0), S: (3, 0.1)}) == 0  # In maths the class makes more of them.
    assert score_with_three({M: (2, 0.1), S: (1, 0.1)}) > LIMIT


def test_an_open_mark_is_never_evidence_for_or_against():
    for r in RECORDS:
        answers = answers_of(HOMEWORKS, r)
        for theme, places in CHOSEN[r.code].items():
            assert theme in HABITS
            for where in places + against(HOMEWORKS, answers, theme):
                assert answers[where].flag is None
            assert not set(places) & set(against(HOMEWORKS, answers, theme))


def test_the_job_holds_no_name_no_id_and_no_open_mark(tmp_path):
    folders = prepare(HOMEWORKS, RECORDS, LIMIT, tmp_path / "jobs", 2)
    codes = [p.stem for f in folders for p in (f / "records").iterdir()]
    assert sorted(codes) == sorted(ALL_WORDS)  # Only the records with a claim need words.
    text = "".join(p.read_text() for p in sorted((tmp_path / "jobs").rglob("*.*")))
    assert '"mixed' not in text and "mixed record" not in text and "expected" not in text
    for pupil in HOMEWORKS[M].pupils:
        assert pupil.pupil.name not in text
        assert f'"{pupil.pupil.id}"' not in text
    r = record("p04")
    shown = view(HOMEWORKS, r, CHOSEN[r.code])
    flagged = [a for a in shown["answers"][S] if not a["decided"]]
    assert flagged and all("marks" not in a and "mistake" not in a for a in flagged)
    assert [tuple(e.values()) for e in shown["claims"][0]["evidence"]] == BLANKS
    with pytest.raises(ProfileError):
        prepare(HOMEWORKS, RECORDS, LIMIT, tmp_path / "jobs", 2)


def test_the_ai_can_only_take_a_claim_away():
    r = record("p04")
    whole = finish(words(r).claims[0], ANSWERS, USUAL, LIMIT)
    assert [(c.subject, c.question_id) for c in whole.evidence] == BLANKS
    assert set(whole.expected) == {M, S} and all(0 < e < 1 for e in whole.expected.values())
    less = [finish(words(r, BLANKS[:n]).claims[0], ANSWERS, USUAL, LIMIT) for n in range(5)]
    assert all(b is None or a is not None for a, b in pairwise(less))
    assert less[2] is None  # Without the maths answers, only one subject is left.


def test_words_for_other_claims_do_not_build():
    r = record("p04")
    with pytest.raises(ProfileError):
        keep_claims(HOMEWORKS, [r], {}, LIMIT)
    other = record("p02")
    with pytest.raises(ProfileError):
        keep_claims(HOMEWORKS, [other], {other.code: words(r)}, LIMIT)


def test_the_file_for_the_app_holds_real_pupils_only():
    built = build(HOMEWORKS, RECORDS, ALL_WORDS, LIMIT)
    claims = {p.pupil_id: [c.mistake for c in p.claims] for p in built.profiles}
    assert list(claims) == PUPILS and claims["p04"] == [Theme.BLANK] and claims["p06"] == []
    assert built.test.real_with_claim == sum(map(bool, claims.values()))
    assert built.test.mixed == 756
    assert not any(r.code in built.model_dump_json() for r in RECORDS)


def test_collect_reports_what_is_missing_or_wrong(tmp_path):
    codes = sorted(ALL_WORDS)
    records = {r.code: r for r in RECORDS}
    folder = tmp_path / "set-1" / "profiles"
    folder.mkdir(parents=True)

    def write(code, written):
        (folder / f"{code}.json").write_text(written.model_dump_json())

    def run():
        return collect(HOMEWORKS, RECORDS, LIMIT, tmp_path, tmp_path / "out")

    assert len(run()) == len(codes)
    for code in codes:
        write(code, ALL_WORDS[code])
    assert run() == [] and sorted(p.stem for p in (tmp_path / "out").iterdir()) == codes
    a, b, c = codes[:3]
    write(a, words(records[a], text="The pupil is careless."))
    write(b, ALL_WORDS[a])
    short = ALL_WORDS[c].model_copy(deep=True)
    short.claims[0].evidence.pop()
    write(c, short)
    faults = run()
    assert ["about the person" in faults[0], "names record" in faults[1], "evidence" in faults[2]] == [
        True
    ] * 3
