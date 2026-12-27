import { readFileSync } from 'node:fs';
import { expect } from '@playwright/test';
import { tenLabel, tenParts } from '../src/shared/route';
import type { Results, TenData } from '../src/shared/types';
import { open, test } from './app';

const read = <T,>(file: string) => JSON.parse(readFileSync(new URL(`../public/data/ten/${file}.json`, import.meta.url), 'utf8')) as T;
const data = read<TenData>('patterns');
const second = read<TenData>('patterns-4');
const claimed = data.pupils.filter((p) => p.claims.length > 0);
const quiet = data.pupils.find((p) => p.claims.length === 0);

test('the results say what we planned and what the AI found', async ({ page }) => {
  await open(page, 'teacher');
  await page.getByRole('link', { name: 'Ten subjects', exact: true }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Ten subjects, one view of each pupil');
  await expect(page.getByText(/^Marks come from 1 saved run of/)).toBeVisible();
  for (const p of data.pupils) {
    const row = page.getByRole('row').filter({ has: page.getByRole('link', { name: p.name }) });
    await expect(row).toContainText(p.planned ?? 'Nothing');
    for (const c of p.claims) await expect(row).toContainText(c.title);
  }
  const checks = page.getByRole('region', { name: 'Three homeworks, from easy to hard' });
  for (const c of data.checks) {
    const row = checks.getByRole('row').filter({ has: page.getByRole('rowheader', { name: c.label, exact: true }) });
    await expect(row).toContainText(`${c.found} of ${c.planned}`);
    await expect(row).toContainText(`${c.right} of ${c.answers}`);
  }
  for (const s of data.subjects) for (const h of s.homeworks) await expect(page.getByRole('link', { name: `${tenLabel(h.id)}: ${h.right} of ${h.answers}`, exact: true })).toBeVisible();
});

test('a pattern shows its evidence, and each answer opens in its own subject', async ({ page }) => {
  const p = claimed[0]!, c = p.claims[0]!, e = c.evidence[0]!;
  await open(page, `ten/patterns/${p.id}`);
  const card = page.getByRole('article', { name: c.title });
  await expect(card).toContainText(c.text);
  await expect(page.locator('.ten-grid td')).toHaveCount(180);
  await card.getByRole('link', { name: new RegExp(`^${tenLabel(e.subject)}, Q${e.question_id.slice(1)}:`) }).first().click();
  await expect(page).toHaveURL(new RegExp(`ten/${e.subject}/teacher/answer/${p.id}/${e.question_id}`));
  await expect(page.getByText(/^AI mark: \d$/)).toBeVisible();
  await page.getByRole('link', { name: 'Back to the patterns' }).click();
  await expect(page.getByRole('heading', { level: 2, name: p.name })).toBeVisible();
});

test('a pupil with no claim gets a clear message', async ({ page }) => {
  test.skip(!quiet, 'every pupil has a claim');
  await open(page, `ten/patterns/${quiet!.id}`);
  await expect(page.getByText('There is no claim about this pupil.')).toBeVisible();
});

test('each subject has its own marks', async ({ page }) => {
  for (const s of ['french', 'french-2', 'history-3'] as const) {
    const results = read<Results>(s), q = results.assignment.questions[5]!;
    await open(page, `ten/${s}/teacher/questions/${q.id}`);
    await expect(page.getByText(q.text).first()).toBeVisible();
  }
});

test('a subject has links to its three homeworks', async ({ page }) => {
  await open(page, 'ten/history/teacher');
  await page.getByRole('navigation', { name: 'Homework' }).getByRole('link', { name: 'Homework 3' }).click();
  await expect(page).toHaveURL(/ten\/history-3\/teacher/);
  expect(tenParts('history-3')).toEqual({ subject: 'history', homework: 3 });
  await expect(page.getByRole('navigation', { name: 'Homework' }).getByRole('link', { name: 'Homework 3' })).toHaveAttribute('aria-current', 'page');
});

test('the second class has its own results, pupils and homework', async ({ page }) => {
  await open(page, 'ten');
  await page.getByRole('link', { name: 'Class 9S, new patterns' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('New patterns, in a new class');
  for (const p of second.pupils) {
    const row = page.getByRole('row').filter({ has: page.getByRole('link', { name: p.name }) });
    await expect(row).toContainText(p.planned ?? 'Nothing');
    for (const c of p.claims) await expect(row).toContainText(c.title);
    if (p.cut) await expect(row).toContainText(`Claude proposed “${p.cut}”`);
  }
  const unnamed = second.pupils.filter((x) => x.listed === false);
  await expect(page.getByText('(no name in the list)')).toHaveCount(unnamed.length);
  await expect(page.getByText(`The AI found ${unnamed.filter((x) => x.found).length} of these ${unnamed.length}`)).toBeVisible();
  const p = second.pupils.find((x) => x.claims.length > 0)!, c = p.claims[0]!, e = c.evidence[0]!;
  await page.getByRole('link', { name: p.name }).click();
  await expect(page.getByRole('article', { name: c.title })).toContainText(c.text);
  await expect(page.locator('.ten-grid td')).toHaveCount(60);
  await page.getByRole('article', { name: c.title }).getByRole('link', { name: new RegExp(`^${tenLabel(e.subject)}, Q${e.question_id.slice(1)}:`) }).first().click();
  await expect(page).toHaveURL(new RegExp(`ten/${e.subject}/teacher/answer/${p.id}/${e.question_id}`));
  // The other class has other pupils, so the link opens the class.
  await page.getByRole('navigation', { name: 'Homework' }).getByRole('link', { name: 'Homework 1' }).click();
  await expect(page).toHaveURL(new RegExp(`ten/${tenParts(e.subject)!.subject}/teacher$`));
});

for (const width of [375, 1360]) {
  test(`no screen of the ten subjects scrolls sideways at ${width} px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 850 });
    for (const route of ['ten', 'ten/class-9s', `ten/patterns/${second.pupils[0]!.id}`, 'ten/maths-4/teacher', `ten/patterns/${claimed[0]!.id}`, 'ten/french/teacher', 'ten/religious-studies-3/teacher', 'ten/computer-science/teacher/questions/q6', 'ten/spanish/pupil/c07/homework']) {
      await open(page, route);
      await expect(page.getByRole('heading', { level: 1 }).first()).toBeVisible();
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth), { message: route }).toBeLessThanOrEqual(0);
    }
  });
}
