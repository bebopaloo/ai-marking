"""What the search for habits may see, and what the code refuses."""

import pytest

from marking import classes, habits


@pytest.mark.parametrize("word", ["careless", "lazy", "weak"])
def test_no_claim_about_the_person(word):
    assert habits.LABELS.search(f"The pupil is {word}")


def test_the_instructions_have_a_place_for_the_names():
    assert habits.SKILL.read_text().count("{names}") == 1


def test_the_two_classes_have_their_own_codes():
    for group in habits.CLASSES:
        assert set(habits.codes(group)) == {p.id for p in classes.pupils(habits.CLASSES[group][0])}
    assert not set(habits.codes("9T").values()) & set(habits.codes("9S").values())


@pytest.mark.parametrize("group", habits.CLASSES)
def test_a_job_shows_no_pupil_and_no_key(tmp_path, group):
    habits.prepare(tmp_path / "jobs", group)
    files = [p for p in (tmp_path / "jobs").rglob("*") if p.is_file()]
    text = "".join(p.read_text() for p in files)
    for p in classes.pupils(habits.CLASSES[group][0]):
        assert p.name not in text and f'"{p.id}"' not in text
    assert not any(word in text for word in ("expected_marks", '"planned"', "prescribed"))


def test_a_paper_that_goes_back_gives_no_evidence():
    homeworks = habits.load_homeworks("9T")
    for name, pupil in classes.RUSHED:
        assert not any(a.pupil_id == pupil for a in homeworks[name].answers)


@pytest.mark.parametrize("group", habits.CLASSES)
def test_each_saved_record_cites_real_mistakes(group):
    homeworks = habits.load_homeworks(group)
    records = habits.load_records(group)
    assert len(records) == 12
    for pupil, record in records.items():
        lost = {
            (name, a.question_id)
            for name, r in homeworks.items()
            for a in r.answers
            if a.pupil_id == pupil and a.theme
        }
        for habit in record.habits:
            assert {(e.subject, e.question_id) for e in habit.evidence} <= lost
