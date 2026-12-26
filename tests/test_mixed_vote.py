import json

import pytest

from marking import mixed_vote as mv
from marking import vote
from marking.claude_pupils import SLIP, Reading, marked
from marking.rules import BY_ID, show


def votes_of(turns, wrong_turns) -> vote.Votes:
    """The readers of the wrong rounds give each careless pupil the same false idea."""
    places, readings = vote.make_places(turns), []
    for p in places:
        pupil = vote.pupil_of(p.test, p.pupil)
        form = BY_ID[pupil.form]
        shift = pupil.cause == SLIP and p.round in wrong_turns
        answers = [tuple(v + shift for v in a) for a in marked(vote.pupils_of(p.test), pupil).rule[3:]]
        readings.append(Reading(item=p.id, cause="", predictions=[show(form, a) for a in answers]))
    return vote.Votes(model="test", places=places, readings=readings)


@pytest.fixture(scope="module")
def sonnet() -> vote.Votes:
    return votes_of(mv.SONNETS, mv.SONNETS)


def test_haiku_and_opus_read_every_pupil_once_in_new_sets(tmp_path):
    places = vote.make_places(mv.TURNS.values())
    assert len(places) == 2 * 202 == len({(p.test, p.pupil, p.round) for p in places})
    first = vote.make_places()

    def sets(some) -> set[frozenset]:
        return {frozenset((p.test, p.pupil) for p in some if p.set == n) for n in {p.set for p in some}}

    assert len(sets(places)) == 18 and not sets(places) & sets(first)
    vote.reader_jobs([p for p in places if p.round == 5], tmp_path / "opus")
    vote.reader_jobs(first[:22], tmp_path / "old")
    jobs = [next(iter(sorted((tmp_path / d).iterdir()))) for d in ("opus", "old")]
    prompts = [(j / "PROMPT.md").read_text().replace(str(j), "") for j in jobs]
    assert prompts[0] == prompts[1]
    assert len(list((tmp_path / "opus").iterdir())) == 9
    view = json.loads((jobs[0] / "pupils.json").read_text())[0]
    assert set(view) == {"item", "homework", "new_questions", "answer_form"}


def test_one_model_that_disagrees_stops_a_false_idea(sonnet):
    bench = mv.Bench(votes_of(mv.TURNS.values(), [mv.TURNS[mv.HAIKU]]), sonnet)
    assert mv.mean(bench.false(mv.SAME)) == 1 and mv.mean(bench.false(mv.MIXED_TWO)) == 1
    assert mv.mean(bench.false(mv.MIXED)) == 0 and mv.mean(bench.ideas(mv.MIXED)) == 1
    assert mv.passes(bench) == (True, True, True)
    assert mv.mixing_helps(bench)
    assert mv.as_good_alone(bench) == ["Opus alone"]  # So here the vote is not worth its cost.


def test_models_that_share_their_mistakes_do_not_pass(sonnet):
    bench = mv.Bench(votes_of(mv.TURNS.values(), mv.TURNS.values()), sonnet)
    assert mv.passes(bench) == (False, True, False)
    assert not mv.mixing_helps(bench)
    for pair in mv.PAIRS:
        assert mv.shared(bench, *pair) == pytest.approx((76, 76, 76))


def test_the_report_shows_the_same_sonnet_scores_as_the_first_vote():
    sonnet = vote.Votes.model_validate_json((mv.SONNET_DATA / "claude.json").read_bytes())
    report = mv.render(votes_of(mv.TURNS.values(), []), sonnet)
    assert "| three Sonnet readers, all agree | 6 of 76 (8%) | 103 of 126 (82%) |" in report
    assert "| Sonnet alone | 9.7 of 76 (13%) | 110 of 126 (87%) |" in report
    assert "| Sonnet alone, with the rule of two | 0 of 76 (0%) | 104.7 of 126 (83%) |" in report
    assert "| 3 | 6 | 0 | 0 | 0 |" in report
    assert "| mark-39, Sonnet round 2 | 3 of 51 (6%) | 8 of 51 (16%) |" in report


def test_a_false_idea_in_words_counts_even_if_the_predictions_are_correct(sonnet):
    assert mv.names_idea("Thinks that a negative times a negative is negative.")
    assert not mv.names_idea("The pupil knows the method but makes a slip.")
    assert not mv.names_idea("Drops the minus sign once. The method is known.")
    assert not mv.names_idea("Knows how to solve these equations but lost a minus sign in the last one.")
    haiku = votes_of(mv.TURNS.values(), [])
    places = [p for p in haiku.places if vote.pupil_of(p.test, p.pupil).cause == SLIP]
    first = next(p.id for p in places if p.round == mv.TURNS[mv.HAIKU])
    next(r for r in haiku.readings if r.item == first).cause = "Ignores the minus sign."
    rows = mv.word_rows(mv.Bench(haiku, sonnet))
    assert "| Haiku alone | 0 of 76 (0%) | 1 of 76 (1%) |" in rows
    assert "| three models, two agree | 0 of 76 (0%) | 1 of 76 (1%) |" in rows
    assert "| three models, all agree | 0 of 76 (0%) | 0 of 76 (0%) |" in rows


def test_the_old_readings_get_the_same_count():
    rows = mv.old_word_rows()
    assert "| mark-38, answers only | 9 of 25 (36%) | 10 of 25 (40%) |" in rows
    assert "| mark-39, answers only | 0 of 51 (0%) | 1 of 51 (2%) |" in rows
