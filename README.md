# AI marking with the teacher in charge

A prototype. Claude marks handwritten homework in ten subjects against a mark scheme. The teacher decides and releases, and the pupil gets a next step.
Claude also finds patterns in the mistakes of one pupil, in one subject or across all ten.

The app is static: it shows saved marks from real Claude runs.

- The app online: <https://ai-marking.netlify.app>. It can be a little older than this repository.
- The whitepaper: [docs/whitepaper.pdf](docs/whitepaper.pdf), made from [docs/whitepaper.md](docs/whitepaper.md)
- The numbers behind it: [docs/report.json](docs/report.json)
- The plan and the decisions: [_context/plan.md](_context/plan.md)

## Aim and limits

The aim is to illustrate a possible solution and a route to build it. It does not prove that the approach works.

- The pupils, their answers and their handwriting are invented. No teacher or pupil has used the app.
- We adjusted the rule for patterns on the same two classes that the results come from.
- Ten of 2,868 marks are wrong, and no flag shows it.
- The app has no server. Its data files hold the correct answers and the teacher's information.

## Run the app

You need [Node](https://nodejs.org/) and [pnpm](https://pnpm.io/). The app holds its saved data, so it needs no Python and no API key.

```sh
git clone https://github.com/bebopaloo/ai-marking.git
cd ai-marking/web
pnpm install
pnpm dev
```

## Run the checks

You also need [uv](https://docs.astral.sh/uv/) and a Chromium browser from Playwright, for the browser tests and the PDF. Run this once, from the root of the repository:

```sh
uv sync
uv run python -m marking.classes build
(cd web && pnpm exec playwright install chromium)
```

The second command draws the handwritten pages. They are not in the repository, because code makes them again.

`./check.sh` runs every check. It fails if the tests run less than 90% of a file, counted in lines and branches. The Python numbers go to `coverage/report.txt`. The report for the app is `web/coverage/report/index.html`, and only the browser tests count there. `./package.sh` runs the checks, builds the paper and the app, and checks the folder `dist/` for things that must not be public.

## What is where

| Folder | What it holds |
|---|---|
| `skills/` | The instructions for Claude: `check-tidiness`, `mark-homework` and `find-habits` |
| `src/marking/` | The Python code: the invented classes, the handwriting, the jobs for Claude, the rule for patterns and the report |
| `data/drafts/` | The questions, the mark schemes and the answers of each homework |
| `data/<homework>/` | The files that code makes from a draft: homework, answers, key and pages. Also the marks from Claude |
| `data/habits/` | The proposed habits, the count, the judges of class 9S and the words for the pupils |
| `web/` | The React app. `web/public/data/` holds its data files |

Class 9T has the homeworks 1 to 3: `maths`, `maths-2` and `maths-3`, and the same for the other subjects. Class 9S has homework 4: `maths-4` and so on.

## Rebuild each step

The saved files are in the repository, except the page images. So run only the steps that you change. Run them from the root of the repository, in this order.
For `<folder>`, use a new folder outside the repository, so that no agent is near the answer key.

| Step | Command |
|---|---|
| Make the answers, the keys and the pages | `uv run python -m marking.classes build` |
| Prepare the marking | `uv run python -m marking.mark prepare --homework 1 2 3 --jobs <folder>` |
| Collect the marks | `uv run python -m marking.mark collect --jobs <folder>` |
| Write the homework files for the app | `uv run python -m marking.mark results` |
| Propose the habits of each pupil | `uv run python -m marking.habits prepare --jobs <folder> --class 9T`, then `collect` |
| Count the habits in the class | `uv run python -m marking.count_habits prepare --jobs <folder> --class 9T`, then `collect` |
| Write the words for the pupils | `uv run python -m marking.pupil_words prepare --jobs <folder>`, then `collect` |
| Compare with the key, and write the class files | `uv run python -m marking.report` |
| Take the screenshots for the whitepaper, with the built app on port 4173 | `cd web && node screenshots.mjs` |
| Build the whitepaper | `uv run python -m marking.paper` |

Between `prepare` and `collect`, a Claude agent works in each job folder. Give it one instruction: read `PROMPT.md` and do what it says.
Code checks the shape of each file that an agent writes, and `collect` stops if one is wrong.

## Add a homework

1. Write a draft in `data/drafts/`, with the questions, the mark scheme and the answers. Use a present draft as the example.
2. Check it with `uv run python -m marking.classes check <homework> <file>`.
3. Run the steps above. The marking instructions do not change.

## The history

The tag `before-cleanup` holds the earlier versions: the first classes, the tests of other approaches and their reports. The final solution does not use them.

## Credits

The questions, the pupils and the handwriting are our own. The fonts Atkinson Hyperlegible and Lexend are used under the [SIL Open Font Licence](https://openfontlicense.org/).

Two sources appear only in the earlier versions:

- The topics of the first two homeworks follow units by [Oak National Academy](https://www.thenational.academy/), under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
- One test used [MAP – Charting Student Math Misunderstandings](https://www.kaggle.com/competitions/map-charting-student-math-misunderstandings) (Kaggle, 2025), with data from Eedi, under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). This repository holds none of its texts.

## Copyright

Copyright © 2026 Tim Closs. This repository has no licence yet, so please ask before you use the work. The fonts keep their own licence.
