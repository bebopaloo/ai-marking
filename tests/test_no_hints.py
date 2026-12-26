import pytest

from marking import no_hints as nh
from marking.claude_pupils import ANSWERS, Reading, asked_of, marked
from marking.follow_up import SLIP
from marking.rules import BY_ID, show
from marking.two_answers import FEW, FOLDERS, few_jobs, reader_jobs, reading_faults
from marking.vote import pupils_of


@pytest.fixture(scope="module")
def record():
    return pupils_of("mark-39")


def same(record) -> list[Reading]:
    return [r.model_copy(deep=True) for r in record.readings]


def test_the_new_readers_get_the_same_sets_and_no_name_of_the_way(record, tmp_path):
    reader_jobs(record, tmp_path / "old")
    few_jobs(record, tmp_path / "old")
    nh.blind_jobs(record, tmp_path / "new")
    old = sorted((job / "pupils.json").read_text() for job in (tmp_path / "old").iterdir())
    new = sorted((job / "pupils.json").read_text() for job in (tmp_path / "new").iterdir())
    assert old == new and len(new) == 24
    assert sorted(job.name for job in (tmp_path / "new").iterdir()) == [f"{n:02}" for n in range(1, 25)]


def test_the_instructions_change_only_in_how_the_reader_answers(record, tmp_path):
    nh.blind_jobs(record, tmp_path)
    told = 0
    for job in tmp_path.iterdir():
        prompt = (job / "PROMPT.md").read_text()
        assert "causes.json" not in prompt and "Write" not in prompt
        assert "Your answer is only one JSON list" in prompt and prompt.endswith(nh.BLIND_END)
        assert "careless" not in prompt and "mark-39" not in prompt
        told += "at least two of the three answers" in prompt
    assert told == 5


def test_the_same_readings_change_nothing(record):
    old, new = nh.Run(record), nh.Run(nh.again(record, same(record)))
    assert not nh.verdict(new, old).careful
    assert new.words == old.words
    # The numbers of the first report, and the count in words of mark-41.
    assert sum(old.later[ANSWERS].values()) == 0 and sum(old.words[ANSWERS].values()) == 1
    assert sum(old.later[FEW].values()) == 3 and sum(old.words[FEW].values()) == 8
    assert sum(r.found for r in old.ideas(ANSWERS)) == 57 and len(old.ideas(FEW)) == 126


def test_readers_who_name_an_idea_for_every_slip_change_the_verdict(record):
    repeat = same(record)
    pupils = {p.id: p for p in record.pupils}
    where = {i.id: i for i in record.items}
    for reading in repeat:
        item = where[reading.item]
        if item.view in FOLDERS and pupils[item.pupil].cause == SLIP:
            reading.cause = "adds the denominators"
    new, old = nh.Run(nh.again(record, repeat)), nh.Run(record)
    found = nh.verdict(new, old)
    assert found.careful and found.helps  # The later answers are correct, so only the words show it.
    assert all(new.words[ANSWERS].values()) and not any(new.later[ANSWERS].values())
    assert sum(nh.ruled(new.record, new.words[ANSWERS]).values()) == 2  # Two pupils have two wrong answers.
    report = nh.render(record, nh.Repeat(model="test", runs={nh.CLEAN: repeat}))
    assert "| words only |" in report and "**2. The first readers were too careful:** yes." in report


def test_a_run_with_a_hint_answers_no_question(record):
    report = nh.render(record, nh.Repeat(model="test", runs={nh.WEAK: same(record)}))
    assert "The four questions have no answer yet" in report
    assert "too careful" not in report and "## The run with a weak hint" in report


def test_a_missing_reading_is_a_fault(record):
    repeat = same(record)
    repeat.pop()
    assert reading_faults(nh.again(record, repeat))
    assert not reading_faults(nh.again(record, same(record)))


def test_the_true_answers_of_each_pupil_are_no_false_idea(record):
    repeat = same(record)
    pupils = {p.id: p for p in record.pupils}
    items = {i.id: i for i in record.items}
    for reading in repeat:
        pupil = pupils[items[reading.item].pupil]
        form = BY_ID[pupil.form]
        assert len(asked_of(record, pupil.form)) == 6
        reading.predictions = [show(form, a) for a in marked(record, pupil).rule[3:]]
        reading.cause = "only slips" if pupil.cause == SLIP else "a cause"
    run = nh.Run(nh.again(record, repeat))
    assert not any(run.words[ANSWERS].values()) and all(r.found for r in run.ideas(ANSWERS))


def test_the_clean_run_keeps_its_result(record):
    repeat = nh.Repeat.model_validate_json(nh.FILE.read_bytes())
    clean, old = nh.Run(nh.again(record, repeat.runs[nh.CLEAN])), nh.Run(record)
    assert sum(clean.later[ANSWERS].values()) == 3 and sum(clean.words[ANSWERS].values()) == 6
    found = nh.verdict(clean, old)
    assert found.few and found.small and found.careful and found.helps and not found.mix
