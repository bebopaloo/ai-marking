import json
import random

import pytest

from marking.contracts import Cited, Claim, ClaimKind, Profile, Subject, Theme
from marking.profile import (
    ProfileError,
    agreed,
    answers_of,
    build,
    claim_faults,
    collect,
    full_marks,
    load_homeworks,
    make_records,
    make_sets,
    marked_pupils,
    prepare,
    view,
)

HOMEWORKS = load_homeworks()
PUPILS, WITHOUT = marked_pupils(HOMEWORKS)
RECORDS = make_records(PUPILS)
FULL = full_marks(HOMEWORKS)
M, S = Subject.MATHS, Subject.SCIENCE


def record(pupil):
    return next(r for r in RECORDS if r.maths == pupil and not r.mixed)


def cite(*places):
    return [Cited(subject=s, question_id=q, note="Blank.") for s, q in places]


def claim(*places, kind=ClaimKind.NEED, mistakes=(Theme.BLANK,), against=(), **words):
    text = {
        "title": "Leaves the last questions blank",
        "text": "The last answers are blank.",
        "try_next": "Ask.",
    }
    return Claim(kind=kind, mistakes=mistakes, evidence=cite(*places), against=cite(*against), **text | words)


BLANKS = [(M, "q9"), (M, "q10"), (S, "q8"), (S, "q9")]  # p04
ANSWERS = answers_of(HOMEWORKS, record("p04"))


def faults(c, answers=ANSWERS):
    return claim_faults(c, answers, FULL)


def test_a_paper_without_marks_gives_no_record():
    assert WITHOUT == ["p01", "p13"]
    assert not {"p01", "p13"} & {p for r in RECORDS for p in (r.maths, r.science)}


def test_each_pupil_has_one_real_and_one_mixed_record():
    assert sorted(r.maths for r in RECORDS if not r.mixed) == PUPILS
    assert (
        sorted(r.maths for r in RECORDS if r.mixed) == sorted(r.science for r in RECORDS if r.mixed) == PUPILS
    )
    assert len({r.code for r in RECORDS}) == len(RECORDS) == 56


def test_no_set_holds_a_homework_twice():
    sets = make_sets(RECORDS, 4, random.Random(1))
    assert sorted(r.code for s in sets for r in s) == [r.code for r in RECORDS]
    for group in sets:
        assert len({r.maths for r in group}) == len({r.science for r in group}) == len(group)


def test_the_job_holds_no_name_no_id_and_no_open_mark(tmp_path):
    prepare(HOMEWORKS, RECORDS, 1, tmp_path / "jobs", 4)
    text = "".join(p.read_text() for p in sorted((tmp_path / "jobs").rglob("*.*")))
    for pupil in HOMEWORKS[M].pupils:
        assert pupil.pupil.name not in text
        assert f'"{pupil.pupil.id}"' not in text
        for homework in HOMEWORKS.values():
            if pattern := next(p for p in homework.pupils if p.pupil.id == pupil.pupil.id).summary.pattern:
                assert json.dumps(pattern.text, ensure_ascii=False) not in text
    flagged = [a for a in view(HOMEWORKS, record("p04"))["answers"][S] if not a["decided"]]
    assert flagged and all("marks" not in a and "mistake" not in a for a in flagged)
    with pytest.raises(ProfileError):
        prepare(HOMEWORKS, RECORDS, 1, tmp_path / "jobs", 4)


def test_a_claim_with_real_evidence_passes():
    assert faults(claim(*BLANKS)) == []


@pytest.mark.parametrize(
    ("bad", "reason"),
    [
        (claim(*BLANKS[:2]), "fewer than three"),
        (claim(*BLANKS[2:], (S, "q1")), "only one subject"),
        (claim(*BLANKS, BLANKS[0]), "twice"),
        (claim(*BLANKS, (M, "q99")), "does not exist"),
        (claim(*BLANKS, (S, "q7")), "not decided"),
        (claim(*BLANKS, (M, "q1")), "without a mistake"),
        (claim(*BLANKS, mistakes=[]), "names of mistakes"),
        (claim(*BLANKS, against=[BLANKS[0]]), "for and against"),
        (claim(*BLANKS, text="The pupil is careless."), "about the person"),
        (claim(*BLANKS, kind=ClaimKind.STRENGTH), "without full marks"),
    ],
)
def test_code_drops_a_claim_that_the_answers_do_not_support(bad, reason):
    assert any(reason in fault for fault in faults(bad))


def test_both_runs_must_share_the_evidence():
    first = claim(*BLANKS, against=[(M, "q1"), (M, "q2")])
    kept = agreed([first], [claim(*BLANKS[1:], (M, "q1"))])
    assert [(c.subject, c.question_id) for c in kept[0].evidence] == BLANKS[1:]
    assert [c.question_id for c in kept[0].against] == ["q2"]  # The other run cites q1 as evidence for it.
    assert agreed([first], [claim(*BLANKS[:2], (S, "q1"))]) == []
    assert agreed([first], [claim(*BLANKS, kind=ClaimKind.STRENGTH)]) == []
    assert agreed([first, first], [claim(*BLANKS)]) == [first]


def profile(code, *claims):
    return Profile(record=code, model="sample", claims=claims)


def test_the_app_shows_only_what_both_runs_say():
    code = record("p04").code
    empty = {r.code: profile(r.code) for r in RECORDS}
    both = build(HOMEWORKS, RECORDS, [empty | {code: profile(code, claim(*BLANKS))}] * 2)
    shown = {p.pupil_id: p for p in both.profiles}
    assert len(shown["p04"].claims) == 1
    assert shown["p04"].class_count[0] >= 1
    assert (both.test.real_with_need, both.test.mixed_with_need, both.can_be_chance) == (1, 0, False)
    one = build(HOMEWORKS, RECORDS, [empty | {code: profile(code, claim(*BLANKS))}, empty])
    assert one.test.real_with_need == 0


def test_collect_reports_what_is_missing_or_broken(tmp_path):
    a, b, c = RECORDS[:3]
    folder = tmp_path / "set-1" / "profiles"
    folder.mkdir(parents=True)
    (folder / f"{a.code}.json").write_text(profile(a.code).model_dump_json())
    (folder / f"{b.code}.json").write_text(profile(a.code).model_dump_json())
    found = collect(tmp_path, [a, b, c], tmp_path / "out")
    assert len(found) == 2 and "names record" in found[0] and "no profile" in found[1]
    assert [p.stem for p in (tmp_path / "out").iterdir()] == [a.code]
