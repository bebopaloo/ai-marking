// Shared helpers. Every expected value comes from the saved files, so that any valid run works.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { expect, test as base, type Page, type TestInfo } from '@playwright/test';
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

/** Each test saves the code that it ran. coverage.mjs makes the report. */
const COVERAGE = new URL('../coverage/raw/', import.meta.url);

const start = (page: Page) => page.coverage.startJSCoverage({ resetOnNavigation: false });
let saved = 0;
async function save(page: Page, { testId }: TestInfo) {
  mkdirSync(COVERAGE, { recursive: true });
  writeFileSync(new URL(`${testId}-${process.pid}-${saved++}.json`, COVERAGE), JSON.stringify(await page.coverage.stopJSCoverage()));
}
/** The browser forgets the code that ran before a reload, so this saves it first. */
export async function reload(page: Page) {
  await save(page, test.info());
  await page.reload();
  await start(page);
}

/** Fails a test on a console error, a failed request or a request to another host. `expected` allows some faults. */
export const test = base.extend<{ expected: RegExp | null; clean: void }>({
  expected: [null, { option: true }],
  clean: [async ({ page, baseURL, expected }, use, testInfo) => {
    const faults: string[] = [];
    page.on('console', (m) => { if (m.type() === 'error') faults.push(`console: ${m.text()}`); });
    page.on('pageerror', (e) => faults.push(`page: ${e.message}`));
    page.on('response', (r) => { if (r.status() >= 400) faults.push(`${r.status()}: ${r.url()}`); });
    page.on('request', (r) => { if (!r.url().startsWith('data:') && new URL(r.url()).host !== new URL(baseURL!).host) faults.push(`other host: ${r.url()}`); });
    await start(page);
    await use();
    await save(page, testInfo);
    expect(faults.filter((f) => !expected?.test(f))).toEqual([]);
  }, { auto: true }],
});

export const open = (page: Page, route: string) => page.goto(`./#/${route}`);
export const title = (page: Page) => page.getByRole('heading', { level: 1 });

/** Decides one answer on the review screen. It keeps the suggested mark, if there is no other `mark`. */
export async function decide(page: Page, a: ResultAnswer, mark = a.suggested_marks, name = NAME) {
  const route = `teacher/9T/${name.split('-')[0]}/check/${name}/${a.pupil_id}/${a.question_id}`;
  await open(page, route);
  const q = homework(name).assignment.questions.find((x) => x.id === a.question_id)!;
  await page.getByRole('group', { name: 'Choose the mark' }).getByRole('button', { name: String(mark), exact: true }).click();
  await page.getByRole('button', { name: `Confirm ${mark} of ${q.marks}` }).click();
  await expect(page).not.toHaveURL(new RegExp(`${route}$`)); // The app moves on.
}
