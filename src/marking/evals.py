"""Compares the marking runs and the final result with the planned mistakes in the mock class."""

from __future__ import annotations

import argparse
import difflib
import json
import re
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

from pydantic import TypeAdapter

from marking.contracts import (
    AnswerKey,
    FlagReason,
    KeyEntry,
    MarkedPaper,
    PupilAnswer,
    Question,
    Results,
    Summary,
)
from marking.results import load_runs

LIMITS = (
    "The answer key comes from planned mistakes in synthetic work. "
    "So these figures do not prove accuracy on real pupils' work."
)

Id = tuple[str, str]  # pupil id, question id


@dataclass
class Marked:
    """What one system (a run, or the final result) says about one answer."""

    marks: int
    transcription: list[str]
    theme: str | None
    error_line: int | None
    went_well: str | None
    what_changed: str | None
    hint: str | None


def _share(count: int, total: int) -> dict:
    return {"count": count, "total": total, "share": count / total if total else None}


def normalise_line(line: str) -> str:
    """Makes two readings of a handwritten line comparable: spaces, case and symbol forms."""
    line = line.lower()
    for old, new in [
        ("−", "-"),
        ("–", "-"),
        ("—", "-"),
        ("×", "x"),
        ("✕", "x"),
        ("*", "x"),
        ("·", "x"),
        ("÷", "/"),
        ("²", "^2"),
        ("³", "^3"),
        ("sqrt", "√"),
        ("’", "'"),
    ]:
        line = line.replace(old, new)
    return "".join(line.split())


# Answer leaks


def _plain(text: str) -> str:
    text = text.lower()
    for old, new in [("−", "-"), ("–", "-"), ("×", "x"), ("²", "^2"), ("³", "^3")]:
        text = text.replace(old, new)
    return text


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def _answer_numbers(answer: str) -> set[str]:
    """The numbers in an answer that is only numbers with units. Expressions such as 5x - 12 give none."""
    rest = re.sub(r"^\s*[a-z]\s*=", "", _plain(answer))
    words = re.sub(r"\d+(?:\.\d+)?|£|°|%|,|-|\b(and|cm|mm|m|kg|g|miles?|visits?)\b", "", rest)
    return set() if words.strip() else _numbers(rest)


def _contains(text: str, expression: str) -> bool:
    tokens = re.findall(r"\d+(?:\.\d+)?|[a-z]+|\S", _plain(expression))
    parts = [r"(?:=|is\b|equals\b)" if t == "=" else re.escape(t) for t in tokens]
    pattern = r"(?<![\w.])" + r"\s*".join(parts) + r"(?![\w^]|\.\d)"
    return re.search(pattern, _plain(text)) is not None


def leaks_answer(text: str, question: Question, pupil_lines: list[str]) -> bool:
    """True if the text gives the pupil a correct answer that is not in the question or in their own work."""
    # "line 4" or "Question 5" is a reference, not an answer.
    text = re.sub(r"(?i)\b(question|line|step|part)s?\s+\d+|\bq\d+|\b\d+\s+marks?\b", " ", text)
    written = " ; ".join(pupil_lines)
    numbers = _answer_numbers(question.answer)
    seen = _numbers(question.text) | _numbers(written)
    if any(re.search(rf"(?<![\d.]){re.escape(n)}(?!\d|\.\d|[xym](?![a-z]))", text) for n in numbers - seen):
        return True
    if numbers and numbers <= _numbers(written):
        return False
    return (
        _contains(text, question.answer)
        and not _contains(question.text, question.answer)
        and not any(_contains(line, question.answer) for line in pupil_lines)
    )


def _find_leaks(
    answers: dict[Id, Marked],
    summaries: dict[str, Summary],
    questions: dict[str, Question],
    planned: dict[Id, list[str]],
) -> list[dict]:
    leaks = []

    def check(pupil: str, question: Question, field: str, text: str | None) -> None:
        # The pupil's own work: the planned lines and the lines that the marker read.
        lines = planned[(pupil, question.id)] + answers[(pupil, question.id)].transcription
        if text and leaks_answer(text, question, lines):
            leaks.append(
                {
                    "pupil_id": pupil,
                    "question_id": question.id,
                    "field": field,
                    "text": text,
                    "answer": question.answer,
                }
            )

    for (pupil, qid), marked in answers.items():
        question = questions[qid]
        check(pupil, question, "what_changed", marked.what_changed)
        check(pupil, question, "hint", marked.hint)
        if marked.marks < question.marks:
            check(pupil, question, "went_well", marked.went_well)
    for pupil, summary in summaries.items():
        for qid, question in questions.items():
            if answers[(pupil, qid)].marks < question.marks:
                check(pupil, question, "summary.did_well", summary.did_well)
                check(pupil, question, "summary.work_on", summary.work_on)
    return leaks


# Measures


def _measure(
    answers: dict[Id, Marked],
    key: dict[Id, KeyEntry],
    planned: dict[Id, list[str]],
    question_ids: list[str],
) -> dict:
    def marks(ids: list[Id]) -> dict:
        exact = sum(answers[i].marks == key[i].expected_marks for i in ids)
        accepted = sum(answers[i].marks in {key[i].expected_marks, *key[i].accepted_marks} for i in ids)
        return {"exact": _share(exact, len(ids)), "exact_or_accepted": _share(accepted, len(ids))}

    totals: dict[str, int] = {}
    for i in key:
        totals[i[0]] = totals.get(i[0], 0) + answers[i].marks - key[i].expected_marks
    by_question = {}
    for qid in question_ids:
        ids = [i for i in key if i[1] == qid]
        by_question[qid] = marks(ids) | {
            "mean_absolute_difference": sum(abs(answers[i].marks - key[i].expected_marks) for i in ids)
            / len(ids)
        }
    themed = [i for i in key if key[i].theme is not None]
    lined = [i for i in key if key[i].error_line is not None]
    exact_answers = matched_lines = all_lines = 0
    for i in key:
        want = [normalise_line(x) for x in planned[i]]
        got = [normalise_line(x) for x in answers[i].transcription]
        exact_answers += want == got
        matcher = difflib.SequenceMatcher(None, want, got, autojunk=False)
        matched_lines += sum(block.size for block in matcher.get_matching_blocks())
        all_lines += max(len(want), len(got))
    return {
        "marks": marks(list(key))
        | {"mean_absolute_total_difference": sum(map(abs, totals.values())) / len(totals)},
        "by_question": by_question,
        "theme": _share(sum(answers[i].theme == key[i].theme for i in themed), len(themed)),
        "error_line": _share(sum(answers[i].error_line == key[i].error_line for i in lined), len(lined)),
        "transcription": {
            "answers": _share(exact_answers, len(key)),
            "lines": _share(matched_lines, all_lines),
        },
    }


def _long(
    key: dict[Id, KeyEntry],
    runs: list[dict[str, MarkedPaper]],
    results: Results,
    questions: dict[str, Question],
) -> dict | None:
    """The long written answers, scheme point by scheme point."""
    ids = [i for i in key if key[i].expected_points is not None]
    if not ids:
        return None
    marked = [{(p, a.question_id): a for p, paper in run.items() for a in paper.answers} for run in runs]
    codes = [p.code for p in questions[ids[0][1]].scheme]
    systems, disputes = {}, []
    for number, run in enumerate(marked, 1):
        gap = {i: run[i].marks - key[i].expected_marks for i in ids}
        fair = {i: {key[i].expected_marks, *key[i].accepted_marks} for i in ids}
        points = {}
        for code in codes:
            want = {i for i in ids if code in key[i].expected_points}
            got = {i for i in ids if code in run[i].awarded}
            points[code] = {
                "right": len(ids) - len(want ^ got),
                "extra": len(got - want),
                "missed": len(want - got),
            }
            disputes += [
                {"run": number, "pupil_id": i[0], "code": code, "marker": i in got}
                for i in sorted(want ^ got)
            ]
        systems[f"run_{number}"] = {
            "exact": _share(sum(g == 0 for g in gap.values()), len(ids)),
            "exact_or_accepted": _share(sum(run[i].marks in fair[i] for i in ids), len(ids)),
            "within_one": _share(sum(abs(g) <= 1 for g in gap.values()), len(ids)),
            "mean_difference": sum(gap.values()) / len(ids),
            "points": _share(sum(p["right"] for p in points.values()), len(ids) * len(codes)),
            "by_point": points,
        }
    checks = {(a.pupil_id, a.question_id): a for a in results.answers}
    silent = [
        i[0]
        for i in ids
        if checks[i].suggested_marks not in {key[i].expected_marks, *key[i].accepted_marks}
        and (checks[i].flag is None or checks[i].flag.reason == FlagReason.LONG_ANSWER)
    ]
    same_marks = sum(len({run[i].marks for run in marked}) == 1 for i in ids)
    same_points = sum(len({c in run[i].awarded for run in marked}) == 1 for i in ids for c in codes)
    return {
        "answers": len(ids),
        "systems": systems,
        "between_runs": {
            "marks": _share(same_marks, len(ids)),
            "points": _share(same_points, len(ids) * len(codes)),
        },
        "wrong_with_no_flag": silent,
        "teacher_checks_all": len(silent) > 1,
        "disputes": disputes,
    }


def _between_runs(systems: dict[str, dict[Id, Marked]], names: list[str]) -> list[dict]:
    out = []
    for a, b in combinations(names, 2):
        first, second = systems[a], systems[b]

        def same(value, first=first, second=second):
            return _share(sum(value(first[i]) == value(second[i]) for i in first), len(first))

        out.append(
            {
                "runs": [a, b],
                "marks": same(lambda m: m.marks),
                "theme": same(lambda m: m.theme),
                "error_line": same(lambda m: m.error_line),
                "transcription": same(lambda m: [normalise_line(x) for x in m.transcription]),
            }
        )
    return out


def _flags(results: Results, key: dict[Id, KeyEntry]) -> dict:
    answers = {(a.pupil_id, a.question_id): a for a in results.answers}
    planned = [i for i in key if key[i].expected_flag is not None]
    flagged = [i for i, a in answers.items() if a.flag]
    sample = [i for i, a in answers.items() if a.sample]
    wrong = [
        i
        for i, a in answers.items()
        if a.suggested_marks not in {key[i].expected_marks, *key[i].accepted_marks}
    ]

    def row(i: Id) -> dict:
        flag = answers[i].flag
        return {
            "pupil_id": i[0],
            "question_id": i[1],
            "planned": key[i].expected_flag,
            "raised": flag.reason if flag else None,
        }

    return {
        "planned_caught": _share(sum(answers[i].flag is not None for i in planned), len(planned)),
        "planned_same_reason": _share(
            sum(bool(answers[i].flag) and answers[i].flag.reason == key[i].expected_flag for i in planned),
            len(planned),
        ),
        "planned": [row(i) for i in planned],
        "extra": [row(i) for i in flagged if i not in planned],
        "flagged": len(flagged),
        "sample": len(sample),
        "extra_sample": sum(a.extra_sample for a in results.answers),
        "workload": _share(len(set(flagged) | set(sample)), len(answers)),
        "wrong_marks": len(wrong),
        "wrong_marks_not_checked": [
            {
                "pupil_id": i[0],
                "question_id": i[1],
                "planned": key[i].expected_marks,
                "suggested": answers[i].suggested_marks,
            }
            for i in wrong
            if i not in flagged and i not in sample
        ],
    }


def _patterns(key: AnswerKey, summaries: dict[str, dict[str, Summary]]) -> dict:
    rows = []
    for planned in key.patterns:
        found = {}
        for name, by_pupil in summaries.items():
            pattern = by_pupil[planned.pupil_id].pattern
            want, got = set(planned.question_ids), set(pattern.question_ids if pattern else [])
            found[name] = {
                "text": pattern.text if pattern else None,
                "question_ids": pattern.question_ids if pattern else [],
                "shared": sorted(want & got),
                "overlap": len(want & got) / len(want | got) if want | got else None,
            }
        rows.append(
            {
                "pupil_id": planned.pupil_id,
                "planned_text": planned.text,
                "planned_question_ids": planned.question_ids,
                "found": found,
            }
        )
    with_plan = {p.pupil_id for p in key.patterns}
    unplanned = {
        name: sorted(p for p, s in by_pupil.items() if s.pattern and p not in with_plan)
        for name, by_pupil in summaries.items()
    }
    return {"planned": rows, "unplanned": unplanned}


def _disagreements(
    systems: dict[str, dict[Id, Marked]],
    run_names: list[str],
    results: Results,
    key: dict[Id, KeyEntry],
    planned: dict[Id, list[str]],
) -> list[dict]:
    rows = []
    checks = {(a.pupil_id, a.question_id): a for a in results.answers}
    for i, entry in key.items():
        said = {name: answers[i] for name, answers in systems.items()}
        differs = []
        if any(m.marks != entry.expected_marks for m in said.values()):
            differs.append("marks")
        if len({said[name].marks for name in run_names}) > 1:
            differs.append("runs")
        if entry.theme is not None and any(m.theme != entry.theme for m in said.values()):
            differs.append("theme")
        if entry.error_line is not None and any(m.error_line != entry.error_line for m in said.values()):
            differs.append("error line")
        want = [normalise_line(x) for x in planned[i]]
        read = {
            name: m.transcription
            for name, m in said.items()
            if [normalise_line(x) for x in m.transcription] != want
        }
        if read:
            differs.append("reading")
        if not differs:
            continue
        check = checks[i]
        rows.append(
            {
                "pupil_id": i[0],
                "question_id": i[1],
                "planned_marks": entry.expected_marks,
                "accepted_marks": entry.accepted_marks,
                "marks": {name: m.marks for name, m in said.items()},
                "planned_theme": entry.theme,
                "themes": {name: m.theme for name, m in said.items()},
                "planned_error_line": entry.error_line,
                "error_lines": {name: m.error_line for name, m in said.items()},
                "differs": differs,
                "check": check.flag.reason if check.flag else "sample" if check.sample else None,
                "lines": planned[i],
                "read": read,
            }
        )
    return rows


def evaluate(
    key: AnswerKey,
    answers: list[PupilAnswer],
    runs: list[dict[str, MarkedPaper]],
    results: Results,
) -> dict:
    entries = {(e.pupil_id, e.question_id): e for e in key.entries}
    planned = {(a.pupil_id, a.question_id): a.lines for a in answers}
    questions = {q.id: q for q in results.assignment.questions}
    final = {(a.pupil_id, a.question_id): a for a in results.answers}
    if set(final) != set(entries) or set(planned) != set(entries):
        raise ValueError("The key, the planned answers and the results do not cover the same answers")
    # A paper that goes back to the pupil has no marks to measure.
    back = {p.pupil.id for p in results.pupils if p.hand_back}
    if back:
        entries = {i: e for i, e in entries.items() if i[0] not in back}
        planned = {i: lines for i, lines in planned.items() if i[0] not in back}
        final = {i: a for i, a in final.items() if i[0] not in back}
        answers = [a for a in answers if a.pupil_id not in back]
        runs = [{p: paper for p, paper in run.items() if p not in back} for run in runs]
        results = results.model_copy(
            update={
                "pupils": [p for p in results.pupils if p.pupil.id not in back],
                "answers": list(final.values()),
            }
        )
        key = key.model_copy(update={"patterns": [p for p in key.patterns if p.pupil_id not in back]})

    systems: dict[str, dict[Id, Marked]] = {}
    summaries: dict[str, dict[str, Summary]] = {}
    for number, run in enumerate(runs, 1):
        name = f"run_{number}"
        summaries[name] = {p: paper.summary for p, paper in run.items()}
        systems[name] = {
            (p, a.question_id): Marked(
                a.marks, a.transcription, a.theme, a.error_line, a.went_well, a.what_changed, a.hint
            )
            for p, paper in run.items()
            for a in paper.answers
        }
        if set(systems[name]) != set(entries):
            raise ValueError(f"Run {number} does not cover the same answers as the key")
    run_names = list(systems)
    systems["final"] = {
        i: Marked(
            a.suggested_marks,
            a.transcription,
            a.theme,
            a.error_line,
            a.feedback.went_well,
            a.feedback.what_changed,
            a.feedback.hint,
        )
        for i, a in final.items()
    }
    summaries["final"] = {p.pupil.id: p.summary for p in results.pupils}

    report = {
        "note": LIMITS,
        "model": results.meta.model,
        "answers": len(entries),
        "handed_back": sorted(back),
        "smudged_answers": sum(a.smudge_line is not None for a in answers),
        "systems": {
            name: _measure(marked, entries, planned, list(questions))
            | {"leaks": _find_leaks(marked, summaries[name], questions, planned)}
            for name, marked in systems.items()
        },
        "between_runs": _between_runs(systems, run_names),
        "flags": _flags(results, entries),
        "patterns": _patterns(key, summaries),
        "long": _long(entries, runs, results, questions),
        "disagreements": _disagreements(systems, run_names, results, entries, planned),
    }
    return json.loads(json.dumps(report))


# Markdown


def _label(name: str) -> str:
    return name.replace("_", " ").capitalize()


def _percent(share: dict) -> str:
    if share["share"] is None:
        return "none to check"
    return f"{share['share']:.1%} ({share['count']}/{share['total']})"


def _cell(value: object) -> str:
    return " ".join(str("-" if value is None else value).split()).replace("|", "\\|")


def _table(head: list[str], rows: list[list[object]]) -> list[str]:
    if not rows:
        return ["None.", ""]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    lines += ["| " + " | ".join(_cell(v) for v in row) + " |" for row in rows]
    return [*lines, ""]


def _render_long(long: dict) -> list[str]:
    systems = long["systems"]
    out = [f"## The long written answer ({long['answers']} answers)", ""]
    rows = [
        ("Mark, exact", "exact"),
        ("Mark, exact or accepted", "exact_or_accepted"),
        ("Mark, within one", "within_one"),
        ("Scheme points right", "points"),
    ]
    out += _table(
        ["Measure", *map(_label, systems), "Runs agree"],
        [
            [
                title,
                *(_percent(s[k]) for s in systems.values()),
                _percent(long["between_runs"]["marks" if k == "exact" else "points"])
                if k in ("exact", "points")
                else "",
            ]
            for title, k in rows
        ]
        + [
            [
                "Mean difference (more than 0: too generous)",
                *(f"{s['mean_difference']:+.2f}" for s in systems.values()),
                "",
            ]
        ],
    )
    codes = list(next(iter(systems.values()))["by_point"])
    out += ["Each cell: points given that the key does not give, and points missed.", ""]
    out += _table(
        ["Scheme point", *map(_label, systems)],
        [
            [
                c,
                *(
                    f"{s['by_point'][c]['extra']} extra, {s['by_point'][c]['missed']} missed"
                    for s in systems.values()
                ),
            ]
            for c in codes
        ],
    )
    rule = (
        "The teacher checks every long answer" if long["teacher_checks_all"] else "The flags stay as they are"
    )
    out += [
        f"Wrong marks with no flag: {', '.join(long['wrong_with_no_flag']) or 'none'}. "
        f"The rule, fixed before the runs: more than one means that the teacher checks all. {rule}.",
        "",
    ]
    return out


def render_markdown(report: dict) -> str:
    systems = report["systems"]
    names = list(systems)
    labels = [_label(n) for n in names]
    out = [
        "# Evaluation report",
        "",
        f"**Limit:** {report['note']}",
        "",
        f"Model: {report['model']}. Answers: {report['answers']}. "
        f"Answers with a planned smudge: {report['smudged_answers']}. "
        f"Papers handed back, and not measured here: {', '.join(report['handed_back']) or 'none'}. "
        '"Final" means the suggested marks before the teacher decides anything.',
        "",
        "## Agreement with the answer key",
        "",
    ]
    measures = [
        ("Mark, exact", lambda s: _percent(s["marks"]["exact"])),
        ("Mark, exact or accepted", lambda s: _percent(s["marks"]["exact_or_accepted"])),
        (
            "Mean difference in total marks per pupil",
            lambda s: f"{s['marks']['mean_absolute_total_difference']:.2f}",
        ),
        ("Theme, where a mistake is planned", lambda s: _percent(s["theme"])),
        ("Line where the mistake starts", lambda s: _percent(s["error_line"])),
        ("Answers read exactly", lambda s: _percent(s["transcription"]["answers"])),
        ("Lines read exactly", lambda s: _percent(s["transcription"]["lines"])),
        ("Suspected answer leaks", lambda s: len(s["leaks"])),
    ]
    out += _table(["Measure", *labels], [[title, *(f(systems[n]) for n in names)] for title, f in measures])
    out += ["## Marks by question", "", "Each cell: exact, exact or accepted, mean difference.", ""]
    out += _table(
        ["Question", *labels],
        [
            [
                qid,
                *(
                    f"{q['exact']['share']:.0%}, {q['exact_or_accepted']['share']:.0%}, "
                    f"{q['mean_absolute_difference']:.2f}"
                    for q in (systems[n]["by_question"][qid] for n in names)
                ),
            ]
            for qid in systems[names[0]]["by_question"]
        ],
    )
    out += ["## Agreement between the runs", ""]
    out += _table(
        ["Runs", "Marks", "Theme", "Error line", "Reading"],
        [
            [
                " and ".join(_label(n) for n in pair["runs"]),
                *(_percent(pair[k]) for k in ("marks", "theme", "error_line", "transcription")),
            ]
            for pair in report["between_runs"]
        ],
    )
    if long := report["long"]:
        out += _render_long(long)
    flags = report["flags"]
    out += [
        "## Flags and the teacher's workload",
        "",
        f"- Planned flags caught: {_percent(flags['planned_caught'])}",
        f"- Planned flags caught for the planned reason: {_percent(flags['planned_same_reason'])}",
        f"- Extra flags: {len(flags['extra'])}",
        f"- Workload (flagged and sample): {_percent(flags['workload'])}. "
        f"The app adds {flags['extra_sample']} more if the teacher changes a sample mark.",
        f"- Wrong suggested marks: {flags['wrong_marks']}. "
        f"Not in the flags or the sample: {len(flags['wrong_marks_not_checked'])}",
        "",
        "### Planned and extra flags",
        "",
    ]
    out += _table(
        ["Pupil", "Question", "Planned", "Raised"],
        [
            [f["pupil_id"], f["question_id"], f["planned"], f["raised"]]
            for f in flags["planned"] + flags["extra"]
        ],
    )
    out += ["### Wrong marks that the teacher does not check", ""]
    out += _table(
        ["Pupil", "Question", "Planned mark", "Suggested mark"],
        [
            [w["pupil_id"], w["question_id"], w["planned"], w["suggested"]]
            for w in flags["wrong_marks_not_checked"]
        ],
    )
    out += [
        "## Suspected answer leaks",
        "",
        "A code rule finds these. A person must read each one.",
        "",
    ]
    out += _table(
        ["System", "Pupil", "Question", "Field", "Correct answer", "Text"],
        [
            [_label(n), x["pupil_id"], x["question_id"], x["field"], x["answer"], x["text"]]
            for n in names
            for x in systems[n]["leaks"]
        ],
    )
    out += ["## Learning patterns", ""]
    for row in report["patterns"]["planned"]:
        out += [
            f"### {row['pupil_id']}",
            "",
            f"Planned ({', '.join(row['planned_question_ids'])}): {row['planned_text']}",
            "",
        ]
        out += _table(
            ["System", "Marker's pattern", "Evidence", "Shared", "Overlap"],
            [
                [
                    _label(n),
                    f["text"],
                    ", ".join(f["question_ids"]),
                    ", ".join(f["shared"]),
                    None if f["overlap"] is None else f"{f['overlap']:.0%}",
                ]
                for n, f in row["found"].items()
            ],
        )
    out += ["Pupils with a pattern that was not planned:", ""]
    out += [f"- {_label(n)}: {', '.join(p) or 'none'}" for n, p in report["patterns"]["unplanned"].items()]
    out += ["", "## Every disagreement", ""]

    def mistake(theme: str | None, line: int | None) -> str:
        return f"{theme or '-'} @ {line or '-'}"

    out += _table(
        [
            "Pupil",
            "Question",
            "Planned mark",
            *(f"{x} mark" for x in labels),
            "Differs",
            "Planned theme @ line",
            *(f"{x} theme @ line" for x in labels),
            "Teacher check",
            "Pupil's lines",
            "Lines read differently",
        ],
        [
            [
                d["pupil_id"],
                d["question_id"],
                str(d["planned_marks"])
                + (f" (accepts {', '.join(map(str, d['accepted_marks']))})" if d["accepted_marks"] else ""),
                *(d["marks"][n] for n in names),
                ", ".join(d["differs"]),
                mistake(d["planned_theme"], d["planned_error_line"]),
                *(mistake(d["themes"][n], d["error_lines"][n]) for n in names),
                d["check"],
                " / ".join(d["lines"]) or "(blank)",
                "; ".join(f"{_label(n)}: {' / '.join(x) or '(blank)'}" for n, x in d["read"].items()) or None,
            ]
            for d in report["disagreements"]
        ],
    )
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Measure the marks against the answer key.")
    for name in ("key", "answers", "runs-dir", "results", "out-md", "out-json"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args(argv)
    report = evaluate(
        AnswerKey.model_validate_json(args.key.read_text()),
        TypeAdapter(list[PupilAnswer]).validate_json(args.answers.read_text()),
        load_runs(args.runs_dir),
        Results.model_validate_json(args.results.read_text()),
    )
    for path, text in [(args.out_md, render_markdown(report)), (args.out_json, json.dumps(report, indent=1))]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n")
    print(f"Wrote {args.out_md} and {args.out_json}")


if __name__ == "__main__":
    main()
