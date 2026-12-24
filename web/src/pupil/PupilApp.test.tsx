// @vitest-environment jsdom
import { act, cleanup, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { fixture } from '../shared/fixture';
import { ClassModel, emptySession, type Session } from '../shared/model';
import { StoreProvider } from '../shared/store';
import { PupilApp } from './PupilApp';

const released: Session = { ...emptySession, released: true };
const show = (hash: string, session: Session = released) => {
  window.location.hash = hash;
  return render(<StoreProvider results={fixture} initial={session}><PupilApp /></StoreProvider>);
};
/** All the text on screen. */
const shown = () => document.body.textContent ?? '';
const status = () => screen.getByRole('status').textContent;

beforeEach(() => sessionStorage.clear());
afterEach(cleanup);

describe('before release', () => {
  it.each(['/pupil/p01/homework/q3', '/pupil/p01/plans', '/pupil/nobody/nothing'])('shows no mark and no feedback at %s', (hash) => {
    show(hash, emptySession);
    expect(screen.getByRole('heading', { level: 1 }).textContent).toContain('is still checking');
    expect(screen.getByRole('link', { name: /teacher view/ }).getAttribute('href')).toBe('#/teacher');
    expect(shown()).not.toMatch(/out of|You did well|went well|hint|Your next step|\d\/\d/);
    expect(screen.queryByRole('textbox')).toBeNull();
    for (const a of fixture.answers.filter((x) => x.pupil_id === 'p01')) {
      for (const text of Object.values(a.feedback)) if (text) expect(shown()).not.toContain(text);
    }
  });
});

describe('after release', () => {
  it('opens the first question that needs practice', () => {
    show('/pupil/p01/homework');
    expect(screen.getByRole('link', { current: 'page', name: /^Q/ }).textContent).toContain('Q1');
    expect(screen.getByText('Error starts here')).toBeTruthy();
    expect(screen.getByText('What could be better')).toBeTruthy();
    expect(screen.getByRole('heading', { name: 'Your next step' })).toBeTruthy();
  });

  it("gives the pupil the teacher's mark and edited feedback", () => {
    const model = new ClassModel(fixture, released);
    const before = model.total('p01');
    show('/pupil/p01/homework/q3', { ...released, decisions: { 'p01/q3': 2 }, edits: { 'p01/q3': { went_well: 'Ms Hart likes your method.' } } });
    expect(screen.getByRole('link', { name: 'Q3: 2/2 marks' })).toBeTruthy();
    expect(shown()).toContain(`${before + 2} out of ${model.maxTotal}`);
    expect(screen.getByText('Ms Hart likes your method.')).toBeTruthy();
    expect(screen.queryByText('What could be better')).toBeNull();
    expect(screen.queryByText('Error starts here')).toBeNull();
    expect(screen.queryByRole('textbox')).toBeNull();
  });

  it('checks a practice answer: empty, wrong, right, then marks the plan done', async () => {
    const user = userEvent.setup();
    show('/pupil/p01/homework/q1');
    await user.click(screen.getByRole('button', { name: 'Check' }));
    expect(status()).toContain('Type your answer first');
    await user.type(screen.getByLabelText('Your answer'), '5{Enter}');
    expect(status()).toContain('Not yet');
    await user.clear(screen.getByLabelText('Your answer'));
    await user.type(screen.getByLabelText('Your answer'), '−17{Enter}');
    expect(status()).toContain('Correct');
    await act(async () => { window.location.hash = '/pupil/p01/plans'; });
    expect(screen.getByRole('link', { name: /Q1 ✓ done/ })).toBeTruthy();
    expect(screen.getByRole('heading', { name: 'Sign errors' })).toBeTruthy();
  });

  it('has a friendly text when there are no plans', () => {
    show('/pupil/p06/plans');
    expect(shown()).toContain('no mistakes to fix');
  });

  it('falls back safely on unknown ids', () => {
    show('/pupil/p99/what/q99');
    expect(screen.getByRole('heading', { level: 1 }).textContent).toContain(fixture.pupils[0]!.pupil.name.split(' ')[0]);
    expect(within(screen.getByRole('navigation', { name: 'My answers' })).getByRole('link', { current: 'page' })).toBeTruthy();
  });

  it('changes pupil from the list of all pupils', async () => {
    show('/pupil/p01/plans');
    await userEvent.setup().selectOptions(screen.getByLabelText('All pupils'), 'p30');
    expect(window.location.hash).toBe('#/pupil/p30/plans');
  });

  it('never shows the answer, the working, the scheme, the flags or the pattern where marks were lost', () => {
    const model = new ClassModel(fixture, released);
    const leaks: string[] = [];
    for (const { pupil, summary } of fixture.pupils) {
      const lost = model.questions.filter((q) => !model.isFull(model.answer(pupil.id, q.id)));
      // A value that the pupil wrote, or that the question gives, is not a leak.
      const allowed = (text: string, qid: string) => model.question(qid).text.includes(text) || model.answer(pupil.id, qid).transcription.some((t) => t.includes(text));
      for (const hash of [...lost.map((q) => `/pupil/${pupil.id}/homework/${q.id}`), `/pupil/${pupil.id}/plans`]) {
        show(hash);
        const text = shown();
        const check = (secret: string, qid?: string) => {
          // Match whole values only: "4" must not match inside "24".
          const whole = new RegExp(`(?<![\\w.])${secret.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![\\w]|\\.\\d)`);
          if (whole.test(text) && !(qid && allowed(secret, qid))) leaks.push(`${hash}: ${qid ?? ''} "${secret}"`);
        };
        if (summary.pattern) check(summary.pattern.text);
        const open = hash.split('/')[4];
        for (const q of lost.filter((x) => !open || x.id === open)) {
          const a = model.answer(pupil.id, q.id);
          [q.answer, ...q.worked, ...q.scheme.map((s) => s.text), ...(a.flag ? [a.flag.detail] : [])].forEach((s) => check(s, q.id));
        }
        cleanup();
      }
    }
    expect(leaks).toEqual([]);
  }, 60_000);
});
