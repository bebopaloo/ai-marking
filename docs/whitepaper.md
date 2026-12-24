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

**A synthetic class.** The class has 30 invented pupils. The homework has 10 questions worth 24 marks. Six pupils have a designed learning pattern. For example, one makes sign errors, and one gives correct answers with no working. Another starts well and leaves the longer questions blank. Code creates the other 24 pupils. A separate answer key records the planned mistakes and the expected marks.

**Page images.** Code draws each pupil's answers onto worksheet pages in one of three handwriting fonts. Some lines are partly covered to imitate a smudge. These images are the marker's only view of the pupil's work.

**A reusable marking skill.** The marking instructions live in one folder, `skills/mark-homework/`. A skill is a set of written instructions that Claude follows for a task. A new homework needs new questions and a new mark scheme, but the same kind of instructions.

**Isolated marking jobs.** Claude agents, started from the command line, did the marking. Each agent worked from an isolated job folder that held no answer key, planned mistakes or expected marks.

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
| Model | {{result:model}} | The Claude model that did the marking. |
| Exact agreement | {{result:exact}} | How often the suggested mark equals the planned mark. |
| Exact or accepted | {{result:exact_or_accepted}} | As above, but a mark that a fair marker could also give counts too. |
| Agreement between runs | {{result:within_run_agreement}} | How often the two runs give the same mark. |
| Flags caught | {{result:flags_caught}} | How many of the answers planned for a flag did get one. |
| Extra flags | {{result:extra_flags}} | Flagged answers that the key did not plan to flag. |
| Teacher workload | {{result:workload}} | How many answers the teacher must check before release. |
| Missed errors | {{result:missed_errors}} | Wrong suggested marks that no flag brought to the teacher. |
| Theme agreement | {{result:theme_agreement}} | How often the marker named the planned kind of mistake. |
| Answer leaks | {{result:leaks}} | Pupil feedback that gives away the correct answer. |
| Mean total difference | {{result:mean_total_difference}} | The average gap between a pupil's suggested total and planned total. |

### Where the marker and the key disagreed

{{result:examples}}

## 5. Limits and the tests that must follow

The results above cannot show that this is safe or useful in a school. Each gap below needs a test or a control first.

| Limit or risk | Test or control that must follow |
|---|---|
| Font handwriting is cleaner and more regular than real scans. | Mark real scans with consent, from phones and school scanners. Include crossings out, arrows and faint pencil. |
| The same team planned the mistakes and built the marker. The key may share its blind spots. | Teachers who did not build the system mark the same scripts blind. Compare teacher with teacher, then AI with teachers. |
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

Topics follow Oak National Academy content, used under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The fonts are used under the [SIL Open Font Licence](https://openfontlicense.org/).
