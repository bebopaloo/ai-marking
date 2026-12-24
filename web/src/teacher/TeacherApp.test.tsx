// @vitest-environment jsdom
import { cleanup, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it } from 'vitest';
import { fixture } from '../shared/fixture';
import { ClassModel, emptySession } from '../shared/model';
import { StoreProvider } from '../shared/store';
import type { ResultAnswer } from '../shared/types';
import { TeacherApp } from './TeacherApp';

const start = new ClassModel(fixture, emptySession);
const user = userEvent.setup();

const open = (path: string) => {
  window.location.hash = path;
  render(<StoreProvider results={fixture} initial={emptySession}><TeacherApp /></StoreProvider>);
};
const reviewPath = (a: ResultAnswer) => `/teacher/review/${a.pupil_id}/${a.question_id}`;
const heading = (a: ResultAnswer) => `${start.pupil(a.pupil_id).name}, Question ${start.question(a.question_id).number}`;
const marks = () => within(screen.getByRole('group', { name: 'Choose the mark' })).getAllByRole('button');
const confirmButton = () => screen.getByRole('button', { name: /^(Confirm|Choose a mark)/ }) as HTMLButtonElement;

/** Confirms the answer on screen. `change` picks a mark that differs from the suggested one. */
const check = async (a: ResultAnswer, change = false) => {
  await screen.findByRole('heading', { level: 1, name: heading(a) });
  if (change) await user.click(marks()[a.suggested_marks === 0 ? 1 : 0]!);
  else if (confirmButton().disabled) await user.click(marks()[a.suggested_marks]!);
  await user.click(confirmButton());
};

afterEach(() => { cleanup(); window.location.hash = ''; sessionStorage.clear(); });

describe('teacher screens', () => {
  it('leads from the review to the release', async () => {
    open('/teacher');
    await user.click(screen.getByRole('link', { name: 'Start review' }));
    // A different mark on a disagreement is a decision, not a change to an AI mark.
    for (const a of start.queue) await check(a, a.flag?.reason === 'runs_disagree');
    await user.click(await screen.findByRole('button', { name: 'Release to 30 pupils' }));
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('Feedback released');
    expect(screen.getByRole('link', { name: 'See what pupils see' }).getAttribute('href')).toBe('#/pupil/p01/homework');
    expect(screen.queryByRole('heading', { name: 'What you changed' })).toBeNull();
  });

  it('keeps Confirm disabled until the teacher chooses, when the runs disagree', async () => {
    open(reviewPath(start.flagged.find((a) => a.flag!.reason === 'runs_disagree')!));
    expect(marks().filter((b) => b.getAttribute('aria-pressed') === 'true')).toHaveLength(0);
    expect(confirmButton().disabled).toBe(true);
    await user.click(marks()[0]!);
    expect(confirmButton().disabled).toBe(false);
  });

  it('adds more checks when the teacher changes a sample mark', async () => {
    const [sample] = start.baseSample;
    open(reviewPath(sample!));
    await check(sample!, true);
    const queue = await screen.findByRole('navigation', { name: 'Answers to check' });
    expect(within(queue).getAllByRole('link')).toHaveLength(start.queue.length + 2);
    expect(within(queue).getByRole('status').textContent).toContain('2 more checks');
  });

  it('keeps edited feedback', async () => {
    const [a] = start.baseSample;
    open(reviewPath(a!));
    await user.click(screen.getByRole('button', { name: 'Edit' }));
    await user.clear(screen.getByRole('textbox', { name: 'A hint' }));
    await user.type(screen.getByRole('textbox', { name: 'A hint' }), 'Look at the sign.');
    await user.click(screen.getByRole('link', { name: 'Class' }));
    await user.click(await screen.findByRole('link', { name: new RegExp(`^${start.pupil(a!.pupil_id).name}, Q${start.question(a!.question_id).number}:`) }));
    expect(await screen.findByText('Look at the sign.')).toBeTruthy();
  });

  it.each([
    ['/teacher/nonsense', fixture.assignment.title],
    ['/teacher/answer/p99/q99', fixture.assignment.title],
    ['/teacher/review/p99/q99', heading(start.queue[0]!)],
    ['/teacher/questions/q99', 'Work by question'],
    ['/teacher/pupils/p99', 'Work by pupil'],
  ])('falls back safely from %s', (path, title) => {
    open(path);
    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe(title);
  });
});
