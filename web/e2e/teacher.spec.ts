import { expect } from '@playwright/test';
import { classes, decide, geography, homework, messy, NAME, open, queue, test, title } from './app';

const { questions } = geography.assignment;
const marked = geography.answers.filter((a) => a.pupil_id !== messy.id);
const of = (id: string) => questions.find((q) => q.id === id)!.marks;
const first = (name: string) => name.split(' ')[0]!;

test('the question screen shows how the class did and who made each kind of mistake', async ({ page }) => {
  await open(page, `teacher/9T/geography/question/${NAME}/q1`);
  await expect(title(page)).toHaveText('Geography, homework 3, by question');
  await page.getByRole('navigation', { name: 'Questions' }).getByRole('link', { name: questions[4]!.title }).click();
  const answers = marked.filter((a) => a.question_id === 'q5');
  await expect(page.getByText(`${answers.filter((a) => a.suggested_marks === of('q5')).length} of ${answers.length} marked papers got full marks.`)).toBeVisible();
  const share = Math.round((100 * answers.reduce((n, a) => n + a.suggested_marks, 0)) / (answers.length * of('q5')));
  await expect(page.getByRole('navigation', { name: 'Questions' }).locator('[aria-current=page]')).toContainText(`${share}%`);

  const theme = answers.find((a) => a.theme && a.suggested_marks < of('q5'))!.theme!, info = geography.themes.find((t) => t.code === theme)!;
  const with_it = answers.filter((a) => a.theme === theme && a.suggested_marks < of('q5'));
  await expect(page.getByRole('heading', { name: `${info.name}: ${with_it.length} pupil` })).toBeVisible();
  await page.locator('.t-group').filter({ hasText: info.name }).locator('.t-chip').first().click();
  await expect(title(page)).toContainText('Question 5');
});

test('a kind of mistake opens the list of its pupils, in all subjects and in one', async ({ page }) => {
  const lost = (names: string[]) => names.flatMap((n) => {
    const r = homework(n), back = r.pupils.filter((p) => p.hand_back).map((p) => p.pupil.id);
    return r.answers.filter((a) => !back.includes(a.pupil_id) && a.theme && (a.theme === 'no_working' || a.suggested_marks < r.assignment.questions.find((q) => q.id === a.question_id)!.marks));
  });
  const all = classes['9T'].subjects.flatMap((s) => s.homeworks.map((h) => h.id)), physics = all.filter((n) => n.startsWith('physics'));
  for (const [route, names] of [['teacher/9T', all], ['teacher/9T/physics', physics]] as const) {
    await open(page, route);
    const kind = page.getByRole('region', { name: 'Kinds of mistake in the class' }).locator('.t-theme').first(), button = kind.getByRole('button');
    const name = await button.locator('.t-theme-name').innerText(), theme = Object.entries(classes['9T'].themes).find(([, n]) => n === name)![0];
    const cases = lost([...names]).filter((a) => a.theme === theme);
    await expect(button).toContainText(`${cases.length} answers`);
    await expect(kind.getByRole('link')).toHaveCount(0);
    await button.click();
    await expect(kind.getByRole('link')).toHaveCount(new Set(cases.map((a) => a.pupil_id)).size);
    await button.click();
    await expect(kind.getByRole('link')).toHaveCount(0);
  }
  await page.getByRole('region', { name: 'Kinds of mistake in the class' }).getByRole('button').first().click();
  await page.locator('.t-theme .t-chip').first().click();
  await expect(title(page)).toContainText('in Physics');
});

test('the pupil gets the mark and the words that the teacher changes', async ({ page }) => {
  const r = homework('french-2'), a = r.answers.find((x) => x.pupil_id === 'c01' && x.suggested_marks > 0 && x.suggested_marks < r.assignment.questions.find((q) => q.id === x.question_id)!.marks)!;
  const q = r.assignment.questions.find((x) => x.id === a.question_id)!, words = 'Look at the ending of the verb.';
  await open(page, `teacher/9T/french/c01/french-2/${q.id}`);
  await expect(title(page)).toContainText(`Question ${q.number}`);
  await page.getByRole('button', { name: 'Edit' }).click();
  await page.getByLabel('A hint').fill(words);
  await page.getByRole('button', { name: 'Done' }).click();
  await expect(page.getByText(words)).toBeVisible();
  await page.getByRole('group', { name: 'Choose the mark' }).getByRole('button', { name: '0', exact: true }).click();
  await expect(page.getByText(`Mark: 0 of ${q.marks}`)).toBeVisible();
  await open(page, `pupil/c01/french/french-2/${q.id}`);
  await expect(page.getByRole('region', { name: 'My feedback' })).toContainText(words);
  await expect(page.getByRole('navigation', { name: 'Homework 2' }).getByRole('link', { name: `Q${q.number}: 0/${q.marks} marks` })).toBeVisible();
});

test('a changed sample mark adds more checks, and the release shows the change', async ({ page }) => {
  const [one, ...others] = queue.filter((a) => a.sample), other = one!.suggested_marks === 0 ? 1 : 0;
  const extra = geography.answers.filter((a) => a.extra_sample);
  await open(page, `teacher/9T/geography/release/${NAME}`);
  await expect(title(page)).toHaveText('Not ready to release');
  await page.getByRole('link', { name: 'Continue the review' }).click();
  await page.getByRole('button', { name: 'Ask for a tidier copy' }).click();
  await decide(page, one!, other);
  await expect(page.getByRole('status')).toHaveText(`You changed a sample mark, so the app added ${extra.length} more checks.`);
  for (const a of queue.filter((x) => x.flag)) await decide(page, a);
  await open(page, 'teacher/9T');
  await expect(page.getByRole('region', { name: 'To check' }).filter({ hasText: 'Geography' })).toContainText('Check the small sample, then release the homework.');
  for (const a of others) await decide(page, a);
  await open(page, `teacher/9T/geography/release/${NAME}`);
  await expect(title(page)).toHaveText('Not ready to release'); // The new checks wait.
  for (const a of extra) await decide(page, a);
  await expect(title(page)).toHaveText('Ready to release');
  const name = geography.pupils.find((p) => p.pupil.id === one!.pupil_id)!.pupil.name;
  await expect(page.getByRole('listitem').filter({ hasText: 'changed to' })).toHaveText([`${name}, Q${one!.question_id.slice(1)}: ${one!.suggested_marks} changed to ${other}`]);
  await page.getByRole('button', { name: /^Release to/ }).click();
  await expect(page.getByRole('status')).toContainText('1 pupil sees a request to write the homework again.');
  await page.getByRole('link', { name: 'See what pupils see' }).click();
  await expect(title(page)).toContainText('Geography feedback');
});

test('the teacher can change the decision about an untidy paper', async ({ page }) => {
  await open(page, `teacher/9T/geography/${messy.id}/${NAME}/q1`); // A link to one answer opens the paper.
  await expect(title(page)).toHaveText(`${messy.name}: too untidy to mark`);
  await page.getByRole('button', { name: 'Ask for a tidier copy' }).click();
  await expect(title(page)).toContainText('Question');
  const list = page.getByRole('navigation', { name: 'Answers to check' });
  await list.getByRole('link', { name: messy.name }).first().click();
  await expect(page.getByRole('status')).toContainText('You asked for a tidier copy.');
  await page.getByRole('button', { name: 'Mark it as it is' }).click();
  await list.getByRole('link').filter({ hasText: 'Done: mark it' }).click();
  await expect(page.getByRole('status')).toContainText('You chose to mark this copy.');
});

test('the teacher can change the words of a shared pattern, or cancel', async ({ page }) => {
  const pupil = classes['9T'].pupils.find((p) => p.claims[0]?.subjects.length === 10)!, words = 'You often use a general word.';
  await open(page, `teacher/9T/all/${pupil.id}`);
  await page.getByRole('button', { name: 'Change the words' }).click();
  await page.getByLabel('What the pattern is').fill('Not these words');
  await page.getByRole('button', { name: 'Cancel' }).click();
  await page.getByRole('button', { name: 'Change the words' }).click();
  await expect(page.getByLabel('What the pattern is')).toHaveValue(pupil.claims[0]!.for_pupil.text);
  await page.getByLabel('What the pattern is').fill(words);
  await page.getByRole('button', { name: `Share with ${first(pupil.name)}` }).click();
  await open(page, `pupil/${pupil.id}`);
  await expect(page.getByRole('article', { name: pupil.claims[0]!.title })).toContainText(words);
});

test('when two marking runs disagree, the teacher must choose a mark', async ({ page }) => {
  // The saved homeworks have one run, so this test adds a second run to one long answer.
  const a = queue.find((x) => x.sample)!, q = questions.find((x) => x.id === 'q6')!, codes = q.scheme.map((s) => s.code);
  const answer = geography.answers.find((x) => x.pupil_id === a.pupil_id && x.question_id === 'q6')!;
  const second = codes.slice(0, 1), both = { ...answer, sample: false, extra_sample: false, suggested_marks: q.marks, awarded: codes, run_marks: [q.marks, 1], run_awarded: [codes, second], evidence: codes.map((code) => ({ code, line: 1 })), flag: { reason: 'runs_disagree', detail: 'The runs give different marks.' } };
  // On another long answer, the two runs agree that nothing is right.
  const zero = geography.answers.find((x) => x.question_id === 'q6' && x !== answer && x.pupil_id !== messy.id)!;
  const agreed = { ...zero, flag: null, suggested_marks: 0, awarded: [], run_marks: [0, 0], run_awarded: [[], []], evidence: [{ code: codes[0], line: 1 }] };
  await page.route(`**/data/${NAME}.json`, (route) => route.fulfill({ json: { ...geography, answers: geography.answers.map((x) => (x === answer ? both : x === zero ? agreed : x)) } }));
  await open(page, `teacher/9T/geography/${zero.pupil_id}/${NAME}/q6`);
  await expect(page.getByText('Both AI runs: 0')).toBeVisible();
  await expect(page.locator('.t-points li').first()).toContainText('No AI run gives it');
  await open(page, `teacher/9T/geography/check/${NAME}/${answer.pupil_id}/q6`);
  await expect(page.getByText('The two marking runs disagree')).toBeVisible();
  await expect(page.getByText(`Run 1: ${q.marks}. Run 2: 1.`)).toBeVisible();
  await expect(page.locator('.t-points li').first()).toContainText('Both AI runs give it, line 1.');
  await expect(page.locator('.t-points li').last()).toContainText('Run 1: yes. Run 2: no, line 1.');
  await expect(page.getByRole('button', { name: 'Choose a mark first' })).toBeDisabled();
  await page.getByRole('group', { name: 'Choose the mark' }).getByRole('button', { name: '1', exact: true }).click();
  await page.getByRole('button', { name: `Confirm 1 of ${q.marks}` }).click();
  await open(page, `teacher/9T/geography/release/${NAME}`);
  await expect(page.getByText('AI marks changed by you').locator('..')).toContainText('0'); // There was no single AI mark to change.
});

test('a homework with no untidy paper needs only the marks before its release', async ({ page }) => {
  const name = 'maths-3', r = homework(name);
  expect(r.pupils.some((p) => p.hand_back)).toBe(false);
  for (const a of r.answers.filter((x) => x.flag || x.sample)) await decide(page, a, a.suggested_marks, name);
  await expect(title(page)).toHaveText('Ready to release');
  await expect(page.getByText('Untidy papers decided')).toHaveCount(0);
  await expect(page.getByRole('status')).not.toContainText('write the homework again');
  await page.getByRole('button', { name: 'Release to 12 pupils' }).click();
  await expect(page.getByRole('status')).toHaveText('12 pupils can now see their marks, hints and next steps.');
});

test('the question screen explains an answer with no working, and a question with no mistake', async ({ page }) => {
  const bare = homework('maths-3').answers.find((a) => a.theme === 'no_working' && a.error_line !== null)!;
  await open(page, `teacher/9T/maths/question/maths-3/${bare.question_id}`);
  await expect(page.getByText('The page shows an answer only.')).toBeVisible();
  await open(page, `teacher/9T/maths/${bare.pupil_id}/maths-3/${bare.question_id}`);
  await expect(page.getByText('No working', { exact: true })).toBeVisible();

  // Every pupil gets full marks on one question in this copy of the homework.
  const r = homework('maths'), answers = r.answers.map((a) => (a.question_id === 'q1' ? { ...a, theme: null, suggested_marks: r.assignment.questions[0]!.marks } : a));
  await page.route('**/data/maths.json', (route) => route.fulfill({ json: { ...r, answers } }));
  await open(page, 'teacher/9T/maths/question/maths'); // With no question in the address, the first one shows.
  await expect(page.getByText('No pupil lost marks on this question.')).toBeVisible();
});

test('a released untidy paper says that the teacher asked for a tidier copy', async ({ page }) => {
  const { pupil } = homework('physics-2').pupils.find((p) => p.hand_back)!;
  await open(page, `teacher/9T/physics/${pupil.id}`);
  await expect(page.getByRole('region', { name: 'Homework 2' })).toContainText('You asked for a tidier copy.');
  await page.getByRole('link', { name: 'Look at the paper' }).click();
  await expect(page.getByRole('status')).toContainText('You asked for a tidier copy.');
  await open(page, `teacher/9T/geography/${messy.id}`);
  await expect(page.getByRole('region', { name: 'Homework 3' })).toContainText('The AI suggests that the pupil writes it again.');
});

test('a pattern in one subject shows only in that subject', async ({ page }) => {
  const pupil = classes['9T'].pupils.find((p) => p.claims[0]?.subjects.length === 1)!, claim = pupil.claims[0]!;
  await open(page, `teacher/9T/history/${pupil.id}`);
  await expect(page.getByText('The pattern of this pupil does not show in this subject.')).toBeVisible();
  await open(page, `teacher/9T/${claim.subjects[0]}/${pupil.id}`);
  await page.getByRole('article', { name: claim.title }).getByRole('link', { name: 'See the pattern, and share it with the pupil' }).click();
  await expect(page.getByRole('button', { name: `Share with ${first(pupil.name)}` })).toBeVisible();
});

test('the list of answers to check scrolls to the current one', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 700 });
  const last = queue.filter((a) => a.sample).at(-1)!;
  await open(page, `teacher/9T/geography/check/${NAME}/${last.pupil_id}/${last.question_id}`);
  const list = page.getByRole('navigation', { name: 'Answers to check' }), current = list.locator('[aria-current]');
  await expect(current).toHaveCount(1);
  expect(await list.evaluate((el) => el.scrollHeight > el.clientHeight)).toBe(true);
  await expect.poll(async () => { const [box, item] = [(await list.boundingBox())!, (await current.boundingBox())!]; return item.y >= box.y && item.y + item.height <= box.y + box.height; }).toBe(true);
});

test('the preview for the pupil shows a page also when the AI read each line', async ({ page }) => {
  const answers = geography.answers.map((a) => (a.pupil_id === messy.id ? { ...a, flag: null } : a));
  await page.route(`**/data/${NAME}.json`, (route) => route.fulfill({ json: { ...geography, answers } }));
  await open(page, `teacher/9T/geography/check/${NAME}/${messy.id}`);
  await expect(page.getByRole('img', { name: 'It is hard to read.' })).toBeVisible();
});
