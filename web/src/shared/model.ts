// Pure rules for marks, checks and releases. No React here.
import { parts } from './route';
import type { ClassData, ClassHomework, Feedback, Group, HandBack, Pupil, PupilText, Question, ResultAnswer, Results, Theme } from './types';

/** What the teacher and the pupils did in one homework. */
export interface Session {
  decisions: Record<string, number>;
  edits: Record<string, Partial<Feedback>>;
  practice: Record<string, { value: string; status: 'empty' | 'correct' | 'wrong' | null }>;
  /** The teacher's choice for each paper that the AI could not read. */
  handBacks: Record<string, 'rewrite' | 'mark'>;
  released: boolean;
}
export interface Saved {
  homeworks: Record<string, Session>;
  /** The patterns that the teacher shares with the pupil, in the words that the pupil reads. */
  shared: Record<string, PupilText | null>;
}
export const emptySession: Session = { decisions: {}, edits: {}, practice: {}, handBacks: {}, released: false };
/** The demo starts with a few homeworks for the visitor to check. The teacher already released the others. */
export const TO_CHECK = ['maths-3', 'geography-3', 'french-4'];
export const sessionOf = (saved: Saved, homework: string): Session => saved.homeworks[homework] ?? { ...emptySession, released: !TO_CHECK.includes(homework) };
export const keyOf = (pupilId: string, questionId: string) => `${pupilId}/${questionId}`;

/** One homework of one class, with the teacher's decisions. */
export class ClassModel {
  private byKey = new Map<string, ResultAnswer>();
  constructor(readonly name: string, readonly results: Results, readonly session: Session) {
    for (const a of results.answers) this.byKey.set(keyOf(a.pupil_id, a.question_id), a);
  }
  with(change: Partial<Session>) { return new ClassModel(this.name, this.results, { ...this.session, ...change }); }
  get questions(): Question[] { return this.results.assignment.questions; }
  get pupils(): Pupil[] { return this.results.pupils.map((p) => p.pupil); }
  /** Papers that the AI suggests the pupil writes again. */
  get suggestedHandBacks() { return this.results.pupils.flatMap((p) => (p.hand_back ? [{ pupil: p.pupil, ...p.hand_back }] : [])); }
  /** What the teacher chose for an untidy paper. A released homework with no saved choice sent it back. */
  choice(pupilId: string) { return this.session.handBacks[pupilId] ?? (this.session.released ? 'rewrite' : undefined); }
  get openHandBacks() { return this.suggestedHandBacks.filter((s) => !this.choice(s.pupil.id)); }
  /** The paper has no marks: the AI could not read it, and the teacher did not choose to mark it as it is. */
  handBack(pupilId: string): HandBack | null {
    return this.session.handBacks[pupilId] === 'mark' ? null : this.results.pupils.find((p) => p.pupil.id === pupilId)?.hand_back ?? null;
  }
  get markedPupils() { return this.pupils.filter((p) => !this.handBack(p.id)); }
  get maxTotal() { return this.questions.reduce((n, q) => n + q.marks, 0); }
  question(id: string): Question { const q = this.questions.find((x) => x.id === id); if (!q) throw new Error(`No question ${id}`); return q; }
  pupil(id: string): Pupil { const p = this.pupils.find((x) => x.id === id); if (!p) throw new Error(`No pupil ${id}`); return p; }
  find(pupilId = '', questionId = '') { return this.byKey.get(keyOf(pupilId, questionId)); }
  answer(pupilId: string, questionId: string): ResultAnswer { const a = this.find(pupilId, questionId); if (!a) throw new Error(`No answer ${pupilId} ${questionId}`); return a; }
  /** The teacher decides everything before the release, so a released homework has no open answer. */
  isDecided(a: ResultAnswer) { return this.session.released || keyOf(a.pupil_id, a.question_id) in this.session.decisions; }
  /** A flagged answer that the teacher has not decided yet. */
  needsDecision(a: ResultAnswer) { return a.flag !== null && !this.isDecided(a); }
  marks(a: ResultAnswer) { return this.session.decisions[keyOf(a.pupil_id, a.question_id)] ?? a.suggested_marks; }
  isFull(a: ResultAnswer) { return this.marks(a) === this.question(a.question_id).marks; }
  total(pupilId: string) { return this.questions.reduce((n, q) => n + this.marks(this.answer(pupilId, q.id)), 0); }
  /** Share of the possible marks that the class got on a question, from 0 to 1. */
  share(questionId: string) {
    return this.markedPupils.reduce((n, p) => n + this.marks(this.answer(p.id, questionId)), 0) / (this.markedPupils.length * this.question(questionId).marks);
  }
  /** The kind of mistake that still applies after the teacher's decisions. */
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
  get sampleGrew() { return this.baseSample.some((a) => this.marks(a) !== a.suggested_marks); }
  get sample() { return this.sampleGrew ? [...this.baseSample, ...this.results.answers.filter((a) => a.extra_sample)] : this.baseSample; }
  get queue() { return [...this.flagged, ...this.sample]; }
  get nextToCheck() { return this.queue.find((a) => !this.isDecided(a)) ?? null; }
  get readyToRelease() { return this.nextToCheck === null && this.openHandBacks.length === 0; }
  doneCount(list: ResultAnswer[]) { return list.filter((a) => this.isDecided(a)).length; }
  /** Answers where the teacher's mark differs from the suggested mark. */
  get changed() { return this.results.answers.filter((a) => !this.handBack(a.pupil_id) && this.marks(a) !== a.suggested_marks); }

  /** The kinds of mistake with the pupils who show them, most common first. */
  get themes() {
    return this.results.themes.map((info) => ({
      ...info,
      pupils: this.markedPupils.map((p) => ({ pupil: p, questionIds: this.questions.filter((q) => this.themeOf(this.answer(p.id, q.id)) === info.code).map((q) => q.id) })).filter((x) => x.questionIds.length > 0),
    })).filter((t) => t.pupils.length > 0).sort((a, b) => b.pupils.length - a.pupils.length);
  }
}

export interface Cell { homework: string; questionId: string; title: string; marks: number; of: number; theme: Theme | null; open: boolean; sentBack: boolean }
export interface Total { marks: number; of: number }
export const percent = ({ marks, of }: Total) => (of ? Math.round((100 * marks) / of) : null);

/** One class in all the subjects, with the teacher's decisions. It needs only the small class file. */
export class ClassView {
  constructor(readonly data: ClassData, readonly saved: Saved) {}
  get group(): Group { return this.data.class_name; }
  get pupils() { return this.data.pupils; }
  get subjects() { return this.data.subjects; }
  pupil(id = '') { return this.pupils.find((p) => p.id === id); }
  subject(id = '') { return this.subjects.find((s) => s.id === id); }
  homework(id: string): ClassHomework | undefined { return this.subject(parts(id).subject)?.homeworks.find((h) => h.id === id); }
  /** The homeworks of one subject, or of all the subjects. */
  homeworks(subject?: string): ClassHomework[] { return (subject ? this.subjects.filter((s) => s.id === subject) : this.subjects).flatMap((s) => s.homeworks); }
  session(homework: string) { return sessionOf(this.saved, homework); }
  released(homework: string) { return this.session(homework).released; }
  sentBack(pupilId: string, homework: string) { return this.session(homework).handBacks[pupilId] !== 'mark' && !!this.pupil(pupilId)?.papers[homework]?.sent_back; }
  /** All the answers of a pupil in these homeworks. */
  cells(pupilId: string, homeworks: ClassHomework[]): Cell[] {
    return homeworks.flatMap((h) => {
      const { decisions, released } = this.session(h.id), sentBack = this.sentBack(pupilId, h.id);
      return h.questions.map((q, i) => {
        const a = this.pupil(pupilId)!.papers[h.id]!.answers[i]!, key = keyOf(pupilId, q.id), marks = decisions[key] ?? a.marks;
        return {
          homework: h.id, questionId: q.id, title: q.title, marks, of: q.marks, sentBack,
          theme: a.theme && (marks < q.marks || a.theme === 'no_working') ? a.theme : null, open: a.flagged && !released && !(key in decisions),
        };
      });
    });
  }
  /** The marks of a pupil. A paper that goes back to the pupil has none. */
  total(pupilId: string, homeworks: ClassHomework[]): Total {
    return this.cells(pupilId, homeworks).filter((c) => !c.sentBack).reduce((n, c) => ({ marks: n.marks + c.marks, of: n.of + c.of }), { marks: 0, of: 0 });
  }
  classTotal(homeworks: ClassHomework[]): Total {
    return this.pupils.map((p) => this.total(p.id, homeworks)).reduce((n, t) => ({ marks: n.marks + t.marks, of: n.of + t.of }), { marks: 0, of: 0 });
  }
  /** The pupils, lowest share of the marks first. */
  lowestFirst(homeworks: ClassHomework[]) {
    const share = (id: string) => percent(this.total(id, homeworks)) ?? 0;
    return [...this.pupils].sort((a, b) => share(a.id) - share(b.id));
  }
  /** The kinds of mistake in these homeworks, most common first, with the pupils who make each one. */
  mistakes(homeworks: ClassHomework[]) {
    const found = new Map<string, Map<string, Cell[]>>();
    for (const p of this.pupils) for (const c of this.cells(p.id, homeworks)) {
      if (!c.theme || c.sentBack) continue;
      const byPupil = found.get(c.theme) ?? found.set(c.theme, new Map()).get(c.theme)!;
      byPupil.set(p.id, [...(byPupil.get(p.id) ?? []), c]);
    }
    return [...found].map(([code, byPupil]) => ({
      code, name: this.data.themes[code] ?? code, answers: [...byPupil.values()].flat().length,
      pupils: [...byPupil].map(([id, cells]) => ({ pupil: this.pupil(id)!, cells })).sort((a, b) => b.cells.length - a.cells.length),
    })).sort((a, b) => b.answers - a.answers);
  }
  /** The words that the pupil reads, or null while the teacher keeps the pattern. */
  shared(claimId: string): PupilText | null {
    if (claimId in this.saved.shared) return this.saved.shared[claimId]!;
    // In the demo, the teacher already shared each pattern that crosses subjects. The others wait for the visitor.
    const claim = this.pupils.flatMap((p) => p.claims).find((c) => c.id === claimId);
    return claim && claim.subjects.length > 1 ? claim.for_pupil : null;
  }
}

/** Makes typed answers comparable: case, spaces, units and different minus or times signs do not matter. */
export const normaliseAnswer = (s: string) =>
  s.trim().toLowerCase().replace(/\.$/, '').replace(/[−–]/g, '-').replace(/[×*]/g, 'x').replace(/²/g, '^2').replace(/³/g, '^3').replace(/[\s£°]/g, '').replace(/(\d)(cm|g|miles|visits)$/, '$1');
export const checkPractice = (q: Question, value: string): 'empty' | 'correct' | 'wrong' => {
  const v = normaliseAnswer(value);
  return !v ? 'empty' : q.practice.accepted.some((a) => normaliseAnswer(a) === v) ? 'correct' : 'wrong';
};
