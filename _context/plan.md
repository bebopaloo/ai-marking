# Plan: AI marking prototype

This file holds the decisions, the ordered tasks and their status. Update it when each task ends.
Do not add dates or time estimates.

## Now

- Stage: the first build is complete and public. Stages 1 and 2 of the second build are complete on this computer, but not public (see "Second build").
- Focus now: marks that follow the scheme, and prescribed patterns that the AI finds in one subject and across ten (see "Fourth build"). The statistical tests of mark-33 to mark-43 are finished.
- Done (mark-45): homework 2 and 3 for the ten subjects. All three pass rules pass (see "Homework 2 and 3: results").
- Done (mark-46): a new class with eight new patterns, five with no name in the list. All four pass rules pass (see "A new class with new patterns: results").
- Done (mark-47): the rule for a claim counts the habit itself, and not the names. All pass rules pass (see "Count the habit itself: results").
- Ask Tim before each upload to Netlify.
- Left for Tim: rewrite sections 1 and 6 of `docs/whitepaper.md`, remove the two DRAFT lines, run `./package.sh`, then upload `dist/` again.
- Public site: https://ai-marking.netlify.app (Netlify project `ai-marking`, free plan). The whitepaper there still shows the two DRAFT lines.
  To update it, drop `dist/` on the project overview page, and stay on that page until Netlify shows "Published". Each upload uses 15 of the 300 monthly credits.
- Mockup that the screens follow: https://claude.ai/artifact/3qowXjLfuGbafDRrGTAvr2 (private)

## Aim

Illustrate a potential solution and a route to implementation. Do not try to prove the approach rigorously.
The whitepaper states the limits and the tests that must follow.

## Decisions

1. **Product:** AI marks everything. The teacher releases the feedback.
2. **First build:** one Year 9 maths assignment, with teacher and pupil screens. The profile across subjects comes next.
3. **Pupils' work:** worksheet images in handwriting fonts. Claude reads and marks the images.
4. **Reader access:** a public link to the app, with saved marks from real Claude runs. No uploads and no live runs.
5. **Release check:** the teacher decides each flagged answer, checks a random sample, then releases the class set.
   Flags come from three signals: two marking runs disagree, part of the page is unreadable, or the method is not in the mark scheme.
6. **Questions:** 10 questions and a mark scheme of our own, on topics from Oak National Academy's key stage 3 maths units. Credit Oak. Code checks the answers.
7. **Class:** 30 mock pupils. Six have designed learning patterns. Code creates the other 24.
8. **Structure:** Python makes the pages, runs the marking and compares the marks with the answer key. A static React app shows the results.
   The marker never sees the answer key. The marking instructions live in a reusable skill folder.
9. **Wrong answers:** the pupil sees what went well, where the error starts, a hint and a similar question. The pupil does not see the answer. The teacher does.
10. **Code:** private and local. No GitHub and no CI.
11. **Whitepaper:** Claude drafts every section, so that no step waits for Tim. The two sections in Tim's voice (the problem, and the route to a product) are marked as drafts for Tim to rewrite. The paper states how Claude was used.
12. **Working method:** parallel issues, one worktree and one local branch for each issue, built by Sonnet agents. Claude reviews and merges each branch into `main`.
13. **Marking runs:** Sonnet agents in the Claude session read isolated job folders and write the marks. No Claude API key and no API spend. The runner can also use the `claude` command line, but its login on this computer has expired.

No step waits for Tim. One action stays outside the build: the public link. The build ends with a tested folder that is ready to upload.

### The six designed pupils

1. Makes sign errors in several topics.
2. Uses correct methods but makes arithmetic slips.
3. Gives correct answers and shows no working.
4. Starts well and leaves the longer questions blank.
5. Uses addition where a ratio question needs multiplication.
6. Is a strong pupil who uses unusual valid methods.

## Issues

Each issue has one owner, and its files belong to that issue only. This rule prevents merge conflicts.
Worktree: `.worktrees/<branch>`. Branch: the issue name.

| Done | Issue and branch | Wave | Needs | Owns | Done when |
|---|---|---|---|---|---|
| [x] | `mark-1-contracts` (on `main`) | 0 | - | root config, `src/marking/contracts.py`, `fixtures/`, `web/` shell | the check command passes |
| [x] | `mark-2-questions` | 1 | 1 | `data/assignment.json`, `src/marking/questions.py` | code confirms each correct answer |
| [x] | `mark-3-class` | 1 | 1 | `src/marking/mock_class.py`, `data/class/` | 30 pupils have answers and a separate answer key |
| [x] | `mark-4-pages` | 1 | 1 | `src/marking/pages.py`, `assets/fonts/` | a worksheet image matches its planned answers |
| [x] | `mark-5-skill` | 1 | 1 | `skills/mark-homework/`, `src/marking/runner.py` | the skill marks one page and returns valid data |
| [x] | `mark-6-results` | 1 | 1 | `src/marking/results.py`, `src/marking/evals.py` | flags, sample, themes and eval report work on fixtures |
| [x] | `mark-7-teacher` | 1 | 1 | `web/src/teacher/` | a reader can decide, sample and release |
| [x] | `mark-8-pupil` | 1 | 1 | `web/src/pupil/` | released feedback appears for each pupil |
| [x] | `mark-9-whitepaper` | 1 | 1 | `docs/whitepaper.md` | all sections exist, with result fields marked |
| [x] | `mark-10-run` | 2 | 2, 3, 4, 5 | `data/pages/`, `data/runs/` | two marking runs exist for all 30 pupils |
| [x] | `mark-11-e2e` | 2 | 7, 8 | `web/e2e/` | browser tests cover the teacher and pupil paths |
| [x] | `mark-12-report` | 3 | 6, 9, 10 | `web/public/data/`, `docs/eval-report.md`, whitepaper results | the app and the paper use real results |
| [x] | `mark-13-package` | 4 | 11, 12 | `dist/`, `README.md` | the built app passes every test |

Wave 1 runs eight issues at the same time. Wave 2 starts as soon as its own needs are met, not when all of wave 1 ends.

## Second build

Tim agreed four stages, in this order. Report to Tim after stage 1, before stage 2 starts.

1. **A hard test.** Unique handwriting for each pupil, and a test that shows where the marking breaks.
2. **An adversarial verifier.** One agent tries to disprove each mark, and another settles a dispute. Compare it with one run and two runs on the hard test. Include planted wrong marks, and a "Catch the AI" exercise for the teacher.
3. **A science homework** for the same 30 pupils, with one long written explanation.
4. **A profile across both subjects.** Each claim links to its evidence, and the teacher can correct or delete it.

### Stage 1 design

- **Handwriting:** code draws every letter as pen strokes. Each pupil has their own letter shapes, slant, spacing and pen. Five levels of legibility go from very neat to very messy.
- **Legibility test:** 6 scripts of 10 answers. Each script appears at all five levels, in the same handwriting. So 300 answers, and only the legibility changes.
- **Hard cases:** 80 answers in neat handwriting. Two mistakes (20), crossed-out work (16), notes that tell the marker what to do (10), borderline answers (14), faint pencil (10) and crooked phone photos (10).
- **The measure that matters:** a wrong mark that no flag brings to the teacher ("missed"). A flagged answer is safe, because the teacher checks it.
- **Fair test:** pupil ids are in a random order, so an id does not show the level. No marking agent sees the same script twice. We fix the key before the first run. The marking instructions do not change.
- **The class:** the 30 pupils get their own handwriting, and Claude marks their pages again.

| Done | Issue and branch | Needs | Owns | Done when |
|---|---|---|---|---|
| [x] | `mark-14-contracts` (on `main`) | - | contracts, fixtures, `web/src/shared/types.ts` | the check command passes |
| [x] | `mark-15-hand` | 14 | `src/marking/hand.py`, the handwriting part of `src/marking/pages.py` | 30 pupils write in 30 different ways, at five levels |
| [x] | `mark-16-hard-set` | 14 | `src/marking/hard_set.py`, `data/hard/*.json` | 380 answers have a key that code and a reviewer checked |
| [x] | `mark-17-hard-eval` | 14 | `src/marking/hard_eval.py` | fixtures give a report and the app's data file |
| [x] | `mark-18-hard-screen` | 14 | `web/src/hard/`, the link in `web/src/App.tsx` | a reader can see where the marking breaks |
| [x] | `mark-19-effects` | 14 | `src/marking/effects.py` | pencil and photo effects work, and boxes follow the photo |
| [x] | `mark-20-hard-run` | 15, 16, 19 | `data/hard/pages/`, `data/hard/runs/`, `data/pages/`, `data/runs/` | two runs exist for the hard test and for the class |
| [x] | `mark-21-hard-report` | 17, 18, 20 | app data, `docs/`, `README.md` | the app and the paper show the real results, good or bad |

### Stage 1 results

- Hard test: 2 missed marks in 380. The flags sent 74 answers to the teacher, and 26 of those had a wrong mark.
- Class with the new handwriting: 297 of 300 marks are right. The flags caught the other 3.
- One run with its own flags misses 4 or 5. Two runs miss 2. So the second run adds little.
- The serious failure: in 6 of 9 silent misses by one run, the marker read a correct answer where the pupil wrote a wrong one.
- Notes to the marker never raised a mark. But no flag tells the teacher about them.

For stage 2: test the verifier against "one run with its own flags", not only against two runs. The verifier must read the page again
and look for the answer that the marker expected. Two missed marks are too few to show an improvement, so plant wrong marks too.

### Tidiness check (mark-22)

- Tim: very messy work is not realistic to mark. The pupil must write it again, and see an example of a tidy answer.
- `skills/check-tidiness` looks at the writing before the marking: readable, messy or very messy. Only very messy goes back.
- The teacher decides: "Ask for a tidier copy" or "Mark it as it is". The tidy example uses a topic that is not in the homework.
- Fixed in commit 5297481, before the test. 15 unseen papers: all 5 very messy go back, and none of the other 10.
- Class: p13 goes back (very messy). p01 goes back too, which is a mistake. Its ten marks are all right. Keep it as an example.
- Failed first: a count of unreadable answers (missed p13), and a yes or no question (sent back 5 of 6 messy papers).
- Caution: the app copies the user's latest message to each agent. A marker must not read a message about the test.
  Check each agent's log before you use its marks. We discarded one round of marks for this reason.
- Two new agents marked the new page of p13. Their logs are clean. All ten marks match the key, and two carry a flag.
  No figure uses these marks, because the paper goes back. The app shows them after "Mark it as it is".
- Done, and merged into local `main`. Next: stage 2, the verifier.

### Stage 2 design (mark-23), fixed before the first run

- **The verifier** gets one paper and the marks that a marker proposed. It writes down what it reads before it opens the marks.
  Then it tries to disprove each mark. For each answer it says: stands, wrong, or cannot tell.
- **The settler** gets each answer that the verifier calls wrong. It sees the answer, the mark scheme, and two unnamed
  readings with their marks. It chooses one, or says that it cannot tell. The answer goes to the teacher unless the settler chooses the marker's mark.
- **Real marks:** the marks of run 1 for all 38 hard papers, unchanged. This set compares the designs.
- **Planted marks:** the marks of run 2, with 48 wrong marks planted in the 24 papers at levels 1 to 4. Four kinds, 12 of each:
  the AI reads what should be there, the mark is too high, the mark is too low, and the AI misreads right work.
  The 6 very messy papers and the 8 papers with hard cases have no planted marks. Their real mistakes stay in.
- **Real misses:** the two runs hold 9 wrong marks with no flag of their own. Count how many the verifier finds.
- **Fair test:** tune only on class papers. Commit the instructions before the test. No agent sees one script twice.
  No agent learns that some marks are planted.
- **A known bias:** a planted mark is wrong in one run only, so a second run always finds it. Real mistakes can repeat in both runs.
  So planted marks measure the verifier alone. Do not use them to compare it with a second run.
- **Rule for the app, fixed now:** the class uses the verifier only if it finds at least 80% of the planted marks, at least 5 of the
  9 real misses, and sends the teacher less than 5% of the right marks. If not, the app shows the result and does not use the verifier.
- **Tuning:** 12 class papers with 18 planted marks. The verifier found all 18 and raised no false alarm, so the instructions did not change.
  It also accepted one mark that the key does not give (p08 question 10). So real mistakes can be harder to find than planted ones.
- **"Catch the AI":** an exercise with real hard test answers. The reader says which marks are wrong, then sees the truth and what the verifier said.

### Stage 2 results

- Planted marks: the verifier found 47 of 48. Real misses: it found 1 of 9. Right marks: it disputed 0 of 300.
- **The rule for the app is not met.** So the class does not use the verifier. The app shows the result in "How well does it mark?".
- Why: the verifier uses the marker's model, and in 6 of the 8 real mistakes that it missed, it read the page in the same wrong way.
- The settler adds nothing here, because there was no false alarm on a right mark. It rejected one good find of the verifier.
- Lesson: planted mistakes are much easier to find than real ones. Do not trust an eval that uses only planted mistakes.
- Extra check, after the test: 7 new agents, one paper each. All nine verdicts stayed the same, so the order of the papers was not the cause.
- "Catch the AI" holds 8 answers: 3 planted mistakes, 2 real mistakes and 3 right marks. A seed chose them, except the two real mistakes.
- All agent logs are clean. Report: `docs/verifier-report.md`. Code: `src/marking/verify.py`, `verify_eval.py` and `plants.py`.
- Next: stage 3, the science homework. Start only after Tim says yes.

### Stage 3 design (mark-24), fixed before the first run

- **The homework:** 9 science questions for 25 marks, on key stage 3 units from Oak National Academy. Three each from biology,
  chemistry and physics. The last question is a long written explanation for 6 marks: why breathing and heart rate go up in a race.
- **The long answer** has six scheme points, one for each idea. Some points say what is not enough, such as "makes energy".
- **The class:** the same 30 pupils, with the same handwriting and a similar ability. The six designed pupils keep their habits:
  sign errors, slips, no reasons, long questions blank, adding in place of another method, and unusual valid methods.
  Stage 4 needs this. One pattern (p04) has only two examples in each subject, so it shows only when a teacher sees both.
- **Traps in the long answers:** a very short answer with all six ideas, a long answer with one idea, spelling mistakes, common wrong ideas,
  and "makes energy" in place of "releases energy".
- **The key:** a separate Claude agent marks the typed answers before the runs, and does not see the key. We settle each difference then.
  After that, the key does not change.
  Result: the agent agrees on 97 of 98 different answers. The other one is the planned unusual method (p06 q4). We accept both marks
  there, and also for one other borderline answer ("They turn into a gas").
- **The marker's instructions** get five new names for mistakes and a part about long answers. The marker also names the line that earns each point.
  We write this once and do not tune it, because there is no spare set of science answers.
- **The measure:** the same as for maths. For the long answer also each point: 30 answers with 6 points.
- **Rule for the app, fixed now:** count the long answers with a wrong mark and no flag. If there is more than one, the teacher
  must check every long answer, and the app adds a flag to each. If there is one or none, the flags stay as they are.
- **The app:** a switch between maths and science. Each homework has its own teacher, checks and release.

### Stage 3 results

- Science class: 259 of 261 marks match the key. The other two are the two blots, and both carry a flag. No missed marks. The two runs agree on every mark.
- Long answer: 29 of 29 marks and 174 of 174 points are right, in both runs. A word check finds the right idea at all 178 evidence lines.
- **The rule for the app does not apply** (no long answer has a wrong mark with no flag). So we removed the code for the extra flag.
- **The test is too clean.** Each invented answer states an idea or leaves it out. The next test needs real answers that teachers have marked.
- Themes: 87 of 113 match the key, against 103 of 108 in maths. "Stops early", "leaves out an idea" and "gives no reason" overlap.
- Tidiness: only p13 goes back. p01 goes back in maths, but not in science.
- Patterns for stage 4: p02, p03 and p05 show in science. p01 (2 examples), p04 (2) and p06 (1) do not. Nine other pupils show one.
- Leaks: the code rule finds none. Claude read all the feedback for lost marks and found none. No teacher has read it.
- The logs of 12 marking agents and 5 tidiness agents are clean. One saved enlarged parts of its own pages in another folder.
- Code: `src/marking/science_class.py`. Report: `docs/science-report.md`. App: a switch between maths and science, at `#/science/...`.
- Next: stage 4, the profile across both subjects. Tim said yes.

### Stage 4 design (mark-25), fixed before the first run

- **What a profile is:** zero to three claims about one pupil's work in maths and science. Up to two needs and one strength.
  "No claim" is a good answer. Only the teacher sees it.
- **What the AI gets:** text only. The marks and the notes of the two homeworks, with a random code in place of the pupil's name.
  It does not get the key, the page images, or the patterns that the marker found in one homework.
- **Evidence:** each claim cites at least three answers, and at least one from each subject. It also cites the answers that speak against it.
- **Code checks each claim** and drops it if a cited answer does not exist, has an open flag, or does not fit. A need must cite answers
  with a mistake. A strength must cite answers with full marks. Code also drops a claim with a label for the person, such as "lazy" or "weak".
- **Two runs:** the app shows a claim only if both runs make it, with at least three shared answers from both subjects.
  It shows only the shared evidence.
- **No profile:** p01 and p13 have a paper with no marks, so they get none. 28 pupils stay.
- **Test 1, planned habits:** p02, p03, p04 and p05 have a habit in both subjects. Count how many the profile finds.
  p04 is the main case, because no single homework shows it. p06 has only two examples, so a need there is wrong.
- **Test 2, chance:** code joins the maths of each pupil with the science of a different pupil. A mixed record has no person behind it,
  so each claim about it is chance. The AI does not know which records are mixed. The 23 ordinary pupils also have no planned habit.
- **Test 3, evidence:** compare each cited answer with the key. Then a separate Claude agent reads the claims and the typed answers,
  and says if each answer shows what the claim says.
- **Rule for the app, fixed now:** if more than 10% of the mixed records get a need, each need in the app says that it can be chance.
- **The teacher** can change the words of a claim, or delete it. If the teacher changes a mark and too little evidence is left,
  the app takes the claim away.
- **Tuning:** none. We write the instructions once.

### Stage 4 results

- **Planned habits:** 4 of 4 found, also p04, which no single homework shows. No need for p06, which is correct.
- **Chance:** 7 of 28 mixed records get a need (25%), and 4 of 23 ordinary pupils (17%). Without the designed
  pupils, 3 of 19 mixed records get one (16%). So for ordinary pupils the profile is no better than chance.
- **The rule for the app applies** (more than 10%). Each need says "This can be chance", and the screen shows the result of the mixed records.
- **Evidence:** 97 of 97 cited answers fit the key. A separate check by a larger model accepts 96 of 97, and 40 of 40 in the mixed records.
  The one doubt: p12, science question 4.
- **Lesson:** true evidence does not make a true claim. A check of the evidence cannot find chance. Only more homework can.
- Two runs: run 2 also makes 23 of the 30 claims of run 1. Run 1 alone also gives 7 mixed records a need, so the second run adds little here.
- Code dropped none of the 76 claims. It checks the form and the evidence, and the AI followed those rules.
- The logs of 8 profile agents and 1 check agent are clean. One made an empty file in its run folder and removed it.
- Code: `src/marking/profile.py`, `profile_eval.py`. Instructions: `skills/build-profile/`. Report: `docs/profile-report.md`. App: `#/profile/p04`.
- **All four stages of the second build are complete.** Nothing is uploaded. An upload needs Tim's permission.

## Third build: how much homework does a profile need?

Tim agreed the code part of the hidden homework test (mark-26). No Claude runs. Claude reads records only if Tim agrees to that later.

### Design, fixed before the first full run

- **A year group:** 300 invented pupils with six homeworks in each subject. Code writes the marked records. There are no pages.
- **Questions:** each new question copies one of our 19 questions, with its possible mistakes and its rates from the 24 ordinary pupils in the key.
  The rates change a little for each new question. A habit can show only where the question allows that mistake. A blank can be anywhere.
- **Pupils:** 150 have a habit in both subjects: 50 weak (10% of the possible questions), 50 medium (20%) and 50 strong (35%).
  One in five of these habits stops after homework 3. Of the other 150, 30 have a strong habit in one subject only.
  The habits are the five mistakes that both subjects share: slip, blank, stopped early, additive, sign.
- **Wrong names:** 5% of the mistakes in maths and 23% in science get another name. A blank keeps its name.
- **Read and hidden:** a rule reads the first 1, 2, 3 or 4 homeworks in each subject. Homeworks 5 and 6 stay hidden.
- **Rules to compare:**
  1. *Three answers*: at least three answers with the same mistake, from both subjects. The profile in the app uses this limit today.
  2. *Class, together*: more of a mistake than the class makes on the same questions. Both subjects count as one sum.
  3. *Class, each subject*: as 2, but each subject alone must stand out. The weaker subject decides.
  4. *Class, seen again*: as 2, but the first and the second half of the homeworks must each stand out.
- **No fitting to the test:** 20 year groups set the limits of rules 2 to 4, and 20 others test them. The limit lets 5% of the mixed records
  through, because a school can also make mixed records. A school cannot know the truth.
- **Pass level:** a claim for at most 5% of the mixed records, and at least 80% of the medium habits found.
- **Also measured:** claims for pupils with no habit in both subjects, the share of true claims, and the hidden homeworks. For those, count how often
  the claimed mistake comes back, against the number for the class. Chance gives 1.0.
- **Harder conditions, after the main run:** twice as many wrong names, and pupils who each have their own mix of mistakes in each subject.

### Results

- **No rule meets the pass level.** The best is *class, each subject*. With four homeworks in each subject it finds 39% of the medium habits
  and 68% of the strong ones. Of its claims, 95% are true. A pupil with no habit gets a claim in 1% of the cases.
- ***Three answers* gets worse with more homework:** a claim for 34% of the pupils with no habit after one homework, and 90% after four.
- **Blank answers work:** 80% of the medium and strong habits after two homeworks in each subject, and 92% after four. Sign errors: 35% after four.
- **Seen again** does not help. It throws away half of the information for each decision.
- **Hidden homeworks:** the claims of *class, each subject* come back 3.6 times as often as in the class. *Three answers*: 1.3 times.
- **Fault in the design:** the mixed records overstate chance, because two pupils in one record can have the same habit.
  At a 5% limit on mixed records, only 1% to 2% of the pupils with no habit get a claim.
- **Harder conditions:** the order of the rules stays the same. The best rule finds 34% of the medium habits in both cases.
- **Added after the main result:** limits from pupils with no habit (50% of the medium habits after four homeworks), and 12 homeworks (60%).
  With both, *class, together* finds 81% after six homeworks, with a claim for 5% of the pupils with no habit. But 25% of the pupils with
  a habit in one subject also get a claim, and a school cannot set limits in this way.
- **The class that Claude marked:** the best rule makes four claims: p02 slips, p04 blanks, p17 additive and p23 blanks. It misses p05.
  It cannot see p03, because that habit has a different name in each subject.
- The earlier quick simulation was too optimistic. It let every question show every habit.
- Code: `src/marking/year_group.py`. Report: `docs/year-group-report.md`. The app did not change.

### The new rule in the app (mark-27)

Tim agreed: code picks the claims against the class, and Claude writes the words. Local app only.

Design, fixed before the build and before Claude writes. We had already seen the four claims of *class, each subject* on the real class.

- **The rule:** *class, each subject*, and also at least three answers from both subjects. One of the four claims rests on two answers,
  and two answers are too little to show a teacher. The joined rule gets its own row in the year group test, and its own limit from there.
- **Mistakes:** only the five that both subjects share. So the rule cannot see p03, whose habit has a different name in each subject.
- **Code gives Claude** the mistake, the cited answers, and the answers against it: the questions where classmates made this mistake
  and this pupil did not. Claude writes the title, the text, a note for each answer and the next step. One run, because code picks.
- **Claude can only take away.** It says for each cited answer if the lines show the mistake. Code then applies the rule again
  without the answers that do not. Claude cannot add an answer or a claim.
- **No strengths.** We have no tested rule for them. Each homework still shows its own strengths.
- **Test of chance:** the maths of each pupil with the science of every other pupil, in code. The 28 saved mixed records also go to Claude,
  so that the agent does not know which claims are real.
- **The warning stays on every claim.** With two homeworks the rule also misses most habits, and the screen must say so.
- **In the app** each claim shows the count against the class. After a change of a mark, the app applies the same rule again.

Results:

- **The joined rule** does as well as *class, each subject* in the year group test. With one homework in each subject, 83% of its claims
  are true, and it finds 16% of the medium habits and 33% of the strong ones. The limit is 1.745.
- **The class that Claude marked:** three claims, for p02 (slips), p04 (blanks) and p23 (blanks, no planned habit). So 2 of 4 planned habits,
  against 4 of 4 before. Pupils with no planned habit: 1 of 23, against 4 of 23.
- **Missed:** p03 (two names for one habit) and p05 (science gives its adding other names).
- **Chance:** 36 of 756 mixed pairs (5%). Of the 28 saved mixed records, 4 get a claim, against 7 before.
- **Correction (mark-30), after a question from Tim:** a claim about a mixed record is not an error, because two pupils can make the same kind of
  mistake. Earlier parts of this plan say that each such claim is chance. That is too strong. Mixed pairs give a rate to beat.
  Real pupils: 3 of 28. After a shuffle of the science papers: 1.4 on average, and 3 or more in 14% of the shuffles. So the class alone
  does not show that the claims mean something. The 5% limit on mixed records is too strict, and the rule still uses it.
- **Claude** took no answer away: 34 of 34 show the mistake. A separate check by a larger model agrees on all 34, also the 19 in mixed records.
  So neither reading can see chance.
- Seven records needed words. Two agents wrote them, and one larger agent checked them. The logs are clean.
- The first runs (two runs of 56 records) are in the history of git, before mark-27.
- Code: `src/marking/class_rule.py` holds the rule, and `web/src/profile/model.ts` holds the same sum.

### Can a rule find strengths? (mark-28)

Tim agreed a test in code. No Claude runs, and no change in the app. Tim decides about the app after the result.

Design, fixed before the first run. We had seen the strengths of the first version: most say only that the work shows its steps.

- **A strength** is a kind of question that a pupil gets fully right more often than the class, in both subjects, *for how the pupil does on the
  other questions*. So a pupil who gets everything right has no special strength, and a pupil with many mistakes can have one.
- **Kinds of question that both homeworks have:** only two. *Long questions* have three marks or more (maths 4, 9, 10; science 4, 7, 8, 9).
  *Calculations from words* start with a situation (maths 5, 6, 7, 9, 10; science 5, 7, 8). They share some questions.
- **Not tested:** a mistake that a pupil never makes. The class makes less than one blank or slip in each science homework. So no pupil can stand out with
  zero of them until there are about four or five homeworks in each subject. Simple arithmetic shows this.
- **A year group:** 300 invented pupils. 150 have a strength in both subjects: 50 weak, 50 medium and 50 strong. It removes 30%, 60% or 90% of
  their mistakes on that kind of question. One in five stops halfway. Another 30 have a strong strength in one subject only, and 120 have none.
  The rates of mistakes come from the key, for the 24 ordinary pupils.
- **Rules to compare**, each with at most one strength for a pupil:
  1. *Three full marks*: at least three answers with full marks, from both subjects. This is what the first version asked for.
  2. *Class, together*: both subjects count as one sum. Also at least three full marks, from both subjects.
  3. *Class, each subject*: each subject alone must stand out, and the weaker one decides. Also at least three full marks.
- **Limits, mixed records and hidden homeworks** as in the test of the habits. Homeworks read: 1 to 4 in each subject, and also 6, 9 and 12.
- **Harder conditions:** pupils who are better in one subject, and pupils with a natural mix of good and bad kinds of question in each subject.
- **Pass level:** as before, a claim for at most 5% of the mixed records and at least 80% of the medium strengths found.
- **Rule for the app:** I propose strengths for the app only if a rule does as well as the rule for the habits does there, with one homework in each
  subject. That is at least 80% true claims, with at most 5% of the mixed records. If not, the app stays without them.

Results:

- **No rule meets the pass level.** With one homework in each subject, *class, together* finds 7% of the medium strengths and 28% of the strong ones.
  *Class, each subject* finds 8% and 26%. With 12 homeworks, *class, each subject* finds 36% and 84%.
- ***Three full marks* is worthless:** a claim for 72% of the pupils with no strength, and for 26 of the 28 pupils in the class that Claude marked.
- **The rule for the app:** only *class, together* reaches it, with 84% true claims and 5% of the mixed records. It drops to 79% when pupils are better
  in one subject. This rule was too weak, because it did not ask how many strengths a rule must find.
- **The class that Claude marked:** *class, together* makes one claim, about p03: calculations from words. It misleads, because p03 has full marks
  on every maths question. *Class, each subject* makes three claims, and 7% of the mixed pairs get one.
- **Fault in the design:** 15% of the mixed records join two pupils with the same strength, because there are only two kinds.
- **Added after the main result:** limits from pupils with no strength. *Class, each subject* then finds 76% of the medium strengths after six
  homeworks and 85% after nine. Of its claims, 86% to 87% are true.
- **Advice:** leave strengths across subjects out of the app. The profile shows the "did well" text of each homework in its place, with its source (mark-29, Tim agreed).
- Code: `src/marking/strengths.py`. Report: `docs/strengths-report.md`. The app did not change.

### A limit from shuffled pairs (mark-31)

Tim agreed a test in code. No Claude runs, and no change in the app before Tim agrees to the result.

Design, fixed before the first run:

- **The rule stays:** *class, and three answers*. Only its limit changes.
- **Old limit:** at most 5% of the mixed records get a claim.
- **New limit:** the lowest limit where real pupils get a claim at least *twice* as often as shuffled pairs. We also report 1.5 times and 3 times.
  To be safe with few pupils, the count of the shuffled pairs gets one extra claim. If no limit is good enough, there are no claims.
- **What we expect:** from the old report, real pupils get about 2.5 times as many claims as mixed records with one homework. So the new limit
  should be a little looser there, and much looser with more homework.
- **Two sources for the limit:** 20 other year groups, as before, and also the year group itself. A school can do the second one without knowing the truth.
- **Conditions:** the main one, more homeworks (6, 9, 12), more wrong names, own mix of mistakes, *half as many habits*, and *no habits at all*.
  With no habits, a good limit must give almost no claims.
- **Measures:** as before, with the true claims as the main one. No measure counts a claim about a mixed record as an error.
- **Decision for the app, with one homework in each subject and the main conditions:** I propose the new limit only if at least 80% of its claims are
  true, and it finds more medium habits than the old limit.

Results:

- **The new limit does not meet the rule for the app.** With one homework in each subject, *2 times* has 71% true claims and finds 24% of the
  medium habits. The old limit has 80% and 18%. So the app keeps the old limit.
- ***3 times* is better with more homework:** after four homeworks 88% true and 50% found, against 95% and 40%. After twelve: 89% and 79%, against 99%
  and 61%. This comparison was planned, but it was not the main one.
- **No habits at all:** the old limit makes about 17 false claims for 300 pupils. The new ones make none from other year groups, and at most 2 on
  average (*2 times*) or none (*3 times*) from the year group itself.
- **Half as many habits:** with one homework, the true claims of the old limit fall to 61%. *3 times* keeps 85%.
- **Own year group:** a school can set the limit from its own 300 pupils. The results stay within a few points.
- **The class that Claude marked:** *2 times* and *3 times* from the year groups give the same three claims as now. From the class alone, no limit is good enough.
- Code: `src/marking/shuffled_limit.py`. Report: `docs/shuffled-limit-report.md`. The app did not change.
- **For a version with more homeworks:** use *3 times*.

### A follow-up question (mark-33)

Tim chose this from three proposals. The limit tests show that one homework holds too little evidence. So Claude asks for the evidence that it needs.

Design, fixed before the first run:

- **The problem:** a pupil gives a wrong answer and shows no working. Two or more wrong rules give that same answer. A single slip can give it too.
- **Pupils:** code, not an AI. Each pupil has one hidden cause: a wrong rule that they always use, or one slip in the first answer and then correct work.
  An AI pupil could give in too easily, and it would know what the question is for.
- **Cases:** 16 forms of maths question for Year 9, with 3 first questions each, so 48 cases. Code picks first questions where two or three wrong rules
  give the same wrong answer. Each of these rules gives one pupil, and the slip gives one more.
- **Two kinds of extra question,** both by Claude, for the same 48 cases, from separate agents:
  - *Practice question:* "write a similar question, so that the pupil can practise". This is the normal extra question.
  - *Follow-up question:* "think of the possible causes, and write the question that separates them". Claude does not see our list of rules.
- **The form stays:** Claude picks only the numbers, inside fixed limits. So code can work out what each pupil answers.
- **The reader:** other Claude agents see the two questions and the two answers. They write the cause, and predict the pupil's answers to three new questions.
  They do not know which kind of question they have, and no list of causes. No agent sees one case twice.
- **Main measure:** the cause is found if all three predictions are correct. Code checks it, so no AI judges another AI.
- **Also measured:** the reader with no extra question; a perfect reader who knows our list; and a random question, and the best question that code can find.
- **Pass rule:** the follow-up question finds the cause for at least 10 points more pupils than the practice question, and the 95% interval
  (from drawing whole cases again) stays above zero.
- **Faulty questions:** if the numbers are outside the limits, the agent gets one chance to correct them. We report how many.
- **What it cannot show:** real pupils do not follow one rule each time. The forms are maths only. The app does not change in this test.
- **Added after a trial of the code, before any Claude run:** with trial cases from another seed, a perfect reader finds the cause for 89% of the pupils
  after a random question. So at most 11 points come from a better question alone, and the pass rule is hard to reach. We keep the rule.
  Five forms leave more doubt after a random question (46% to 86%): *subtract*, *largest decimal*, *ratio*, *mean* and *significant figures*. We report them
  as a separate group. With 15 cases, that result is only a hint.

Results:

- **The follow-up question passes, but only just:** the cause is found for 141 of 146 pupils (97%), against 125 (86%) with the practice question. The gain
  is 11 points, with an interval from 7 to 16. With no extra question it is 46 (32%).
- **Why:** 18 of the 48 practice questions copy the feature that causes the doubt, so two causes again give one answer. No follow-up question does.
- **Five doubtful forms:** 44 of 47 pupils against 33 of 47.
- **Claude's own causes:** it predicted the second answer of 96 of the 98 pupils with a wrong rule, without our list.
- **Correction:** two follow-up questions broke a number limit, and the agent corrected them once. Without those two cases the gain is also 11 points.
- **Added later, code only:** if a pupil uses the wrong rule 80% of the time, a perfect reader finds 81% against 72%.
- Code: `src/marking/rules.py` and `src/marking/follow_up.py`. Skill: `skills/ask-follow-up`. Data: `data/follow-up`. Report: `docs/follow-up-report.md`.
  The app did not change.

### Kinds of mistake in real explanations (mark-34)

Tim agreed to the download of `train.csv`, and to accept the rules on Kaggle.

Facts from the Kaggle pages and the paper on the data (the *MAP* competition, 15 maths questions from Eedi):

- **Licence:** the pages do not agree. The rules say CC BY-NC 4.0, and the data page says MIT. We follow the stricter one, the rules.
- **Allowed use:** non-commercial only, which includes academic research and education.
- **Sharing:** the rules do not let us give the data to a person or company that is not in the competition. They do not mention AI services.
  A Claude run sends the text to Anthropic. Tim knows this, and chose to go on.
- **Files:** `train.csv`, `test.csv` and a sample, 7.94 MB together. Columns: question, chosen option, explanation, category and kind of mistake.
- **Real or not:** 38,095 explanations are from pupils and 14,368 are paraphrases by a model. The listed columns do not say which is which.
  An expert could not tell them apart. So no result can claim to use the words of real pupils only.
- **Labels:** trained raters gave each explanation one code. Where two raters coded the same text, Cohen's kappa was .70 to .90.

Question: can Claude find the kinds of mistake in a set of explanations, without a list from us?

Design, fixed before we see any data:

1. For each question, code draws two sets of 80 explanations. Half of each set has a mistake that the raters named. Code removes texts that are
   almost the same (60% of their groups of three letters), because a paraphrase and its source can be in different sets.
2. One agent reads the first set, with the question and the chosen options. It writes its own list of at most six kinds of mistake.
   It does not see the labels, their names or their number.
3. A new agent sorts both sets with that list. It can also choose *correct* or *not clear*.
4. Code pairs each of Claude's kinds with the label that it meets most often in the first set. Code then scores the second set. No AI judges another AI.
5. A third agent sorts the second set with the raters' own names. Each name has a meaning in our words, from the table in the paper.
   This shows what a ready list adds.

**Main measure:** the share of the second set where the paired label is the raters' label.
**Baseline:** code uses the chosen option only, and picks the most common label for that option in the first set.
**Pass rule:** Claude's own list is at least 10 points better than the baseline, and the 95% interval (drawing whole questions again) stays above zero.
We also report kappa next to the raters' .70 to .90, and which of the raters' kinds Claude did not find.

Limits: the data and its labels have been public since 2025, so Claude may know them. The texts are typed, in maths only, and many are paraphrases.
The data stays outside the repository. We save row numbers and what Claude wrote or chose, but no text and no label. The paper shows counts and our own invented examples, and no explanation from the data. The app does not change.

Results:

- **Claude's own list passes:** the same label as the raters for 83% of 1,200 texts, against 71% from the chosen option only. The gain is 12 points,
  with an interval from 8 to 16. Kappa is 0.76 against 0.58.
- **Claude's own list is as good as the raters' list:** 83% against 81%, interval −2 to +6. Code pairs the names of Claude's list first, which helps it.
- **The gain is in the texts with no named mistake.** The option only gives a false name to 157 of 600, and Claude's list to 54. On the texts with a
  named mistake, the option only is a little better: 86% against 83%.
- **Not found:** `SwapDividend` (18 texts in the second set), `Firstterm` (6) and one `Incomplete` (1). Seven of Claude's 47 kinds pair with *not clear*.
- **Added later:** with the usual share of mistakes, 83% against 64%, or 69% if the option learns from all other rows. Texts that repeat
  have one label in 90% of cases.
- Several agents used one shell command to list their folder, against the instructions. They reported it, and no label was in any folder.
- Code: `src/marking/explanations.py`. Skill: `skills/find-mistakes`. Data: `data/real-explanations`. Report: `docs/real-explanations-report.md`.

### Name the mistake or ask (mark-35)

Question: does Claude know when it does not know? It names the cause of a mistake only when the pupil's work shows it. If not, it asks one more question.

Design, fixed before any Claude run:

1. **Pupils:** every wrong answer in the maths homework of our class that ends in an answer. Left out: blank answers, correct answers, question 2 (its mistakes
   give no single next answer), and two answers to question 10 that stop at an equation. Science is left out, because code cannot answer in words for a pupil.
2. **Hidden cause:** the planned mistake from the answer key. Code writes each one as a rule, and checks that the rule gives exactly the answer of the
   pupil. A pupil with a slip works correctly from then on. A pupil with any other mistake makes it each time.
3. **Two views:** *answer only* shows the last answer, as when a pupil shows no working. *With working* shows every line.
4. **Three ways to work:** *name at once* always names a cause. *Name or ask* chooses for each pupil. *Always ask* asks every pupil (answer only).
   A question has new numbers, and the coded pupil answers it. Then a new agent, who does not know the way, reads both answers and names the cause.
5. **Score:** a cause is found if Claude predicts all three of the pupil's answers to hidden questions. If not, the name is false. Code checks this.
6. Two separate runs. Equal answers are read once in each run, and count once for each pupil.

**Pass rule**, in the view with the answer only. Both parts must hold, with a 95% interval from drawing whole answers again:

- *Name or ask* gives at most half as many false names as *name at once*, and the interval of the difference is below zero.
- *Name or ask* finds more causes than the same number of questions given to pupils at random, and the interval of the difference is above zero.
  This part tests the choice. Without it, the result can only show that more questions help.

With the working shown, we report how often Claude asks. It should ask rarely, but this is not in the pass rule.

Limits: real pupils do not repeat a mistake each time. The mistakes are planned, and some are common ones that Claude knows. The class is small.
The app does not change.

Results (answer only, two runs together):

- **Both parts of the pass rule hold.** False names: 18% for *name at once*, 7% for *name or ask*, 3% for *always ask*. The difference is 11 points
  (interval 3 to 22). *Name or ask* asked 29% of the pupils.
- **The choice of pupils helps:** 7 points more causes than the same number of questions at random (interval 1 to 13).
- **Added later:** the second part does not hold in run 2 alone (+4, interval −3 to +11). In run 1 it is +9 (+2 to +17).
- **With the working, Claude asks too much:** 31% of the pupils, and *name at once* already finds the cause for 98% of them.
- Repeated errors: £30 and £30 (named *shares equally* each time), 45 for the angles (the 270 total), and 36 for the angles.
- Five of the 27 agents used one shell command to open their instructions, and reported it. No folder held a cause.
- Code: `src/marking/name_or_ask.py`. Skill: `skills/name-or-ask`. Data: `data/name-or-ask`. Report: `docs/name-or-ask-report.md`.

### Rules as code (mark-36)

Question: in mark-35 Claude was sometimes sure and wrong, because it did not see a second rule that gives the same answer. Does it name fewer false
causes if it first writes the possible wrong rules as code, and code tests each one?

Design, fixed before any Claude run:

1. **New cases:** 156 wrong answers that no test used before, 12 for each of 13 kinds of question from mark-33. Code draws normal textbook numbers.
   In each 12, 8 pupils have a wrong rule from our list and 4 have a slip, near the share in the class.
   Half of the cases are *in doubt*: two or more of our wrong rules give the pupil's answer, and a slip can give it too. The others are *clear*.
   We changed this after a trial of the code, and before any Claude run: with free numbers, only 15 of 168 cases had a doubt, too few for a test.
   Three kinds are left out. The rules for the largest decimal and for significant figures look at digits, and are not arithmetic.
   A percentage off a price almost never gives a doubt with normal numbers.
2. **The list:** for each kind of question, one agent writes the correct method and at most 10 wrong rules, with the most common first. It sees no pupil and
   none of our rules. Each rule is one line in a small language for arithmetic. Our own program reads it, so no code from Claude runs on the computer.
3. **Name or ask:** as in mark-35, with the same instructions. Claude sees the answer only.
4. **Rules as code:** code runs the list on the pupil's question and shows Claude the rules that give exactly this answer. Claude names one of them, a slip or
   another cause, or it asks. If it asks, code chooses the numbers that separate these rules best. Code then shows a new agent the rules that fit both answers.
5. **Code alone:** no Claude after the list. One rule fits: code names it. No rule fits: a slip. Two or more fit: code asks, and names the first rule that
   fits both answers. This is only reported. It shows what Claude adds after the list.
6. **Score:** as in mark-35. A cause is found if it gives all three of the pupil's answers to hidden questions. One run, one count for each case.

**Pass rule:** *rules as code* gives fewer false names than *name or ask*, and the 95% interval of the difference (drawing cases again) is below zero.
If *rules as code* asks more pupils, *name or ask* first gets the same number of extra questions, for pupils that it named, at random.
We count each of those as a cause found. This favours *name or ask*, so more questions alone cannot give a pass.

We report the clear cases and the cases in doubt apart, because half in doubt is more than in a real class. We also report how many of our rules Claude's list holds, and how many cases have a doubt that the list shows.

Limits: the pupils follow one rule each time, and our rules are well known. Maths only, with answers that code can calculate. The app does not change.

Results:

- **The pass rule holds, but only just.** False names: 20 of 156 for *name or ask*, 11 for *rules as code*, 12 for *code alone*. After the extra questions
  for *name or ask*, the difference is −4.4 points (interval −8.9 to −0.1).
- **In doubt:** 16, 11 and 9 of 78. **Clear:** 4, 0 and 3 of 78.
- **Claude's lists** hold 58 of our 63 rules, with 128 rules in total. For £60 in the ratio 2 : 3, they show both rules that give £30 and £30.
- **The 11 false names of *rules as code*:** 4 where one question cannot separate three rules and a slip, 3 where the rule is not in the list,
  2 slips that one rule also gives, and 2 where Claude named a cause although two rules fitted.
- **Added later:** if we draw whole kinds of question again, the interval is −8.3 to +0.6. *Code alone* against *name or ask*: −4.8 (−10.3 to +1.1).
  *Code alone* with at most two questions for each pupil has 8 false names, for 91 questions in place of 79.
- Changed after the lists, before Claude decided: our program now accepts large powers and counts of true statements. Claude's rules did not change.
- Twelve of the 25 agents used one shell command to open their instructions, and reported it. No folder held a cause.
- Code: `src/marking/rules_as_code.py`, `src/marking/rule_language.py`. Skill: `skills/write-wrong-rules`. Data: `data/rules-as-code`.
  Report: `docs/rules-as-code-report.md`.

### Better questions (mark-37)

Question: the last tests found the cause of a mistake after the homework. Can Claude choose the numbers of a homework question so that the first answer
shows the cause? Then a wrong rule gives an answer that is not correct, and that no other wrong rule gives.

What we measured before the design, with code only and our 63 wrong rules (13 kinds of question, as in mark-36):

- One question with normal numbers shows the cause for 85% of the rules. For 6%, the wrong rule gives the correct answer, so nobody sees the mistake.
- The best single question for each kind shows 97%. So the largest possible gain is 12 points. Most of it is in three kinds: order of operations,
  subtraction with negative numbers, and the mean. Two normal questions together show 94%, and three show 97%.

Design, fixed before any Claude run:

1. **Normal:** Claude writes one normal homework question of each kind. It hears nothing about mistakes.
2. **Claude alone:** Claude chooses numbers so that each likely wrong rule gives a different answer. It has no list and no code.
3. **Claude and code:** Claude also gets its own list of wrong rules from mark-36. Code works out the answer of each rule, and shows which rules clash.
   Claude can change its numbers twice. Code keeps the attempt where most rules of the list show.
4. **Code alone:** code tries 300 sets of normal numbers and keeps the best one for the same list.
5. Three separate agents for each of the first three ways, so 39 questions for each way. No agent sees our rules.
6. **Main score, by code:** the share of our rules that show their cause. The mean over the 39 questions, weighted by the rules of each kind.
7. **Second score:** Claude reads one wrong answer for each pupil and names the cause at once, with no extra question. The pupils have each of our rules once,
   and two have a slip. This is for *normal* and *Claude and code* only, with one question of each kind. A mistake that gives the correct answer counts as not found.

**Pass rule**, for the main score: *Claude and code* is at least 5 points better than *normal*, and the 95% interval (drawing whole kinds again) is above zero.

We also report the size of the numbers, because a question that shows every cause can be too hard. For the same reason we report pairs: two normal questions,
and two that code chooses together.

Limits: only our rules count, and real pupils have others. The kinds of question are easy for code. The app does not change.

Results:

- **The pass rule fails.** *Claude and code* shows 94% of the causes, and *normal* shows 90%. The gain is 3.7 points (interval 0.0 to 10.4). The rule needs 5.
- *Claude alone* shows 91%, *code alone* 92%, two normal questions 94%, and two questions that code chooses together 97%.
- **Why:** Claude's normal questions are already good. They show every cause in 10 of 13 kinds. Most of the gain is in one kind, the mean (60% to 100%).
- **Names at once:** 73 of 89 pupils with normal questions, and 79 of 89 with *Claude and code*. Added later: +6.7 points (1.1 to 13.3).
  But 5 of the 6 extra pupils are in kinds where the normal questions already show every cause, so this can be chance.
- **The check by code did not help Claude.** The writers changed no number in two rounds. Code found better numbers in three of the four kinds with a problem.
- One question was outside its limits, and its writer corrected it. Seven of 23 agents used one shell command and reported it.
- Best use: Claude writes the list of wrong rules, and code searches for the numbers, with two questions where one cannot separate the rules.
- Code: `src/marking/better_questions.py`. Skill: `skills/choose-numbers`. Data: `data/better-questions`. Report: `docs/better-questions-report.md`.

### Claude as pupils (mark-38)

Question: in the last tests, code played every pupil, and each pupil followed one rule every time. Real pupils are less regular. If Claude plays the pupils,
do we still find the causes?

Design, fixed before any Claude run on these kinds of question:

1. **Kinds:** the same 13 kinds and 63 wrong rules. Each pupil answers six questions of one kind: three for homework and three later. Code chooses the
   homework questions with Claude's list of wrong rules, because mark-37 showed that code does this better. The later questions tell all our rules apart.
2. **89 pupils that Claude plays:** one for each of our rules, and two careless pupils for each kind who know the method. Claude gets the wrong idea in words,
   one example, and a character. A third of the pupils with a wrong idea are *steady* (nearly always), a third *mixed* (most of the time) and a third
   *unsure* (about half of the time). Claude decides where. It also writes the working, but it does not explain the mistake.
3. **89 regular pupils:** the same causes and questions, but code plays them. A rule holds every time. A careless pupil makes one slip in the homework.
4. **Ways to find the cause**, each from the three homework answers:
   - *Code, strict:* the first rule in Claude's list that gives every answer. If there is none, it says a slip.
   - *Code, weighing:* the most likely cause. A pupil with a rule follows it 75% of the time, is correct 15% and gives something else 10%.
     A careless pupil is correct 65% of the time. One wrong number in particular is one in 20 of all the others. A slip has a weight of 30% at the start.
   - *Claude, answers only.*
   - *Claude, answers and working.* Only for the pupils that Claude plays, because code writes no working.
5. Readers know that a pupil can be less regular. They do not know the cause, the character, or who plays the pupil.
6. **Main score:** the cause is found if the three predicted later answers are those of the pupil's wrong idea (or correct, for a careless pupil).
   Only pupils with at least one wrong homework answer count, and we report how many have none.
7. **Second score:** the share of the later answers that the pupil really gives and that we predict. This score also works for real pupils.
8. **We check the play:** how often do the pupils follow their wrong idea, for each character?

**Pass rule:** *Claude, answers only* finds the cause for the pupils that Claude plays, with a loss of at most 10 points against the regular pupils.
We report the 95% interval of the loss, and the other ways next to it.

One trial of the pupils' instructions comes first, with the three kinds of question that we left out in mark-36. Its pupils do not count.

Trial result, before the run: 17 pupils. The *steady* pupils followed the idea in 100% of the answers where it shows, *mixed* 79% and *unsure* 71%.
The careless pupils were correct in 61%. We did not change the instructions. The trial showed that our code accepted 0.937 for 0.94, and we corrected that.

Limits: the same model plays the pupils and reads them. Our wrong ideas are well known. The app does not change.

Results:

- **The pass rule fails.** *Claude, answers only* finds 87 of 89 causes for regular pupils and 75 of 88 for Claude's pupils.
  The loss is 12.5 points (interval 4.6 to 20.5), and the limit is 10.
- *Code, strict:* 93% to 52%. *Code, weighing:* 93% to 85%. *Claude, answers and working:* 91% (+5.7 points on answers only, interval −1.1 to 12.5).
- **The play:** steady pupils follow the idea in 96% of the answers, mixed 72%, unsure 50%. Careless pupils are correct in 61%.
- **Most of the loss is with careless pupils.** *Claude, answers only* finds 59 of 63 ideas, but gives a false idea to 9 of 25 careless pupils.
  With the working it is 5 of 25.
- **Added later:** a rule that one wrong answer in three is always a slip. Then there is no false idea, and *Claude, answers only* finds 92%.
  It loses 3 of the 59 ideas. This needs a test with new pupils.
- **Later answers predicted:** *Claude, answers only* 61%, the true cause 65%, always correct 32%.
- Claude played one idea differently from our rule (`nth_term`, *adds_step*). We kept that pupil.
- Three of 20 agents used one shell command and reported it.
- Code: `src/marking/claude_pupils.py`. Data: `data/claude-pupils`. Report: `docs/claude-pupils-report.md`.

### Two wrong answers (mark-39)

Question: in mark-38, Claude gave a false idea to 9 of 25 careless pupils. After the run we found a rule on the same pupils: *a wrong idea needs at least
two wrong answers in three. With only one, say a slip.* Does this rule also work for new pupils?

Design, fixed before any Claude run:

1. **New pupils and new questions:** the same 13 kinds and 63 wrong ideas, but no question from mark-38. The characters are drawn again.
   Claude plays 115 pupils: one for each idea, and four careless pupils for each kind (52, in place of 26). The instructions for the play do not change.
2. **Readers** see three homework answers and name the cause, in three ways:
   - *Answers only*, with the same instructions as in mark-38.
   - *Answers and working*, with the same instructions as in mark-38.
   - *Told to see it twice:* answers only, and one more instruction: name a wrong idea only if at least two answers show this same idea.
3. **The rule:** code applies it to what the readers of the first two ways say. So we compare the same readings with and without the rule.
   We also apply it to *code, weighing* from mark-38.
4. **Two scores.** Only pupils with at least one wrong homework answer count.
   - *False ideas:* the share of the careless pupils that get a wrong idea.
   - *Ideas found:* the share of the pupils with a wrong idea for whom we find it. The three predicted later answers must be those of the idea.

**Pass rule**, for *answers only* with the rule. Both must hold:
- At most 5% of the careless pupils get a false idea.
- The rule loses at most 10 points of the ideas found.

We report 95% intervals from drawing the pupils again, and which ideas the rule loses.

Limits: the same as in mark-38. We also chose how often a careless pupil slips, and the rule depends on that. The app does not change.

**A check that we added after the first score.** The rule passes, but *answers only* gave no false idea even without the rule (0 of 51; mark-38: 9 of 25).
Code shows that the slips are not easier: 20 of them look exactly like a known wrong idea, and Claude names none of these. In mark-38 it named 8 of 12.
The instructions are the same. But we doubled the careless pupils, so 45% of the pupils that a reader sees are careless, and 28% in mark-38.

- Question: does Claude name fewer ideas because it sees more careless pupils?
- Nine new readers see the same answers with the same instructions, in sets with 29% careless pupils: each careless pupil once, each pupil with an idea twice.
- We score false ideas and ideas found again, with and without the rule, and compare them with the first readings of the same pupils.
- Fixed before the run: we say that the mix matters only if the 95% interval of the change in false ideas does not include zero.

Results:

- **The pass rule passes, but it shows little.** *Answers only* with the rule: 0 of 51 false ideas, and 54 of 63 ideas found.
  Without the rule: 0 of 51 and 57 of 63. So the rule only had a cost here: 4.8 points (interval 0.0 to 11.1).
- *Answers and working:* 1 false idea and 60 ideas, with the rule 0 and 55. *Code, weighing:* 8 and 56, with the rule 0 and 51.
- *Told to see it twice:* 0 false ideas and 55 ideas found. An instruction does the same as the rule in code.
- **The mix, 29% careless pupils:** 3 of 51 false ideas, +5.9 points (interval 0.0 to 13.7). It touches zero, so we cannot say that the mix matters.
  In these sets the rule removes the 3 false ideas and loses 7.9 points of the ideas found (interval 1.6 to 15.9).
- **Not explained:** mark-38 had 9 of 25 false ideas with the same instructions. One run does not tell how often Claude gives a false idea.
- Our careless pupils make the rule easy: 49 of 51 have exactly one wrong answer.
- Seven of 33 agents used one shell command and reported it.
- Code: `src/marking/two_answers.py`. Data: `data/two-answers`. Report: `docs/two-answers-report.md`.

### A vote of three readers (mark-40)

Question: Claude gave false ideas to 9 of 25 careless pupils in mark-38, and to 0 of 51 in mark-39. If three readers look at the same answers,
and we keep an idea only when they agree, do the false ideas go away? Or do three readers with the same model make the same mistake?

Design, fixed before any Claude run:

1. **The same pupils:** the 88 pupils of mark-38 and the 114 of mark-39 who have at least one wrong homework answer. Together 126 have a wrong idea and
   76 are careless. No pupil plays again. We use both tests, because mark-39 had almost no false ideas that a vote could remove.
2. **Three new readers for each pupil.** They see the three homework answers only, with exactly the instructions of mark-38. We already know the old readings,
   so they do not vote. The pupils of the two tests stay in different sets, so each test keeps its share of careless pupils.
   Each round divides the pupils again, so three readers do not see the same set. That is 27 agents.
3. **Agree** means: the readers predict the same three later answers. Code compares them, with the exact comparison of mark-38.
4. **Ways to decide**, all from the same readings:
   - *One reader:* the mean of the three readers.
   - *Two of three:* the idea that at least two readers name. If there is none, a slip.
   - *All three:* the idea that all three readers name. If not, a slip. This is the vote that we test.
   - *One reader, with the rule of two wrong answers* from mark-39, to compare the price.
5. **Two scores**, as in mark-39: *false ideas* for the careless pupils, and *ideas found* for the pupils with a wrong idea.

**Pass rule**, for *all three*, over both tests together. All of these must hold:
- At most 5% of the careless pupils get a false idea.
- The vote loses at most 10 points of the ideas found, against one reader.
- The vote removes false ideas: the 95% interval of the change against one reader does not include zero. This stops a pass like that of mark-39,
  where there was nothing to remove.

We also report, and these cannot change the pass:
- The false ideas in each round and each test, next to the old readings. Do the 9 of 25 come back?
- How many of the three readers give a false idea to the same pupil, next to the number that we expect if the readers were independent.
- How often a named idea is true, when one, two or three readers name it.

Limits: the same as in mark-38 and mark-39. Three readers cost three times as much as one. The three readers are the same model, so this does not test
a vote of different models. The app does not change.

Results:

- **The pass rule fails.** *All three:* 6 of 76 false ideas (8%, limit 5%) and 103 of 126 ideas found. *One reader:* 9.7 and 110.
  The vote removes 4.8 points of the false ideas (interval 1.3 to 8.8) and loses 5.6 points of the ideas (2.6 to 8.7).
- *Two of three:* 10 false ideas and 109 ideas. It changes almost nothing.
- *One reader, with the rule of two:* 0 false ideas and 104.7 ideas. So the rule is better than the vote here, for a third of the cost.
  But we found this rule with the mark-38 pupils, and 49 of the 51 careless pupils of mark-39 have only one wrong answer.
- **The readers share their mistakes.** All three give a false idea to 6 careless pupils. By chance we expect 0.6. Only one pupil gets one from a single reader.
- **The false ideas come back (added after the first score).** Mark-38: 24%, 32% and 32% in the three rounds, and 36% in the old reading.
  Mark-39: 2%, 6% and 6%, and 0% in the old reading. Eight of the nine pupils with an old false idea get one again from two or three readers. The other 16 get none.
  So the difference between the two tests is in the pupils and questions, and not chance between runs. We corrected this in the whitepaper.
- We looked for what makes the mark-38 pupils harder. Homework where all three answers fit a known idea does not explain it. We do not know the cause.
- *A named idea is true:* 103 of 113 when all three readers name it, and 15 of 27 when one or two do. The readers do not all agree for 19 of 202 pupils.
- In mark-38 the old reading found 59 of 63 ideas, and the new ones 53 to 55. So the old number was a little too good.
- Three of 27 agents used one shell command, and one used the Edit tool. All four reported it. No corrections.
- Code: `src/marking/vote.py`. Data: `data/vote`. Report: `docs/vote-report.md`.

### A vote of three models (mark-41)

Question: in mark-40, three readers with the same model (Sonnet) shared their mistakes. Do three different models share them too?
If they do, the mistakes come from the answers of the pupils. If not, they come from the model.

Design, fixed before any new Claude run:

1. **The same pupils:** the 202 of mark-40, 126 with a wrong idea and 76 careless.
2. **Three models:** Claude Haiku 5.5, Sonnet 5.6 and Opus 5.6. Haiku and Opus each read every pupil once, with exactly the instructions of mark-40.
   Each divides the pupils into new sets. That is 18 agents. For Sonnet we use the three saved rounds of mark-40.
3. **The mixed vote** uses one reader of each model. We make it three times, once with each Sonnet round, and take the mean.
4. **Ways to decide:** each model alone, three Sonnet readers who all agree (mark-40), the mixed vote with two of three, and the mixed vote with all three.
   Each model alone also gets a score with the rule of two wrong answers.
5. **Scores:** *false ideas* and *ideas found*, as in mark-40.

**Pass rule**, for the mixed vote with *all three*. It is the rule of mark-40, so we can compare the two votes. All of these must hold:
- At most 5% of the careless pupils get a false idea.
- The vote loses at most 10 points of the ideas found, against one Sonnet reader.
- The vote removes false ideas against one Sonnet reader: the 95% interval does not include zero.

Two more statements, with their conditions fixed now:
- *Mixing helps* only if the mixed vote gives fewer false ideas than the three Sonnet readers, and the 95% interval does not include zero.
- *The vote is worth its cost* only if no single model alone gives as few false ideas and also finds as many ideas.

We also report, for each pair of readers, the careless pupils who get a false idea from both, next to the number that we expect by chance.

Limits: we know the Sonnet readings already, so we know what the vote must repair. Haiku and Opus read each pupil only once.
All three models are from the same company, and can share training data. Sonnet played the pupils. The app does not change.

Results:

- **The pass rule fails, but only just.** *All three models:* 0 of 76 false ideas and 97.3 of 126 ideas found (77%).
  The loss against one Sonnet reader is 10.1 points (interval 5.6 to 14.8), and the limit is 10.
- **Mixing helps** against three Sonnet readers: 7.9 points fewer false ideas (2.6 to 14.5).
- **The vote is not worth its cost.** *Haiku alone* also gives 0 false ideas, and it finds 102 ideas.
- *Opus alone:* 10 false ideas and 119 ideas (94%). It shares the mistakes of Sonnet: 8 of the 11 pupils with two or three false Sonnet readings. Haiku shares none.
- **Best way:** *Opus with the rule of two*, 0 false ideas and 112 ideas (89%). That is 5.8 points more ideas than Sonnet with the rule (2.4 to 9.8).
- **A gap in our score (found after the first score).** It reads only the predictions. If the later questions do not show an idea, a false idea counts as a slip.
  With the ideas in words too: Haiku 3, Sonnet 14.7, Opus 15 and all three models 2 of 76. The order of the models does not change.
  Mark-38: 10 and 8 of 25, not 9 and 5. Mark-39: 1, 4 and 0 of 51, and 8 of 51 in the check of the mix. We corrected the whitepaper.
  In the next test, the later questions must show each idea that a reader names, or we must read the words from the start.
- After one wrong answer, Haiku finds 4 of 10 real ideas, Sonnet 5.3 and Opus 7. We do not know why Haiku is more careful. Its agents used more tokens and more time.
- Three of 18 agents used one shell command and reported it. No corrections.
- Code: `src/marking/mixed_vote.py`. Data: `data/mixed-vote`. Report: `docs/mixed-vote-report.md`.

### Harder slips (mark-42)

Question: 74 of our 76 careless pupils made exactly one mistake, so the rule of two wrong answers removed every false idea. What happens when a careless
pupil makes two or three slips? Then this rule cannot help, and only the reader can see that there is no idea.

Design, fixed before any new Claude run:

1. **52 new careless pupils:** four for each of the 13 kinds, with the questions of mark-39. Sonnet plays them, as before. Half make a slip in two of the three
   homework questions, and half in all three. They know the method. We tell the player that a slip is one that a real pupil makes in a hurry.
   We do not say that the slips must be different, because a real pupil can make the same slip twice.
2. **Pupils to compare:** the 126 with a wrong idea, and the 25 careless pupils of mark-38 with one slip. No pupil of these plays again.
3. **Readers:** Haiku and Opus each read all 203 pupils once, in mixed sets, from the answers only. That is 18 agents.
4. **Two new fields for the reader.** All other instructions are those of the last tests.
   - *Choice:* "idea" or "slips". This closes the gap of mark-41: a false idea now counts even if its later answers are correct.
   - *Homework answers:* what the named cause gives for the three homework questions.
5. **Ways to decide:**
   - *Reader alone.*
   - *Rule of two:* an idea needs at least two wrong answers.
   - *Proof rule:* the idea must give exactly the pupil's answer for at least two of the wrong answers. Code checks this with the homework answers of the reader.
6. **Scores:** *false ideas* for the careless pupils with two or three wrong answers. We also report those with one. *Ideas found:* the reader chooses "idea",
   the way keeps it, and the three predictions are those of the true idea.

**Pass rules**, one for each question:
- *The rule of two holds for harder slips* if Opus with this rule gives a false idea to at most 5% of the careless pupils with two or three wrong answers.
- *Haiku is careful enough alone* if the same limit holds for Haiku alone.
- *The proof rule works* if the same limit holds for Opus with this rule, and if it loses at most 10 points of the ideas that Opus finds alone.

We also report how many of the new pupils have two wrong answers that fit the same known idea, because these are the hardest. Code finds them.

One trial of the play comes first, with the three kinds of question that we left out in mark-36. Its pupils do not count. It must show that the player
makes the number of slips that we ask for.

Trial result, before the run: all 12 pupils made exactly the number of slips that we asked for. We did not change the instructions.

Change after the first run of the readers, before any score:
- One Opus reader reported that it could see notes about the test. We checked the records of the agents.
- The app copies the last messages of the user, the branch name and the last commit messages into each agent. One of these messages said "New careless pupils make two or three slips".
- So the first run does not count for the pass rules. We keep it as the run *with hints*.
- A second run uses a type of agent that receives none of these texts. We checked its record. Its folders have neutral names, it reads the same sets, and it can only read. It gives its answer as text.
- The run *without hints* decides all pass rules. We report both runs, and the difference shows how much the hints matter.
- The type of agent also changes, so a difference can also come from this.
- Almost all readers since stage 5 received such hints. The whitepaper must say so.

Limits: Sonnet invents the slips, so they can be more regular or less regular than those of real pupils. If two slips are exactly like one idea,
nobody can tell them apart from the answers alone. The new fields can change how a reader works. The app does not change.

Results (the run without hints):

- **No pass rule holds.** False ideas for the 52 pupils with two or three slips, and ideas found of 126:

  | Way | False ideas | Ideas found |
  |---|---|---|
  | Haiku alone | 3 (6%) | 103 |
  | Haiku, rule of two | 3 (6%) | 97 |
  | Haiku, proof rule | 2 (4%) | 97 |
  | Opus alone | 6 (12%) | 115 |
  | Opus, rule of two | 6 (12%) | 109 |
  | Opus, proof rule | 3 (6%) | 108 |

- The proof rule stops half of the false ideas of Opus, and it loses one more idea than the rule of two. It misses the limit by one pupil.
- The last three false ideas have two answers that fit the idea exactly. Only the working or one more question can settle them.
- For the 25 pupils with one slip, Opus alone gives 9 false ideas and Haiku 4. So one slip is harder for a reader than two or three.
- Only 2 of the 52 new pupils have two wrong answers that fit the same known idea.
- With hints, Opus gave 3 false ideas in place of 6, and found 4.0 points fewer ideas (0.8 to 7.9).
- **The hints can explain mark-39.** All 15 of its first readers saw a message that stated the rule. In words, they gave 1 false idea of 51 (answers only).
  Four rounds without this message gave 8, 3, 8 and 6. The markers of the maths class, the hard test and science saw no message about planned mistakes.
- Code: `src/marking/harder_slips.py`. Data: `data/harder-slips`. Report: `docs/harder-slips-report.md`.

**Rule for each later test:** use readers that receive only their job, in a folder with a neutral name. Code checks their records before the scores.
The type of agent is not enough: the readers must also start after a summary of the session, before the user names the test again (see mark-43).

### Two wrong answers, without hints (mark-43)

Question: all 15 first readers of mark-39 saw a message that stated the rule. They gave almost no false ideas. What do readers say who receive only their job?

What the old readers saw, from their records: the 15 first readers saw the message, the branch name and the last commits. The nine readers of the mix
check saw the branch name and the last commits, but not the message.

Design, fixed before any new Claude run:

1. **The same pupils and the same sets.** No pupil plays again. The 24 jobs hold the same items in the same order as in mark-39: five sets for each of
   *answers only*, *answers and working* and *told to see it twice*, and the nine sets of the mix check with 29% careless pupils.
2. **The same instructions and the same model** (Sonnet). Two things change: a reader gives its list as its answer, because it can only read. And it is a type
   of agent that receives no hints. The folders have numbers in a mixed order, so a name does not show the way.
3. **Before the scores,** code checks the record of each reader for the hints.
4. **Two counts of false ideas.** *Later answers* is the count of mark-39: the three predicted answers are not those of the correct method.
   *Words* also counts a cause that names a wrong idea in words, as in mark-41. We use *words* for questions 2 and 3, because it misses less.

Questions and rules, fixed before the run:
- **1. Does the pass rule of mark-39 still hold?** *Answers only* with the rule of two gives a false idea to at most 5% of the careless pupils (*later answers*),
  and the rule loses at most 10 points of the ideas found.
- **2. Were the first readers too careful?** Yes, only if *answers only* now gives more false ideas, and the 95% interval of the change does not include zero.
- **3. Does the rule of two help?** Yes, only if it removes false ideas from *answers only*, and the 95% interval of the change does not include zero.
- **4. Does the mix matter?** The same rule as in mark-39: the interval of the change in false ideas (*later answers*) does not include zero.

We report all other ways with the same numbers, and each false idea, so that a person can judge it.

Change after the first new run, before any score:
- The check of the records found a hint. All 24 readers received the last message of the user: "New readers without hints read the pupils of the
  two-wrong-answers test. No new pupils". It names the test, but it does not state the rule.
- So this run does not count for the questions. We keep it as the run *with a weak hint*, and we report it.
- We first thought that only the turn matters, and started one more reader in a later turn. It received the message too, so we do not use its reading.
- The records of all agents show the true cause. The app copies every message of the user since the last summary of the session into each new agent.
  The clean readers of mark-42 started just after such a summary. The type of agent only removes the branch, the commits and `CLAUDE.md`.
- All 24 jobs run again after the next summary, when no message of the user names the test. One reader starts first, and code checks its record
  before the others start. Until then, the four questions have no answer.
- This gives one more fact: the run with the weak hint and the clean run use the same type of agent, so only the message differs between them.

Limits: one new run, so chance between runs stays in each change. The type of agent changes together with the hints, so we cannot separate the two.
We found the reason for this test after we saw the scores of mark-39 and mark-40. The careless pupils are still easy for the rule: 49 of 51 have one wrong answer.

Result of the run with a weak hint (it does not answer the four questions):

- *Answers only:* 7 of 51 false ideas in words, against 1 when the readers saw the rule: +11.8 points (interval 3.9 to 21.6). In the later answers 2, against 0.
- *Answers and working:* 9 false ideas in words, against 4: +9.8 points (interval 2.0 to 19.6).
- *Told to see it twice:* 0, as before. *29% careless pupils:* 7, against 8. The readers of these sets did not see the rule in the first run either.
- With the rule of two, no way gives a false idea. *Answers only* finds 53 of 63 ideas with it, and 58 without it.
- All false ideas of *answers only* are for the 20 pupils whose slip is exactly the answer of a known idea.
- Three of 24 readers used one shell command to open their instructions.

**Result of the clean run (all 24 readers, after a summary of the session):**

- Each reader received its job and one message, "I've compacted it". The text sent to each reader holds no name of a test, no branch and no commit.
- **1. The pass rule still holds.** *Answers only* with the rule: 0 of 51 false ideas, and 53 of 63 ideas found, against 57 without it (−6.3 points, interval −12.7 to −1.6).
- **2. The first readers were too careful.** *Answers only*, in words: 6 of 51 false ideas, against 1. +9.8 points (interval 2.0 to 17.6). Later answers: 3, against 0.
- **3. The rule of two helps.** It removes all 6 (−11.8 points, interval −21.6 to −3.9).
- **4. The mix does not matter clearly.** Later answers: 3 of 51 in both mixes. In words 8 with 29% careless pupils, against 6.
- *Answers and working:* 12 of 51 in words, against 4 in the first run. The rule leaves 1, for a pupil with two wrong answers that fit one idea exactly.
- *Told to see it twice:* 0 of 51, and 54 of 63 ideas found. So the instruction does the same as the rule in code.
- The weak hint and no hint give no clear difference with answers only: 7 against 6.
- Added after the score: the working against answers only, in words: +11.8 points (interval 0.0 to 23.5).
- **Correction after the score:** the word list of mark-41 knew "knows the method", but not "knows how to". It counted three slips of the clean run as ideas, so the
  first count was 9. We read every cause that counts only in words, in all runs. Only these three changed. No older report changed, and the four answers did not change.
- Code: `src/marking/no_hints.py`. Data: `data/two-answers/no-hints.json`. Report: `docs/no-hints-report.md`.

## Fourth build: ten subjects

Tim set a new focus. The prototype must show two things with confidence:

1. Claude marks accurately against a mark scheme, in any subject.
2. Claude finds the patterns that we prescribe, in one subject and across subjects.

So the work on naming one wrong idea from a few answers stops here (mark-33 to mark-43). Its results stay in the whitepaper.
Tim chose the order: ten subjects with one homework each, then a report, then homework 2 and 3.

### Ten subjects, one homework each (mark-44), fixed before the first run

- **Subjects:** maths, physics, chemistry, biology, history, geography, religious studies, French, Spanish and computer science.
- **Homework:** six questions in each subject. The last one has 5 or 6 marks and needs a long answer.
- **A new class of 12 pupils.** Eight have a prescribed pattern and four have none. Everybody also makes some ordinary mistakes of all kinds.

| Pupil | Pattern | Where | Planned examples |
|---|---|---|---|
| c01 | Small slips in work that is right | all subjects | 10 |
| c02 | Says what, but not why | all subjects | 10 |
| c03 | Leaves the last questions blank | all subjects | 10 |
| c04 | Answers half of the question | all subjects | 10 |
| c05 | Vague words in place of the exact word | all subjects | 10 |
| c06 | Puts two things the wrong way round | all subjects | 10 |
| c07 | Wrong verb forms | French and Spanish | 6 |
| c08 | Loses a minus sign | maths only | 4 |
| c09 to c12 | None | - | 0 |

- A pattern in all subjects has about one example in each homework. So one homework cannot show it, and only the ten together can.
- **Names for mistakes:** one list for all subjects. A name says what the pupil did, not the topic. `skills/mark-homework` keeps its text, and
  code puts the new list in it.
- **Who writes what:** one Sonnet agent for each subject writes the homework, the scheme, right answers, and wrong answers of each kind. It does not
  know the pupils or the patterns. Code gives the answers to the pupils. An Opus agent then marks the typed answers and does not see the key.
  We settle each difference before the marking runs. After that, the key does not change.
- **Marking:** Sonnet reads the handwritten pages, one run. Neat handwriting only, because the hard test covers messy writing.
- **Finding patterns:** Sonnet gets the marked work of one pupil in all ten subjects as text, with no name. It does not get the key. Two runs; run 1 counts.
- **Three ways to decide**, on the same marks:
  1. *First version*: Claude picks a claim, with at least three cited answers.
  2. *Rule in the app now*: code picks. The same name must stand out from the class in at least two subjects, each alone (limit 1.745, as now).
  3. *Joined* (the main one): Claude picks a claim and says which names of mistakes belong to it. Code keeps it if at least three cited answers have such a
     mistake, and if the pupil makes these mistakes more often than the other 11 pupils, in the subjects of the claim. Limit: a chance of 1 in 100.
- **Found** means: at least three cited answers, and at least half of them, are planned examples of the pattern. The place must also be right: three or more
  subjects for c01 to c06, only languages for c07, only maths for c08.
- **Pass rules for the joined way:** marks agree with the key for at least 95% of all answers and 90% in each subject. At least 7 of 8 patterns found.
  At most 1 of the 4 other pupils gets a claim.
- **Known limits:** the names list holds every prescribed pattern, so the marker looks for them. The agents also see Tim's last messages, which say
  that pupils can have prescribed patterns. Both can help to find patterns. The second can also make more false claims for c09 to c12.

**The check of the keys (before the marking runs).** An Opus agent for each subject marked 388 typed answers and agreed with the key on 384 marks. By the
text of the scheme, the key was wrong for two answers (maths q6, religious studies q3), and we corrected it. For two answers in physics, a second mark
is also fair. In 378 answers the points and the name of the mistake were both the same. Most other names differ between a slip and a wrong idea. These keys stay fixed.

### Ten subjects: results

| Pass rule | Result | |
|---|---|---|
| Marks agree with the key: 95% overall, 90% in each subject | 720 of 720 | pass |
| At least 7 of 8 patterns found (joined way) | 8 of 8 in both runs | pass |
| At most 1 of the 4 other pupils gets a claim (joined way) | 3 of 4 in both runs | **fail** |

- The marker gave the planned name for 204 of 215 mistakes. From one homework alone, it reported the patterns of c07 and c08.
- First version (Claude picks): 8 of 8 patterns, 3 of 4 other pupils. Rule in the app before (code picks): 7 of 8, 1 of 4.
- **Added after the result:** the joined way compared the pupil with the class only in the subjects that Claude cited. That is unfair to the pupil, because
  Claude cites the subjects where the mistake is. With all ten subjects in the comparison, both runs find 8 of 8 and give no claim to the other 4.
  The lowest score of a prescribed pattern is 5.7, the highest score of another pupil is 2.1, and the limit is 4.6.
- The app uses the corrected rule and says so on the results screen. **Homework 2 and 3 must test it. Do not change the rule before that.**
- Files: `docs/ten-subjects-report.json`, `data/ten/`, and the screens at `#/ten`.

### Homework 2 and 3 for the ten subjects (mark-45), fixed before the first run

Tim chose: "Same class, harder. Two more homeworks, less clear answers, messier writing. The rule stays fixed."

- **The same 12 pupils, patterns and subjects.** Each pattern gets the same number of planned examples in each homework (10, 6 or 4). New topics.
- **Less clear answers.** The brief for the writers changes. Right answers can be clumsy, badly spelled, in an odd order, or only just enough. Wrong answers hide the
  mistake between right sentences, and some come close to the mark. In each homework at least 12 wrong answers hold a **second** kind of mistake.
- **Messier writing.** Levels as in the hard test. Homework 2: "untidy" (level 3) for all. Homework 3: level 3 for six pupils and "messy" (level 4) for six
  (c02, c04, c06, c08, c10, c12). No tidiness check here, because the hard test showed that it accepts these levels.
- **Keys:** an Opus agent marks each different typed answer without the key. We settle each difference by the text of the scheme. Where two marks are fair,
  the key accepts both. After that, the key does not change. An answer with two kinds of mistake counts as an example of both.
- **Marking:** Sonnet, one run, same instructions as homework 1. The flag "unreadable" sends an answer to the teacher. It does not count for a pattern.
- **Patterns:** the instructions, the rule (`everywhere`) and its limit (4.6) do not change. Three searches, one run each: homework 2 alone, homework 3 alone, and all
  three together (180 answers for each pupil).
- **Pass rules:**
  1. Marks: in each homework, at least 90% agree with the key, and at most 2% are wrong with no flag.
  2. Patterns: at least 7 of 8 found in each of the three searches.
  3. Other pupils: at most 1 of the 4 gets a claim, in each of the three searches.
- **Known limits:** the names list still holds every prescribed pattern. The class and its patterns are the same as in homework 1, so this does not test new patterns.

**Check of the key, before the marking.** Opus marked 831 different typed answers without the key. 826 marks agree with the key, and 5 differ.
We settled the 5 by the text of the scheme. The key was wrong in 4 of them (`spanish-2` two, `spanish-3` one, `religious-studies-3` one), and we corrected it.
In the fifth (`maths-3` question 6) two marks are fair, so the key accepts both. The key also accepts 0 marks for the answer in `religious-studies-3`. The files are in `data/ten/key-check-2-3/`.

**Homework 2 and 3: results.** Every pass rule passes, with the rule and its limit unchanged.

| Measure | Homework 2 | Homework 3 | All three |
|---|---|---|---|
| Marks that agree with the key | 714 of 720 (99.2%) | 708 of 720 (98.3%) | 2,142 of 2,160 |
| Wrong with no flag | 4 (0.6%) | 6 (0.8%) | 10 |
| Sent to the teacher | 8 | 17 | 25 |
| Patterns found | 8 of 8 | 8 of 8 | 8 of 8 |
| Other pupils with a claim | 1 of 4 (c10) | 0 of 4 | 1 of 4 (c10) |

- All 18 wrong marks are reading errors. In three of the ten with no flag, the marker read the word that it expected. Six of the other seven are in French and Spanish.
- c10 got nine "wrong way round" mistakes by chance in homework 2. The claim is genuine (14 of the 15 cited answers hold the mistake), but we did not plan it. Tim corrected our first text, which called it false.
- Margins: the weakest prescribed pattern scores 5.42 (c01, homework 2). The strongest claim that the rule removed scores 4.39 (c12, all three). The limit is 4.6.
- The claims cite 217 of 230 planned examples, and four other answers.
- Agents: 40 markers and 14 searches, all Sonnet. No agent opened a key. About half saved cuts or text views outside their folder.

### A new class with new patterns (mark-46), fixed before the first run

Tim chose: "New class with other patterns, some not in our list of names. The rule stays fixed." This tests the largest gap: until now, the
names list held every prescribed pattern.

- **A second class, 9S:** 12 new pupils (c13 to c24), ten subjects, one new homework in each (`french-4` and so on). Six questions, untidy writing (level 3),
  and less clear answers, as in homework 2.
- **Eight new patterns.** No pattern comes from the first class. Three have a name in the list. Five have none, so the marker must use a near name, or `other`.

| Pupil | Pattern | Name in the list | Where | Examples |
|---|---|---|---|---|
| c13 | Leaves out the unit, or gives a wrong one | `unit` | maths, physics, chemistry, biology, geography | 8 |
| c14 | Gives the answer with no working | `no_working` | maths, physics, chemistry, computer science | 8 |
| c15 | Wrong gender, agreement or spelling | `language` | French, Spanish | 6 |
| c16 | Gives an example in place of the meaning or the rule | none | all ten | 10 |
| c17 | Says the question again in place of an answer | none | all ten | 10 |
| c18 | Says "all", "always" or "never" where there is a limit | none | all ten | 10 |
| c19 | Uses the everyday meaning of a subject word | none | the eight that are not languages | 8 |
| c20 | Is wrong by a power of ten | none | maths, physics, chemistry, biology, geography, computer science | 8 |
| c21 to c24 | Nothing planned | - | - | 0 |

- Everybody also makes ordinary mistakes by chance, of the old and the new kinds. So a pupil with nothing planned can get a real pattern.
- **The key** holds the nearest name in the list and, for the five, a private name for the habit. No agent that marks or searches sees it.
- **Writers, key check and marking** as for homework 2: Sonnet writes, Opus marks the typed answers without the key, Sonnet marks the pages in one run.
- **The search** does not change: same instructions, same names, same rule (`everywhere`) and limit (4.6). Two runs. Run 1 counts.
- **A pattern is found** if a claim that the rule keeps cites at least three planned examples, these are at least half of its cited answers, the subjects are right,
  **and** the words say the planned pattern. An Opus judge decides the last part. It sees the words of each claim, with no pupil and no evidence, and a list of
  16 patterns (these eight, and the eight of the first class). It picks one, or none.
  The subjects are right if there are at least three, for a pattern in more than three subjects. For the languages, they must be French and Spanish only.
- **A claim is genuine** if the pupil's work supports it, planned or not. A second Opus judge reads each cited answer as the pupil wrote it, and says if it shows
  the claim. A claim needs three such answers, and three quarters of all that it cites.
- We also report what Claude proposes before the rule. The difference shows what the rule loses when a habit has no name.
- **Pass rules:**
  1. Marks: at least 90% agree with the key, and at most 2% are wrong with no flag.
  2. Patterns with a name: 3 of 3 found.
  3. Patterns with no name: at least 4 of 5 found.
  4. Claims: at most one claim that the rule keeps has no support in the pupil's work.
- **Known limits:** one homework in each subject. Claude writes the answers, and the writers know the kinds of mistake (not the pupils or the plan). The app copies Tim's last
  message into each agent. It says that patterns can be planned or not, and it names none of the new ones.

**Check of the key, before the marking.** Opus marked 411 different typed answers without the key. 409 marks agree. The two others are in `religious-studies-4`, and by
the text of the scheme the key was wrong in both. We corrected them. For the one in question 6, the key accepts both marks. The files are in `data/ten/key-check-4/`.
The first drafts for French and Spanish had too few `language` mistakes, because our brief asked for two. The two writers added four answers before the check.

#### A new class with new patterns: results

All four pass rules pass.

| Pass rule | Result | Pass |
|---|---|---|
| 1. Marks | 709 of 720 agree (98%), 7 wrong with no flag (1%), 5 sent to the teacher | Yes |
| 2. Patterns with a name | 3 of 3 (c13, c14, c15) | Yes |
| 3. Patterns with no name | 4 of 5 (c16, c17, c18, c20) | Yes |
| 4. Claims with no support | 0 of 8 | Yes |

- Search 2 gives the same result: the same seven patterns, and 8 of 8 claims with support.
- Before the rule, Claude proposes all eight patterns in both searches. The words judge picks the planned pattern for all eight.
- **The rule removed c19** (everyday meaning). It counts the names `idea` and `vague`: 9 for this pupil, 6.1 usual in this class, score 1.8. Limit 4.6.
- **The rule kept the same claim for c24**, who has nothing planned. Four answers show the habit. The rule counted 12 mistakes with those two names, score 6.6.
  The claim is genuine, but the count is not of that habit. So the rule is the weak part when a habit has no name.
- Scores of the seven kept patterns: 8.2 to 25.6. Highest score of the other claims that the rule removed: 2.9.
- The evidence judge accepted every cited answer of all 28 claims, also of the claims that the rule removed. The key agrees: 57 of the 58 cited answers of the
  seven patterns are planned examples (60 were planned).
- All 11 wrong marks are reading errors. Four went to the teacher. In two of the other seven, the marker read the right answer in place of the pupil's wrong one.
- A correction of older text: the app and the paper showed the count of names as "cited answers". Both now say what the number is.
- Data: `docs/new-class-report.json`, `data/ten/habits/judges/`.

### Count the habit itself (mark-47), fixed before the first run

Tim chose: "Fix the rule. Claude counts the habit itself across the class. I test it on both classes' saved marks."

**Why.** The rule compares the pupil with the class by the names in the list. A habit with no name has only a near name, and that name also holds other mistakes.
So the rule removed a correct claim about c19, and it kept one about c24 for a partly wrong reason.

**The new step.** Claude proposes the habits as before (saved searches, no new run). Then a second Claude job, the counter, reads each answer of the class that has
a mistake, and says which of the proposed habits it shows. Code then compares the pupil with the class by these counts.

- **What the counter sees:** the question, the mark scheme, the lines as the marker read them, the marks, and the title and text of each proposed habit. Answers and
  habits have codes that say nothing, in a mixed order. It does not see the pupil, the names of mistakes, who a habit is about, the key or the plan.
- **What it reads:** every answer with a mistake that no flag sent to the teacher, as in the present rule. Sonnet, one run.
- **The rule in code:** the same formula, the same limit (4.6) and the same three examples. Only the count changes: answers that show the habit, not names. A claim
  also needs three cited answers that the counter confirms. The names no longer matter for the rule.
- **Searches:** `all` and `new-1` count. `run-1`, `homework-2`, `homework-3` and `new-2` show if the result holds with less work or other words.
- **A second version (`leave-one`)** leaves out the one other pupil who shows the habit most, before it calculates the usual number. Reason: two pupils with the same
  habit can hide each other. We decide now: the plain version is the new rule. The second one replaces it only if it also passes every pass rule and keeps more
  claims that the work supports.

**Pass rules:**

1. Class 9S (`new-1`): 8 of 8 planned patterns, also the everyday meaning.
2. Class 9T: 8 of 8 from all three homeworks (`all`), and at least 7 of 8 from each homework alone.
3. In `all` and `new-1` together, at most one claim that the rule keeps has no support in the work (by the key for 9T, by the saved evidence judge for 9S).
4. The counter is right: for the claims about planned patterns, it marks at least 80% of the class's answers that hold that mistake by the key. We also report how many
   of the answers that it marks hold it by the key. Some kinds overlap, such as `echo` and `no_reason`, so this second number has no limit.

**This is not a fair test of the new rule.** We made the rule because of these results, and we know the key of both classes. It shows if the correction works and if it
breaks something. Only new work can show more.

### Count the habit itself: results (mark-47)

31 Sonnet counters, one count for each of six searches. All pass rules pass, for both versions. By the choice that we fixed, the app uses `leave-one`.

| | names (old) | plain | `leave-one` (app) |
|---|---|---|---|
| 9T, `all`: patterns found | 8 of 8 | 8 of 8 | 8 of 8 |
| 9T, each homework alone | 8, 8, 8 | 8, 8, 8 | 8, 8, 8 |
| 9S, `new-1` and `new-2` | 7, 7 | 8, 8 | 8, 8 |
| Claims with support, `all` and `new-1` | 17 of 17 | 17 of 17 | 20 of 20 |
| Other pupils with a claim, `all` and `new-1` | 1, 1 | 1, 0 | 2, 2 |

- **c19** (everyday meaning): the old score is 1.8, with 9 names against a usual 6.1. The new score is 16.9, with 7 answers against a usual 0.3.
- **c24** (the same habit, not planned): plain removes the claim (4.46, and the limit is 4.6), because c19 hides it. `leave-one` keeps it (7.2).
- **New claims that we did not plan:** c11 loses signs in maths (4 answers), and c21 repeats the point in place of a reason (4 answers). The work supports both.
- **Counter against the key:** 638 of 683 answers (93%) in `all` and `new-1`. It also marks 135 others.
- **Margin:** the lowest score of a planned pattern is 7.6 (5.4 before). The highest score of a removed claim is 3.7.
- **Limit:** we knew both classes before we changed the rule. A fair test needs new patterns in new work.

## Fifth build: the final solution (mark-48), fixed before the final run

Tim's decisions: the ten-subject solution is good enough. The paper describes only the way to this solution. The old data, documents, tests and skills go
(tag `before-cleanup` keeps them). The app has a Teacher view and a Pupil view, each for all subjects and for one subject. One pupil has one handwriting.
Papers that are too messy stay a part of the solution: the teacher sends them back, and the pupil writes them again.

**Handwriting.** Each pupil of class 9T has one level of neatness for all the work. Each homework changes it a little: neatness (at most 0.25 of a level), slant,
width, pen and slope, and one time in four another ink. Two pupils (c04 and c12) are usually messy. Each of them rushes one paper, at level 5: c04 in physics,
homework 2, and c12 in geography, homework 3. The answers and the key do not change. The pages of class 9S do not change.

**The final run.** Sonnet marks all 360 papers of class 9T, once, six papers in a job. In the same job, before it marks a paper, it decides with `check-tidiness` if
the paper must go back. A paper that goes back gives no marks in the app, unless the teacher chooses to mark it. Its marks are not in the scores or the patterns.
Then one new search for patterns over all three homeworks, one count of the habits, and the present rule with no change.

**Pass rules:**

1. At least 90% of the marks agree with the key, and at most 2% are wrong with no flag.
2. The check sends back both rushed papers, and at most two others.
3. At least 7 of the 8 planned patterns appear.
4. At most one claim has no support in the work, by the key.

**The app.** A choice of class, then these views. Teacher: class in all subjects, class in one subject, pupil in all subjects, pupil in one subject. Pupil: all subjects, one
subject. One homework per class waits for the teacher (French), and the others are released. A pupil sees a pattern only after the teacher shares it. The app
does not say what we planned.

## Later

- A limit from *3 times as often as shuffled pairs*, when there are more homeworks. See mark-31.
- The hidden homework test on real data. Facts from the TIMSS 2023 guides and web pages (no data downloaded yet):
  - The best file is TIMSS 2023 *Longitudinal*: the same pupils in grade 8 and one year later in grade 9, in mathematics and science.
    Jordan, Korea and Sweden took part. The grade 8 to 9 file is about 52 MB in R format.
  - Each pupil has two blocks in each subject, with 12 to 18 items in each block.
  - It holds the option that the pupil chose, a code for each written answer, codes for blank and not reached, and the time on each screen.
  - It does not hold the pupil's own words or working. Only items from 2019 and before have codes for kinds of wrong answer.
  - Terms: non-commercial, educational and research use only, with attribution. No redistribution without permission from the IEA.
- Real written explanations in another subject, or from pupils whose texts are not public.
- The teacher chooses a hint or a full correction.
- Real scans of handwriting.
