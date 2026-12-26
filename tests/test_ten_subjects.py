"""The class for ten subjects: the plan of its patterns, and what each job folder may hold."""

from collections import Counter

import pytest

from marking import ten_subjects as ten
from marking.contracts import Theme


@pytest.fixture(scope="module", params=ten.EVERY)
def homework(request):
    return request.param


@pytest.fixture(scope="module")
def drafts(homework):
    return {s: ten.load_draft(ten.name_of(s, homework)) for s in ten.SUBJECTS}


@pytest.fixture(scope="module")
def planned(drafts, homework):
    return ten.plan_kinds(drafts, homework)


def test_every_draft_is_valid(drafts, homework):
    faults = {s: ten.draft_faults(d, ten.name_of(s, homework)) for s, d in drafts.items()}
    assert faults == {s: [] for s in ten.SUBJECTS}


def test_a_homework_has_a_name():
    assert ten.name_of("french") == "french" and ten.name_of("french", 3) == "french-3"
    assert ten.split_name("religious-studies-2") == ("religious-studies", 2)
    assert ten.split_name("religious-studies") == ("religious-studies", 1)


def test_the_harder_homeworks_hold_answers_with_two_mistakes():
    for name in ten.names_in((2, 3)):
        entries = ten.key_of(name).values()
        assert any(e.second for e in entries)
        assert all(e.theme and e.second != e.theme for e in entries if e.second)
    assert not any(e.second for name in ten.names_in((1,)) for e in ten.key_of(name).values())


def test_the_same_pattern_moves_to_other_questions():
    plans = []
    for n in ten.ROUNDS:
        drafts = {s: ten.load_draft(ten.name_of(s, n)) for s in ten.SUBJECTS}
        plans.append(ten.plan_kinds(drafts, n)["c01"])
    assert plans[0] != plans[1] and plans[1] != plans[2] and plans[0] != plans[2]


def test_a_faulty_draft_is_refused():
    draft = ten.load_draft("history").model_copy(deep=True)
    draft.answers["q1"].wrong[0].awarded = [p.code for p in draft.assignment.questions[0].scheme]
    draft.answers["q2"].correct[0] = "→ no pen for this"
    faults = ten.draft_faults(draft, "history")
    assert any("at least one must be missing" in f for f in faults)
    assert any("cannot write →" in f for f in faults)


def test_each_pattern_has_its_planned_examples(planned, homework):
    for p in ten.prescribed_in(homework):
        places = [slot for slot, kind in planned[p.pupil_id].items() if ten.is_example(p, slot, kind)]
        # An ordinary mistake can be of the same kind, so there can be one or two more.
        assert p.examples <= len(places) <= p.examples + 2
        if len(p.subjects) == len(ten.SUBJECTS):
            assert max(Counter(s for s, _ in places).values()) <= 2, "one homework must not show the pattern"


def test_four_pupils_have_no_pattern(planned, homework):
    others = {p.id for p in ten.pupils(homework)} - {p.pupil_id for p in ten.prescribed_in(homework)}
    assert len(others) == 4
    for pupil in others:
        assert len(set(planned[pupil].values())) >= 4  # Ordinary mistakes of many kinds.


def test_the_key_is_the_plan(planned, homework):
    for subject in ten.SUBJECTS:
        for (pupil, question), entry in ten.key_of(ten.name_of(subject, homework)).items():
            assert (entry.habit or entry.theme) == planned[pupil].get((subject, question))


def test_the_second_class_is_new():
    first, second = ({p.id for p in ten.pupils(n)} for n in (1, ten.NEW))
    assert len(second) == 12 and not first & second
    assert not {p.name for p in ten.pupils()} & {p.name for p in ten.pupils(ten.NEW)}
    assert not {p.what for p in ten.PRESCRIBED} & {p.what for p in ten.NEW_PRESCRIBED}
    unnamed = {p.habit for p in ten.NEW_PRESCRIBED if p.habit}
    assert unnamed == set(ten.HABITS) and not unnamed & {t.code.value for t in ten.THEMES}


def test_the_marker_does_not_see_the_private_names():
    skill = ten.any_subject_skill()
    assert not any(f"`{habit}`" in skill for habit in ten.HABITS)


def test_the_wrong_line_is_marked_after_the_wrap():
    hand = ten.make_hand("x", 1)
    lines, error = ten.wrap("one\ntwo ¦three\nfour", hand)
    assert (lines, error) == (["one", "two three", "four"], 2)
    long, error = ten.wrap("word " * 30 + "¦wrong " + "word " * 5, hand)
    assert "wrong" in long[error - 1]
    assert ten.wrap("if x:\n  print(x)", hand)[0][1].startswith("    print")


def test_the_marker_gets_one_list_of_names():
    skill = ten.any_subject_skill()
    assert "`half_answer`" in skill and "`ratio_parts`" not in skill
    assert skill.count("### 5. Name the mistake") == 1 and "### 6. Long written answers" in skill
    for kind in {k for p in ten.PRESCRIBED for k in [p.kind]} | {Theme.IDEA, Theme.LANGUAGE}:
        assert f"| `{kind}` |" in skill
        assert kind in {t.code for t in ten.THEMES}


def test_no_job_holds_the_key(tmp_path, homework):
    first = ten.pupils(homework)[0].id
    if not (ten.folder(ten.name_of("maths", homework)) / "pages" / f"{first}-1.png").exists():
        pytest.skip("the pages are not drawn on this computer")
    jobs = ten.prepare(tmp_path / "jobs", (homework,))
    assert len(jobs) == 20
    for job in jobs:
        pages = {p.name for p in job.glob("*.png")}
        assert len(pages) == 12
        assert {p.name for p in job.iterdir()} == pages | {
            "PROMPT.md", "SKILL.md", "assignment.json", "marked", "schema.json",
        }  # fmt: skip
        words = "".join((job / n).read_text() for n in ("PROMPT.md", "SKILL.md", "assignment.json"))
        assert not any(
            w in words for w in ("prescribed", "expected_marks", "planned", *ten.PUPILS, *ten.NEW_PUPILS)
        )
