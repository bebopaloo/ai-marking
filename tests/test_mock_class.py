import math
import re
import string
from collections import Counter, defaultdict

import pytest
from sympy import Eq, Rational, factorint, solve, symbols

from marking import mock_class
from marking.contracts import FlagReason, Theme

PUPILS, ANSWERS, KEY = mock_class.build()
LINES = {(a.pupil_id, a.question_id): a.lines for a in ANSWERS}
QUESTIONS = [f"q{i}" for i in range(1, 11)]
FULL = dict(zip(QUESTIONS, [2, 2, 2, 3, 2, 2, 2, 2, 3, 4], strict=True))


def test_same_seed_gives_same_files(tmp_path):
    mock_class.write(tmp_path / "a")
    mock_class.write(tmp_path / "b")
    for name in ("pupils", "answers", "key"):
        first = (tmp_path / "a" / f"{name}.json").read_bytes()
        assert first == (tmp_path / "b" / f"{name}.json").read_bytes()
        assert first == (mock_class.ROOT / "data" / "class" / f"{name}.json").read_bytes()


def test_thirty_different_pupils_with_ten_answers_each():
    assert len(PUPILS) == 30
    assert Counter(a.pupil_id for a in ANSWERS) == {p.id: 10 for p in PUPILS}
    assert [(a.pupil_id, a.question_id) for a in ANSWERS] == [
        (e.pupil_id, e.question_id) for e in KEY.entries
    ]
    scripts = {tuple(tuple(LINES[p.id, q]) for q in QUESTIONS) for p in PUPILS}
    assert len(scripts) == 30


def test_marks_are_in_range_and_agree_with_the_theme():
    for e in KEY.entries:
        lines = LINES[e.pupil_id, e.question_id]
        assert 0 <= e.expected_marks <= FULL[e.question_id]
        assert all(0 <= m <= FULL[e.question_id] and m != e.expected_marks for m in e.accepted_marks)
        if e.theme is None:
            assert e.expected_marks == FULL[e.question_id] and e.error_line is None
        elif e.theme == Theme.BLANK:
            assert not lines and e.expected_marks == 0
        else:
            assert 1 <= e.error_line <= len(lines)
            assert e.theme == Theme.NO_WORKING or e.expected_marks < FULL[e.question_id]


def test_class_average_and_spread():
    totals = defaultdict(int)
    for e in KEY.entries:
        totals[e.pupil_id] += e.expected_marks
    percent = [100 * t / sum(FULL.values()) for t in totals.values()]
    assert 65 <= sum(percent) / len(percent) <= 85
    assert max(percent) - min(percent) >= 40


def test_flags():
    flagged = [e for e in KEY.entries if e.expected_flag]
    assert 5 <= len(flagged) <= 7
    assert {e.expected_flag for e in flagged} == set(FlagReason)
    for e in flagged:
        if e.expected_flag == FlagReason.RUNS_DISAGREE:
            assert e.accepted_marks
        if e.expected_flag == FlagReason.METHOD_NOT_IN_SCHEME:
            assert e.expected_marks == FULL[e.question_id]
    smudged = {(a.pupil_id, a.question_id) for a in ANSWERS if a.smudge_line}
    assert smudged == {
        (e.pupil_id, e.question_id) for e in flagged if e.expected_flag == FlagReason.UNREADABLE
    }
    for a in ANSWERS:
        if a.smudge_line:
            assert re.search(r"\d", a.lines[a.smudge_line - 1])


def test_every_theme_appears():
    science = {Theme.IDEA, Theme.NO_REASON, Theme.MISSING_IDEA, Theme.FORMULA, Theme.UNIT}
    ten_subjects = {Theme.HALF_ANSWER, Theme.VAGUE, Theme.SWAP, Theme.VERB_FORM, Theme.LANGUAGE}
    assert {e.theme for e in KEY.entries if e.theme} == set(Theme) - science - ten_subjects


def correct_values():
    """The numbers in each right answer, calculated here."""
    x, m = symbols("x m")
    primes = factorint(84)
    part = Rational(60, 2 + 3)
    return {
        "q1": [-7 + 3 * -2],
        "q2": sorted(p for p, n in primes.items() for _ in range(n)),
        "q3": [3 + 2, 3 * -4],
        "q4": solve(Eq(5 * x + 3, 2 * x + 18), x),
        "q5": [2 * part, 3 * part],
        "q6": [Rational(300, 4) * 10],
        "q7": [80 * Rational(85, 100)],
        "q8": solve(Eq(x + 2 * x + 3 * x, 180), x),
        "q9": [math.hypot(6, 8)],
        "q10": solve(Eq(3 + 2 * m, 5 + Rational(3, 2) * m), m),
    }


def final_values(qid, line):
    line = line.replace("−", "-")
    if qid == "q2":
        factors = []
        for term in line.split("=")[-1].split("×"):
            factors += [int(term.strip()[0])] * 2 if "²" in term else [int(term)]
        return sorted(factors)
    if qid == "q3":
        a, b = re.fullmatch(r"(?:= )?(\d+)x - (\d+)", line).groups()
        return [int(a), -int(b)]
    tail = line if qid == "q5" else line.split("=")[-1]
    return [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", tail)]


def test_full_mark_answers_end_in_the_calculated_value():
    values = correct_values()
    for e in KEY.entries:
        if e.expected_marks == FULL[e.question_id]:
            last = LINES[e.pupil_id, e.question_id][-1]
            assert final_values(e.question_id, last) == [float(v) for v in values[e.question_id]], last


@pytest.mark.parametrize("qid", QUESTIONS)
def test_correct_layouts_hold_true_sums(qid):
    """Each plain sum of numbers in a correct layout balances."""
    for layout in mock_class.CORRECT[qid]:
        for line in layout:
            sides = line.replace("−", "-").replace("×", "*").replace("÷", "/").replace("²", "**2").split("=")
            numeric = [eval(s) for s in sides if re.fullmatch(r"[\d\s.+*/()-]+", s) and s.strip()]
            assert all(math.isclose(n, numeric[0]) for n in numeric), line


def test_only_characters_that_the_fonts_can_draw():
    allowed = set(string.ascii_letters + string.digits + " +−×÷=√²³£%°().,/")
    assert not {c for a in ANSWERS for line in a.lines for c in line} - allowed


def test_answers_file_holds_no_plan(tmp_path):
    mock_class.write(tmp_path)
    text = (tmp_path / "answers.json").read_text()
    for word in ["marks", "theme", "error_line", "flag", "pattern"]:
        assert word not in text


def test_designed_pupils_match_the_fixtures():
    from pydantic import TypeAdapter

    from marking.contracts import PupilAnswer

    fixtures = mock_class.ROOT / "fixtures"
    answers = TypeAdapter(list[PupilAnswer]).validate_json((fixtures / "answers.json").read_text())
    designed = {f"p0{i}" for i in range(1, 7)}
    assert [a for a in ANSWERS if a.pupil_id in designed] == [a for a in answers if a.pupil_id in designed]


def test_bare_answers_are_in_the_key():
    bare = {e.question_id for e in KEY.entries if e.theme == "no_working"}
    assert bare == set(mock_class.BARE_ANSWERS)
    assert all(
        e.pupil_id == "p03" and e.expected_marks == FULL[e.question_id]
        for e in KEY.entries
        if e.theme == "no_working"
    )
