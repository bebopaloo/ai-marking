import { describe, expect, it } from 'vitest';
import { classes, results, view } from '../test/saved';
import { spread } from './Evidence';
import { checkPractice, ClassModel, emptySession, keyOf, percent, sessionOf, type Session } from './model';

const NAME = 'geography-3', MESSY = 'c12';
const model = (change: Partial<Session> = {}) => new ClassModel(NAME, results, { ...emptySession, ...change });
const start = model();
/** Every answer to check gets a mark. One of them can get a different mark. */
const decideAll = (m: ClassModel, change?: string) => Object.fromEntries(m.queue.map((a) => { const k = keyOf(a.pupil_id, a.question_id); return [k, k === change ? (a.suggested_marks === 0 ? 1 : 0) : a.suggested_marks]; }));

describe('one homework', () => {
  it('waits for the untidy paper, the flagged answers and the sample', () => {
    expect(start.openHandBacks.map((p) => p.pupil.id)).toEqual([MESSY]);
    expect([start.sample.length, start.markedPupils.length, start.readyToRelease]).toEqual([3, 11, false]);
    expect(start.flagged.some((a) => a.pupil_id === MESSY)).toBe(false);
    expect(model({ decisions: decideAll(start) }).readyToRelease).toBe(false);
    expect(model({ decisions: decideAll(start), handBacks: { [MESSY]: 'rewrite' } }).readyToRelease).toBe(true);
  });
  it('asks for more checks when the teacher changes a sample mark', () => {
    const s = start.baseSample[0]!;
    const m = model({ handBacks: { [MESSY]: 'rewrite' }, decisions: decideAll(start, keyOf(s.pupil_id, s.question_id)) });
    expect([m.sample.length, m.readyToRelease, m.changed.length]).toEqual([5, false, 1]);
  });
  it('uses the saved marks of the untidy paper only when the teacher asks for it', () => {
    const m = model({ handBacks: { [MESSY]: 'mark' } });
    expect(m.markedPupils.length).toBe(12);
    expect(m.flagged.some((a) => a.pupil_id === MESSY)).toBe(true);
  });
  it("uses the teacher's words", () => {
    expect(model({ edits: { 'c01/q3': { hint: 'New' } } }).feedback(start.answer('c01', 'q3')).hint).toBe('New');
  });
  it('checks practice answers in different forms', () => {
    const q = start.question('q2');
    expect([checkPractice(q, ' Mixed Farming. '), checkPractice(q, 'arable'), checkPractice(q, ' ')]).toEqual(['correct', 'wrong', 'empty']);
  });
});

describe('one class in all the subjects', () => {
  const all = view();
  it('starts with a few homeworks to check', () => {
    expect(all.homeworks().filter((h) => !all.released(h.id)).map((h) => h.id)).toEqual(['maths-3', NAME]);
    const other = view({}, '9S');
    expect(other.homeworks().filter((h) => !other.released(h.id)).map((h) => h.id)).toEqual(['french-4']);
  });
  it('agrees with the homework file', () => {
    const h = all.homework(NAME)!;
    for (const p of start.markedPupils) expect(all.total(p.id, [h])).toEqual({ marks: start.total(p.id), of: start.maxTotal });
    expect(all.total(MESSY, [h])).toEqual({ marks: 0, of: 0 });
    expect(percent(all.total(MESSY, [h]))).toBeNull();
  });
  it("uses the teacher's decisions", () => {
    const h = all.homework(NAME)!, before = all.cells('c01', [h])[0]!, mark = before.marks === before.of ? 0 : before.of;
    const saved = { homeworks: { [NAME]: { ...sessionOf({ homeworks: {}, shared: {} }, NAME), decisions: { 'c01/q1': mark } } } };
    expect(view(saved).cells('c01', [h])[0]!.marks).toBe(mark);
    expect(view(saved).total('c01', [h]).marks).toBe(all.total('c01', [h]).marks + mark - before.marks);
  });
  it('starts with the patterns that cross subjects as shared, and the teacher can change that', () => {
    expect(all.shared('c08-0')).toBeNull(); // Only in maths.
    expect(view({ shared: { 'c08-0': all.pupil('c08')!.claims[0]!.for_pupil } }).shared('c08-0')).not.toBeNull();
    expect(all.shared('c01-0')).toEqual(all.pupil('c01')!.claims[0]!.for_pupil);
    expect(view({ shared: { 'c01-0': null } }).shared('c01-0')).toBeNull();
  });
  it('counts each mistake once', () => {
    const cells = all.pupils.flatMap((p) => all.cells(p.id, all.homeworks())).filter((c) => c.theme && !c.sentBack);
    expect(all.mistakes(all.homeworks()).reduce((n, m) => n + m.answers, 0)).toBe(cells.length);
  });
  it('shows first examples from different homeworks and subjects', () => {
    const evidence = classes['9T'].pupils[0]!.claims[0]!.evidence, top = spread(evidence, 4);
    expect(new Set(top.map((e) => e.subject)).size).toBe(4);
    expect(spread(evidence, 99).length).toBe(evidence.length);
  });
});
