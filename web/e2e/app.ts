// Shared helpers. Every expected value comes from the results file, so that any valid file works.
import { readFileSync } from 'node:fs';
import { expect, test as base, type Page } from '@playwright/test';
import type { ResultAnswer, Results } from '../src/shared/types';

export const results = JSON.parse(readFileSync(new URL('../public/data/results.json', import.meta.url), 'utf8')) as Results;
export const questions = results.assignment.questions;
export const question = (id: string) => questions.find((q) => q.id === id)!;
export const pupil = (id: string) => results.pupils.find((p) => p.pupil.id === id)!.pupil;
/** Papers that the AI suggests the pupil writes again. Their answers are not in the queue. */
export const messy = results.pupils.filter((p) => p.hand_back).map((p) => p.pupil);
export const flagged = results.answers.filter((a) => a.flag && !messy.some((p) => p.id === a.pupil_id));
export const sample = results.answers.filter((a) => a.sample);
export const extra = results.answers.filter((a) => a.extra_sample);
export const release = `Release to ${results.pupils.length} pupil${results.pupils.length === 1 ? '' : 's'}`;
export const otherMark = (a: ResultAnswer) => (a.suggested_marks === 0 ? 1 : a.suggested_marks - 1);

/** Fails a test on a console error, a failed request or a request to another host. */
export const test = base.extend<{ clean: void }>({
  clean: [async ({ page, baseURL }, use) => {
    const faults: string[] = [];
    page.on('console', (m) => { if (m.type() === 'error') faults.push(`console: ${m.text()}`); });
    page.on('pageerror', (e) => faults.push(`page: ${e.message}`));
    page.on('requestfailed', (r) => faults.push(`failed: ${r.url()}`));
    page.on('response', (r) => { if (r.status() >= 400) faults.push(`${r.status()}: ${r.url()}`); });
    page.on('request', (r) => { if (!r.url().startsWith('data:') && new URL(r.url()).host !== new URL(baseURL!).host) faults.push(`other host: ${r.url()}`); });
    await use();
    expect(faults).toEqual([]);
  }, { auto: true }],
});

export const open = (page: Page, route: string) => page.goto(`./#/${route}`);

/** Decides the answer on the review screen. It keeps the suggested mark unless the caller gives one. */
export async function decide(page: Page, a: ResultAnswer, marks = a.suggested_marks) {
  await open(page, `teacher/review/${a.pupil_id}/${a.question_id}`);
  const max = question(a.question_id).marks;
  await expect(page.getByRole('heading', { level: 1 })).toContainText(`${pupil(a.pupil_id).name}, Question ${question(a.question_id).number}`);
  await page.getByRole('group', { name: 'Choose the mark' }).getByRole('button', { name: String(marks), exact: true }).click();
  await page.getByRole('button', { name: `Confirm ${marks} of ${max}` }).click();
  // The app moves on, to the next answer or to the release screen.
  await expect(page).not.toHaveURL(new RegExp(`review/${a.pupil_id}/${a.question_id}$`));
}

/** Asks for a tidier copy of each messy paper. */
export async function handBack(page: Page) {
  for (const p of messy) {
    await open(page, `teacher/hand-back/${p.id}`);
    await page.getByRole('button', { name: 'Ask for a tidier copy' }).click();
    await expect(page).not.toHaveURL(new RegExp(`hand-back/${p.id}$`));
  }
}

export async function releaseClass(page: Page) {
  await handBack(page);
  await open(page, 'teacher/release');
  await page.getByRole('button', { name: release }).click();
  await expect(page.getByRole('heading', { name: 'Feedback released' })).toBeVisible();
}

/** Decides everything that the release needs, without changing a sample mark, then releases. */
export async function reviewAndRelease(page: Page) {
  for (const a of [...flagged, ...sample]) await decide(page, a);
  await releaseClass(page);
}

export const total = (pupilId: string, changed: Record<string, number> = {}) =>
  results.answers.filter((a) => a.pupil_id === pupilId).reduce((n, a) => n + (changed[`${a.pupil_id}/${a.question_id}`] ?? a.suggested_marks), 0);
