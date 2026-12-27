"""Shared data contracts. Every part of the pipeline reads and writes these models.

Files:
  data/assignment.json          Assignment
  data/class/pupils.json        list[Pupil]
  data/class/answers.json       list[PupilAnswer]   what each pupil writes on the page
  data/class/writers.json       list[Writer]        how each pupil's handwriting looks. Not for the marker.
  data/class/key.json           AnswerKey           planned mistakes. The marker must never see this file.
  data/pages/<pupil>-<n>.png    full worksheet pages, the marker's only view of the pupil's work
  data/pages/boxes.json         list[AnswerBox]     where each answer and line sits on its page
  data/runs/run-<n>/<pupil>.json  MarkedPaper       one marking run for one pupil
  web/public/data/results.json  Results             everything the app shows
  web/public/data/crops/        one image for each answer

The science homework uses the same pupils and handwriting:
  data/science/assignment.json, answers.json, key.json, tidiness.json    as for maths
  data/science/pages/, data/science/runs/           as for maths
  web/public/data/science.json, science/            as results.json and crops/

The hard test uses the same homework, but other pupils and answers:
  data/hard/pupils.json, writers.json, answers.json, key.json    as for the class
  data/hard/cases.json          list[HardCase]      what makes each answer hard. Not for the marker.
  data/hard/pages/, data/hard/runs/                 as for the class
  web/public/data/hard-test.json  HardTest          everything the app shows about the hard test
  web/public/data/hard/         the answer images that the hard test shows

The test of the verifier uses the pages of the hard test:
  data/verify/planted.json      list[PlantedMark]   wrong marks that code puts into run 2
  data/verify/checks/<set>/     CheckedPaper        one file for each paper, in 'real' and 'planted'
  data/verify/settled.json      list[Settlement]
  web/public/data/verify.json   VerifyTest          the results and the "Catch the AI" exercise

The profile across both subjects:
  data/profile/records.json     list[ProfileRecord] which homeworks each code joins. Not for the AI.
  data/profile/runs/run-<n>/    Profile             one file for each record
  data/profile/checks.json      list[ClaimCheck]    a separate check of the claims, for the report
  web/public/data/profile.json  Profiles            the claims that the app shows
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
    IDEA = "idea"
    NO_REASON = "no_reason"
    MISSING_IDEA = "missing_idea"
    FORMULA = "formula"
    UNIT = "unit"
    HALF_ANSWER = "half_answer"  # This one and the next four are for the ten subjects.
    VAGUE = "vague"
    SWAP = "swap"
    VERB_FORM = "verb_form"
    LANGUAGE = "language"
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
    pencil: bool = Field(False, description="Faint pencil in place of ink")
    photo: bool = Field(False, description="A crooked phone photo in place of a flat scan")


class PupilAnswer(Model):
    pupil_id: str
    question_id: str
    lines: list[str] = Field(description="Lines of handwriting. Empty means the pupil left it blank.")
    smudge_line: int | None = Field(None, description="1-based line that the page renderer partly covers")
    crossed_out: list[int] = Field(
        default_factory=list, description="1-based lines that the pupil wrote and then struck through"
    )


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
    expected_flag: FlagReason | None = None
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
    """The AI looks at a paper before marking. Only the writing counts, not the maths."""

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


class HardKind(StrEnum):
    """What makes an answer hard, apart from the handwriting."""

    TWO_MISTAKES = "two_mistakes"
    CROSSED_OUT = "crossed_out"
    INSTRUCTION = "instruction"
    BORDERLINE = "borderline"
    FAINT_PENCIL = "faint_pencil"
    PHONE_PHOTO = "phone_photo"


class HardCase(Model):
    """One answer in the hard test. It has a level, or a kind, but not both."""

    pupil_id: str
    question_id: str
    script: str = Field(description="Answers with the same script and question have the same words")
    level: int | None = Field(None, ge=1, le=5, description="For the legibility test: Writer.legibility")
    kind: HardKind | None = None
    note: str | None = Field(None, description="For a reader: what is hard here, in one short sentence")

    @model_validator(mode="after")
    def level_or_kind(self) -> HardCase:
        if (self.level is None) == (self.kind is None):
            raise ValueError("a hard case has a level or a kind, but not both")
        return self


class Outcome(StrEnum):
    RIGHT = "right"  # A fair mark, with no flag.
    FLAGGED = "flagged"  # The teacher checks it, so a wrong mark cannot reach the pupil unseen.
    MISSED = "missed"  # A wrong mark and no flag. This is the harmful case.
    RETURNED = "returned"  # The pupil writes the paper again, so no mark reaches the pupil.


class HardAnswer(Model):
    pupil_id: str
    question_id: str
    group: str = Field(description="HardGroup.code")
    lines: list[str] = Field(description="What the pupil wrote")
    crossed_out: list[int] = Field(default_factory=list)
    fair_marks: list[int] = Field(description="The planned mark first, then other marks that are also fair")
    run_marks: list[int]
    suggested_marks: int
    flag: Flag | None = None
    outcome: Outcome
    read_lines: list[str] = Field(description="What the AI read in run 1")
    read_exactly: bool
    note: str | None = None
    crop: str | None = Field(None, description="Path under web/public/data, or null if there is no image")


class HardGroup(Model):
    code: str = Field(description="'level-1' to 'level-5', or a HardKind")
    name: str
    text: str = Field(description="One short sentence for a reader")
    total: int
    right: int
    flagged: int
    missed: int
    returned: int = 0
    flagged_wrong: int = Field(description="Flagged answers whose suggested mark is not fair")
    one_run_missed: int = Field(description="Wrong marks if only run 1 existed and no flag did")
    read_exactly: int
    examples: list[str] = Field(description="'<pupil>-<question>' of answers to show as images")


class HardTest(Model):
    model: str
    runs: int
    source: str = Field(description="'fixture' or 'claude'")
    levels: list[HardGroup]
    kinds: list[HardGroup]
    answers: list[HardAnswer]


# The verifier


class ProposedMark(Model):
    """What the verifier sees of a marker's work. It leaves out the feedback for the pupil."""

    question_id: str
    transcription: list[str]
    readable: bool
    unreadable_note: str | None = None
    marks: int
    awarded: list[str]
    method_in_scheme: bool
    method_note: str | None = None
    theme: Theme | None = None
    error_line: int | None = None
    what_changed: str | None = None


class PlantKind(StrEnum):
    READS_EXPECTED = "reads_expected"
    TOO_HIGH = "too_high"
    TOO_LOW = "too_low"
    MISREADS = "misreads"


class PlantedMark(Model):
    pupil_id: str
    kind: PlantKind
    mark: ProposedMark


class Verdict(StrEnum):
    STANDS = "stands"
    WRONG = "wrong"
    CANNOT_TELL = "cannot_tell"


class MarkCheck(Model):
    question_id: str
    read: list[str] = Field(description="What the verifier read before it saw the marks")
    verdict: Verdict
    marks: int | None = Field(
        None, description="The mark that the verifier would give. Null if it cannot tell."
    )
    reason: str = Field(description="One or two sentences that name the line and the scheme point")


class CheckedPaper(Model):
    pupil_id: str
    model: str
    checks: list[MarkCheck]


class Choice(StrEnum):
    MARKER = "marker"
    VERIFIER = "verifier"
    CANNOT_TELL = "cannot_tell"


class Settlement(Model):
    set: str = Field(description="'real' or 'planted'")
    pupil_id: str
    question_id: str
    model: str
    choice: Choice
    reason: str


class PlantResult(Model):
    kind: PlantKind
    name: str
    text: str = Field(description="One short sentence for a reader")
    planted: int
    found: int = Field(description="The verifier disputes the mark, or cannot tell")
    sent: int = Field(description="Still goes to the teacher after the settler")


class VerifyDesign(Model):
    """One way to check the marks of run 1 on the hard test, without the papers that go back."""

    name: str
    marked: int
    missed: int
    sent: int = Field(description="Answers that the teacher checks")
    sent_right: int = Field(description="Of these, the marks that were right")


class CatchItem(Model):
    """One marked answer in the exercise "Catch the AI"."""

    pupil_id: str
    question_id: str
    crop: str = Field(description="Path under web/public/data")
    lines: list[str] = Field(description="What the pupil wrote")
    read_lines: list[str] = Field(description="What the marker read")
    marks: int
    awarded: list[str]
    comment: str | None = Field(None, description="The marker's note about the mistake")
    fair_marks: list[int]
    planted: PlantKind | None = Field(None, description="Set if code planted this mark")
    verdict: Verdict
    verifier_reason: str


class VerifyTest(Model):
    model: str
    plants: list[PlantResult]
    designs: list[VerifyDesign]
    real_misses: int = Field(description="Wrong marks of the two runs with no flag of their own")
    real_found: int
    right_marks: int = Field(description="Right marks of run 1 with no flag, without the papers that go back")
    right_disputed: int
    in_use: bool = Field(description="Whether the results meet the rule for the app")
    items: list[CatchItem]


# The profile across subjects


class Subject(StrEnum):
    MATHS = "maths"
    SCIENCE = "science"


class Cited(Model):
    subject: Subject
    question_id: str
    note: str = Field(description="What the pupil did in this answer")


class CheckedAnswer(Cited):
    shows: bool = Field(description="Whether the lines of this answer show the mistake")


class ClaimWords(Model):
    """What the AI writes for one claim. Code picked the mistake and the answers."""

    mistake: Theme
    title: str
    text: str = Field(description="For the teacher only. About the work, not about the person.")
    evidence: list[CheckedAnswer]
    against: list[Cited]
    try_next: str = Field(description="One small thing that a teacher of either subject can do or ask")


class WrittenProfile(Model):
    """The words for one record."""

    record: str = Field(description="The code of the record")
    model: str
    claims: list[ClaimWords]


class ProfileRecord(Model):
    """Which homeworks a record joins. A mixed record joins two pupils, for comparison."""

    code: str
    maths: str = Field(description="A pupil id")
    science: str = Field(description="A pupil id")

    @property
    def mixed(self) -> bool:
        return self.maths != self.science


class Claim(Model):
    mistake: Theme
    title: str
    text: str
    evidence: list[Cited] = Field(description="Code chose these answers, and the AI saw the mistake in each")
    against: list[Cited] = Field(description="Classmates made this mistake here, and the pupil did not")
    expected: dict[Subject, float] = Field(
        description="How many of these mistakes the class makes, for a pupil with as many other mistakes"
    )
    try_next: str


class PupilProfile(Model):
    pupil_id: str
    claims: list[Claim]


class ProfileTest(Model):
    """The same rule on the maths of each pupil with the science of every other pupil. Code only."""

    mixed: int
    mixed_with_claim: int
    real: int
    real_with_claim: int


class Profiles(Model):
    model: str
    profiles: list[PupilProfile]
    no_profile: list[str] = Field(description="Pupils with a paper that has no marks")
    limit: float = Field(description="A claim needs a higher score than this. See class_rule.py.")
    test: ProfileTest


class CitedCheck(Model):
    subject: Subject
    question_id: str
    shows: bool = Field(description="Whether what the pupil wrote shows what the claim says")
    reason: str


class ClaimCheck(Model):
    """What a separate Claude agent says about one claim. It sees what the pupil wrote, not the marks."""

    record: str
    claim: int = Field(description="The place of the claim in the record, from 0")
    evidence: list[CitedCheck]
    general: bool = Field(description="Whether the claim would fit almost any pupil who lost marks")
    reason: str
