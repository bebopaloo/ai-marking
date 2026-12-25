import json
import random
from fractions import Fraction

import pytest

from marking import name_or_ask as na
from marking.contracts import Assignment
from marking.follow_up import SLIP, texts
from marking.name_or_ask import ALL, ANSWER, CHOOSE, FORMS, NOW, WORKING, Choice, Reading, Record
from marking.rules import pupil_answer

CASES, LEFT_OUT = na.class_cases()
HIDDEN = {q: [texts(n) for n in na.hidden_questions(f, random.Random(q))] for q, f in FORMS.items()}
BY_ID = {c.id: c for c in CASES}


def right(question: str, cause: str) -> list[str]:
    form = FORMS[question]
    return [na.show(form, pupil_answer(form, cause, na.values(h))) for h in HIDDEN[question]]


def played(asks) -> Record:
    """A run where Claude always names a slip at once, and finds every cause after a question."""
    record = Record(model="test", hidden=HIDDEN, cases=CASES, first=na.first_items(CASES))
    rng = random.Random(1)
    for i in record.first:
        form = FORMS[i.question]
        if i.arm == ALL or (i.arm == CHOOSE and asks(BY_ID[i.cases[0]])):
            numbers = next(
                n
                for n in iter(lambda f=form: na.draw(f, rng), None)
                if n not in [na.class_numbers(form.id), *map(na.values, HIDDEN[form.id])]
                and len({na.show(form, pupil_answer(form, c, n)) for c in [SLIP, *form.wrong]})
                > len(form.wrong)
            )
            record.choices.append(Choice(item=i.id, choice="ask", numbers=texts(numbers)))
        else:
            record.choices.append(Choice(item=i.id, choice="name", predictions=right(i.question, SLIP)))
    record.second = na.second_items(record)
    question = {i.id: i.question for i in record.first}
    record.readings = [
        Reading(item=s.id, cause="", predictions=right(question[s.first], BY_ID[s.cases[0]].cause))
        for s in record.second
    ]
    return record


def test_the_first_question_is_the_one_in_the_homework():
    homework = Assignment.model_validate_json((na.ROOT / "data" / "assignment.json").read_bytes())
    asked = {q.id: q.text for q in homework.questions}
    for q, form in FORMS.items():
        assert na.write(form, na.class_numbers(q)) == asked[q]


def test_each_wrong_answer_has_one_cause():
    assert (len(CASES), sum(len(c.pupils) for c in CASES), LEFT_OUT) == (47, 84, 2)
    for c in CASES:
        form = FORMS[c.question]
        wrote = na.read(form, c.view(ANSWER))
        assert not na.same(wrote, pupil_answer(form, SLIP, na.class_numbers(form.id)))
        if c.cause != SLIP:
            assert na.same(wrote, pupil_answer(form, c.cause, na.class_numbers(form.id)))


def test_the_answer_only_view_hides_the_working():
    case = next(c for c in CASES if c.lines == ["3 × −2 = 6", "−7 + 6 = −1"])
    assert case.view(ANSWER) == "−1"
    assert case.view(WORKING) == "3 × −2 = 6 / −7 + 6 = −1"


@pytest.mark.parametrize("question", FORMS)
def test_the_hidden_questions_tell_the_causes_apart(question):
    found = [right(question, c) for c in [SLIP, *FORMS[question].wrong]]
    assert len({tuple(f) for f in found}) == len(found)


@pytest.mark.parametrize(
    ("question", "text", "answer"),
    [
        ("q4", "x = 15 ÷ 7", (Fraction(15, 7),)),
        ("q10", "m = 8 ÷ 3.5", (Fraction(16, 7),)),
        ("q3", "= −7x", (Fraction(-7), Fraction(0))),
        ("q3", "5x − 12", (Fraction(5), Fraction(-12))),
        ("q5", "£24 and £36", (Fraction(24), Fraction(36))),
        ("q9", "√28 = 5.3 cm", (Fraction(53, 10),)),
    ],
)
def test_reads_what_a_pupil_wrote(question, text, answer):
    assert na.read(FORMS[question], text) == answer


def test_a_rounded_prediction_counts():
    assert na.same((Fraction("2.3"),), (Fraction(16, 7),))
    assert not na.same((Fraction("2.5"),), (Fraction(16, 7),))
    assert not na.same((Fraction(12),), (Fraction(12), Fraction(18)))


def test_the_jobs_hold_no_cause(tmp_path):
    record = Record(model="test", hidden=HIDDEN, cases=CASES, first=na.first_items(CASES))
    na.first_jobs(record, tmp_path)
    jobs = sorted(tmp_path.iterdir())
    assert len(jobs) == 20
    seen = []
    for job in jobs:
        view = json.loads((job / "pupils.json").read_text())
        seen += [v["item"] for v in view]
        for v in view:
            assert not {"cause", "cases", "arm", "pupils"} & set(v)
            assert ("pupil_wrote" in v) != ("pupil_answer" in v)
    assert sorted(seen) == [i.id for i in record.first]


def test_a_question_must_be_new_and_inside_the_limits():
    record = Record(model="test", hidden=HIDDEN, cases=CASES, first=na.first_items(CASES))
    ask = next(i for i in record.first if i.arm == ALL and i.question == "q7")
    now = next(i for i in record.first if i.arm == NOW)

    def fault(numbers):
        return na.choice_faults(record, [Choice(item=ask.id, choice="ask", numbers=numbers)])

    assert not fault({"p": "90", "r": "35"})
    assert "limits" in fault({"p": "90", "r": "0"})[0]
    assert "new" in fault({"p": "80", "r": "15"})[0]
    assert "new" in fault(HIDDEN["q7"][0])[0]
    assert "choice" in na.choice_faults(record, [Choice(item=now.id, choice="ask")])[0]


def test_good_choices_pass():
    """It asks only when the first idea, a slip, would be false."""
    record = played(lambda case: case.cause != SLIP)
    assert not na.choice_faults(record, record.choices)
    table = na.Table(na.results_of(record), ANSWER)
    slips = sum(len(c.pupils) for c in CASES if c.cause == SLIP) / 84
    assert table.false(NOW) == pytest.approx(1 - slips)
    assert table.false(CHOOSE) == table.false(ALL) == 0
    assert na.passes(table) == (True, True)
    assert "both parts hold" in na.render(record, na.results_of(record))


def test_to_ask_everybody_shows_no_choice():
    table = na.Table(na.results_of(played(lambda case: True)), ANSWER)
    assert na.passes(table) == (True, False)


def test_never_to_ask_does_not_pass():
    table = na.Table(na.results_of(played(lambda case: False)), ANSWER)
    assert na.passes(table) == (False, False)


def test_the_readers_do_not_see_the_way(tmp_path):
    record = played(lambda case: case.cause != SLIP)
    na.reader_jobs(record, tmp_path, 7)
    views = [v for job in sorted(tmp_path.iterdir()) for v in json.loads((job / "pupils.json").read_text())]
    assert sorted(v["item"] for v in views) == [s.id for s in record.second]
    assert all(set(v) == {"item", "first", "second", "new_questions", "answer_form"} for v in views)


def test_counts_the_questions_that_nobody_needs():
    needed = na.results_of(played(lambda case: case.cause != SLIP))
    wasted = na.results_of(played(lambda case: case.cause == SLIP))
    assert na.not_needed(needed, ANSWER) == 0
    assert na.not_needed(wasted, ANSWER) == 1


def test_the_saved_run_still_gives_the_saved_report():
    record = Record.model_validate_json((na.DATA / "claude.json").read_bytes())
    report = (na.ROOT / "docs" / "name-or-ask-report.md").read_text(encoding="utf-8")
    assert na.render(record, na.results_of(record)) == report
