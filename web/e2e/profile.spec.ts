import { readFileSync } from 'node:fs';
import { expect } from '@playwright/test';
import type { Profiles, Results } from '../src/shared/types';
import { open, results as maths, reviewAndRelease, test } from './app';

const read = <T,>(name: string) => JSON.parse(readFileSync(new URL(`../public/data/${name}`, import.meta.url), 'utf8')) as T;
const profiles = read<Profiles>('profile.json');
const science = read<Results>('science.json');
const nameOf = (id: string) => maths.pupils.find((p) => p.pupil.id === id)!.pupil.name;
const own = (id: string) => profiles.profiles.find((p) => p.pupil_id === id)!;
// The main case: no single homework shows this habit.
const claim = own('p04').claims.find((c) => c.mistake === 'blank')!;

test('a claim links to each answer that supports it, and back', async ({ page }) => {
  await open(page, 'teacher/pupils/p04');
  await page.getByRole('link', { name: 'See both subjects together' }).click();
  await expect(page.getByRole('heading', { level: 2, name: nameOf('p04') })).toBeVisible();
  const card = page.getByRole('article', { name: claim.title });
  for (const subject of ['maths', 'science'] as const) {
    await expect(card.getByRole('region', { name: `Evidence in ${subject}` }).getByRole('link')).toHaveCount(claim.evidence.filter((e) => e.subject === subject).length);
  }
  await expect(card.getByText('This can be chance.')).toBeVisible();
  await card.getByRole('region', { name: 'Evidence in science' }).getByRole('link').first().click();
  await expect(page).toHaveURL(/#\/science\/teacher\/answer\/p04\/q\d+\/profile$/);
  await page.getByRole('link', { name: 'Back to the profile' }).click();
  await expect(page).toHaveURL(/#\/profile\/p04$/);
});

test('the teacher changes the words, deletes the claim and brings it back', async ({ page }) => {
  await open(page, 'profile/p04');
  await page.getByRole('article', { name: claim.title }).getByRole('button', { name: 'Change the words' }).click();
  await page.getByLabel('Claim').fill('Runs out of time');
  await page.getByRole('button', { name: 'Save' }).click();
  await page.reload();
  const card = page.getByRole('article', { name: 'Runs out of time' });
  await expect(card).toContainText('You changed the words');
  await card.getByRole('button', { name: 'Delete this claim' }).click();
  await expect(card).toHaveCount(0);
  await page.getByRole('button', { name: 'Bring it back' }).click();
  await expect(card).toBeVisible();
  await page.getByRole('button', { name: 'Start the demo again' }).click();
  await expect(page.getByRole('heading', { name: maths.assignment.title })).toBeVisible();
  await open(page, 'profile/p04');
  await expect(page.getByRole('article', { name: claim.title })).toBeVisible();
});

test('a claim goes away when a new mark removes its evidence', async ({ page }) => {
  for (const { question_id: id } of claim.evidence.filter((e) => e.subject === 'science')) {
    const { marks } = science.assignment.questions.find((q) => q.id === id)!;
    await open(page, `science/teacher/answer/p04/${id}`);
    await page.getByRole('group', { name: 'Choose the mark' }).getByRole('button', { name: String(marks), exact: true }).click();
    const confirm = page.getByRole('button', { name: `Confirm ${marks} of ${marks}` });
    if (await confirm.count()) await confirm.click();
  }
  await open(page, 'profile/p04');
  await expect(page.getByText(`The app took away the claim “${claim.title}”`)).toBeVisible();
  await expect(page.getByRole('article', { name: claim.title })).toHaveCount(0);
});

test('the profile shows what went well in each homework, with its source', async ({ page }) => {
  const didWell = (r: Results, id: string) => r.pupils.find((p) => p.pupil.id === id)!.summary.did_well;
  await open(page, 'profile/p04');
  for (const [subject, results] of [['maths', maths], ['science', science]] as const) {
    await expect(page.getByRole('region', { name: `What went well in ${subject}` })).toContainText(didWell(results, 'p04'));
  }
  // p01 has a maths paper without marks, so only the science text may show.
  await open(page, 'profile/p01');
  await expect(page.getByRole('region', { name: 'What went well in maths' })).toContainText('too messy to mark');
  await expect(page.getByText(didWell(maths, 'p01'))).toHaveCount(0);
  await expect(page.getByRole('region', { name: 'What went well in science' })).toContainText(didWell(science, 'p01'));
  await page.getByRole('region', { name: 'What went well in science' }).getByRole('link').click();
  await expect(page).toHaveURL(/#\/science\/teacher\/pupils\/p01$/);
});

test('a pupil has no way to a profile', async ({ page }) => {
  await reviewAndRelease(page);
  for (const route of ['pupil/p04/homework', 'pupil/p04/plans']) {
    await open(page, route);
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    await expect(page.locator('a[href*="profile"]')).toHaveCount(0);
    for (const c of own('p04').claims) await expect(page.getByText(c.title)).toHaveCount(0);
  }
});

test('the screen says why a pupil has no claim or no profile', async ({ page }) => {
  await open(page, `profile/${profiles.no_profile[0]}`);
  await expect(page.getByText('There is no profile')).toBeVisible();
  await open(page, `profile/${profiles.profiles.find((p) => p.claims.length === 0)!.pupil_id}`);
  await expect(page.getByText('There is no claim about this pupil')).toBeVisible();
});

for (const width of [375, 1360]) {
  test(`no profile scrolls sideways at ${width} px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 850 });
    for (const id of ['p02', 'p03', 'p04', profiles.no_profile[0]!]) {
      await open(page, `profile/${id}`);
      await expect(page.getByRole('heading', { level: 2, name: nameOf(id) })).toBeVisible();
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth), { message: id }).toBeLessThanOrEqual(0);
    }
  });
}
