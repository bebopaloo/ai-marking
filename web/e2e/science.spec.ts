import { readFileSync } from 'node:fs';
import { expect } from '@playwright/test';
import type { Results } from '../src/shared/types';
import { open, results as maths, reviewAndRelease, test } from './app';

const science = JSON.parse(readFileSync(new URL('../public/data/science.json', import.meta.url), 'utf8')) as Results;
const { assignment } = science;
const back = science.pupils.filter((p) => p.hand_back).map((p) => p.pupil.id);
const long = assignment.questions.find((q) => q.marks >= 5)!;

test('the switch opens the other homework for the same pupil', async ({ page }) => {
  await open(page, 'teacher');
  const homework = page.getByRole('navigation', { name: 'Homework' });
  await homework.getByRole('link', { name: 'Science' }).click();
  await expect(page.getByRole('heading', { level: 1, name: assignment.title })).toBeVisible();
  await expect(page.getByText(assignment.teacher).first()).toBeVisible();
  // The links stay inside the science homework.
  await page.getByRole('navigation', { name: 'Screens' }).getByRole('link', { name: 'Pupils' }).click();
  await expect(page).toHaveURL(/#\/science\/teacher\/pupils$/);
  await open(page, 'science/teacher/pupils/p05');
  await homework.getByRole('link', { name: 'Maths' }).click();
  await expect(page).toHaveURL(/#\/teacher\/pupils\/p05$/);
});

test('each homework has its own release', async ({ page }) => {
  await reviewAndRelease(page);
  await open(page, 'pupil/p05/homework');
  await expect(page.locator('.pupil-total')).toBeVisible();
  await page.getByRole('navigation', { name: 'Homework' }).getByRole('link', { name: 'Science' }).click();
  await expect(page.getByRole('heading', { name: `${assignment.teacher} is still checking` })).toBeVisible();
  await expect(page.locator('.pupil-total')).toHaveCount(0);
  await page.reload();
  await expect(page.getByRole('heading', { name: `${assignment.teacher} is still checking` })).toBeVisible();
  // The demo starts again for both homeworks.
  await page.getByRole('button', { name: 'Start the demo again' }).click();
  await open(page, 'pupil/p05/homework');
  await expect(page.getByRole('heading', { name: `${maths.assignment.teacher} is still checking` })).toBeVisible();
});

test('the teacher sees where a long answer earns each point', async ({ page }) => {
  const a = science.answers.find((x) => x.question_id === long.id && (x.evidence?.length ?? 0) > 1 && x.line_boxes.length > 0 && !back.includes(x.pupil_id))!;
  await open(page, `science/teacher/answer/${a.pupil_id}/${a.question_id}`);
  const points = page.locator('.t-points li');
  await expect(points).toHaveCount(long.scheme.length);
  for (const { code, line } of a.evidence!) await expect(points.filter({ hasText: code })).toContainText(`line ${line}`);
  await expect(page.locator('.point-tag')).toHaveCount(new Set(a.evidence!.map((e) => e.line)).size);
});

for (const width of [375, 1360]) {
  test(`no science screen scrolls sideways at ${width} px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 850 });
    for (const route of ['teacher', `teacher/questions/${long.id}`, 'teacher/pupils/p04', `teacher/answer/p02/${long.id}`, 'teacher/review', 'pupil/p02/homework', ...back.map((id) => `teacher/hand-back/${id}`)]) {
      await open(page, `science/${route}`);
      await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth), { message: route }).toBeLessThanOrEqual(0);
    }
  });
}
