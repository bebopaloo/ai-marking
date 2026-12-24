import { describe, expect, it } from 'vitest';
import { fixture } from '../shared/fixture';
import { ClassModel, emptySession, type Session } from '../shared/model';
import type { Claim } from '../shared/types';
import { claimsOf, emptyProfileSession, type Models } from './model';

const models = (session: Partial<Session> = {}): Models => ({ maths: new ClassModel(fixture, { ...emptySession, ...session }), science: new ClassModel(fixture, emptySession) });
const base = models().maths;
const pupil = base.markedPupils.find((p) => base.questions.filter((q) => base.themeOf(base.answer(p.id, q.id))).length >= 2)!.id;
const wrong = base.questions.filter((q) => base.themeOf(base.answer(pupil, q.id)) && !base.isFull(base.answer(pupil, q.id))).map((q) => q.id);
const cite = (subject: 'maths' | 'science', question_id: string) => ({ subject, question_id, note: '' });
const claim: Claim = { kind: 'need', title: 'Title', text: 'Text', mistakes: ['slip'], evidence: [cite('maths', wrong[0]!), cite('maths', wrong[1]!), cite('science', wrong[0]!)], against: [], try_next: '' };
const state = (m: Models, session = emptyProfileSession) => claimsOf(m, session, pupil, [claim])[0]!;

describe('a claim in the app', () => {
  it('shows while three answers from both subjects support it', () => {
    expect(state(models()).state).toBe('shown');
  });
  it('goes away when the teacher gives full marks to an answer that it needs', () => {
    const q = base.question(wrong[0]!);
    const changed = state(models({ decisions: { [`${pupil}/${q.id}`]: q.marks } }));
    expect(changed.evidence).toHaveLength(2);
    expect(changed.state).toBe('unproven');
  });
  it('keeps the words of the teacher, and can be deleted', () => {
    const key = `${pupil}/0`;
    expect(state(models(), { words: { [key]: { title: 'Mine', text: 'My text' } }, deleted: [] })).toMatchObject({ title: 'Mine', text: 'My text', changed: true, state: 'shown' });
    expect(state(models(), { words: {}, deleted: [key] }).state).toBe('deleted');
  });
});
