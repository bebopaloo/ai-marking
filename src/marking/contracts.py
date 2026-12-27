"""Shared data contracts. Every part of the pipeline reads and writes these models.

A homework has a name such as `french-2`. Its files:
  data/drafts/<name>.json          the questions, and the right and wrong answers that a writer made
  data/<name>/assignment.json      Assignment
  data/<name>/answers.json         list[PupilAnswer]   what each pupil writes on the page
  data/<name>/key.json             AnswerKey           planned mistakes. The marker never sees it.
  data/<name>/pages/               the page images, and boxes.json with the place of each answer
  data/<name>/tidiness/<pupil>.json   Tidiness         the decision before the marking
  data/<name>/runs/run-1/<pupil>.json  MarkedPaper
  web/public/data/<name>.json      Results             what the app shows, with one image for each answer
"""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, model_validator

ROOT = Path(__file__).resolve().parents[2]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Theme(StrEnum):
    """The kind of mistake. The answer key and the marker use the same codes."""

    SLIP = "slip"
    SWAP = "swap"
    NO_REASON = "no_reason"
    HALF_ANSWER = "half_answer"
    VAGUE = "vague"
    BLANK = "blank"
    IDEA = "idea"
    SIGN = "sign"
    VERB_FORM = "verb_form"
    LANGUAGE = "language"
    NO_WORKING = "no_working"
    UNIT = "unit"
    OTHER = "other"


class FlagReason(StrEnum):
    RUNS_DISAGREE = "runs_disagree"
    UNREADABLE = "unreadable"
    METHOD_NOT_IN_SCHEME = "method_not_in_scheme"


LONG_MARKS = 5  # A question with this many marks or more is a long written answer.


class SchemePoint(Model):
    code: str = Field(description="For example M1 for a method mark or A1 for an accuracy mark")
    marks: int = 1
    text: str


class Practice(Model):
    """A similar question. Code checks the pupil's answer, so the accepted answers are fixed."""

    text: str
    accepted: list[str]


class OakSource(Model):
    unit: str
    url: str


class Question(Model):
    id: str
    number: int
    title: str
    text: str
    topic: str
    marks: int
    answer: str
    worked: list[str]
    scheme: list[SchemePoint]
    practice: Practice
    oak: OakSource | None = None

    @model_validator(mode="after")
    def scheme_adds_up(self) -> Question:
        if sum(p.marks for p in self.scheme) != self.marks:
            raise ValueError(f"{self.id}: scheme points do not add up to {self.marks}")
        return self


class Assignment(Model):
    id: str
    title: str
    class_name: str
    teacher: str
    credit: str
    questions: list[Question]


class Pupil(Model):
    id: str
    name: str


class Writer(Model):
    """How one pupil's pages look. The pages show it, so the marker sees the effect but not this record."""

    pupil_id: str
    hand: str = Field(description="The same text always gives the same handwriting")
    legibility: float = Field(2, ge=1, le=5, description="1 is very neat and 5 is very messy")
    day: str | None = Field(None, description="Another day changes the same handwriting a little")


class PupilAnswer(Model):
    pupil_id: str
    question_id: str
    lines: list[str] = Field(description="Lines of handwriting. Empty means the pupil left it blank.")


class KeyEntry(Model):
    pupil_id: str
    question_id: str
    expected_marks: int
    theme: Theme | None = None
    second: Theme | None = Field(
        None, exclude_if=lambda v: v is None, description="Another kind of mistake in the same answer"
    )
    habit: str | None = Field(
        None, exclude_if=lambda v: v is None, description="Our own name for a mistake that the list lacks"
    )
    error_line: int | None = Field(None, description="1-based line where the mistake starts")
    accepted_marks: list[int] = Field(
        default_factory=list,
        description="Other marks that a fair marker could give. Used for borderline cases.",
    )
    expected_points: list[str] | None = Field(
        None, exclude_if=lambda v: v is None, description="Scheme points that a long answer earns"
    )


class PlannedPattern(Model):
    pupil_id: str
    text: str
    question_ids: list[str]


class AnswerKey(Model):
    entries: list[KeyEntry]
    patterns: list[PlannedPattern]


class Box(Model):
    x: float
    y: float
    w: float
    h: float


class AnswerBox(Model):
    """Pixel positions on the page. Line boxes are relative to the answer box, as fractions from 0 to 1."""

    pupil_id: str
    question_id: str
    page: int
    box: Box
    lines: list[Box]


class Evidence(Model):
    code: str = Field(description="An awarded scheme point")
    line: int = Field(description="1-based line of the transcription where the pupil shows it")


class MarkedAnswer(Model):
    question_id: str
    transcription: list[str] = Field(description="Each handwritten line, in order. Empty if blank.")
    readable: bool
    unreadable_note: str | None = None
    marks: int
    awarded: list[str] = Field(description="Codes of the scheme points awarded")
    evidence: list[Evidence] = Field(
        default_factory=list,
        exclude_if=lambda v: not v,
        description="For a long written answer: where each awarded point is",
    )
    method_in_scheme: bool
    method_note: str | None = None
    theme: Theme | None = None
    error_line: int | None = Field(
        None, description="1-based line of the transcription where the mistake starts"
    )
    went_well: str | None = None
    what_changed: str | None = None
    hint: str | None = None


class Pattern(Model):
    text: str
    question_ids: list[str]


class Summary(Model):
    did_well: str
    work_on: str
    pattern: Pattern | None = Field(None, description="For the teacher only")


class MarkedPaper(Model):
    pupil_id: str
    run: int
    model: str
    answers: list[MarkedAnswer]
    summary: Summary


class Feedback(Model):
    went_well: str | None = None
    what_changed: str | None = None
    hint: str | None = None


class Flag(Model):
    reason: FlagReason
    detail: str


class ResultAnswer(Model):
    pupil_id: str
    question_id: str
    run_marks: list[int]
    suggested_marks: int
    run_awarded: list[list[str]] = Field(
        default_factory=list, description="The scheme points that each run awards"
    )
    evidence: list[Evidence] = Field(default_factory=list, description="From run 1, for a long answer")
    flag: Flag | None = None
    sample: bool = Field(False, description="In the random sample")
    extra_sample: bool = Field(False, description="Added when the teacher changes a sample mark")
    transcription: list[str]
    theme: Theme | None = None
    error_line: int | None = None
    feedback: Feedback
    crop: str | None = Field(None, description="Path under web/public/data, or null if there is no image")
    line_boxes: list[Box] = Field(default_factory=list)


class TidinessLevel(StrEnum):
    READABLE = "readable"
    MESSY = "messy"  # The AI marks it, and asks the teacher about the unclear places.
    VERY_MESSY = "very_messy"  # The pupil writes it again.


class Tidiness(Model):
    """The AI looks at a paper before marking. Only the writing counts, not the answers."""

    pupil_id: str
    model: str
    level: TidinessLevel
    reason: str = Field(description="One sentence for the teacher")


class HandBack(Model):
    """The writing is too messy to mark, so the AI suggests that the pupil writes the paper again."""

    reason: str


class PupilResult(Model):
    pupil: Pupil
    summary: Summary
    hand_back: HandBack | None = Field(None, description="Set when the AI suggests that the pupil rewrites")


class TidyExample(Model):
    """A tidy answer for a pupil to copy the layout of. Its question is not in the homework."""

    question: str
    lines: list[str]
    tips: list[str]
    image: str | None = Field(None, description="Path under web/public/data, or null if there is no image")


class ThemeInfo(Model):
    code: Theme
    name: str
    plan: str


class ResultsMeta(Model):
    model: str
    runs: int
    source: str = Field(description="'fixture' or 'claude'")


class Results(Model):
    assignment: Assignment
    themes: list[ThemeInfo]
    pupils: list[PupilResult]
    answers: list[ResultAnswer]
    meta: ResultsMeta
    tidy_example: TidyExample | None = None


# The hard test


# The verifier


# The profile across subjects
