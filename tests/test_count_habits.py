"""The count of a habit across the class: what the counter may see, and how code uses the count."""

import json

import pytest

from marking import count_habits as count
from marking import count_report, habits
from marking.ten_subjects import NEW, pupils

PUPILS = [f"p{n}" for n in range(6)]


def answers(**numbers):
    """So many answers for each pupil, each with its own place."""
    return [("maths-4", f"q{n}", p) for p, many in numbers.items() for n in range(many)]


def test_the_count_ignores_the_names_of_mistakes():
    mistakes = answers(p0=10, p1=10, p2=10, p3=10, p4=10, p5=10)
    shown = {a for a in mistakes if a[2] == "p0" and int(a[1][1:]) < 6}
    seen, expected = count.against_class(shown, mistakes, "p0")
    assert (seen, expected) == (6, 0)
    # The others show it 6 times in 5 pupils. p1 has 10 other mistakes, and the others have 8.8.
    assert count.against_class(shown, mistakes, "p1") == (0, pytest.approx(6 / 5 * (10 + 3) / (8.8 + 3)))


def test_a_second_pupil_with_the_habit_does_not_hide_the_first():
    mistakes = answers(p0=10, p1=10, p2=10, p3=10, p4=10, p5=10)
    shown = {a for a in mistakes if a[2] in ("p0", "p1") and int(a[1][1:]) < 5}
    assert count.against_class(shown, mistakes, "p0")[1] > 0
    assert count.against_class(shown, mistakes, "p0", leave_one=True) == (5, 0)


@pytest.mark.parametrize("search", ["homework-2", "new-1"])
def test_the_counter_sees_no_pupil_no_name_and_no_key(tmp_path, search):
    made = count.prepare(tmp_path / "jobs", search)
    homeworks = habits.load_homeworks(habits.SEARCHES[search])
    folders = sorted((tmp_path / "jobs").glob("set-*"))
    assert len(folders) == made
    seen = []
    for f in folders:
        assert sorted(p.name for p in f.iterdir()) == ["PROMPT.md", "answers.json", "habits.json"]
        text = (f / "answers.json").read_text()
        for p in pupils(NEW if search == "new-1" else 1):
            assert p.id not in text and p.name not in text
        for g in json.loads(text):
            assert set(g) == {"homework", "question", "text", "scheme", "answers"}
            for a in g["answers"]:
                assert set(a) == {"answer", "lines", "marks"}
                seen.append(a["answer"])
        assert all(set(h) == {"habit", "title", "text"} for h in json.loads((f / "habits.json").read_text()))
    assert sorted(seen) == sorted(count.answer_codes(homeworks, search))
    assert len(seen) == len(set(seen)) == len(count.read(homeworks))


@pytest.fixture(scope="module")
def scored():
    return {s: count_report.score(s) for s in habits.SEARCHES if s != "run-2"}


@pytest.mark.parametrize("version", count_report.VERSIONS)
def test_the_new_rule_passes_the_pass_rules_of_the_plan(scored, version):
    for search, result in scored.items():
        assert len(result[version]["found"]) >= (8 if search in ("all", "new-1") else 7)
        quality = result["quality"].values()
        assert sum(q["marked_of_these"] for q in quality) >= 0.8 * sum(q["in_key"] for q in quality)
    kept = [r for s in ("all", "new-1") for r in scored[s][version]["rows"] if r["kept"]]
    assert sum(not r["supported"] for r in kept) <= 1


def test_the_app_uses_the_version_that_keeps_more_true_claims(scored):
    kept = {v: sum(scored[s][v]["supported"] for s in ("all", "new-1")) for v in count_report.VERSIONS}
    assert count_report.RULE == max(kept, key=kept.get)
    new = scored["new-1"]
    assert set(new[count_report.RULE]["found"]) - set(new["names"]["found"]) == {"c19"}


def test_every_kept_claim_has_three_confirmed_answers():
    for search in ("all", "new-1"):
        shown = count.load_shown(search)
        checked = count.check_all(search, habits.load_homeworks(habits.SEARCHES[search]))
        for pupil, claims in checked.items():
            for n, c in enumerate(claims):
                cited = {(e.subject, e.question_id, pupil) for e in c.habit.evidence}
                assert c.faults or len(cited & shown[pupil, n]) >= 3
