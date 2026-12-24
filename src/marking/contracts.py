"""Shared data contracts. Every part of the pipeline reads and writes these models.

Files:
  data/assignment.json          Assignment
  data/class/pupils.json        list[Pupil]
  data/class/answers.json       list[PupilAnswer]   what each pupil writes on the page
  data/class/key.json           AnswerKey           planned mistakes. The marker must never see this file.
  data/pages/<pupil>-<n>.png    full worksheet pages, the marker's only view of the pupil's work
  data/pages/boxes.json         list[AnswerBox]     where each answer and line sits on its page
  data/runs/run-<n>/<pupil>.json  MarkedPaper       one marking run for one pupil
  web/public/data/results.json  Results             everything the app shows
  web/public/data/crops/        one image for each answer
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Theme(StrEnum):
    """The kind of mistake. The answer key and the marker use the same codes."""

    SIGN = "sign"
    SLIP = "slip"
    RATIO_PARTS = "ratio_parts"
    ADDITIVE = "additive"
    STOPPED_EARLY = "stopped_early"
    ANGLE_FACT = "angle_fact"
    BLANK = "blank"
    ORDER = "order"
    UNLIKE_TERMS = "unlike_terms"
    NO_WORKING = "no_working"
    OTHER = "other"


class FlagReason(StrEnum):
    RUNS_DISAGREE = "runs_disagree"
    UNREADABLE = "unreadable"
    METHOD_NOT_IN_SCHEME = "method_not_in_scheme"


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
    font: str = Field(description="caveat, patrick-hand or kalam")


class PupilAnswer(Model):
    pupil_id: str
    question_id: str
    lines: list[str] = Field(description="Lines of handwriting. Empty means the pupil left it blank.")
    smudge_line: int | None = Field(None, description="1-based line that the page renderer partly covers")


class KeyEntry(Model):
    pupil_id: str
    question_id: str
    expected_marks: int
    theme: Theme | None = None
    error_line: int | None = Field(None, description="1-based line where the mistake starts")
    expected_flag: FlagReason | None = None
    accepted_marks: list[int] = Field(
        default_factory=list,
        description="Other marks that a fair marker could give. Used for borderline cases.",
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


class MarkedAnswer(Model):
    question_id: str
    transcription: list[str] = Field(description="Each handwritten line, in order. Empty if blank.")
    readable: bool
    unreadable_note: str | None = None
    marks: int
    awarded: list[str] = Field(description="Codes of the scheme points awarded")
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
    flag: Flag | None = None
    sample: bool = Field(False, description="In the random sample")
    extra_sample: bool = Field(False, description="Added when the teacher changes a sample mark")
    transcription: list[str]
    theme: Theme | None = None
    error_line: int | None = None
    feedback: Feedback
    crop: str | None = Field(None, description="Path under web/public/data, or null if there is no image")
    line_boxes: list[Box] = Field(default_factory=list)


class PupilResult(Model):
    pupil: Pupil
    summary: Summary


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
