import json
import random

import pytest

from marking import harder_slips as hs
from marking.claude_pupils import SLIP, Work, asked_of, marked
from marking.rules import BY_ID, pupil_answer, show
from marking.rules_as_code import slip


@pytest.fixture(scope="module")
def trial() -> hs.Trial:
    """Code plays the slips. Opus names an idea for every pupil, and Haiku always finds the cause."""
    made = hs.new_trial("test")
    for pupil in made.record.pupils:
        form, rng = BY_ID[pupil.form], random.Random(pupil.id)
        answers = [pupil_answer(form, SLIP, n) for n in asked_of(made.record, pupil.form)]
        for place in rng.sample(range(3), hs.SLIPS[pupil.character]):
            answers[place] = slip(form, answers[place], rng)
        pupil.work = [Work(working=[], answer=show(form, a)) for a in answers]
    made.seats = hs.make_seats(made)
    for seat in made.seats:
        pupil = hs.pupil_of(made, seat.test, seat.pupil)
        form, work = BY_ID[pupil.form], marked(hs.record_of(made, seat.test), pupil)
        rule = [show(form, a) for a in work.rule]
        idea = pupil.cause != SLIP or seat.model == hs.OPUS
        made.said.append(
            hs.Said(
                item=seat.id,
                choice="idea" if idea else "slips",
                cause="a cause",
                homework_answers=rule[:3],
                predictions=rule[3:],
            )
        )
    made.hinted = made.said
    return made


def test_the_new_pupils_are_careless_and_the_readers_see_everyone_once(trial):
    assert len(trial.record.pupils) == 52
    assert all(p.cause == SLIP for p in trial.record.pupils)
    assert sorted(p.character for p in trial.record.pupils) == ["three slips"] * 26 + ["two slips"] * 26
    assert len(hs.all_pupils(trial)) == 52 + 88 + 63
    for model in hs.MODELS:
        here = [(s.test, s.pupil) for s in trial.seats if s.model == model]
        assert len(here) == len(set(here)) == 203
    assert not {s.set for s in trial.seats if s.model == hs.HAIKU} & {
        s.set for s in trial.seats if s.model == hs.OPUS
    }


def test_the_player_hears_the_number_of_slips_and_the_reader_does_not(trial, tmp_path):
    hs.player_jobs(trial.record, tmp_path / "play", hs.ACTORS)
    seen = []
    for job in (tmp_path / "play").iterdir():
        for view in json.loads((job / "pupils.json").read_text()):
            pupil = next(p for p in trial.record.pupils if p.id == view["pupil"])
            assert ("exactly two of them" in view["character"]) == (pupil.character == "two slips")
            seen.append(pupil.id)
    assert sorted(seen) == [p.id for p in trial.record.pupils]
    hs.reader_jobs(trial, tmp_path / "read")
    jobs = [*(tmp_path / "read").glob("*/answers-*")]
    assert len(jobs) == 18
    for job in jobs:
        assert "homework_answers" in (job / "PROMPT.md").read_text()
        for view in json.loads((job / "pupils.json").read_text()):
            assert set(view) == {"item", "homework", "new_questions", "answer_form"}
            assert all(set(one) == {"question", "answer"} for one in view["homework"])


def test_a_blind_reader_gets_the_same_pupils_and_no_name_of_the_test(trial, tmp_path):
    hs.reader_jobs(trial, tmp_path / "with")
    hs.reader_jobs(trial, tmp_path / "blind", blind=True)
    for job in (tmp_path / "with").glob("*/answers-*"):
        blind = tmp_path / "blind" / job.name[-2:]
        assert (blind / "pupils.json").read_text() == (job / "pupils.json").read_text()
        prompt = (blind / "PROMPT.md").read_text()
        assert "causes.json" not in prompt and "Write" not in prompt
        assert "Your answer is only one JSON list" in prompt


def case(wrong: int, explains: int, idea: bool = True) -> hs.Case:
    return hs.Case(
        model=hs.OPUS,
        test=hs.NEW,
        pupil="s001",
        careless=True,
        wrong=wrong,
        idea=idea,
        correct_predictions=False,
        true=False,
        explains=explains,
        cause="",
    )


def test_the_rules_keep_an_idea_only_with_enough_evidence():
    assert [case(1, 1).named(w) for w in hs.WAYS] == [True, False, False]
    assert [case(2, 1).named(w) for w in hs.WAYS] == [True, True, False]
    assert [case(3, 2).named(w) for w in hs.WAYS] == [True, True, True]
    assert not any(case(3, 3, idea=False).named(w) for w in hs.WAYS)


def test_the_scores_count_the_choice_and_not_the_predictions(trial):
    scores = hs.Scores(trial)
    assert all(scores.false(hs.OPUS, hs.RULED))  # The rule of two cannot help here.
    assert not any(scores.false(hs.OPUS, hs.PROVED))  # Correct answers explain no wrong answer.
    assert not any(scores.false(hs.HAIKU, hs.ALONE))
    assert all(scores.ideas(hs.HAIKU, hs.ALONE)) and len(scores.ideas(hs.HAIKU, hs.ALONE)) == 126
    assert not scores.low(hs.OPUS, hs.RULED) and scores.low(hs.HAIKU, hs.ALONE)
    assert len(scores.false(hs.OPUS, hs.ALONE, (1,))) == 25


def test_the_proof_counts_only_wrong_answers_that_the_idea_gives(trial):
    for c in hs.cases_of(trial):
        assert c.explains <= c.wrong
        if c.careless:
            assert c.explains == 0
    regular = [c for c in hs.cases_of(trial) if not c.careless]
    assert any(c.explains >= 2 for c in regular)


def test_the_report_and_the_faults(trial):
    report = hs.render(trial)
    assert "**Haiku is careful enough alone:** yes." in report
    assert "**The rule of two holds for harder slips (Opus):** no." in report
    assert hs.faults_of(trial) == []
    broken = trial.model_copy(deep=True)
    broken.said[0].choice = "maybe"
    broken.said[1].homework_answers = ["1"]
    assert len(hs.faults_of(broken)) == 2


def test_the_first_trial_uses_other_kinds_of_question():
    record = hs.first_trial("test")
    assert not {p.form for p in record.pupils} & {f.id for f in hs.USED}
    assert len(record.pupils) == 12
