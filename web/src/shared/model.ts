// Pure rules for marks, the release check and themes. No React here.
import type { Feedback, HandBack, Pupil, Question, ResultAnswer, Results, Theme } from './types';

export interface Session {
  decisions: Record<string, number>;
  edits: Record<string, Partial<Feedback>>;
  practice: Record<string, { value: string; status: 'empty' | 'correct' | 'wrong' | null }>;
  /** The teacher's choice for each paper that the AI could not read. */
  handBacks: Record<string, 'rewrite' | 'mark'>;
  released: boolean;
}
export const emptySession: Session = { decisions: {}, edits: {}, practice: {}, handBacks: {}, released: false };
export const keyOf = (pupilId: string, questionId: string) => `${pupilId}/${questionId}`;

export class ClassModel {
  private byKey = new Map<string, ResultAnswer>();
  constructor(readonly results: Results, readonly session: Session) {
    for (const a of results.answers) this.byKey.set(keyOf(a.pupil_id, a.question_id), a);
  }
  get questions(): Question[] { return this.results.assignment.questions; }
  get pupils(): Pupil[] { return this.results.pupils.map((p) => p.pupil); }
  /** Papers that the AI suggests the pupil writes again. */
  get suggestedHandBacks() { return this.results.pupils.flatMap((p) => (p.hand_back ? [{ pupil: p.pupil, ...p.hand_back }] : [])); }
  get openHandBacks() { return this.suggestedHandBacks.filter((s) => !this.session.handBacks[s.pupil.id]); }
  /** The paper has no marks: the AI could not read it, and the teacher did not choose to mark it as it is. */
  handBack(pupilId: string): HandBack | null {
    return this.session.handBacks[pupilId] === 'mark' ? null : this.results.pupils.find((p) => p.pupil.id === pupilId)?.hand_back ?? null;
  }
  get markedPupils() { return this.pupils.filter((p) => !this.handBack(p.id)); }
  get maxTotal() { return this.questions.reduce((n, q) => n + q.marks, 0); }
  question(id: string): Question { const q = this.questions.find((x) => x.id === id); if (!q) throw new Error(`No question ${id}`); return q; }
  pupil(id: string): Pupil { const p = this.pupils.find((x) => x.id === id); if (!p) throw new Error(`No pupil ${id}`); return p; }
  answer(pupilId: string, questionId: string): ResultAnswer {
    const a = this.byKey.get(keyOf(pupilId, questionId)); if (!a) throw new Error(`No answer ${pupilId} ${questionId}`); return a;
  }
  isDecided(a: ResultAnswer) { return keyOf(a.pupil_id, a.question_id) in this.session.decisions; }
  /** A flagged answer that the teacher has not decided yet. */
  needsDecision(a: ResultAnswer) { return a.flag !== null && !this.isDecided(a); }
  marks(a: ResultAnswer) { return this.session.decisions[keyOf(a.pupil_id, a.question_id)] ?? a.suggested_marks; }
  isFull(a: ResultAnswer) { return this.marks(a) === this.question(a.question_id).marks; }
  total(pupilId: string) { return this.questions.reduce((n, q) => n + this.marks(this.answer(pupilId, q.id)), 0); }
  get classAverage() { return this.markedPupils.reduce((n, p) => n + this.total(p.id), 0) / this.markedPupils.length; }
  /** Share of the possible marks that the class got on a question, from 0 to 1. */
  share(questionId: string) {
    return this.markedPupils.reduce((n, p) => n + this.marks(this.answer(p.id, questionId)), 0) / (this.markedPupils.length * this.question(questionId).marks);
  }
  /** The mistake theme that still applies after the teacher's decisions. */
  themeOf(a: ResultAnswer): Theme | null { return a.theme && (a.theme === 'no_working' || !this.isFull(a)) ? a.theme : null; }
  feedback(a: ResultAnswer): Feedback {
    const full = this.isFull(a) && a.theme !== 'no_working';
    const base: Feedback = full ? { went_well: a.feedback.went_well, what_changed: null, hint: null } : a.feedback;
    return { ...base, ...this.session.edits[keyOf(a.pupil_id, a.question_id)] };
  }
  /** Pupils practise a question when they lost marks or showed no working. */
  needsPractice(a: ResultAnswer) { return !this.isFull(a) || a.theme === 'no_working'; }

  get flagged() { return this.results.answers.filter((a) => a.flag !== null && !this.handBack(a.pupil_id)); }
  get baseSample() { return this.results.answers.filter((a) => a.sample); }
  /** The teacher changed a sample mark, so the app asks for more checks. */
  get sampleGrew() { return this.baseSample.some((a) => this.isDecided(a) && this.marks(a) !== a.suggested_marks); }
  get sample() { return this.sampleGrew ? [...this.baseSample, ...this.results.answers.filter((a) => a.extra_sample)] : this.baseSample; }
  get queue() { return [...this.flagged, ...this.sample]; }
  get nextToCheck() { return this.queue.find((a) => !this.isDecided(a)) ?? null; }
  get readyToRelease() { return this.nextToCheck === null && this.openHandBacks.length === 0; }
  doneCount(list: ResultAnswer[]) { return list.filter((a) => this.isDecided(a)).length; }
  /** Answers where the teacher's mark differs from the suggested mark. */
  get changed() { return this.results.answers.filter((a) => this.isDecided(a) && !this.handBack(a.pupil_id) && this.marks(a) !== a.suggested_marks); }

  /** Themes with the pupils who show them, most common first. */
  get themes() {
    return this.results.themes.map((info) => ({
      ...info,
      pupils: this.markedPupils.map((p) => ({ pupil: p, questionIds: this.questions.filter((q) => this.themeOf(this.answer(p.id, q.id)) === info.code).map((q) => q.id) })).filter((x) => x.questionIds.length > 0),
    })).filter((t) => t.pupils.length > 0).sort((a, b) => b.pupils.length - a.pupils.length);
  }
}

/** Makes typed maths comparable: case, spaces, units and different minus or times signs do not matter. */
export const normaliseAnswer = (s: string) =>
  s.trim().toLowerCase().replace(/\.$/, '').replace(/[−–]/g, '-').replace(/[×*]/g, 'x').replace(/²/g, '^2').replace(/³/g, '^3').replace(/[\s£°]/g, '').replace(/(cm|g|miles|visits)$/, '');
export const checkPractice = (q: Question, value: string): 'empty' | 'correct' | 'wrong' => {
  const v = normaliseAnswer(value);
  return !v ? 'empty' : q.practice.accepted.some((a) => normaliseAnswer(a) === v) ? 'correct' : 'wrong';
};
