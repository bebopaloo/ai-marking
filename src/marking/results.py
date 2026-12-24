"""Joins the marking runs into the app's results file. It never reads the planned mistakes."""

from __future__ import annotations

import argparse
import random
from pathlib import Path

from pydantic import TypeAdapter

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
    Theme,
    ThemeInfo,
    Tidiness,
    TidinessLevel,
    TidyExample,
)

SAMPLE_SIZE = 3
EXTRA_SAMPLE_SIZE = 2
LONG_DETAIL = (
    "The two runs agree, but the AI is less reliable on long written answers. Please check this one."
)

THEMES = [
    ThemeInfo(code=code, name=name, plan=plan)
    for code, name, plan in [
        (Theme.SIGN, "Sign errors", "Write the sign in front of every number before you calculate."),
        (Theme.SLIP, "Arithmetic slips", "Check your last line in a different way before you move on."),
        (Theme.RATIO_PARTS, "Divides by each part of a ratio", "Find the total number of parts first."),
        (
            Theme.ADDITIVE,
            "Adds where another method is needed",
            "Write down the rule you need before you start to calculate.",
        ),
        (
            Theme.STOPPED_EARLY,
            "Stops one step early",
            "Read the question again before you write your final answer.",
        ),
        (Theme.ANGLE_FACT, "Uses the wrong angle fact", "Write the angle fact next to the question first."),
        (Theme.BLANK, "Leaves the question blank", "Write one thing you know, even if you cannot finish."),
        (Theme.ORDER, "Works in the wrong order", "Underline the multiplication before you start."),
        (Theme.UNLIKE_TERMS, "Combines unlike terms", "Collect the x terms and the numbers separately."),
        (Theme.NO_WORKING, "Shows no working", "Write one line of working for each step."),
        (Theme.IDEA, "Has a wrong science idea", "Write the correct idea in one sentence, then use it."),
        (Theme.NO_REASON, "Gives no reason", "Add the word 'because' and finish the sentence."),
        (
            Theme.MISSING_IDEA,
            "Leaves out an idea",
            "Count the marks. Then check that you have one idea for each mark.",
        ),
        (Theme.FORMULA, "Uses the wrong formula", "Write the formula in words before you use the numbers."),
        (Theme.UNIT, "Wrong or missing unit", "Write the unit next to every number in your working."),
        (Theme.OTHER, "Other mistakes", "Check each step against the question."),
    ]
]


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
    check_long: bool = False,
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
            flag = _flag(answers)
            if check_long and flag is None and question.marks >= LONG_MARKS and first.transcription:
                flag = Flag(reason=FlagReason.LONG_ANSWER, detail=LONG_DETAIL)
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
                    flag=flag,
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
        themes=THEMES,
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


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Build the app's results file from the marking runs.")
    parser.add_argument("--assignment", type=Path, required=True)
    parser.add_argument("--pupils", type=Path, required=True)
    parser.add_argument("--runs-dir", type=Path, required=True)
    parser.add_argument("--boxes", type=Path)
    parser.add_argument("--crops", type=Path)
    parser.add_argument("--tidiness", type=Path, help="the decisions of the check before marking")
    parser.add_argument("--tidy-example", type=Path, help="the file that marking.tidy writes")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--crop-folder", default="crops", help="the name of the image folder in the app")
    parser.add_argument("--check-long", action="store_true", help="flag every long written answer")
    args = parser.parse_args(argv)
    results = build_results(
        Assignment.model_validate_json(args.assignment.read_text()),
        TypeAdapter(list[Pupil]).validate_json(args.pupils.read_text()),
        load_runs(args.runs_dir),
        TypeAdapter(list[AnswerBox]).validate_json(args.boxes.read_text()) if args.boxes else None,
        args.crops,
        args.seed,
        TidyExample.model_validate_json(args.tidy_example.read_text()) if args.tidy_example else None,
        TypeAdapter(list[Tidiness]).validate_json(args.tidiness.read_text()) if args.tidiness else None,
        args.crop_folder,
        args.check_long,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(results.model_dump_json(indent=1) + "\n")
    flagged = sum(a.flag is not None for a in results.answers)
    returned = sum(p.hand_back is not None for p in results.pupils)
    print(
        f"Wrote {args.out}: {len(results.answers)} answers, {flagged} flagged, {returned} papers to hand back"
    )


if __name__ == "__main__":
    main()
