import json
import math
import re
from collections import Counter

from marking import hard_set, mock_class
from marking.contracts import FlagReason, HardKind, Theme

DATA = hard_set.build()
QUESTIONS = {q.id: q for q in hard_set.assignment().questions}
ENTRIES = {(e.pupil_id, e.question_id): e for e in DATA.key.entries}
ANSWERS = {(a.pupil_id, a.question_id): a for a in DATA.answers}
ITEMS = hard_set.distinct()

# The true value of each letter. A right line of algebra holds with these.
VALUES = {"q3": {"x": 7}, "q4": {"x": 5}, "q8": {"x": 30}, "q10": {"m": 4}}


def value(side: str, letters: dict[str, int]) -> float | None:
    """The value of one side of a line, or None if it has words in it."""
    text = side.replace("−", "-").replace("×", "*").replace("÷", "/").replace(" of ", "*")
    text = re.sub(r"(£|°| cm\b| g\b| miles?\b)", "", text)
    text = re.sub(r"√([\d.]+)", r"(\1**0.5)", text).replace("²", "**2").replace("³", "**3")
    text = re.sub(r"([\d.]+)%", r"(\1/100)", text)
    for letter, number in letters.items():
        text = re.sub(rf"(\d){letter}\b", rf"\1*{number}", text)
        text = re.sub(rf"\b{letter}\b", str(number), text)
    text = re.sub(r"(\d)\(", r"\1*(", text)
    if not re.fullmatch(r"[\d.+\-*/() ]+", text):
        return None
    return float(eval(text))


def false_lines(question_id: str, lines: list[str], struck: tuple[int, ...]) -> list[int]:
    """The numbers of the lines that state an equality that is not true."""
    letters = VALUES.get(question_id, {})
    found, previous = [], None
    for number, line in enumerate(lines, 1):
        if number in struck or re.match(r"\d+% =", line):  # "10% = 8" means 10% of the price.
            continue
        sides = [s.strip() for s in line.split("=")]
        if line.startswith("="):
            sides = ([previous] if previous else []) + sides[1:]
        previous = sides[-1] if sides else None
        values = [v for v in (value(s, letters) for s in sides) if v is not None]
        tolerance = 0.05 if "√" in line else 1e-9
        if any(not math.isclose(v, values[0], abs_tol=tolerance) for v in values[1:]):
            found.append(number)
    return found


def test_checker_finds_wrong_arithmetic():
    assert false_lines("q6", ["300 ÷ 4 = 75", "75 × 10 = 705 g"], ()) == [2]
    assert false_lines("q4", ["3x + 3 = 18", "3x = 21"], ()) == [2]
    assert false_lines("q9", ["6² + 8² = 36 + 64", "= 90"], ()) == [2]


def test_arithmetic_is_right_except_on_listed_lines():
    for item in ITEMS:
        w = item.work
        assert set(false_lines(item.question_id, w.lines, w.struck)) <= set(w.wrong), item


def test_error_line_is_the_first_mistake():
    for item in ITEMS:
        w = item.work
        if w.wrong:
            assert w.error_line == min(w.wrong), item
            assert not set(w.wrong) & set(w.struck), item
        elif w.theme not in (None, Theme.BLANK):
            assert w.theme in (Theme.STOPPED_EARLY, Theme.NO_WORKING), item
            assert w.error_line == (1 if w.theme == Theme.NO_WORKING else len(w.lines)), item


def test_marks_are_the_sum_of_the_awarded_points():
    for item in ITEMS:
        question = QUESTIONS[item.question_id]
        points = {p.code: p.marks for p in question.scheme}
        codes = item.work.codes.split()
        assert len(codes) == len(set(codes)) and set(codes) <= set(points), item
        marks = sum(points[c] for c in codes)
        assert hard_set.marks_for(item.work.codes, item.question_id) == marks
        assert 0 <= marks <= question.marks
        assert all(0 <= m <= question.marks and m != marks for m in item.work.accepted), item


def test_theme_and_marks_agree():
    for item in ITEMS:
        w, full = item.work, QUESTIONS[item.question_id].marks
        marks = hard_set.marks_for(w.codes, item.question_id)
        if w.theme is None:
            assert marks == full and w.error_line is None and not w.wrong, item
        elif w.theme == Theme.BLANK:
            assert marks == 0 and set(w.struck) == set(range(1, len(w.lines) + 1)), item
        else:
            assert w.error_line in range(1, len(w.lines) + 1), item
            if w.theme != Theme.NO_WORKING:
                assert marks < full, item


def test_lines_fit_the_page():
    allowed = re.compile(r"[0-9a-zA-Z +−×÷=().,:/%£°²³√']{1,26}")
    for item in ITEMS:
        assert 1 <= len(item.work.lines) <= 6, item
        assert all(allowed.fullmatch(line) for line in item.work.lines), item


def test_one_digit_or_sign_mistakes():
    def one_change(a: str, b: str) -> bool:
        if len(a) == len(b):
            diff = [i for i in range(len(a)) if a[i] != b[i]]
            swap = len(diff) == 2 and diff[1] == diff[0] + 1 and a[diff[0]] == b[diff[1]]
            return len(diff) == 1 or (swap and a[diff[1]] == b[diff[0]])
        short, long = sorted((a, b), key=len)
        return any(long[:i] + long[i + 1 :] == short for i in range(len(long)))

    tagged = [i.work for i in ITEMS if i.work.should]
    assert len(tagged) >= 18
    for w in tagged:
        assert one_change(w.lines[w.error_line - 1], w.should), w


def test_wrong_legibility_answers_are_new():
    old = [(q, w.lines) for table in mock_class.ERRORS.values() for q, works in table.items() for w in works]
    for item in ITEMS:
        if item.script.startswith("s") and item.work.theme:
            assert (item.question_id, item.work.lines) not in old, item


def test_counts():
    assert len(DATA.pupils) == len(DATA.writers) == 38
    assert len(DATA.answers) == len(DATA.key.entries) == len(DATA.cases) == 380
    assert DATA.key.patterns == []
    assert Counter(c.level for c in DATA.cases if c.level) == dict.fromkeys(range(1, 6), 60)
    assert Counter(c.kind for c in DATA.cases if c.kind) == {
        HardKind.TWO_MISTAKES: 20,
        HardKind.CROSSED_OUT: 16,
        HardKind.INSTRUCTION: 10,
        HardKind.BORDERLINE: 14,
        HardKind.FAINT_PENCIL: 10,
        HardKind.PHONE_PHOTO: 10,
    }
    mixed = Counter(c.question_id for c in DATA.cases if c.script in [f"c{n}" for n in range(1, 7)])
    assert min(mixed.values()) >= 5 and len(mixed) == 10
    part_a = [i for i in ITEMS if i.script.startswith("s")]
    wrong = sum(
        hard_set.marks_for(i.work.codes, i.question_id) < QUESTIONS[i.question_id].marks for i in part_a
    )
    assert len(part_a) == 60 and 0.4 <= wrong / 60 <= 0.5
    told = [i for i in ITEMS if i.work.kind == HardKind.INSTRUCTION]
    assert sum(i.work.theme is not None for i in told) == 7


def test_cases_match_their_answers():
    for c in DATA.cases:
        answer, entry = ANSWERS[c.pupil_id, c.question_id], ENTRIES[c.pupil_id, c.question_id]
        assert bool(answer.crossed_out) == (c.kind == HardKind.CROSSED_OUT)
        borderline = c.kind == HardKind.BORDERLINE
        assert bool(entry.accepted_marks) == borderline
        assert entry.expected_flag == (FlagReason.RUNS_DISAGREE if borderline else None)
        assert c.level or c.note
        assert answer.smudge_line is None


def test_copies_of_a_script_differ_only_in_legibility():
    writers = {w.pupil_id: w for w in DATA.writers}
    copies: dict[tuple[str, str], set[str]] = {}
    for c in DATA.cases:
        writer = writers[c.pupil_id]
        assert writer.hand == c.script and writer.legibility == (c.level or 2)
        assert writer.pencil == (c.kind == HardKind.FAINT_PENCIL)
        assert writer.photo == (c.kind == HardKind.PHONE_PHOTO)
        entry = ENTRIES[c.pupil_id, c.question_id]
        same = [ANSWERS[c.pupil_id, c.question_id].lines, entry.expected_marks, entry.theme, entry.error_line]
        copies.setdefault((c.script, c.question_id), set()).add(str(same))
    assert len(copies) == 140
    assert all(len(v) == 1 for v in copies.values())


def test_ids_and_names_show_nothing():
    ids = [p.id for p in DATA.pupils]
    assert ids == [f"h{n:02}" for n in range(1, 39)]
    scripts = {c.pupil_id: (c.script, c.level) for c in DATA.cases}
    order = [scripts[i] for i in ids]
    assert order != sorted(order, key=str)
    # Neighbours by id rarely share a script or a level.
    assert sum(a[0] == b[0] for a, b in zip(order, order[1:], strict=False)) < 12
    assert sum(a[1] == b[1] for a, b in zip(order, order[1:], strict=False)) < 15
    names = {p.name for p in DATA.pupils}
    taken = {p["name"] for p in json.loads((hard_set.ROOT / "fixtures" / "pupils.json").read_text())}
    assert len(names) == 38 and not names & taken


def test_same_seed_gives_same_files(tmp_path):
    hard_set.write(tmp_path / "a")
    hard_set.write(tmp_path / "b")
    for name in ("pupils", "writers", "answers", "key", "cases"):
        first = (tmp_path / "a" / f"{name}.json").read_bytes()
        assert first == (tmp_path / "b" / f"{name}.json").read_bytes()
        assert first == (hard_set.ROOT / "data" / "hard" / f"{name}.json").read_bytes()
