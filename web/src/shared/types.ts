// Mirrors src/marking/contracts.py and app_data in src/marking/report.py. Change the files together.
export type Theme =
  | 'slip' | 'swap' | 'no_reason' | 'half_answer' | 'vague' | 'blank' | 'idea' | 'sign' | 'verb_form' | 'language'
  | 'no_working' | 'unit' | 'other';
export type FlagReason = 'runs_disagree' | 'unreadable' | 'method_not_in_scheme';

// One homework: `data/<name>.json`.
export interface Question {
  id: string; number: number; title: string; text: string; topic: string; marks: number; answer: string; worked: string[];
  scheme: { code: string; marks: number; text: string }[];
  practice: { text: string; accepted: string[] };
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

// One class in all the subjects: `data/class-9T.json`.
export type Group = '9T' | '9S';
export interface Cited { subject: string; question_id: string; note: string }
export interface PupilText { text: string; try_next: string }
/** A pattern that repeats in the work of one pupil. */
export interface Claim {
  id: string; title: string; text: string; mistakes: Theme[]; evidence: Cited[]; try_next: string;
  subjects: string[]; seen: number; expected: number; for_pupil: PupilText;
}
export interface Paper {
  sent_back: boolean; did_well: string; work_on: string; pattern: string | null;
  answers: { marks: number; theme: Theme | null; flagged: boolean }[];
}
export interface ClassHomework { id: string; title: string; questions: { id: string; marks: number; title: string }[] }
export interface ClassSubject { id: string; name: string; teacher: string; homeworks: ClassHomework[] }
export interface ClassData {
  class_name: Group; themes: Record<string, string>; subjects: ClassSubject[];
  pupils: { id: string; name: string; claims: Claim[]; papers: Record<string, Paper> }[];
}
