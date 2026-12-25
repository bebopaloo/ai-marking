import json
from fractions import Fraction

import pytest

from marking import claude_pupils as cp
from marking.claude_pupils import CLAUDE, REGULAR, SLIP, USED, Played, Reading, Record, Work
from marking.follow_up import values
from marking.rules import BY_ID, pupil_answer, show

LISTS = cp.claude_lists()


@pytest.fixture(scope="module")
def record() -> Record:
    """Here code also plays Claude's pupils, and a perfect reader names the causes."""
    made = cp.new_record("test")
    for pupil in made.pupils:
        if pupil.player == CLAUDE:
            pupil.work = cp.play_by_code(pupil, cp.asked_of(made, pupil.form))
    made.items = cp.make_items(made)
    pupils = {p.id: p for p in made.pupils}
    for item in made.items:
        pupil = pupils[item.pupil]
        form = BY_ID[pupil.form]
        said = [show(form, a) for a in cp.marked(made, pupil).rule[3:]]
        made.readings.append(Reading(item=item.id, cause="", predictions=said))
    return made


def test_a_rounded_decimal_is_equal_but_another_fraction_is_not():
    number, fraction = BY_ID["mean"], BY_ID["add_fractions"]
    assert cp.equal(number, (Fraction(20, 3),), (Fraction("6.7"),))
    assert cp.equal(number, (Fraction("6.67"),), (Fraction(20, 3),))
    assert not cp.equal(number, (Fraction(20, 3),), (Fraction(7),))
    assert not cp.equal(number, (Fraction("6.6"),), (Fraction("6.7"),))
    assert not cp.equal(number, (Fraction("0.937"),), (Fraction("0.94"),))
    assert not cp.equal(fraction, (Fraction(56, 45),), (Fraction(55, 45),))
    assert not cp.equal(fraction, (Fraction(1, 3),), (Fraction(3, 10),))
    assert cp.equal(number, None, None)
    assert not cp.equal(number, None, (Fraction(1),))


def test_each_rule_has_one_pupil_and_each_kind_two_careless_ones(record):
    for player in (CLAUDE, REGULAR):
        causes = sorted((p.form, p.cause) for p in record.pupils if p.player == player)
        assert causes == sorted([(f.id, c) for f in USED for c in [*f.wrong, SLIP, SLIP]])
    of = [{(p.form, p.cause): p.character for p in record.pupils if p.player == x} for x in (CLAUDE, REGULAR)]
    assert of[0] == of[1]
    count = [list(of[0].values()).count(c) for c in (cp.STEADY, cp.MIXED, cp.UNSURE)]
    assert count == [21, 21, 21]


def test_each_question_is_new_and_the_later_ones_tell_the_rules_apart(record):
    for form in USED:
        asked = cp.asked_of(record, form.id)
        assert len({tuple(n.items()) for n in asked}) == 6
        answers = [tuple(pupil_answer(form, c, n) for n in asked[3:]) for c in [SLIP, *form.wrong]]
        assert len(set(answers)) == len(answers)


def test_a_regular_careless_pupil_makes_one_slip(record):
    for pupil in record.pupils:
        if pupil.cause == SLIP:
            work = cp.marked(record, pupil)
            right = cp.agree(BY_ID[pupil.form], work.answers, work.correct)
            assert right.count(False) == 1
            assert all(right[3:])


def test_the_actors_see_the_idea_but_not_the_correct_answers(record, tmp_path):
    cp.actor_jobs(record, tmp_path, 7)
    views = [v for job in tmp_path.iterdir() for v in json.loads((job / "pupils.json").read_text())]
    assert len(views) == 89
    for view in views:
        assert set(view) <= {"pupil", "idea", "example", "character", "questions", "answer_form"}
        assert len(view["questions"]) == 6
        if "example" in view:
            assert view["example"]["question"] not in view["questions"]


def test_the_readers_do_not_see_the_cause_or_the_player(record, tmp_path):
    cp.reader_jobs(record, tmp_path)
    keys = {"item", "homework", "new_questions", "answer_form"}
    seen = []
    for job in tmp_path.iterdir():
        for view in json.loads((job / "pupils.json").read_text()):
            assert set(view) == keys
            assert all(("working" in one) == job.name.startswith("working") for one in view["homework"])
            seen.append(view["item"])
        prompt = (job / "PROMPT.md").read_text()
        assert not any(word in prompt for word in ("Claude", "play", "steady", "unsure", "careless"))
    assert sorted(seen) == [i.id for i in record.items]


def test_faults_in_the_work(record):
    pupils = [p for p in record.pupils if p.player == CLAUDE]
    good = [Played(pupil=p.id, answers=p.work) for p in pupils]
    assert not cp.work_faults(pupils, good)
    assert cp.work_faults(pupils, good[1:]) == ["the pupils do not match"]
    short = [good[0].model_copy(update={"answers": good[0].answers[:5]}), *good[1:]]
    assert "5 answers" in cp.work_faults(pupils, short)[0]
    odd = [Work(working=[], answer="about right"), *good[0].answers[1:]]
    assert "cannot read" in cp.work_faults(pupils, [Played(pupil=good[0].pupil, answers=odd), *good[1:]])[0]
    blank = [Work(working=[], answer=""), *good[0].answers[1:]]
    assert not cp.work_faults(pupils, [Played(pupil=good[0].pupil, answers=blank), *good[1:]])


def three(form: str) -> list[dict]:
    given = {"a": ["9", "7", "8"], "b": ["4", "3", "5"]}
    assert form == "squares"
    return [values({"a": a, "b": b}) for a, b in zip(*given.values(), strict=True)]


def test_weighing_forgives_one_correct_answer_and_strict_does_not():
    form, asked, rules = BY_ID["squares"], three("squares"), LISTS["squares"]
    doubles = [pupil_answer(form, "doubles", n) for n in asked]
    correct = [pupil_answer(form, SLIP, n) for n in asked]
    later = [values({"a": "10", "b": "3"})]
    want = [pupil_answer(form, "doubles", later[0])]
    for find in (cp.strict, cp.weighing):
        assert cp.rule_answers(find(form, rules, asked, doubles), later) == want
    mixed = [doubles[0], correct[1], doubles[2]]
    assert cp.strict(form, rules, asked, mixed) == rules.correct
    assert cp.rule_answers(cp.weighing(form, rules, asked, mixed), later) == want
    once = [correct[0], (Fraction(41),), correct[2]]
    assert cp.weighing(form, rules, asked, once) == rules.correct


def test_a_perfect_reader_finds_every_cause(record):
    assert not cp.reading_faults(record)
    results = cp.results_of(record)
    table = cp.Table(record, results)
    assert table.found(CLAUDE, cp.ANSWERS) == table.found(REGULAR, cp.ANSWERS) == 1
    assert table.found(CLAUDE, cp.WORKING) == 1
    assert table.loss(cp.ANSWERS)[0] == 0
    assert all(r.later == 3 for r in results if r.way == cp.ANSWERS)
    assert 0.8 < table.found(REGULAR, cp.STRICT) < 1
    report = cp.render(record)
    assert "answers only passes" in report
    assert "| steady | 21 | 100% | 0% | 0% | 0 |" in report


def test_the_trial_uses_only_the_kinds_that_do_not_count():
    trial = cp.trial_record("test")
    assert {p.form for p in trial.pupils} == cp.LEFT_OUT
    assert not {p.form for p in trial.pupils} & {f.id for f in USED}


def test_the_saved_run_still_gives_the_saved_report():
    saved = Record.model_validate_json((cp.DATA / "claude.json").read_bytes())
    report = (cp.ROOT / "docs" / "claude-pupils-report.md").read_text(encoding="utf-8")
    assert cp.render(saved) == report


def test_the_saved_jobs_use_the_questions_and_pupils_of_the_code():
    saved, new = Record.model_validate_json((cp.DATA / "claude.json").read_bytes()), cp.new_record("test")
    assert (saved.homework, saved.later) == (new.homework, new.later)
    assert [(p.id, p.cause, p.character) for p in saved.pupils] == [
        (p.id, p.cause, p.character) for p in new.pupils
    ]
