// Mirrors src/marking/contracts.py. Change both files together.
import type { TenHomework, TenSubject } from './route';

export type Theme = 'sign' | 'slip' | 'ratio_parts' | 'additive' | 'stopped_early' | 'angle_fact' | 'blank' | 'order' | 'unlike_terms' | 'no_working' | 'idea' | 'no_reason' | 'missing_idea' | 'formula' | 'unit' | 'other'
  | 'half_answer' | 'vague' | 'swap' | 'verb_form' | 'language';
export type FlagReason = 'runs_disagree' | 'unreadable' | 'method_not_in_scheme';
export interface Question {
  id: string; number: number; title: string; text: string; topic: string; marks: number; answer: string; worked: string[];
  scheme: { code: string; marks: number; text: string }[];
  practice: { text: string; accepted: string[] };
  oak: { unit: string; url: string } | null;
}
export interface Assignment { id: string; title: string; class_name: string; teacher: string; credit: string; questions: Question[] }
export interface Pupil { id: string; name: string }
export interface Feedback { went_well: string | null; what_changed: string | null; hint: string | null }
export interface Box { x: number; y: number; w: number; h: number }
export interface ResultAnswer {
  pupil_id: string; question_id: string; run_marks: number[]; suggested_marks: number;
  flag: { reason: FlagReason; detail: string } | null; sample: boolean; extra_sample: boolean;
  transcription: string[]; theme: Theme | null; error_line: number | null; feedback: Feedback; crop: string | null; line_boxes: Box[];
  run_awarded?: string[][]; evidence?: { code: string; line: number }[];
}
export interface Summary { did_well: string; work_on: string; pattern: { text: string; question_ids: string[] } | null }
export interface HandBack { reason: string }
export interface PupilResult { pupil: Pupil; summary: Summary; hand_back?: HandBack | null }
export interface TidyExample { question: string; lines: string[]; tips: string[]; image: string | null }
export interface Results {
  assignment: Assignment; themes: { code: Theme; name: string; plan: string }[]; pupils: PupilResult[]; answers: ResultAnswer[];
  meta: { model: string; runs: number; source: string };
  tidy_example?: TidyExample | null;
}

// The hard test. Outcome: "missed" is a wrong mark with no flag.
export type HardKind = 'two_mistakes' | 'crossed_out' | 'instruction' | 'borderline' | 'faint_pencil' | 'phone_photo';
export type Outcome = 'right' | 'flagged' | 'missed' | 'returned';
export interface HardAnswer {
  pupil_id: string; question_id: string; group: string; lines: string[]; crossed_out: number[]; fair_marks: number[]; run_marks: number[];
  suggested_marks: number; flag: ResultAnswer['flag']; outcome: Outcome; read_lines: string[]; read_exactly: boolean; note: string | null; crop: string | null;
}
export interface HardGroup {
  code: string; name: string; text: string; total: number; right: number; flagged: number; missed: number; returned: number;
  flagged_wrong: number; one_run_missed: number; read_exactly: number; examples: string[];
}
export interface HardTest { model: string; runs: number; source: string; levels: HardGroup[]; kinds: HardGroup[]; answers: HardAnswer[] }

// The test of the second AI, which checks the marks, and the exercise "Catch the AI".
export type Verdict = 'stands' | 'wrong' | 'cannot_tell';
export type PlantKind = 'reads_expected' | 'too_high' | 'too_low' | 'misreads';
export interface CatchItem {
  pupil_id: string; question_id: string; crop: string; lines: string[]; read_lines: string[]; marks: number; awarded: string[];
  comment: string | null; fair_marks: number[]; planted: PlantKind | null; verdict: Verdict; verifier_reason: string;
}
export interface VerifyTest {
  model: string; plants: { kind: PlantKind; name: string; text: string; planted: number; found: number; sent: number }[];
  designs: { name: string; marked: number; missed: number; sent: number; sent_right: number }[];
  real_misses: number; real_found: number; right_marks: number; right_disputed: number; in_use: boolean; items: CatchItem[];
}

// The profile across both subjects. Only the teacher sees it.
export type SubjectName = 'maths' | 'science';
export interface Cited { subject: SubjectName; question_id: string; note: string }
export interface Claim {
  mistake: Theme; title: string; text: string; evidence: Cited[]; against: Cited[]; expected: Record<SubjectName, number>; try_next: string;
}
export interface Profiles {
  model: string; profiles: { pupil_id: string; claims: Claim[] }[]; no_profile: string[]; limit: number;
  test: { mixed: number; mixed_with_claim: number; real: number; real_with_claim: number };
}

// Ten subjects, and the habits that repeat across them.
export interface TenAnswer { subject: TenHomework; question_id: string; marks: number; of: number; theme: Theme | null; flagged: boolean; crop: string | null }
export interface TenClaim {
  title: string; text: string; mistakes: Theme[]; evidence: { subject: TenHomework; question_id: string; note: string }[]; try_next: string;
  subjects: TenSubject[]; seen: number; expected: number;
}
export interface TenCount { answers: number; right: number; flagged: number; missed: number }
export interface TenPupil { id: string; name: string; planned: string | null; planned_kind: string | null; found: boolean; claims: TenClaim[]; answers: TenAnswer[];
  /** Only in class 9S: the pattern has a name in the marker's list, and the correct claim that the rule removed. */
  listed?: boolean | null; cut?: string | null }
export interface TenData {
  model: string; names: Record<string, string>; pupils: TenPupil[];
  checks: (TenCount & { label: string; found: number; planned: number; others_with_claim: number; others: number; claims: number; supported: number })[];
  subjects: { id: TenSubject; name: string; homeworks: (TenCount & { id: TenHomework })[] }[];
}
