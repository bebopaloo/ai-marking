# Plan: AI marking prototype

This file holds the decisions, the ordered tasks and their status. Update it when each task ends.
Do not add dates or time estimates.

## Now

- Stage: the build is complete. All 13 issues are merged, and `./package.sh` makes the folder to upload.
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

## Later

- The pupil profile across subjects.
- The teacher chooses a hint or a full correction.
- Real scans of handwriting.
