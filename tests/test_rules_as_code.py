import json
from collections import Counter

import pytest

from marking import rules_as_code as rc
from marking.follow_up import SLIP, texts, values
from marking.name_or_ask import CHOOSE
from marking.rules import BY_ID, draw, pupil_answer, show
from marking.rules_as_code import (
    ALONE,
    CODE,
    OTHER,
    USED,
    Bench,
    Choice,
    Record,
    Result,
    Rule,
    RuleList,
    Table,
)

CASES, HIDDEN = rc.make_cases()
# Two rules of Claude for each of two kinds of question, one of which fits a doubtful answer.
SQUARES = RuleList(
    form="squares",
    correct="a ** 2 - b ** 2",
    rules=[
        Rule(rule="Doubles in place of squaring.", code="2 * a - 2 * b"),
        Rule(rule="Subtracts, then squares.", code="(a - b) ** 2"),
        Rule(rule="Doubles the difference.", code="2 * (a - b)"),
        Rule(rule="Is correct.", code="(a - b) * (a + b)"),
    ],
)


def squares() -> RuleList:
    return rc.tested_list(SQUARES)[0]


def test_each_kind_has_the_same_mix():
    for form in USED:
        mine = [c for c in CASES if c.form == form.id]
        assert Counter((c.doubt, c.cause == SLIP) for c in mine) == {
            (False, False): 4,
            (False, True): 2,
            (True, False): 4,
            (True, True): 2,
        }


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_the_answer_is_wrong_and_in_the_right_group(case):
    form, numbers = BY_ID[case.form], values(case.numbers)
    assert case.wrote() != pupil_answer(form, SLIP, numbers)
    fit = [r for r in form.wrong if pupil_answer(form, r, numbers) == case.wrote()]
    assert len(fit) >= 2 if case.doubt else fit == ([] if case.cause == SLIP else [case.cause])
    if case.cause != SLIP:
        assert case.cause in fit


def test_a_list_loses_the_rules_that_repeat():
    kept, faults, dropped = rc.tested_list(SQUARES)
    assert [r.id for r in kept.rules] == ["r1", "r2"]
    assert not faults
    assert len(dropped) == 2


@pytest.mark.parametrize(
    ("change", "fault"),
    [
        ({"correct": "a ** 2 + b ** 2"}, "is not the correct method"),
        ({"rules": [Rule(rule="", code="a - z")]}, "unknown name z"),
        ({"rules": [Rule(rule="", code="[a, b]")]}, "wrong number of answers"),
        ({"rules": [Rule(rule="", code="a")] * 11}, "11 rules"),
    ],
)
def test_a_list_must_work(change, fault):
    assert fault in " ".join(rc.tested_list(SQUARES.model_copy(update=change))[1])


def test_code_sees_the_doubt_and_ends_it():
    form, rules = BY_ID["squares"], squares()
    first = values({"a": "9", "b": "7"})
    fit = rc.fits(rules, [(first, (4,))])
    assert [r.id for r in fit] == ["r1", "r2"]
    numbers = rc.best_question(form, rules, fit, [first], "seed")
    answers = [pupil_answer(form, c, numbers) for c in (SLIP, "doubles", "subtracts_first")]
    assert len(set(answers)) == 3
    left = rc.fits(rules, [(first, (4,)), (numbers, answers[2])])
    assert [r.id for r in left] == ["r2"]


def test_the_jobs_hold_no_cause(tmp_path):
    record = Record(model="test", hidden=HIDDEN, cases=CASES)
    rc.first_jobs(record, tmp_path)
    seen = []
    for job in tmp_path.glob("ask-*"):
        view = json.loads((job / "pupils.json").read_text())
        seen += [v["item"] for v in view]
        assert not {"cause", "doubt"} & {k for v in view for k in v}
    assert sorted(seen) == [c.id for c in CASES]
    lists = [json.loads((job / "questions.json").read_text()) for job in tmp_path.glob("list-*")]
    assert sorted(q["form"] for found in lists for q in found) == sorted(f.id for f in USED)
    assert all(set(q) == {"form", "question", "numbers", "result"} for found in lists for q in found)


def small_record() -> Record:
    """The squares only. Name or ask always says a slip. Rules as code asks, and names the true rule."""
    cases = [c for c in CASES if c.form == "squares" and c.cause in (SLIP, "doubles", "subtracts_first")]
    form = BY_ID["squares"]
    slips = [show(form, pupil_answer(form, SLIP, values(h))) for h in HIDDEN["squares"]]
    ids = {"doubles": "r1", "subtracts_first": "r2", SLIP: SLIP}
    return Record(
        model="test",
        hidden=HIDDEN,
        cases=cases,
        lists=[squares()],
        choices={
            CHOOSE: [Choice(item=c.id, rule=OTHER, predictions=slips) for c in cases],
            CODE: [Choice(item=c.id, choice="ask") for c in cases],
        },
        readings={CHOOSE: [], CODE: [Choice(item=c.id, rule=ids[c.cause]) for c in cases]},
    )


def test_scores_each_way_to_work():
    record = small_record()
    results = {(r.arm, r.case): r for r in rc.results_of(Bench(record))}
    for case in record.cases:
        assert results[CHOOSE, case.id].found == (case.cause == SLIP)
        assert results[CODE, case.id].found
        assert results[ALONE, case.id].found
        assert results[ALONE, case.id].asked == case.doubt


def test_the_readers_see_what_code_found(tmp_path):
    bench = Bench(small_record())
    rc.reader_jobs(bench, tmp_path)
    [job] = tmp_path.iterdir()
    for view in json.loads((job / "pupils.json").read_text()):
        cause = bench.cases[view["item"]].cause
        assert view["second_is_correct"] == (cause == SLIP)
        fit = [r["id"] for r in view["rules_that_fit"]]
        assert fit == {"doubles": ["r1"], "subtracts_first": ["r2"], SLIP: []}[cause]


def test_faults_in_a_choice():
    bench = Bench(small_record())
    item = bench.record.cases[0].id
    hidden = HIDDEN["squares"][0]
    good = texts(draw(BY_ID["squares"], rc.random.Random(5)))
    assert not rc.choice_faults(bench, CHOOSE, Choice(item=item, choice="ask", numbers=good))
    assert "new" in rc.choice_faults(bench, CHOOSE, Choice(item=item, choice="ask", numbers=hidden))[0]
    assert "limits" in rc.choice_faults(bench, CHOOSE, Choice(item=item, choice="ask", numbers={"a": "1"}))[0]
    assert "no rule" in rc.choice_faults(bench, CODE, Choice(item=item, rule="r9"))[0]
    assert "predictions" in rc.choice_faults(bench, CODE, Choice(item=item, rule=OTHER))[0]


def table(ask: list[tuple[bool, bool]], code: list[tuple[bool, bool]]) -> Table:
    return Table(
        [
            Result(case=f"c{n:03}", arm=arm, asked=asked, found=found)
            for arm, rows in ((CHOOSE, ask), (CODE, code))
            for n, (asked, found) in enumerate(rows)
        ]
    )


def test_more_questions_alone_are_not_a_gain():
    """Rules as code asks half of the pupils, and is right for them. Name or ask never asks."""
    found = table([(False, False)] * 10, [(True, True)] * 5 + [(False, False)] * 5)
    assert found.false(CHOOSE) == 1
    assert found.helped() == found.false(CODE) == 0.5
    assert found.fewer() == 0


def test_fewer_questions_get_no_gift():
    found = table([(True, True)] * 5 + [(False, False)] * 5, [(False, True)] * 10)
    assert found.helped() == 0.5
    assert found.fewer() == -0.5


def test_the_saved_run_still_gives_the_saved_report():
    record = Record.model_validate_json((rc.DATA / "claude.json").read_bytes())
    report = (rc.ROOT / "docs" / "rules-as-code-report.md").read_text(encoding="utf-8")
    assert rc.render(record) == report


def test_one_question_is_the_same_as_code_alone():
    bench = Bench(Record.model_validate_json((rc.DATA / "claude.json").read_bytes()))
    for case in bench.record.cases:
        asked, rule = bench.patient(case, 1)
        assert (asked == 1, rule) == bench.alone(case)


def test_the_list_shows_the_doubt_that_claude_missed_in_the_class():
    """In mark-35, Claude always named only one of these two rules for £60 in the ratio 2 : 3."""
    record = Record.model_validate_json((rc.DATA / "claude.json").read_bytes())
    ratio = next(x for x in record.lists if x.form == "ratio")
    fit = rc.fits(ratio, [(values({"t": "60", "a": "2", "b": "3"}), (30, 30))])
    assert [r.code for r in fit] == ["[t/a, t-t/a]", "[t/2, t/2]"]
