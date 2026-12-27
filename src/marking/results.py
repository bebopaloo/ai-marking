"""Joins the marking runs into the app's results file. It never reads the planned mistakes."""

from __future__ import annotations

import random
from pathlib import Path

from marking.contracts import (
    LONG_MARKS,
    AnswerBox,
    Assignment,
    Feedback,
    Flag,
    FlagReason,
    HandBack,
    MarkedAnswer,
    MarkedPaper,
    Pupil,
    PupilResult,
    Question,
    ResultAnswer,
    Results,
    ResultsMeta,
    ThemeInfo,
    Tidiness,
    TidinessLevel,
    TidyExample,
)

SAMPLE_SIZE = 3
EXTRA_SAMPLE_SIZE = 2


def _plural(marks: int) -> str:
    return f"{marks} mark" if marks == 1 else f"{marks} marks"


def _sentence(text: str) -> str:
    text = text.strip()
    return text if text.endswith((".", "?", "!")) else f"{text}."


def _marks_sentence(answers: list[MarkedAnswer]) -> str:
    parts = [f"run {i} gives {_plural(a.marks)}" for i, a in enumerate(answers, 1)]
    return _sentence(" and ".join(parts).capitalize())


def _flag(answers: list[MarkedAnswer]) -> Flag | None:
    """The most serious reason to ask the teacher, or None."""
    marks_differ = len({a.marks for a in answers}) > 1
    for reason, hit, note_of, lead in [
        (
            FlagReason.UNREADABLE,
            lambda a: not a.readable,
            "unreadable_note",
            "Part of the answer is unreadable",
        ),
        (
            FlagReason.METHOD_NOT_IN_SCHEME,
            lambda a: not a.method_in_scheme,
            "method_note",
            "The method is not in the mark scheme",
        ),
    ]:
        hits = [a for a in answers if hit(a)]
        if not hits:
            continue
        note = next((n for a in hits if (n := getattr(a, note_of))), None)
        detail = f"{lead}: {_sentence(note)}" if note else _sentence(lead)
        if marks_differ:
            detail += f" {_marks_sentence(answers)}"
        return Flag(reason=reason, detail=detail)
    if not marks_differ:
        return None
    detail = _marks_sentence(answers)
    # Explain the difference with the note from the run that took marks away.
    lowest = min(range(len(answers)), key=lambda i: answers[i].marks)
    low = answers[lowest]
    if note := low.method_note or low.unreadable_note or low.what_changed:
        detail += f" Run {lowest + 1} says: {_sentence(note)}"
    elif len({tuple(a.transcription) for a in answers}) > 1:
        detail += " The runs also read the page differently."
    return Flag(reason=FlagReason.RUNS_DISAGREE, detail=detail)


def _usable_feedback(answer: MarkedAnswer, lost_marks: bool) -> bool:
    fields = (answer.what_changed, answer.hint) if lost_marks else (answer.went_well,)
    return any(text and text.strip() for text in fields)


def _feedback(answers: list[MarkedAnswer], question: Question) -> Feedback:
    lost = answers[0].marks < question.marks
    source = answers[0]
    if len(answers) > 1 and not _usable_feedback(source, lost) and _usable_feedback(answers[1], lost):
        source = answers[1]
    return Feedback(went_well=source.went_well, what_changed=source.what_changed, hint=source.hint)


def _choose_sample(answers: list[ResultAnswer], handed_back: set[str], seed: int) -> None:
    """Marks unflagged answers from different pupils, with work on the page first."""
    rng = random.Random(seed)
    unflagged = [a for a in answers if a.flag is None and a.pupil_id not in handed_back]
    with_work = [a for a in unflagged if a.transcription]
    blank = [a for a in unflagged if not a.transcription]
    rng.shuffle(with_work)
    rng.shuffle(blank)
    chosen: dict[str, ResultAnswer] = {}
    for answer in with_work + blank:
        if len(chosen) == SAMPLE_SIZE + EXTRA_SAMPLE_SIZE:
            break
        chosen.setdefault(answer.pupil_id, answer)
    for index, answer in enumerate(chosen.values()):
        answer.sample = index < SAMPLE_SIZE
        answer.extra_sample = index >= SAMPLE_SIZE


def paper_faults(paper: MarkedPaper, assignment: Assignment, pupil_id: str, run: int) -> list[str]:
    """What is wrong with a marked paper. An empty list means that the app can use it."""
    faults = []
    if paper.pupil_id != pupil_id:
        faults.append(f"pupil_id is {paper.pupil_id!r}, expected {pupil_id!r}")
    if paper.run != run:
        faults.append(f"run is {paper.run}, expected {run}")

    questions = {q.id: q for q in assignment.questions}
    ids = [a.question_id for a in paper.answers]
    if missing := [i for i in questions if i not in ids]:
        faults.append(f"missing questions: {', '.join(missing)}")
    if repeated := sorted({i for i in ids if ids.count(i) > 1}):
        faults.append(f"questions marked more than once: {', '.join(repeated)}")
    if unknown := sorted(set(ids) - set(questions)):
        faults.append(f"unknown questions: {', '.join(unknown)}")

    for answer in paper.answers:
        question = questions.get(answer.question_id)
        if question is None:
            continue
        where = answer.question_id
        points = {p.code: p.marks for p in question.scheme}
        if bad := [c for c in answer.awarded if c not in points]:
            faults.append(f"{where}: codes not in the scheme: {', '.join(bad)}")
        if len(set(answer.awarded)) != len(answer.awarded):
            faults.append(f"{where}: a code is awarded more than once")
        total = sum(points.get(c, 0) for c in set(answer.awarded))
        if answer.marks != total:
            faults.append(f"{where}: marks is {answer.marks}, but the awarded points give {total}")
        if answer.error_line is not None and not 1 <= answer.error_line <= len(answer.transcription):
            faults.append(
                f"{where}: error_line {answer.error_line} is outside the "
                f"{len(answer.transcription)} transcribed lines"
            )
        lines = range(1, len(answer.transcription) + 1)
        if any(e.line not in lines for e in answer.evidence):
            faults.append(f"{where}: evidence names a line that is not in the transcription")
        if question.marks >= LONG_MARKS:
            if sorted(e.code for e in answer.evidence) != sorted(answer.awarded):
                faults.append(f"{where}: evidence needs one entry for each awarded point")
        elif answer.evidence:
            faults.append(f"{where}: evidence is only for a long written answer")
        if not answer.readable and not answer.unreadable_note:
            faults.append(f"{where}: readable is false but unreadable_note is empty")
        if not answer.method_in_scheme and not answer.method_note:
            faults.append(f"{where}: method_in_scheme is false but method_note is empty")

    if pattern := paper.summary.pattern:
        supporting = set(pattern.question_ids)
        if len(supporting) < 3 or not supporting <= set(questions):
            faults.append("summary.pattern needs at least 3 different question ids from the assignment")
    return faults


def build_results(
    assignment: Assignment,
    pupils: list[Pupil],
    runs: list[dict[str, MarkedPaper]],
    boxes: list[AnswerBox] | None = None,
    crops_dir: Path | None = None,
    seed: int = 0,
    tidy_example: TidyExample | None = None,
    tidiness: list[Tidiness] | None = None,
    crop_folder: str = "crops",
    themes: list[ThemeInfo] | None = None,
) -> Results:
    """Run 1 gives the suggested marks. With crops_dir, a crop path is set only if the image is there."""
    if not runs:
        raise ValueError("There are no marking runs")
    for number, run in enumerate(runs, 1):
        for pupil in pupils:
            if pupil.id not in run:
                raise ValueError(f"Run {number} has no paper for {pupil.id}")
    messy = {
        t.pupil_id: HandBack(reason=t.reason) for t in tidiness or [] if t.level == TidinessLevel.VERY_MESSY
    }
    box_of = {(b.pupil_id, b.question_id): b for b in boxes or []}
    results: list[ResultAnswer] = []
    summaries: list[PupilResult] = []
    for pupil in pupils:
        papers = [run[pupil.id] for run in runs]
        by_question = [{a.question_id: a for a in paper.answers} for paper in papers]
        summaries.append(PupilResult(pupil=pupil, summary=papers[0].summary, hand_back=messy.get(pupil.id)))
        for question in assignment.questions:
            answers = []
            for number, marked in enumerate(by_question, 1):
                if question.id not in marked:
                    raise ValueError(f"Run {number} has no answer for {pupil.id} {question.id}")
                answer = marked[question.id]
                if not 0 <= answer.marks <= question.marks:
                    raise ValueError(f"Run {number} gives {answer.marks} marks to {pupil.id} {question.id}")
                answers.append(answer)
            first = answers[0]
            box = box_of.get((pupil.id, question.id))
            name = f"{pupil.id}-{question.id}.webp"
            has_crop = box is not None and (crops_dir is None or (crops_dir / name).is_file())
            # A wrong number of boxes could put the error ring on the wrong line.
            lines_match = box is not None and len(box.lines) == len(first.transcription)
            results.append(
                ResultAnswer(
                    pupil_id=pupil.id,
                    question_id=question.id,
                    run_marks=[a.marks for a in answers],
                    suggested_marks=first.marks,
                    run_awarded=[a.awarded for a in answers],
                    evidence=first.evidence,
                    flag=_flag(answers),
                    transcription=first.transcription,
                    theme=first.theme,
                    error_line=first.error_line,
                    feedback=_feedback(answers, question),
                    crop=f"{crop_folder}/{name}" if has_crop else None,
                    line_boxes=box.lines if lines_match else [],
                )
            )
    _choose_sample(results, {s.pupil.id for s in summaries if s.hand_back}, seed)
    models = sorted({paper.model for run in runs for paper in run.values()})
    meta = ResultsMeta(
        model=", ".join(models),
        runs=len(runs),
        source="fixture" if models == ["sample"] else "claude",
    )
    return Results(
        assignment=assignment,
        themes=themes or [],
        pupils=summaries,
        answers=results,
        meta=meta,
        tidy_example=tidy_example,
    )


def load_runs(runs_dir: Path) -> list[dict[str, MarkedPaper]]:
    """Reads runs_dir/run-<n>/<pupil>.json, in order of n."""
    folders = sorted(
        (p for p in runs_dir.glob("run-*") if p.is_dir() and p.name[4:].isdigit()),
        key=lambda p: int(p.name[4:]),
    )
    if not folders:
        raise ValueError(f"No run folders in {runs_dir}")
    runs = []
    for folder in folders:
        papers = [MarkedPaper.model_validate_json(p.read_text()) for p in sorted(folder.glob("*.json"))]
        runs.append({paper.pupil_id: paper for paper in papers})
    return runs
