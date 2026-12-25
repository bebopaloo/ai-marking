import json

import pytest

from marking import two_answers as ta
from marking.claude_pupils import DATA as OLD_DATA
from marking.claude_pupils import SLIP, USED, Reading, Record, asked_of, marked, play_by_code, wrong_answers
from marking.rules import BY_ID, show


@pytest.fixture(scope="module")
def record() -> Record:
    """Code plays the pupils. This reader always gives a careless pupil a wrong idea."""
    made = ta.new_record("test")
    for pupil in made.pupils:
        pupil.work = play_by_code(pupil, asked_of(made, pupil.form))
    made.items = ta.make_items(made)
    pupils = {p.id: p for p in made.pupils}
    for item in made.items:
        pupil = pupils[item.pupil]
        form = BY_ID[pupil.form]
        said = [show(form, a) for a in marked(made, pupil).rule[3:]]
        if pupil.cause == SLIP and item.view != ta.TOLD:
            said = [show(form, tuple(v + 1 for v in a)) for a in marked(made, pupil).rule[3:]]
        made.readings.append(Reading(item=item.id, cause="", predictions=said))
    return made


def test_the_pupils_and_questions_are_new(record):
    old = Record.model_validate_json((OLD_DATA / "claude.json").read_bytes())
    for form in USED:
        asked = asked_of(record, form.id)
        assert not any(n in asked_of(old, form.id) for n in asked)
        assert len({tuple(n.items()) for n in asked}) == 6
    causes = sorted((p.form, p.cause) for p in record.pupils)
    assert causes == sorted((f.id, c) for f in USED for c in [*f.wrong, *[SLIP] * 4])
    assert len(record.pupils) == 115
    before = {(p.form, p.cause): p.character for p in old.pupils}
    assert any(before[p.form, p.cause] != p.character for p in record.pupils)


def test_the_rule_says_a_slip_only_after_one_wrong_answer():
    def one(careless: bool, wrong: int, found: bool) -> bool:
        row = ta.Result(pupil="p", careless=careless, way=ta.ANSWERS, wrong=wrong, found=found)
        return row.with_rule().found

    assert one(careless=True, wrong=1, found=False)
    assert not one(careless=False, wrong=1, found=True)
    assert one(careless=False, wrong=2, found=True)
    assert not one(careless=True, wrong=2, found=False)


def test_the_readers_see_no_cause_and_only_one_way_hears_the_rule(record, tmp_path):
    ta.reader_jobs(record, tmp_path)
    seen = []
    for job in tmp_path.iterdir():
        views = json.loads((job / "pupils.json").read_text())
        prompt = (job / "PROMPT.md").read_text()
        assert ("at least two of the three answers" in prompt) == job.name.startswith("told")
        for view in views:
            assert set(view) == {"item", "homework", "new_questions", "answer_form"}
            assert all(("working" in one) == job.name.startswith("working") for one in view["homework"])
            seen.append(view["item"])
    assert sorted(seen) == [i.id for i in record.items]
    assert len(record.items) == 3 * sum(wrong_answers(record, p) > 0 for p in record.pupils)


def test_the_check_shows_fewer_careless_pupils_and_changes_nothing_else(record, tmp_path):
    sets = ta.few_sets(record)
    causes = {p.id: p.cause for p in record.pupils}
    shown = [i.pupil for one in sets for i in one]
    assert all(len({i.pupil for i in one}) == len(one) for one in sets)
    for p in record.pupils:
        assert shown.count(p.id) == (wrong_answers(record, p) > 0) * (1 if p.cause == SLIP else 2)
    assert all(sum(causes[i.pupil] == SLIP for i in one) / len(one) < 0.32 for one in sets)
    ta.few_jobs(record, tmp_path / "few")
    ta.reader_jobs(record, tmp_path / "all")
    prompts = [(tmp_path / d / "PROMPT.md").read_text() for d in ("few/few-01", "all/answers-01")]
    assert prompts[0].replace("few/few-01", "all/answers-01") == prompts[1]


def test_the_rule_removes_the_false_ideas_of_regular_careless_pupils(record):
    rows = [r for r in ta.results_of(record) if r.way == ta.ANSWERS]
    before, after = ta.Score(rows), ta.Score([r.with_rule() for r in rows])
    assert all(before.false) and not any(after.false)
    assert all(before.ideas)
    assert ta.passes(before, after)[0]
    assert not ta.passes(before, before)[0]
    value, (low, high) = ta.change(after.false, before.false)
    assert value == low == high == -1


def test_the_check_compares_the_same_pupils(record):
    checked = record.model_copy(deep=True)
    said = {i.pupil: i.id for i in record.items if i.view == ta.TOLD}
    readings = {r.item: r for r in record.readings}
    for one in ta.few_sets(record):
        for item in one:
            checked.items.append(item)
            checked.readings.append(readings[said[item.pupil]].model_copy(update={"item": item.id}))
    lines = "\n".join(ta.mix_check(checked, ta.results_of(checked)))
    assert "change the false ideas by -100.0 points" in lines  # This reader names no false idea in the check.
    assert "and the ideas found by +0.0 points" in lines
    assert ta.mix_check(record, ta.results_of(record)) == []


def test_the_report_names_each_idea_that_the_rule_loses(record):
    report = ta.render(record)
    rows = [r for r in ta.results_of(record) if r.way == ta.ANSWERS and not r.careless]
    assert len(ta.lost(record, ta.results_of(record), ta.ANSWERS)) == sum(r.wrong == 1 for r in rows)
    assert "told to see it twice" in report
    assert "told to see it twice, with the rule" not in report
