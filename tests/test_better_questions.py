import json
from fractions import Fraction

import pytest

from marking import better_questions as bq
from marking.better_questions import CHECKED, NORMAL, THINK, USED, Reading, Record, Written
from marking.follow_up import SLIP, texts, values
from marking.rules import BY_ID, pupil_answer, show

LISTS = bq.claude_lists()
HIDDEN = {f.id: [texts(n) for n in bq.hidden_questions(f, bq.random.Random(1))] for f in USED}


def writer(seed: str, clever: bool) -> list[Written]:
    """A writer made of code. The clever one uses Claude's list."""
    rng = bq.random.Random(seed)
    found = []
    for form in USED:
        numbers = bq.search(form, LISTS[form.id], 1, f"{seed}{form.id}")[0] if clever else bq.draw(form, rng)
        found.append(Written(form=form.id, numbers=texts(numbers)))
    return found


@pytest.fixture(scope="module")
def record() -> Record:
    normal, clever = ([writer(f"{c}{i}", c) for i in range(3)] for c in (False, True))
    made = Record(model="test", hidden=HIDDEN, questions={NORMAL: normal, THINK: normal, CHECKED: clever})
    made.tried = [[w, w] for w in clever]
    made.items = bq.reader_items(made)
    for item in made.items:  # This reader always believes the first cause.
        form = BY_ID[item.form]
        said = [show(form, pupil_answer(form, item.causes[0], values(h))) for h in HIDDEN[form.id]]
        made.readings.append(Reading(item=item.id, cause="", predictions=said))
    return made


def test_a_cause_shows_only_if_no_other_rule_gives_it():
    form = BY_ID["squares"]
    correct, answers = bq.our_answers(form, [values({"a": "9", "b": "7"})])
    assert answers["doubles"] == answers["subtracts_first"] == ((4,),)
    assert set(bq.shown(correct, answers)) == {"first_only", "last_only", "adds"}
    correct, answers = bq.our_answers(form, [values({"a": "9", "b": "4"})])
    assert len(bq.shown(correct, answers)) == 5


def test_a_mistake_can_hide():
    form = BY_ID["order"]
    correct, answers = bq.our_answers(form, [values({"a": "3", "b": "4", "c": "5"})])
    assert answers["product_sign"] == correct
    assert "product_sign" not in bq.shown(correct, answers)
    assert bq.scores_of(form, [[values({"a": "3", "b": "4", "c": "5"})]]).hides == 0.5


def test_two_questions_show_more_than_one():
    form = BY_ID["order"]
    one, two = values({"a": "3", "b": "4", "c": "5"}), values({"a": "-7", "b": "3", "c": "-2"})
    assert bq.scores_of(form, [[one, two]]).shows > bq.scores_of(form, [[one]]).shows


def test_code_tells_claude_what_is_wrong():
    text = " | ".join(bq.problems(BY_ID["squares"], LISTS["squares"], values({"a": "9", "b": "7"})))
    assert "r1 and r2 clash: all give 4" in text
    text = " | ".join(bq.problems(BY_ID["subtract"], LISTS["subtract"], values({"a": "9", "b": "4"})))
    assert "give the correct answer, 5: the mistake hides" in text


def test_code_keeps_the_best_attempt():
    bad = [Written(form=f.id, numbers={}) for f in USED]
    place = next(n for n, f in enumerate(USED) if f.id == "squares")
    good = writer("x", True)
    bad = [w.model_copy() for w in good]
    bad[place] = Written(form="squares", numbers={"a": "9", "b": "7"})
    assert bq.best_attempt([bad, good], LISTS)[place] == good[place]
    assert bq.best_attempt([good, bad], LISTS)[place] == good[place]


def test_the_writers_do_not_see_our_rules(tmp_path):
    bq.question_jobs(tmp_path)
    assert len(list(tmp_path.iterdir())) == 9
    for job in tmp_path.iterdir():
        text = (job / "questions.json").read_text() + (job / "PROMPT.md").read_text()
        view = json.loads((job / "questions.json").read_text())
        assert [v["form"] for v in view] == [f.id for f in USED]
        assert ("wrong_rules" in view[0]) == job.name.startswith("checked")
        assert (job / "SKILL.md").exists() != job.name.startswith("normal")
        assert not any(
            sentence in text for f in USED for sentence, _ in f.wrong.values() if len(sentence) > 60
        )
    assert "mistake" not in (tmp_path / "normal-1" / "PROMPT.md").read_text()


def test_faults_in_the_numbers():
    good = writer("y", False)
    assert not bq.written_faults("w", good)
    wrong = [good[0].model_copy(update={"numbers": {"a": "0", "b": "1", "c": "1"}}), *good[1:]]
    assert "limits" in bq.written_faults("w", wrong)[0]
    assert "kinds" in bq.written_faults("w", good[1:])[0]


def test_each_pupil_has_one_item(record):
    for arm in (NORMAL, CHECKED):
        for n, form in enumerate(USED):
            numbers = bq.chosen_question(record, arm, n)
            correct = pupil_answer(form, SLIP, numbers)
            causes = [c for i in record.items if (i.arm, i.form) == (arm, form.id) for c in i.causes]
            hides = [r for r in form.wrong if pupil_answer(form, r, numbers) == correct]
            assert sorted(causes + hides) == sorted([*form.wrong, SLIP, SLIP])


def test_the_readers_do_not_see_the_cause_or_the_way(record, tmp_path):
    bq.reader_jobs(record, tmp_path)
    views = [v for job in tmp_path.iterdir() for v in json.loads((job / "pupils.json").read_text())]
    assert sorted(v["item"] for v in views) == [i.id for i in record.items]
    keys = {"item", "question", "pupil_answer", "new_questions", "answer_form"}
    assert all(set(v) == keys for v in views)


def test_scores_and_names(record):
    assert not bq.reading_faults(record)
    scores = bq.all_scores(record, LISTS)
    value, (low, high) = bq.gain(scores, CHECKED)
    assert low <= value <= high
    assert bq.gain(scores, THINK)[0] == 0
    assert bq.total(scores["pair, normal"]) > bq.total(scores[NORMAL])
    for arm in (NORMAL, CHECKED):
        for pupils, right, hides in bq.named(record, arm).values():
            assert 0 < right <= pupils - hides
    assert "Pass rule" in bq.render(record)


def test_the_share_counts_each_rule_once():
    scores = {f.id: bq.Score(shows=1 if f.id == "recipe" else 0, hides=0) for f in USED}
    rules = sum(len(f.wrong) for f in USED)
    assert bq.total(scores) == pytest.approx(float(Fraction(6, rules)))


def test_the_saved_run_still_gives_the_saved_report():
    saved = Record.model_validate_json((bq.DATA / "claude.json").read_bytes())
    report = (bq.ROOT / "docs" / "better-questions-report.md").read_text(encoding="utf-8")
    assert bq.render(saved) == report
