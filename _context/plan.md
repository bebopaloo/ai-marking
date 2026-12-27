# Plan: AI marking prototype

This file holds the decisions, the tasks and their status. Update it when each task ends.
Do not add dates or time estimates.

## Now

- The final solution for ten subjects is complete and public (mark-48 and mark-49).
- Public site: https://ai-marking.netlify.app (Netlify project `ai-marking`, free plan). It shows the version of mark-49, with the two DRAFT lines in the whitepaper. Local `main` also has the favicon (mark-52) and the new whitepaper (mark-53 to mark-59), which wait for the next upload. The other changes (mark-51) do not change what a visitor sees.
- **Ask Tim before each upload to Netlify.** To update it, drop `dist/` on the project overview page, and stay on that page until Netlify shows "Published".
  Tim does this step: the folder is 66 MB, and the browser tool of Claude sends at most 10 MB. The `netlify` command can also do it after `netlify login`.
- The tests run 99% of the Python code, and 98% of the lines and 96% of the branches of the app (mark-51). `check.sh` fails if one file is below 90%.
- `pnpm` asks to approve an agent skill in `monocart-coverage-reports`. We do not need it, so do not approve it.
- Tim rewrote sections 1 and 6 of `docs/whitepaper.md` and edited the rest (mark-53).
- The git tag `before-cleanup` holds everything that the final solution does not use: the two first classes, the tests of other approaches, their reports and the long plan.

## Aim

The prototype must show two things clearly:

1. Claude marks work accurately against a prescribed mark scheme.
2. Claude finds prescribed patterns in a pupil's work, in one subject and across subjects.

It illustrates a possible solution and a route to build it. It does not try to prove the approach rigorously. The whitepaper states the limits.

## Decisions

1. **Product:** the AI marks everything. The teacher releases the feedback.
2. **Pupils' work:** images of handwritten pages. Claude reads and marks the images. One pupil has one handwriting, with a little change between homeworks.
3. **Wrong answers:** the pupil sees what went well, where the mistake starts, a hint and a similar question. The pupil does not see the correct answer. The teacher does.
4. **Release check:** the teacher decides each flagged answer, checks a random sample, then releases the homework.
5. **Untidy papers:** the teacher asks for a tidier copy, or marks the page as it is. The pupil gets the request with a tidy example of a different question.
6. **Patterns:** Claude proposes, Claude counts in the class, and code decides. A claim is genuine if the pupil's work supports it, planned or not.
7. **Who sees a pattern:** the teacher. The pupil sees it only after the teacher shares it, in words that the teacher can change.
   The demo starts with each pattern that crosses subjects as shared. A pattern in one subject waits for the visitor.
8. **The app:** a Teacher view and a Pupil view, each for all subjects and for one subject. The app does not say what we planned.
9. **Structure:** Python makes the pages, prepares the jobs and compares the marks with the key. A static React app shows the results. No server, no uploads, no live runs.
10. **Isolation:** no job folder holds the answer key or the planned answers.
11. **Claude runs:** agents in a Claude Code session. No API key and no API cost. Sonnet marks and finds patterns. Opus checks the keys. No model that costs more than Opus.
12. **Code:** public at https://github.com/bebopaloo/ai-marking. No CI. One branch for each task, merged into local `main`. Ask Tim before each push.
13. **Whitepaper:** Claude drafts it. Tim rewrites the problem and the route to a product. It describes only the way to the final solution.
14. **Runs:** fix the design and the pass rules here, and commit them, before a run. Report the result, good or bad.

## The final run (mark-48)

The design below was fixed before the run.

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

**Results.** All four pass rules pass.

| Measure | Class 9T, final run | Class 9S, earlier run |
|---|---|---|
| Marks that agree with the key | 2,139 of 2,148 (99.6%) | 709 of 720 (98.5%) |
| Sent to the teacher | 21 | 5 |
| Wrong with no flag | 3 (0.1%) | 7 (1.0%) |
| Papers sent back | the two rushed papers, and no others | not tested |
| Planned patterns found | 8 of 8 | 8 of 8 |
| Claims that the work supports | 10 of 10 | 10 of 10 |
| Pupils with no planned pattern who get a claim | 2 of 4 (c10, c11) | 2 of 4 (c21, c24) |

- The rule removed 11 of 31 proposed habits, because they do not stand out from the class.
- The marker also marks an untidy paper. The app hides these marks unless the teacher chooses to mark the page as it is.
- Added after the design: one more Claude job writes each pattern in words for the pupil. It does not change a mark or a claim.
- Homeworks that wait for a check in the app: `maths-3` (two flags), `geography-3` (the untidy paper) and `french-4` (two flags). The design named French for both
  classes. We changed it, so that a visitor sees both the flags and the untidy paper.
- Agents: no agent opened a key or a plan. Two markers saved cuts of their own pages outside their job folder. Some searches and one count wrote text views of their own records there.

## Later

- New work that no rule has seen: answers that Claude did not write, with patterns that a teacher prescribes.
- Real scans of handwriting, with consent.
- The hidden homework test on real data. Facts from the TIMSS 2023 guides and web pages (no data downloaded yet):
  - The best file is TIMSS 2023 *Longitudinal*: the same pupils in grade 8 and one year later in grade 9, in mathematics and science.
    Jordan, Korea and Sweden took part. The grade 8 to 9 file is about 52 MB in R format.
  - Each pupil has two blocks in each subject, with 12 to 18 items in each block.
  - It holds the option that the pupil chose, a code for each written answer, codes for blank and not reached, and the time on each screen.
  - It does not hold the pupil's own words or working. Only items from 2019 and before have codes for kinds of wrong answer.
  - Terms: non-commercial, educational and research use only, with attribution. No redistribution without permission from the IEA.
- Real written explanations in another subject, or from pupils whose texts are not public.
- The teacher chooses a hint or a full correction.
