import { describe, expect, it } from 'vitest';
import { fixture } from './fixture';
import { checkPractice, ClassModel, emptySession, keyOf } from './model';

const start = new ClassModel(fixture, emptySession);
const decideAll = (m: ClassModel, change?: string) => Object.fromEntries(m.queue.map((a) => { const k = keyOf(a.pupil_id, a.question_id); return [k, k === change ? (a.suggested_marks === 0 ? 1 : 0) : a.suggested_marks]; }));

describe('ClassModel', () => {
  it('starts with the flagged answers and the sample open', () => {
    expect([start.flagged.length, start.sample.length, start.readyToRelease]).toEqual([5, 3, false]);
  });
  it('is ready when every flagged and sample answer is decided', () => {
    expect(new ClassModel(fixture, { ...emptySession, decisions: decideAll(start) }).readyToRelease).toBe(true);
  });
  it('asks for more checks when the teacher changes a sample mark', () => {
    const s = start.baseSample[0]!;
    const m = new ClassModel(fixture, { ...emptySession, decisions: decideAll(start, keyOf(s.pupil_id, s.question_id)) });
    expect([m.sample.length, m.readyToRelease, m.changed.length]).toEqual([5, false, 1]);
  });
  it('totals the marks and puts the most common theme first', () => {
    expect(start.maxTotal).toBe(24);
    expect(start.total('p01')).toBe(17);
    const n = start.themes.map((t) => t.pupils.length);
    expect(n).toEqual([...n].sort((a, b) => b - a));
  });
  it('uses the teacher\'s edited feedback', () => {
    const a = start.answer('p01', 'q3');
    expect(new ClassModel(fixture, { ...emptySession, edits: { 'p01/q3': { hint: 'New' } } }).feedback(a).hint).toBe('New');
  });
  it('gives a messy paper no marks until the teacher decides to mark it', () => {
    const messy = { ...fixture, pupils: fixture.pupils.map((p) => (p.pupil.id === 'p01' ? { ...p, hand_back: { reason: 'The digits look the same.' } } : p)) };
    const m = new ClassModel(messy, { ...emptySession, decisions: decideAll(start) });
    expect([m.markedPupils.length, m.openHandBacks.length, m.readyToRelease, m.flagged.some((a) => a.pupil_id === 'p01')]).toEqual([29, 1, false, false]);
    const again = new ClassModel(messy, { ...m.session, handBacks: { p01: 'rewrite' } });
    expect([again.markedPupils.length, again.readyToRelease, again.themes.some((t) => t.pupils.some((p) => p.pupil.id === 'p01'))]).toEqual([29, true, false]);
    const mark = new ClassModel(messy, { ...m.session, handBacks: { p01: 'mark' } });
    expect([mark.markedPupils.length, mark.classAverage]).toEqual([30, start.classAverage]);
  });
  it('checks practice answers in different forms', () => {
    const q = start.question('q3');
    expect([checkPractice(q, ' 5Y − 12 '), checkPractice(q, '5y+12'), checkPractice(q, ' ')]).toEqual(['correct', 'wrong', 'empty']);
  });
});
