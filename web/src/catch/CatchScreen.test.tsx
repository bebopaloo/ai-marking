// @vitest-environment jsdom
import { cleanup, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, expect, it, vi } from 'vitest';
import type { CatchItem, Question, VerifyTest } from '../shared/types';
import { CatchScreen } from './CatchScreen';
import { explain, truth, verifierCorrect } from './model';

const item = (question_id: string, over: Partial<CatchItem> = {}): CatchItem => ({
  pupil_id: 'x1', question_id, crop: `catch/${question_id}.webp`, lines: ['1 + 1', '2'], read_lines: ['1 + 1', '2'], marks: 2, awarded: ['M1', 'A1'],
  comment: null, fair_marks: [2], planted: null, verdict: 'stands', verifier_reason: 'It fits.', ...over,
});
const question = (id: string, number: number): Question => ({
  id, number, title: id, text: `Text of ${id}`, topic: 't', marks: 2, answer: '2', worked: [], practice: { text: '', accepted: [] }, oak: null,
  scheme: [{ code: 'M1', marks: 1, text: 'adds' }, { code: 'A1', marks: 1, text: 'gets 2' }],
});
const right = item('q1');
const planted = item('q2', { marks: 1, awarded: ['M1'], planted: 'too_low', verdict: 'wrong' });
const real = item('q3', { lines: ['1 + 1', '7'], fair_marks: [1] });
const data: VerifyTest = {
  model: 'm', plants: [], designs: [], real_misses: 1, real_found: 0, right_marks: 1, right_disputed: 0, in_use: false, items: [right, planted, real],
};
const show = (ok = true) => {
  vi.stubGlobal('fetch', vi.fn(async () => ({ ok, status: ok ? 200 : 404, json: async () => data })));
  render(<CatchScreen questions={[question('q1', 1), question('q2', 2), question('q3', 3)]} />);
};
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

it('knows the truth about a mark and says what went wrong', () => {
  expect([right, planted, real].map(truth)).toEqual(['right', 'wrong', 'wrong']);
  expect([right, planted, real].map(verifierCorrect)).toEqual([true, true, false]);
  expect(verifierCorrect(item('q1', { verdict: 'cannot_tell' }))).toBe(false);
  expect(explain(real)).toBe('The pupil wrote "7". The AI read "2".');
  expect(explain(planted)).toContain('took away a point');
  expect(explain(item('q1', { fair_marks: [0] }))).toContain('gave a point');
});

it('hides the truth until the reader decides, then counts the score', async () => {
  const user = userEvent.setup();
  show();
  expect(await screen.findByRole('heading', { name: 'Answer 1 of 3' })).toBeTruthy();
  expect(screen.queryByText(/The mark is right\./)).toBeNull();
  expect(screen.queryByText(/The second AI:/)).toBeNull();
  await user.click(screen.getByRole('button', { name: 'The mark is right' }));
  expect(screen.getByRole('status').textContent).toContain('Yes. The mark is right.');
  await user.click(screen.getByRole('button', { name: 'Next answer' }));
  expect(document.activeElement?.textContent).toBe('Answer 2 of 3');
  await user.click(screen.getByRole('button', { name: 'The mark is right' }));
  expect(screen.getByRole('status').textContent).toContain('No. The mark is wrong. The fair mark is 2.');
  expect(screen.getByText('Code planted this mistake.')).toBeTruthy();
  await user.click(screen.getByRole('button', { name: 'Next answer' }));
  await user.click(screen.getByRole('button', { name: 'The mark is wrong' }));
  expect(screen.getByRole('status').textContent).toContain('It did not see the mistake.');
  await user.click(screen.getByRole('button', { name: 'See your result' }));
  expect(screen.getByText('You were correct on 2 of 3. The second AI was correct on 2.')).toBeTruthy();
  expect(within(screen.getByRole('table')).getAllByRole('row')).toHaveLength(4);
  await user.click(screen.getByRole('button', { name: 'Start again' }));
  expect(screen.getByRole('heading', { name: 'Answer 1 of 3' })).toBeTruthy();
});

it('says so when the data does not load', async () => {
  show(false);
  expect((await screen.findByRole('alert')).textContent).toContain('did not load');
});
