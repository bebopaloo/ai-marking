# AI marking with the teacher in charge

A prototype. AI marks homework in ten subjects, the teacher decides and releases, and the pupil gets a next step.
It also finds patterns in the mistakes of one pupil, in one subject or across all ten.
The app is static: it shows saved marks from real Claude runs.

## Aim and limits

The aim is to illustrate a possible solution and a route to build it. It does not prove that the approach works.

- The class, the pupils and their work are invented. Code draws the handwriting.
- The ten subjects have 12 pupils and three homeworks each. The larger class of 30 has two homeworks: maths and science.
- We corrected the rule for patterns after homework 1. It held on homework 2 and 3, but only for the same class and the same patterns.
- The marker misreads some handwriting. In homework 2 and 3, 10 of 1,440 marks are wrong and no flag shows it. In the class with new patterns, it is 7 of 720.
- A claim in the profile of the larger class can be chance. In the class, 3 of 28 pupils get one, and 1.4 do after a shuffle. The rule also misses many habits.
- One separate test uses real explanations from a public data set. That data is not in this repository.
- No teacher or pupil has used it.
- The app has no server. Its data file holds the correct answers and the teacher's information.

The full list of limits is in [docs/whitepaper.md](docs/whitepaper.md).

## Run the app on your computer

You need [uv](https://docs.astral.sh/uv/), Node and pnpm.
The tests and the PDF use a Chromium browser that Playwright has already installed.

```sh
uv sync
cd web
pnpm install
pnpm dev
```

`./check.sh` runs every check.

## Rebuild each stage

Run these commands from the root of the repository. Each stage uses the output of the stage before it.
The saved files are already in the repository, so you only run the stages that you change.

**Questions.** Prove the correct answers in `data/assignment.json`:

```sh
uv run python -m marking.questions
```

**Class.** Make the 30 invented pupils, their answers and the answer key:

```sh
uv run python -m marking.mock_class
```

**Pages.** Draw the worksheet pages and the answer images:

```sh
uv run python -m marking.pages --assignment data/assignment.json --pupils data/class/pupils.json \
  --answers data/class/answers.json --writers data/class/writers.json \
  --out data/pages --crops web/public/data
```

**Marking jobs.** Make one job folder for each pupil. Do this for run 1 and for run 2.
Use a folder outside the repository, so that a marker is not near the answer key.

```sh
uv run python -m marking.runner prepare --run 1 --jobs ~/marking-jobs
```

Then give each job folder to a Claude agent with the instruction in `PROMPT.md`.
As an alternative, the `claude` command line can mark the folders:

```sh
uv run python -m marking.runner mark --run 1 --jobs ~/marking-jobs --model <model>
```

**Collect.** Check the marked papers and copy them into `data/runs/`:

```sh
uv run python -m marking.runner collect --run 1 --jobs ~/marking-jobs
```

**Results.** Join the runs into the data file of the app. Seed 2027 gives the saved random sample.

```sh
uv run python -m marking.results --assignment data/assignment.json --pupils data/class/pupils.json \
  --runs-dir data/runs --boxes data/pages/boxes.json --crops web/public/data/crops \
  --tidiness data/class/tidiness.json \
  --tidy-example data/tidy-example.json --out web/public/data/results.json --seed 2027
```

**Evals.** Compare the marks with the answer key:

```sh
uv run python -m marking.evals --key data/class/key.json --answers data/class/answers.json \
  --runs-dir data/runs --results web/public/data/results.json \
  --out-md docs/eval-report.md --out-json docs/eval-report.json
```

**Science.** The same pupils write the science homework. Make their answers and the key, then draw the pages:

```sh
uv run python -m marking.science_class
uv run python -m marking.pages --assignment data/science/assignment.json --pupils data/class/pupils.json \
  --answers data/science/answers.json --writers data/class/writers.json \
  --out data/science/pages --crops web/public/data/science
```

Mark the pages in two runs, as for maths. To prepare the jobs, use `--pages data/science/pages` and
`--assignment data/science/assignment.json`. To collect them, use `--runs data/science/runs`.
Then join the runs and measure the marks:

```sh
uv run python -m marking.results --assignment data/science/assignment.json --pupils data/class/pupils.json \
  --runs-dir data/science/runs --boxes data/science/pages/boxes.json \
  --crops web/public/data/science/crops --crop-folder science/crops \
  --tidiness data/science/tidiness.json \
  --tidy-example data/science/tidy-example.json --out web/public/data/science.json --seed 2027
uv run python -m marking.evals --key data/science/key.json --answers data/science/answers.json \
  --runs-dir data/science/runs --results web/public/data/science.json \
  --out-md docs/science-report.md --out-json docs/science-report.json
```

**Ten subjects.** A new class of 12 pupils writes three homeworks in each of ten subjects, and eight pupils have a prescribed pattern.
Make the answers, the keys and the pages from `data/ten/drafts/`. Then prepare the marking jobs:

```sh
uv run python -m marking.ten_subjects build --homework 1 2 3
uv run python -m marking.ten_subjects prepare --jobs <folder> --homework 2 3
```

An agent follows `PROMPT.md` in each set folder. Then collect the marks, and prepare the search for patterns. The searches are `run-1` and `run-2` (homework 1), `homework-2`, `homework-3` and `all`. Do the last step for each search:

```sh
uv run python -m marking.ten_subjects collect --jobs <folder>
uv run python -m marking.ten_subjects results
uv run python -m marking.habits prepare --jobs <folder> --search homework-2
```

An agent follows `PROMPT.md` in each set folder. Then collect the claims and score them. This writes `docs/ten-subjects-report.json`:

```sh
uv run python -m marking.habits collect --jobs <folder> --search homework-2
uv run python -m marking.habits report
```

Then an agent counts each proposed habit in the work of the whole class, and code compares the pupil with the others. Do the first two steps for each search. The last step writes `docs/count-habits-report.json` and the two files for the app:

```sh
uv run python -m marking.count_habits prepare --jobs <folder> --search homework-2
uv run python -m marking.count_habits collect --jobs <folder> --search homework-2
uv run python -m marking.count_report
```

The second class, 9S, has homework 4 and the searches `new-1` and `new-2`. Some of its patterns have no name in the list, so two judges read the claims. An agent follows `PROMPT.md` in each job folder between the first two steps:

```sh
uv run python -m marking.new_class prepare --jobs <folder>
uv run python -m marking.new_class collect --jobs <folder>
uv run python -m marking.new_class report
```

**Profiles.** Join both homeworks. Code picks the claims against the class, and an agent writes the words. The limit of the rule
comes from `docs/year-group-report.json`. First make the records, then prepare the jobs:

```sh
uv run python -m marking.profile records
uv run python -m marking.profile prepare --jobs <folder>
```

An agent follows `PROMPT.md` in each set folder. Then collect the words, build the file for the app, and measure the claims:

```sh
uv run python -m marking.profile collect --jobs <folder>
uv run python -m marking.profile build
uv run python -m marking.profile_eval
```

For the separate check, `marking.profile_eval --check-job <folder>` writes a job for another agent. Put its `checks.json` in
`data/profile/`.

**How much homework does a profile need?** This test is code only. It writes `docs/year-group-report.md`:

```sh
uv run python -m marking.year_group
```

**Which limit should the rule have?** Code only. It writes `docs/shuffled-limit-report.md`:

```sh
uv run python -m marking.shuffled_limit
```

**Does a follow-up question find the cause of a mistake?** Code makes the pupils. Claude writes the questions and reads the answers. An agent follows
`PROMPT.md` in each folder, first for the questions and then for the readers:

```sh
uv run python -m marking.follow_up cases --jobs <folder> --sets 2
uv run python -m marking.follow_up questions --jobs <folder>
uv run python -m marking.follow_up readers --jobs <new folder> --sets 14
uv run python -m marking.follow_up readings --jobs <new folder>
uv run python -m marking.follow_up report
```

**Does Claude know when to name a mistake, and when to ask?** The wrong answers are those of the class, and code plays the pupils. An agent follows
the `PROMPT.md` of each job folder.

```sh
uv run python -m marking.name_or_ask cases --jobs <folder>
uv run python -m marking.name_or_ask answers --jobs <folder> --new-jobs <new folder>
uv run python -m marking.name_or_ask readings --jobs <new folder>
uv run python -m marking.name_or_ask report
```

**Does it help if Claude writes the wrong rules as code?** Our own program reads the rules, so no code from Claude runs on the computer. The
`answers` step needs the `ask-*` and `code-*` folders of the first two steps in one folder.

```sh
uv run python -m marking.rules_as_code cases --jobs <folder>
uv run python -m marking.rules_as_code lists --jobs <folder> --new-jobs <new folder>
uv run python -m marking.rules_as_code answers --jobs <folder with both> --new-jobs <new folder>
uv run python -m marking.rules_as_code readings --jobs <new folder>
uv run python -m marking.rules_as_code report
```

**Can Claude choose homework numbers that show the cause of a mistake?** Run `check` three times: each time, code checks the numbers of the last
round and makes the folders of the next one.

```sh
uv run python -m marking.better_questions questions --jobs <folder>
uv run python -m marking.better_questions check --jobs <folder> --new-jobs <next folder>
uv run python -m marking.better_questions names --new-jobs <reader folder>
uv run python -m marking.better_questions readings --jobs <reader folder>
uv run python -m marking.better_questions report
```

**Do we still find the cause if pupils are less regular?** Claude plays the pupils. The trial uses kinds of question that do not count.

```sh
uv run python -m marking.claude_pupils trial --jobs <trial folder>
uv run python -m marking.claude_pupils trial-report --jobs <trial folder>
uv run python -m marking.claude_pupils pupils --jobs <folder>
uv run python -m marking.claude_pupils answers --jobs <folder> --new-jobs <reader folder>
uv run python -m marking.claude_pupils readings --jobs <reader folder>
uv run python -m marking.claude_pupils report
```

**Does a wrong idea need two wrong answers?** Claude plays new pupils. The two `few` steps are the check with fewer careless pupils.

```sh
uv run python -m marking.two_answers pupils --jobs <folder>
uv run python -m marking.two_answers answers --jobs <folder> --new-jobs <reader folder>
uv run python -m marking.two_answers readings --jobs <reader folder>
uv run python -m marking.two_answers few --new-jobs <check folder>
uv run python -m marking.two_answers few-readings --jobs <check folder>
uv run python -m marking.two_answers report
uv run python -m marking.no_hints jobs --jobs <folder>
uv run python -m marking.no_hints readings --jobs <folder> [--hint "a weak hint"]
uv run python -m marking.no_hints report
```

**Does a vote of three readers remove false ideas?** This uses the pupils of the last two tests again.

```sh
uv run python -m marking.vote jobs --jobs <folder>
uv run python -m marking.vote readings --jobs <folder>
uv run python -m marking.vote report
```

**Do different models share their mistakes?** Haiku and Opus read the same pupils. The Sonnet readings are those of `marking.vote`.

```sh
uv run python -m marking.mixed_vote jobs --jobs <folder>
uv run python -m marking.mixed_vote readings --jobs <folder>
uv run python -m marking.mixed_vote report
```

**What happens when a careless pupil makes two or three slips?** The readers of `blind` must receive no hints: use agents of a type that gets no
copied messages, no commit list and no `CLAUDE.md`. Their answer is the text of `causes.json`.

```sh
uv run python -m marking.harder_slips pupils --jobs <folder>
uv run python -m marking.harder_slips answers --jobs <folder> --new-jobs <new folder>
uv run python -m marking.harder_slips blind --new-jobs <folder>
uv run python -m marking.harder_slips blind-readings --jobs <folder>
uv run python -m marking.harder_slips report
```

**Can Claude find the kinds of mistake in real explanations?** This needs `train.csv` from the
[MAP competition](https://www.kaggle.com/competitions/map-charting-student-math-misunderstandings). Accept its rules first. They permit non-commercial
use only, and you must not share the data. Keep it outside this repository. An agent follows `PROMPT.md` in each folder, first to write the lists and then to sort:

```sh
uv run python -m marking.explanations sample --train <train.csv> --jobs <folder>
uv run python -m marking.explanations lists --train <train.csv> --jobs <folder> --new-jobs <new folder>
uv run python -m marking.explanations sorted --train <train.csv> --jobs <new folder>
uv run python -m marking.explanations report --train <train.csv>
```

**Can a rule find strengths?** This test is code only too. The app does not use it. It writes `docs/strengths-report.md`:

```sh
uv run python -m marking.strengths
```

**Hard test.** Make the 38 hard scripts and their key, then draw their pages:

```sh
uv run python -m marking.hard_set
uv run python -m marking.pages --assignment data/assignment.json --pupils data/hard/pupils.json \
  --answers data/hard/answers.json --writers data/hard/writers.json --out data/hard/pages
```

Mark the pages in two runs, as for the class. Use `--pages data/hard/pages` to prepare the jobs.
Use `--runs data/hard/runs` to collect them. Do not give one agent the same script at two levels.
Then measure the marks. This writes the app's data file, its images and `docs/hard-test-report.md`:

```sh
uv run python -m marking.hard_eval
```

**Tidiness check.** Do this before the marking. For each pupil, make a folder with the pages and `skills/check-tidiness/SKILL.md`.
An agent writes `tidiness.json` in each folder. Then collect the decisions, and draw the tidy example:

```sh
uv run python -m marking.tidiness collect --jobs <folder> --dir data/class
uv run python -m marking.tidiness collect --jobs <folder> --dir data/science --pupils data/class/pupils.json
uv run python -m marking.tidy
```

To test the check, make 15 papers in new handwriting, draw them as for the hard test, and check them.
Then compare the decisions with the handwriting level:

```sh
uv run python -m marking.tidiness write
uv run python -m marking.tidiness report
```

**Verifier.** Test a second AI that tries to disprove each mark. Plant the wrong marks, then make the job folders for each set.
Give each `set-<n>.md` file to a new agent, then collect the answers:

```sh
uv run python -m marking.verify plant
uv run python -m marking.verify prepare --set real --jobs <folder> --groups 5
uv run python -m marking.verify collect --set real --jobs <folder>
```

Do the same with `--set planted`. Then make a folder for each dispute, give the set files to new agents, and save the result.
The last command writes `docs/verifier-report.md` and the data for "Catch the AI":

```sh
uv run python -m marking.verify disputes --jobs <new folder> --groups 5
uv run python -m marking.verify settle --jobs <new folder>
uv run python -m marking.verify_eval
```

**Paper.** Make the web page and the PDF from `docs/whitepaper.md`:

```sh
uv run python -m marking.paper
```

If you change the diagram in the paper, change its drawing in `src/marking/paper.py` too.
The build fails until the two agree.

**Package.** Build the paper, run the checks, build the app, check the built folder and copy it to `dist/`:

```sh
./package.sh
```

## Folders

| Path | Holds |
|---|---|
| `src/marking/` | the Python code for each stage |
| `skills/mark-homework/` | the marking instructions, which you can use again |
| `data/` | the homework, the class, the answer key, the pages and the marking runs |
| `skills/check-tidiness/` | the instructions for the check before the marking |
| `data/science/` | the science homework: its questions, answers, key, pages and marking runs |
| `data/ten/` | the ten subjects: the drafts, homeworks, answers, keys, marks and the patterns that Claude names |
| `skills/names-any-subject/`, `skills/find-habits/` | the names of mistakes for all subjects, and the instructions to find patterns |
| `skills/build-profile/` | the instructions for the profiles |
| `data/profile/` | the profiles across both subjects: records, words and the separate check |
| `data/hard/` | the hard test: its scripts, key, pages and marking runs |
| `skills/ask-follow-up/`, `data/follow-up/` | the test of a follow-up question: its instructions, cases and answers |
| `skills/name-or-ask/`, `data/name-or-ask/` | the test of name the mistake or ask: its instructions, choices and answers |
| `data/claude-pupils/` | the pupils that Claude and code play: their work, and the causes that Claude names |
| `data/two-answers/` | the new pupils for the rule about two wrong answers: their work, and the causes that Claude names; `no-hints.json` holds the readings of the later runs |
| `data/vote/` | the causes that three new readers name for the pupils of the last two tests |
| `data/mixed-vote/` | the causes that Haiku and Opus name for the same pupils |
| `data/harder-slips/` | the careless pupils with two or three slips: their work, and the causes that readers name with and without hints |
| `skills/choose-numbers/`, `data/better-questions/` | the test of better homework questions: its instructions, questions and named causes |
| `skills/write-wrong-rules/`, `data/rules-as-code/` | the test of wrong rules as code: its instructions, lists, choices and answers |
| `skills/find-mistakes/`, `data/real-explanations/` | the test on real explanations: its instructions, row numbers and what Claude wrote |
| `skills/verify-marks/`, `skills/settle-dispute/` | the instructions for the test of a second AI |
| `data/verify/` | the planted marks, the checks and the settled disputes |
| `data/hand-back/` | the 15 new papers that test the tidiness check |
| `web/` | the app, its browser tests and its public files |
| `docs/` | the whitepaper and the evaluation reports |
| `assets/fonts/` | the font for the printed text on the pages |
| `tests/`, `fixtures/` | the Python tests and the sample data |

## One rule

**The marker never sees the answer key.** A job folder holds only one pupil's pages, the homework,
the marking instructions and the output format. Never add the key, the planned answers or the expected
marks to it, or to any place where the marker can read.

## Upload

`./package.sh` makes `dist/`. Put everything inside it on any static web host. No server code is needed.

**Caution: all of `dist/` is public once you upload it.** This includes the data file with the correct
answers, the marks and the teacher's information. Never put real pupils' data in this app.

## Credits

- One test uses the [MAP data set](https://www.kaggle.com/competitions/map-charting-student-math-misunderstandings) by King and others (Kaggle, 2025),
  with data from Eedi, under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). None of its texts are here.
- The question topics follow maths units by [Oak National Academy](https://www.thenational.academy/),
  licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
  The questions are our own.
- The fonts Lexend, Atkinson Hyperlegible and Caveat are used under the
  [SIL Open Font Licence](https://openfontlicense.org/).
