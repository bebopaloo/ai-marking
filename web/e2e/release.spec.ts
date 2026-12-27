import { expect } from '@playwright/test';
import { decide, geography, homework, messy, NAME, open, queue, reload, test, title } from './app';

test('the teacher sends an untidy paper back, checks the sample and releases, and only then the pupil sees it', async ({ page }) => {
  await open(page, `pupil/${messy.id}/geography`);
  await expect(page.getByText('is still checking homework 3')).toBeVisible();
  await expect(page.getByText('Please write homework 3 again')).toHaveCount(0);

  await open(page, 'teacher/9T');
  await page.getByRole('region', { name: 'To check' }).filter({ hasText: 'Geography' }).getByRole('link').click();
  await expect(title(page)).toHaveText(`${messy.name}: too untidy to mark`);
  await page.getByRole('button', { name: 'Ask for a tidier copy' }).click();
  for (const a of queue) await decide(page, a);
  await open(page, `teacher/9T/geography/release/${NAME}`);
  await page.getByRole('button', { name: /^Release to/ }).click();
  await expect(page.getByRole('heading', { name: 'Feedback released' })).toBeVisible();

  await open(page, `pupil/${messy.id}/geography`);
  const again = page.getByRole('region', { name: 'Write homework 3 again' });
  await expect(again).toContainText('Please write your answers again');
  await expect.poll(() => again.getByRole('img').last().evaluate((el: HTMLImageElement) => el.naturalWidth)).toBeGreaterThan(0);
  await expect(page.getByRole('navigation', { name: 'Homework 3' })).toHaveCount(0); // No marks for this paper.
  await open(page, 'pupil/c01/geography');
  await expect(page.getByRole('navigation', { name: 'Homework 3' })).toBeVisible();

  await reload(page);
  await expect(page.getByRole('navigation', { name: 'Homework 3' })).toBeVisible();
  await page.getByRole('button', { name: 'Start the demo again' }).click();
  await open(page, 'pupil/c01/geography');
  await expect(page.getByText('is still checking homework 3')).toBeVisible();
});

test('the teacher can choose to mark the untidy paper as it is', async ({ page }) => {
  await open(page, `teacher/9T/geography/check/${NAME}/${messy.id}`);
  await page.getByRole('button', { name: 'Mark it as it is' }).click();
  await expect(title(page)).toContainText('Question');
  await open(page, `teacher/9T/geography/${messy.id}`);
  await expect(page.getByRole('region', { name: 'Homework 3' }).getByRole('link')).toHaveCount(geography.assignment.questions.length);
});

test('a pupil finds the request for a tidier copy in the view of all subjects', async ({ page }) => {
  const pupil = homework('physics-2').pupils.find((p) => p.hand_back)!.pupil;
  await open(page, `pupil/${pupil.id}`);
  await page.getByRole('region', { name: 'Write again' }).getByRole('link', { name: 'See what to do' }).click();
  await expect(page.getByRole('region', { name: 'Write homework 2 again' })).toContainText('tidy answer');
});
