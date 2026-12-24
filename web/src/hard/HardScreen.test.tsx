// @vitest-environment jsdom
import { cleanup, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, expect, it, vi } from 'vitest';
import sample from '../../../fixtures/hard-test.json';
import type { HardAnswer, HardGroup, HardTest, VerifyTest } from '../shared/types';
import { HardScreen } from './HardScreen';
import { differing, trendSentence, worstSentence, wrongAnswers } from './model';

const group = (code: string, over: Partial<HardGroup> = {}): HardGroup => ({
  code, name: code, text: 'A group.', total: 10, right: 10, flagged: 0, missed: 0, returned: 0, flagged_wrong: 0, one_run_missed: 0, read_exactly: 10, examples: [], ...over,
});
const answer = (pupil_id: string, group_: string, over: Partial<HardAnswer> = {}): HardAnswer => ({
  pupil_id, question_id: 'q1', group: group_, lines: ['1 + 1', '2'], crossed_out: [], fair_marks: [1], run_marks: [0, 0], suggested_marks: 0,
  flag: null, outcome: 'missed', read_lines: ['1 + 1', '7'], read_exactly: false, note: null, crop: null, ...over,
});
const flagged = { flag: { reason: 'unreadable', detail: 'A digit is not clear.' }, outcome: 'flagged' } as const;
const data: HardTest = {
  model: 'm', runs: 2, source: 'claude',
  levels: [group('messy', { right: 6, flagged: 2, missed: 2, flagged_wrong: 1 })],
  kinds: [group('photo', { right: 9, flagged: 1, flagged_wrong: 1 })],
  answers: [answer('a1', 'photo', flagged), answer('a2', 'messy'), answer('a3', 'messy', { ...flagged, suggested_marks: 1 })],
};

const checked: VerifyTest = {
  model: 'm', plants: [{ kind: 'too_high', name: 'Too generous', text: '', planted: 12, found: 11, sent: 11 }], designs: [],
  real_misses: 9, real_found: 1, right_marks: 300, right_disputed: 0, in_use: false, items: [],
};
const show = (body: unknown, ok = true) => {
  vi.stubGlobal('fetch', vi.fn(async (url: string) => ({ ok, status: ok ? 200 : 404, json: async () => (url.includes('verify') ? checked : body) })));
  render(<HardScreen questions={[]} />);
};
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

const items = () => screen.getAllByRole('heading', { level: 3 }).map((h) => h.textContent).filter((t) => t?.includes('pupil'));

it('reports what the check caught and what it did not', async () => {
  show(data);
  expect(await screen.findByText('The marking gave 4 wrong marks. The check sent 2 of them to the teacher. 2 were not noticed.')).toBeTruthy();
  expect(screen.getByText('The check also sent 1 right mark to the teacher.')).toBeTruthy();
  expect(screen.getByText('messy: 2 of 10 marks were wrong and not noticed.')).toBeTruthy();
  expect(screen.queryByText('Sample data for development.')).toBeNull();
});

it('lists wrong marks with the unnoticed ones first, and filters them by group', async () => {
  show(data);
  await screen.findByRole('heading', { name: 'Look at the mistakes' });
  // a3 has a fair mark, so it is not a mistake.
  expect(items()).toEqual(['Question q1, pupil a2', 'Question q1, pupil a1']);
  await userEvent.click(within(screen.getByRole('group', { name: 'Filter the wrong marks' })).getByRole('button', { name: 'photo (1)' }));
  expect(items()).toEqual(['Question q1, pupil a1']);
  expect(screen.getByText(/No wrong mark here went unnoticed/)).toBeTruthy();
});

it('says so when no wrong mark went unnoticed', async () => {
  show({ ...data, levels: [group('messy')], answers: [answer('a1', 'photo', flagged)] });
  expect(await screen.findByText(/No wrong mark here went unnoticed/)).toBeTruthy();
});

it('shows more mistakes on request', async () => {
  show({ ...data, answers: Array.from({ length: 6 }, (_, i) => answer(`p${i}`, 'messy')) });
  await userEvent.click(await screen.findByRole('button', { name: 'Show more' }));
  expect(items()).toHaveLength(6);
});

it('labels the sample data', async () => {
  show(sample);
  expect(await screen.findByText('Sample data for development.')).toBeTruthy();
});

it('shows loading text, then a plain error when the file is missing', async () => {
  show(null, false);
  expect(screen.getByRole('status').textContent).toContain('Loading');
  expect((await screen.findByRole('alert')).textContent).toContain('did not load');
});

it('marks only the lines that the AI read differently', () => {
  expect(differing(['wrong start', '3 × −2 = −6', '−13'], ['3×-2=-6', '−17'])).toEqual([false, true]);
});

it('says how the work of the teacher grows, and says nothing when it does not grow', () => {
  expect(trendSentence([group('Neat'), group('Messy', { flagged: 7 })])).toBe('Neat: the AI sent 0 of 10 answers to the teacher. Messy: it sent 7 of 10.');
  expect(trendSentence([group('Neat'), group('Messy')])).toBeNull();
});

it('does not invent a worst group, and keeps the unnoticed marks first', () => {
  expect(worstSentence([group('a')])).toContain('every wrong mark went to the teacher');
  expect(wrongAnswers(data).map((a) => a.pupil_id)).toEqual(['a2', 'a1']);
});

it('leaves handed back papers out of the marks', async () => {
  const back = answer('b1', 'messy', { outcome: 'returned' });
  show({ ...data, levels: [group('neat'), group('messy', { right: 5, flagged: 2, returned: 3 })], answers: [...data.answers, back] });
  expect(await screen.findByText('1 of 4 papers was too messy to mark, so the app asks the pupil to write it again.')).toBeTruthy();
  expect(items()).not.toContain('Question q1, pupil b1');
  expect(trendSentence([group('neat'), group('messy', { flagged: 2, returned: 3 }), group('worst', { returned: 10 })])).toContain('messy: it sent 2 of 7.');
});

it('says that the app does not use the verifier, and why', async () => {
  show(data);
  expect(await screen.findByRole('heading', { name: 'Planted mistakes that it found: 11 of 12' })).toBeTruthy();
  expect(screen.getByRole('heading', { name: 'Real mistakes that it found: 1 of 9' })).toBeTruthy();
  expect(screen.getByText(/this app does not use it/)).toBeTruthy();
});
