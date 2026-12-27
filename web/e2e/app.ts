// Shared helpers. Every expected value comes from the saved files, so that any valid run works.
import { readFileSync } from 'node:fs';
import { expect, test as base, type Page } from '@playwright/test';
import { TO_CHECK } from '../src/shared/model';
import type { ClassData, ResultAnswer, Results } from '../src/shared/types';

const read = <T>(name: string) => JSON.parse(readFileSync(new URL(`../public/data/${name}.json`, import.meta.url), 'utf8')) as T;
export const classes = { '9T': read<ClassData>('class-9T'), '9S': read<ClassData>('class-9S') };
export const homework = (name: string) => read<Results>(name);
export const waiting = TO_CHECK;
export const NAME = 'geography-3';
export const geography = homework(NAME);
/** The paper that is too untidy to mark. Its answers are not in the queue. */
export const messy = geography.pupils.find((p) => p.hand_back)!.pupil;
export const queue = geography.answers.filter((a) => (a.flag || a.sample) && a.pupil_id !== messy.id);

/** Fails a test on a console error, a failed request or a request to another host. */
export const test = base.extend<{ clean: void }>({
  clean: [async ({ page, baseURL }, use) => {
    const faults: string[] = [];
    page.on('console', (m) => { if (m.type() === 'error') faults.push(`console: ${m.text()}`); });
    page.on('pageerror', (e) => faults.push(`page: ${e.message}`));
    page.on('response', (r) => { if (r.status() >= 400) faults.push(`${r.status()}: ${r.url()}`); });
    page.on('request', (r) => { if (!r.url().startsWith('data:') && new URL(r.url()).host !== new URL(baseURL!).host) faults.push(`other host: ${r.url()}`); });
    await use();
    expect(faults).toEqual([]);
  }, { auto: true }],
});

export const open = (page: Page, route: string) => page.goto(`./#/${route}`);
export const title = (page: Page) => page.getByRole('heading', { level: 1 });

/** Decides one answer on the review screen. It keeps the suggested mark. */
export async function decide(page: Page, a: ResultAnswer) {
  const route = `teacher/9T/geography/check/${NAME}/${a.pupil_id}/${a.question_id}`;
  await open(page, route);
  const q = geography.assignment.questions.find((x) => x.id === a.question_id)!;
  await page.getByRole('group', { name: 'Choose the mark' }).getByRole('button', { name: String(a.suggested_marks), exact: true }).click();
  await page.getByRole('button', { name: `Confirm ${a.suggested_marks} of ${q.marks}` }).click();
  await expect(page).not.toHaveURL(new RegExp(`${route}$`)); // The app moves on.
}
