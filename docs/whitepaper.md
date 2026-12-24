# AI marking with the teacher in charge

A short paper about a prototype. The prototype illustrates a possible solution and a route to build it. It does not prove that the approach works with real pupils.

The prototype covers one Year 9 maths homework for an invented class. No real pupil's work appears in it.

## 1. The problem

> DRAFT: Tim to rewrite in his own words.

Marking takes teachers' time. In a Department for Education survey in 2026, full-time teachers in England reported a [working week of 49.9 hours on average](https://www.gov.uk/government/publications/working-lives-of-teachers-and-leaders-wave-5). That figure covers all their work, not only marking. In the same survey, [37% of teachers and middle leaders](https://www.gov.uk/government/publications/working-lives-of-teachers-and-leaders-wave-5) said they spent too much time on marking and correcting pupils' work.

The picture differs by subject. In the 2025 survey, [31% of secondary maths teachers](https://www.gov.uk/government/publications/working-lives-of-teachers-and-leaders-wave-4) said they spent too much time on marking. For English teachers the figure was 55%. A maths prototype is therefore a convenient place to start, not the place with the greatest need.

Feedback can help pupils to learn, but not all feedback helps equally. A [review of 435 studies](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2019.03087/full) found a medium positive effect on average. It also found large differences between studies. Feedback that carried more information tended to work better. A [government review group on marking](https://www.gov.uk/government/publications/reducing-teacher-workload-marking-policy-review-group-report) said marking should be meaningful, manageable and motivating.

We think prompt and specific feedback is the most useful kind: it arrives while the pupil still remembers the work, and it says what to do next. It is also slow to write by hand for a whole class.

A mark alone does not show a pattern. Two pupils can both score 15 out of 24. One drops signs in several topics. The other leaves the long questions blank. They need different help, and a list of totals hides the difference.

## 2. The solution

The idea is simple. AI does the first mark. The teacher decides and releases. The pupil then gets help to think, not an answer to copy.

**The AI marks every answer.** For each one it suggests a mark against the mark scheme. It copies out what the pupil wrote. Where the pupil lost marks, it says where the mistake starts.

**The teacher decides.** Some answers carry a flag, and the teacher chooses the mark for each one. The teacher also checks a random sample of other answers. The teacher can edit the feedback. The app does not let the class set go to pupils until these checks are complete.

**The pupil gets a next step.** For an answer that needs work, the pupil sees what went well and where the error starts. They also get a hint and a similar question. The pupil screen does not show the correct answer. When the pupil answers the similar question, fixed code checks it against a list of accepted answers. No AI marks that step.

**The teacher sees the class.** The app groups mistakes into themes, such as sign errors or blank answers. It shows which pupils share each theme. It also shows a learning pattern for a pupil where the marking found one, with the questions that support it. The pupil screens do not show this pattern.

## 3. How it works

**A synthetic class.** The class has 30 invented pupils. The homework has 10 questions worth 24 marks. Its topics follow key stage 3 maths units from Oak National Academy, and the questions are our own. Six pupils have a designed learning pattern. For example, one makes sign errors, and one gives correct answers with no working. Another starts well and leaves the longer questions blank. Code creates the other 24 pupils. A separate answer key records the planned mistakes and the expected marks.

**Page images.** Code draws each pupil's answers onto worksheet pages in one of three handwriting fonts. Two answers have a smudge over an important digit. These images are the marker's only view of the pupil's work.

**A reusable marking skill.** The marking instructions live in one folder, `skills/mark-homework/`. A skill is a set of written instructions that Claude follows for a task. A new homework needs new questions and a new mark scheme, but the same kind of instructions.

**Isolated marking jobs.** Twelve Claude Sonnet 5.6 agents did the marking. Each one marked five pupils in one run, one pupil at a time. Their job folders held no answer key, planned mistakes or expected marks. The separation was an instruction, not a technical lock. We checked the logs of all twelve agents afterwards, and no agent opened a file outside its job folders.

**Two independent runs.** Claude marks each pupil's work twice. The second run does not see the first.

**Three flag signals.** An answer goes to the teacher when:

- the two runs disagree;
- part of the page is unreadable; or
- the pupil used a method that is not in the mark scheme.

The app does not ask the model how confident it is. A model's own confidence score can be high when the model is wrong. The three signals are things that the teacher can check.

**A random sample.** Flags cannot catch a mistake that both runs make. So the teacher also checks a random sample of answers. If the teacher changes a mark in the sample, the app adds more answers to check.

**A static app.** The results go into a data file. A web app reads that file. It has no server and no database. It accepts no uploads and makes no live AI calls. The teacher's changes stay in the reader's browser tab.

```mermaid
flowchart LR
    A[Invented class] --> B[Page images]
    B --> C[Marking run 1]
    B --> D[Marking run 2]
    C --> E[Compare and flag]
    D --> E
    E --> F[Teacher checks flags and sample]
    F --> G[Release]
    G --> H[Pupil: hint and similar question]
    K[Answer key] -.-> M[Evaluation only]
    E -.-> M
```

One limit follows from the static design. The data file holds the correct answers and the teacher's information, and a determined reader could open it. That is acceptable for invented pupils. A real product must keep this data on a server and check who asks for it.

## 4. Results

We compare the marks from the runs with the planned answer key. The marker does not see the key. The figures describe this one synthetic set and no more.

| Measure | Result | What it means |
|---|---|---|
| Model | Claude Sonnet 5.6 | The Claude model that did the marking. |
| Exact agreement | 300 of 300 (100%) | How often the suggested mark equals the planned mark. |
| Exact or accepted | 300 of 300 (100%) | As above, but a mark that a fair marker could also give counts too. |
| Agreement between runs | 300 of 300 (100%) | How often the two runs give the same mark. |
| Flags caught | 4 of 6 | How many of the answers planned for a flag did get one. |
| Extra flags | 0 | Flagged answers that the key did not plan to flag. |
| Teacher workload | 7 of 300 (2.3%) | How many answers the teacher must check before release. |
| Missed errors | 0 | Wrong suggested marks that no flag brought to the teacher. |
| Theme agreement | 114 of 118 (97%) | How often the marker named the planned kind of mistake. |
| Answer leaks | 0 found | Pupil feedback that gives away the correct answer. |
| Learning patterns | 3 of 6 | How many of the six designed patterns the marker reported. |
| Extra patterns | 6 | Patterns that the marker reported for pupils with no designed pattern. |
| Mean total difference | 0 marks | The average gap between a pupil's suggested total and planned total. |

A code rule looks for leaked answers. Claude then read all the feedback that the app shows, and found no leak. No teacher has read it.

A review before the marking found two kinds of fault in the answer key: one wrong flag, and missing themes for the pupil who shows no working. We corrected them before the first run. We did not change the key or the marking instructions after we saw the marks.

### Why a perfect score is not proof

Both runs gave the planned mark for every answer. That tells us more about the test than about the marker. The test was easy in four ways:

- The writing is a clean font. The marker read 795 of 797 lines exactly, and the other two lines were the smudges.
- Each wrong answer holds one planned mistake of a known kind. Real work is less tidy.
- The questions are short, and most marks depend on one clear step.
- Claude wrote the answers, the answer key and the marking instructions, and Claude did the marking. All of them can share the same blind spots.

We checked that the measurement itself works. A test in the code spoils 12 marks on purpose, and the evaluation finds all 12.

### What the test did show

**One signal never fired.** We planned two borderline answers on which two markers might disagree. One pupil wrote a correct answer with no working. Another reached the correct answer and then changed it into a wrong one. The marking instructions hold a rule for each case, so both runs agreed. This test therefore does not show that the "runs disagree" signal works. The other two signals caught all four of their planned cases: two smudges and two unusual methods.

**Names for mistakes are less certain than marks.** A mark follows the scheme. The kind of mistake is a judgement. When a pupil added 15% and did not subtract it, one run called it a sign error and the other called it a different kind of mistake. Themes should guide a teacher, not label a pupil.

**The marker is careful with patterns.** It reported the sign errors, the arithmetic slips and the missing working. It did not report the pupil who left the last two questions blank, or the pupil with one unusual method. Our instructions ask for at least three examples, so that is correct behaviour. It also missed one real pattern: a pupil who used adding or simple dividing in three questions that needed a different method.

The marker also reported a pattern for six pupils whose work was not designed to have one. We compared these with the key. Each one rests on at least three planned mistakes of the same kind, so the patterns are real. They came from the way that code dealt out the mistakes.

## 5. Limits and the tests that must follow

The results above cannot show that this is safe or useful in a school. Each gap below needs a test or a control first.

| Limit or risk | Test or control that must follow |
|---|---|
| The test was too easy to separate a good marker from an excellent one. | Build a harder set: several mistakes in one answer, crossings out, and questions where teachers themselves disagree. Report where the marker fails. |
| Font handwriting is cleaner and more regular than real scans. | Mark real scans with consent, from phones and school scanners. Include crossings out, arrows and faint pencil. |
| Claude planned the mistakes, wrote the key and did the marking. The key may share the marker's blind spots. | Teachers who did not build the system mark the same scripts blind. Compare teacher with teacher, then AI with teachers. |
| There is one homework and one subject. | Test more homeworks, year groups and subjects, including long written answers. Set a pass level for each before the test. |
| No pupil or teacher has used it. | Watch teachers and pupils use it. Measure the teacher's total time, and whether pupils can solve a later question unaided. |
| Accuracy may differ by handwriting style, language or special educational needs. | Compare error and flag rates across these groups on real work. Agree adjustments with specialist staff. Do not release where a group fares worse. |
| Pupils' work is personal data about children, and UK GDPR applies. | Complete a data protection impact assessment before any real data. Set the lawful basis, retention, deletion, processor terms and where data goes. Remove names before marking. |
| A pupil may write something worrying on a page. The prototype has no control for this. | Flag possible safeguarding concerns to a named adult at once, outside the release queue. Test with example pages, and agree the process with the school's safeguarding lead. A person must still be able to see the page. |
| Teachers may accept suggestions without checking them (automation bias). | Put known wrong marks into trial batches and count how many teachers catch. Try hiding the suggested mark until the teacher has chosen one. Set the sample size from the results. |
| Two runs on every page may cost too much at scale. | Record cost and time for each script. Compare one run with two, and smaller models with larger ones, at the same accuracy bar. |
| A page may contain text that tries to instruct the marker. | Include such pages in the tests. Limit what a marking job can read and do, and check its output against a fixed format. |

## 6. Route to a product

> DRAFT: Tim to rewrite in his own words.

The next step is evidence, not more features. Each stage below should start only when the one before it has passed.

**A blind pilot.** A few teachers mark the same scripts without seeing the AI marks. We compare their marks with each other and with the AI. We agree in advance what result would stop the work. Data protection and safeguarding controls must be in place first.

**A supervised class trial.** Teachers use the app with their own classes and check every answer at first. They reduce checks only where the evidence supports it.

**More subjects.** Extend to subjects with longer written answers. Each subject needs its own tests, because success in maths does not carry over.

**A pupil profile across subjects.** This could show that a pupil struggles to read questions in maths and in science. It also carries risk. A label can follow a child and lower what adults expect. A profile needs evidence for each claim, a teacher who can correct or delete it, an expiry, and limits on who sees it.

**Links to school systems.** Class lists should come in, and released marks should go out, without retyping. This needs the school's agreement, secure sign-in and the least data that will do the job.

## How Claude was used

Claude helped with the design of the prototype. Claude agents wrote the code and created the synthetic data. Claude also reviewed and merged the code. Claude agents did the marking runs and wrote the drafts of this paper.

A person made the decisions on the product and its rules. These include that the teacher releases the feedback and that pupils do not get the answer.

## Credits

The question topics follow maths units by [Oak National Academy](https://www.thenational.academy/), licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The questions are our own. The fonts are used under the [SIL Open Font Licence](https://openfontlicense.org/).
