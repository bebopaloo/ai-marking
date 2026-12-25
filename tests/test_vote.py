import json

import pytest

from marking import vote
from marking.claude_pupils import SLIP, Reading, marked
from marking.rules import BY_ID, show


def said_by(test: str, pupil_id: str, idea: bool, shift: int = 1) -> list[str]:
    """The later answers of the true cause, or of an idea that is not true."""
    pupil, record = vote.pupil_of(test, pupil_id), vote.pupils_of(test)
    form = BY_ID[pupil.form]
    answers = marked(record, pupil).rule[3:]
    return [show(form, a if idea else tuple(v + shift for v in a)) for a in answers]


@pytest.fixture(scope="module")
def votes() -> vote.Votes:
    """Only the reader of the first round gives false ideas. The others find each cause."""
    places = vote.make_places()
    readings = []
    for p in places:
        careless = vote.pupil_of(p.test, p.pupil).cause == SLIP
        good = not careless or p.round > 1
        readings.append(Reading(item=p.id, cause="", predictions=said_by(p.test, p.pupil, good)))
    return vote.Votes(model="test", places=places, readings=readings)


def test_each_pupil_gets_three_readers_and_the_tests_stay_apart(votes):
    assert len(votes.places) == 3 * (88 + 114)
    assert len({(p.test, p.pupil, p.round) for p in votes.places}) == len(votes.places)
    sets: dict[int, list[vote.Place]] = {}
    for p in votes.places:
        sets.setdefault(p.set, []).append(p)
    assert sorted(sets) == list(range(1, 28))
    for one in sets.values():
        assert len({(p.test, p.round) for p in one}) == 1
        assert 22 <= len(one) <= 23
        assert len({p.pupil for p in one}) == len(one)
    together = [{(p.test, p.pupil) for p in one} for one in sets.values()]
    assert len({frozenset(s) for s in together}) == 27  # Each round divides the pupils again.


def test_the_readers_get_the_old_instructions_and_no_cause(votes, tmp_path):
    vote.reader_jobs(votes.places, tmp_path / "new")
    vote.claude_pupils.reader_jobs(vote.pupils_of("mark-38"), tmp_path / "old")
    new, old = tmp_path / "new" / "answers-01", tmp_path / "old" / "answers-01"
    prompts = [(d / "PROMPT.md").read_text().replace(str(d), "") for d in (new, old)]
    assert prompts[0] == prompts[1]
    seen = []
    for job in (tmp_path / "new").iterdir():
        for view in json.loads((job / "pupils.json").read_text()):
            assert set(view) == {"item", "homework", "new_questions", "answer_form"}
            assert all(set(one) == {"question", "answer"} for one in view["homework"])
            seen.append(view["item"])
    assert sorted(seen) == [p.id for p in votes.places]


def case(careless: bool, groups: list[tuple[int, bool, bool]], wrong: int = 2) -> vote.Case:
    made = [vote.Group(readers=n, slip=slip, true=true) for n, slip, true in groups]
    single = [g.true for g in made for _ in range(g.readers)]
    return vote.Case(test="mark-38", pupil="p", careless=careless, wrong=wrong, single=single, groups=made)


def test_a_vote_keeps_an_idea_only_if_enough_readers_agree():
    all_agree = case(False, [(3, False, True)])
    two_agree = case(False, [(2, False, True), (1, True, False)])
    alone = case(False, [(2, True, False), (1, False, True)])
    assert [all_agree.found(w) for w in (vote.TWO, vote.ALL)] == [True, True]
    assert [two_agree.found(w) for w in (vote.TWO, vote.ALL)] == [True, False]
    assert [alone.found(w) for w in (vote.TWO, vote.ALL)] == [False, False]
    assert alone.found(vote.ONE) == pytest.approx(1 / 3)


def test_a_careless_pupil_gets_a_false_idea_only_if_the_readers_share_it():
    shared = case(True, [(3, False, False)])
    apart = case(True, [(1, False, False), (1, False, False), (1, True, True)])
    assert not shared.found(vote.ALL)
    assert apart.found(vote.ALL) and apart.found(vote.TWO)
    assert case(True, [(3, False, False)], wrong=1).found(vote.RULED)


def test_readers_agree_if_they_predict_the_same_answers():
    form = next(iter(BY_ID.values()))
    a, b, c = [(1,)] * 3, [(2,)] * 3, [(3,)] * 3
    groups = vote.groups_of(form, [a, b, b], correct=a, rule=c)
    assert [(g.readers, g.slip, g.true) for g in groups] == [(2, False, False), (1, True, False)]


def test_the_scores_and_the_pass_rule(votes):
    cases = vote.cases_of(votes)
    assert sum(c.careless for c in cases) == 76 and len(cases) == 202
    assert vote.mean(vote.false_ideas(cases, vote.ONE)) == pytest.approx(1 / 3)
    assert sum(vote.false_ideas(cases, vote.TWO)) == sum(vote.false_ideas(cases, vote.ALL)) == 0
    assert vote.mean(vote.ideas_found(cases, vote.ALL)) == 1
    assert vote.passes(cases) == (True, True, True)
    calm = [c.model_copy(update={"single": [True] * 3}) for c in cases]
    assert vote.passes(calm) == (True, True, False)  # Nothing to remove, so the vote does not pass.


def test_the_expected_numbers_add_up_and_the_report_shows_the_old_readings(votes):
    cases = vote.cases_of(votes)
    assert sum(vote.expected(cases, n) for n in range(4)) == pytest.approx(76)
    report = vote.render(votes)
    assert "| mark-38, old readings | 9 of 25 (36%) | 59 of 63 (94%) |" in report
    assert "| mark-39, old readings, fewer careless pupils | 3 of 51 (6%) | 116 of 126 (92%) |" in report
    assert "| 1 | 76 | 33.8 |" in report  # Chance alone does not give each pupil exactly one.
    assert "| mark-38, a false idea | 9 | 0 | 9 | 0 | 0 |" in report
    assert "| mark-39, a false idea | 0 | 0 | 0 | 0 | 0 |" in report
    assert vote.faults_of(votes) == []


def test_a_fault_in_a_reading_stops_the_program(votes):
    broken = votes.model_copy(deep=True)
    broken.readings[0].predictions = ["1"]
    assert vote.faults_of(broken) == [f"{broken.readings[0].item}: 1 predictions"]
    broken.readings.pop()
    assert vote.faults_of(broken) == ["the items do not match"]
