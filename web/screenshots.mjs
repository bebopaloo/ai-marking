// Takes the screenshots for the appendix of the whitepaper, and writes them to docs/images/.
// First start the built app: pnpm exec vite preview --port 4173. Then run: node screenshots.mjs
import { chromium } from '@playwright/test';
import { fileURLToPath } from 'node:url';

const APP = process.env.APP ?? 'http://localhost:4173/';
const OUT = process.env.OUT ?? fileURLToPath(new URL('../docs/images/', import.meta.url));

// Each picture: the route, the text that goes to the top, and a step to do first. A step may return what goes to the bottom.
const SHOTS = [
  ['teacher-class', 'teacher/9T'],
  ['teacher-class-marks', 'teacher/9T', 'Marks in each subject'],
  ['teacher-class-patterns', 'teacher/9T', 'Patterns in the work of one pupil'],
  ['teacher-one-subject', 'teacher/9T/french', 'Every answer in the class'],
  ['teacher-check-an-answer', 'teacher/9T/maths/check/maths-3', 'Ethan Obi, Question 4'],
  ['teacher-untidy-paper', 'teacher/9T/geography/check/geography-3/c12', 'Marcus Hill: too untidy to mark'],
  ['teacher-pattern', 'teacher/9T/all/c02', 'Patterns across the subjects'],
  ['teacher-share-a-pattern', 'teacher/9T/all/c08', null, async (page) => {
    await page.getByRole('button', { name: 'Share with Isaac' }).click();
    return page.getByRole('form', { name: 'Share with Isaac' });
  }],
  ['pupil-all-subjects', 'pupil/c02', 'What your teacher noticed'],
  ['pupil-feedback', 'pupil/c01/geography/geography-2/q1', 'Homework 2'],
];

const browser = await chromium.launch({ channel: 'chrome' });
await Promise.all(SHOTS.map(async ([name, route, top, step], i) => {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5 });
  page.setDefaultTimeout(8000);
  await page.goto(`${APP}#/${route}`);
  await page.locator('h1').waitFor();
  await page.waitForLoadState('networkidle');
  const bottom = await step?.(page);
  await page.evaluate(() => Promise.all([document.fonts.ready, ...[...document.images].map((image) => { image.loading = 'eager'; return image.decode().catch(() => {}); })]));
  if (top) await page.getByText(top).first().evaluate((el) => window.scrollTo(0, (el.closest('.card') ?? el).getBoundingClientRect().top + window.scrollY - 14));
  await bottom?.evaluate((el) => window.scrollTo(0, el.getBoundingClientRect().bottom + window.scrollY - window.innerHeight + 30));
  await page.screenshot({ path: `${OUT}${String(i + 1).padStart(2, '0')}-${name}.png` });
}));
await browser.close();
