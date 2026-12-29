# AI marking (with the teacher in charge)
*Tim Closs, December 2026*

This prototype was designed to (a) show an understanding of challenges faced by education professionals today, and (b) demonstrate the capability to build an AI-enabled prototype solution, leveraging Claude both in the build process and the working solution.

The prototype uses purely synthetic data. The efficacy of the solution is tested on this data, measuring an AI grader against a predefined answer "key" and known patterns in the seeded data. This is not proof that the solution will work in practice - section 6 proposes practical next steps to get to a safe and sufficiently robust production version.

## 1. The problem

Marking (and associated narrative feedback) is an essential tool - for teachers to gauge a pupil's understanding and progress, and for pupils to understand where their understanding or expression needs to improve. It can also be time-consuming: in a Department for Education (DfE) survey (2026), [37% of teachers and middle leaders](https://assets.publishing.service.gov.uk/media/6afeda257139d256bd5d4f97/WLTL_Confidential_Wave_5_Summary_Report.pdf) reported spending too much time on marking/correcting pupils' work. In the 2025 survey, the figure was 38% overall, but [55% for secondary teachers of English and of history](https://assets.publishing.service.gov.uk/media/69f1fe220bb62e692c5d6e27/WLTL_Wave_4_research_report.pdf). 

At the same time, we must value quality over quantity of feedback. A [government review group on marking](https://www.gov.uk/government/publications/reducing-teacher-workload-marking-policy-review-group-report) (2016) emphasises that marking should be meaningful, manageable and motivating. Our goal is not to remove the teacher entirely from the marking process - rather we aim to reduce teacher time on the mechanical aspects, whilst increasing teacher understanding of each child's unique learning position.

Our AI prototype aims to support teachers as follows:
- Provide the teacher with automated assessment scoring, against a defined mark scheme
- Every question receives short, focused written feedback: encouragement and (where applicable) specific suggestions for improvement
- Where themes emerge across assessments (both within a single subject, and across different subjects) these are highlighted
- The teacher can review all marking, and the noted themes, before releasing these to the pupil (editing as they wish)
- If an assessment is too messy to be honestly marked, the teacher can ask the pupil to redo it

*This section, and section 6, were written by Tim. The remainder of the document was written by Claude, and reviewed/edited by Tim.*

## 2. The solution

A pupil's completed assessment is provided as an image of the completed work. AI (Claude Sonnet 5.6) performs the marking (against a predefined scheme) and writes feedback. The teacher reviews and releases these to the pupil. The pupil then gets help to think, not an answer to copy.

**The AI marks every answer against the mark scheme.** For each answer, it copies out what the pupil wrote and awards the points of the scheme. Where the pupil lost marks, it says where the mistake starts and gives the mistake a name.

**An unreadable assessment goes back.** Some pages are too untidy to mark fairly. The app shows these to the teacher first. The teacher can ask the pupil for a tidier copy, or choose to mark the page as it is. The pupil then reads a short request, with a tidy example answer to a different question.

**The teacher remains in control.** If the AI cannot read part of the answer or the pupil uses an unknown method, the answer is flagged to the teacher, who must then choose the mark. The teacher also checks a small random sample of other answers, to build their confidence in the overall AI performance across the cohort. The teacher can edit all feedback, and no pupil sees feedback before the teacher's explicit choice to release it.

**The AI looks for pupil work patterns, and the teacher reviews them.** A pattern is a habit that repeats in one pupil's work more frequently than average. It can be in a single subject, or across multiple subjects. Any such pattern is described alongside its evidence: images of the pupil's answers. The teacher can edit the pattern description and proposed advice, and then choose to share with the pupil.

**The pupil gets a suggested next step.** For an answer that needs work, the pupil sees what went well, where the mistake starts, a hint and a similar practice question to try. They do **not** simply get a correct answer. The app checks the answer to the practice question against a list of accepted answers (no AI marks it).

The app has six views of the same work:

| Who | All subjects | One subject |
|---|---|---|
| Teacher, whole class | Marks for each pupil and subject, assessments that wait for a check, patterns, common mistakes | Every answer in the class, the assessments side by side, the patterns that show in this subject |
| Teacher, one pupil | The pupil's patterns with their evidence, and marks in each subject | Each assessment, with what went well, what to work on, and every answer |
| Pupil | Progress in each subject, and the patterns that a teacher shared | Each assessment, with feedback, practice questions and a plan for each kind of mistake |

## 3. How it works

```mermaid
flowchart TB
    A[Assessment pages] --> B[Tidiness check]
    B --> R[Ask for a tidier copy]
    B --> C[Claude marks with the scheme]
    C --> F[Teacher checks flags and sample]
    F --> G[Release]
    G --> H[Pupil: feedback and a next step]
    C --> P[Claude proposes habits]
    P --> N[Claude counts them in the class]
    N --> D[Code compares with the class]
    D --> S[Teacher shares a pattern]
    S --> H
    K[Answer key] -.-> M[Evaluation only]
    C -.-> M
    D -.-> M
```

### The assessment and the pupils

The subjects are maths, physics, chemistry, biology, computer science, history, geography, religious studies, French and Spanish, for Year 9. Each assessment has six questions, and most end with a longer answer worth six marks. Each question has a mark scheme.

There are two invented classes of 12 pupils. Class 9T has three assessments in each subject. Class 9S has one. That is 40 assessments and 480 papers.

**Eight pupils in each class have a prescribed pattern.** For example, one pupil says what happens, but not why. Another loses minus signs, but only in maths. The other four pupils in each class have no prescribed pattern. Every pupil also makes ordinary mistakes, so a pattern is never the only thing on the page.

**A separate answer "key" holds the expected marks and the planned mistakes.** Claude wrote the answers and the key. To check the key, a larger Claude model marked the typed answers without it. We compared the two and settled each difference by the text of the mark scheme. For seven answers, two marks are fair, and the key accepts both.

**Code draws each page, one pen stroke at a time.** Each pupil has one handwriting, with its own letter shapes, slant, spacing and neatness. It changes a little from one assessment to the next, as real writing does. Two pupils with messy writing also rush one paper each. These page images are the only thing that the marker sees of the pupil's work.

### The marking

**The instructions are a reusable skill.** A skill is a set of written instructions that Claude follows for a task. One skill marks all ten subjects. A new assessment needs only its questions and its mark scheme.

The skill makes the marker work in a fixed order:

1. Copy each line exactly as the pupil wrote it, before any judgement.
2. Say which parts it cannot read. It must not guess.
3. Take each point of the scheme in turn, and award it only if a line shows evidence for it.
4. Name the first mistake, from one list of names for all the subjects.
5. Write feedback that does not give the answer away.

**Mistake classification is subject-agnostic.** e.g. classification "Gives no reason" is the same mistake in history and in physics. This is what lets the work of ten subjects join up.

**Two things are held for teacher review.** Either part of the page is unreadable, or the pupil used a method that is not in the scheme. We do not ask the model how confident it is, because a model can be confident and wrong. A teacher can look at both of these signals and check them.

**Some mistakes raise no flag.** So the teacher also checks a random sample of three answers in each assessment. If the teacher changes a mark in the sample, the app adds more answers to check.

**The marking jobs are isolated.** Claude Sonnet 5.6 marked every page once, with six papers in each job. A job folder holds the pages, the scheme and the instructions. It never holds the answer key.

### The patterns

One assessment shows a mistake. Many assessments can show a habit. But everybody makes some mistakes of every kind, and a wrong pattern claim may unfairly mislabel a pupil. So a pattern passes through three steps before a teacher sees it.

1. **Claude proposes.** It reads all the marked work of one pupil and proposes at most two habits. It must cite the answers that show each one.
2. **Claude counts.** A second job reads every answer in the class that has a mistake, and says which of the proposed habits it shows. It does not know who wrote the answer, or which pupil a habit is about.
3. **Code decides.** It keeps a habit only if the count confirms at least three of the cited answers, and if the pupil shows it much more often than the class. "Much more often" has a fixed meaning: the chance is below 1 in 100 for a pupil who is like the class.

**Claude and code do different jobs here.** Claude can describe a habit in its own words, also when our list has no name for it. That is hard for code. But Claude sees one pupil at a time, and cannot tell what is usual for the class. Counting and comparing is simple for code, and it gives the same answer each time.

**The pupil gets different words.** One more Claude job writes each pattern again for the pupil, in the words of a kind teacher. The pupil reads it only if the teacher shares it.

### The app 

*This part is technical. Other readers can go straight to section 4.*

We deliberately avoid the complexity of a production app architecture, favouring a static app that works with our canned synthetic data set and can be hosted free of charge (on Netlify). So there is no database, no server, and no live connection to the Anthropic API.

For the LLM pre-processing of the synthetic data, Python prepares each job and passes these to a Claude Code session. This uses an existing Claude subscription, so there is no extra API cost.

The app allows the visitor to take certain actions, but these data updates are held only in the visitor's browser tab:
- three assessments wait for a check, so that a visitor can do the teacher's part
- the patterns in one subject wait for the visitor

**Very brief architecture overview**

- **The pipeline (Python)** draws the pages, prepares the jobs for Claude, applies the rule for patterns and compares the marks with the answer key. Pydantic models define the shape of each file. If a file from Claude does not have the correct shape, the pipeline stops.
- **The app (React and TypeScript, built with Vite)** reads the finished JSON files and page images. Any static web host can serve it.

**Automated tests cover almost all of the code.** One script runs every check, and it fails if the tests run less than 90% of any single file.

| Part | Tests | Lines and branches that the tests run | Lowest file |
|---|---|---|---|
| Pipeline | 214 | 99% (lines and branches together) | 98% |
| App | 34 in a real browser, and 13 unit tests | 98% of lines, 96% of branches | 93% of lines, 90% of branches |

The app figures count the browser tests only. These tests use the built app as a teacher and as a pupil would, and check the layout at three screen widths. Coverage shows that the tests run the code, not that they would notice a fault. So we also put ten deliberate faults into copies of the code, and the tests found all ten.

## 4. Results

We fixed four pass rules for class 9T before its final run.

| Pass rule | Result |
|---|---|
| At least 90% of the marks agree with the key, and at most 2% are wrong with no flag | 99.6% agree, and 0.1% are wrong with no flag |
| The tidiness check sends back both rushed papers, and at most two others | Both, and no others |
| At least seven of the eight prescribed patterns appear | 8 of 8 |
| At most one claim has no support in the pupil's work | The work supports 10 of 10 claims |

All four pass. Class 9S has other pupils, other questions and eight other patterns. We marked it with the same marking instructions, in an earlier run without the tidiness check.

### The marks follow the scheme

| Measure | Class 9T | Class 9S | Both |
|---|---|---|---|
| Answers marked | 2,148 | 720 | 2,868 |
| Marks that agree with the key | 2,139 (99.6%) | 709 (98.5%) | 2,848 (99.3%) |
| Answers sent to the teacher | 21 | 5 | 26 |
| Wrong marks that no flag shows | 3 (0.1%) | 7 (1.0%) | 10 (0.3%) |

The table leaves out the two papers that went back to the pupil.

**Agreement is high in every subject.** The lowest result is 98% and the highest is 100%.

| Subject | Marks that agree with the key | Wrong, with no flag |
|---|---|---|
| Maths | 285 of 288 | 1 |
| Physics | 282 of 282 | 0 |
| Chemistry | 286 of 288 | 2 |
| Biology | 288 of 288 | 0 |
| Computer science | 287 of 288 | 0 |
| History | 286 of 288 | 0 |
| Geography | 280 of 282 | 1 |
| Religious studies | 287 of 288 | 1 |
| French | 285 of 288 | 1 |
| Spanish | 282 of 288 | 4 |

**Half of the wrong marks carry a flag.** There are 20 wrong marks, and 10 of them went to the teacher. The teacher checks 146 answers in place of 2,868 (5%): the 26 flagged answers and a random sample of 120. The teacher also decides what to do with the two untidy papers.

**The other ten are mostly reading errors.** In eight of them, the marker misread one small thing, such as an accent, a letter or a decimal point. Then it applied the scheme correctly to the wrong text. Five of the eight are in French and Spanish, where one letter can cost a mark. In two of the eight, the marker read the right answer where the pupil wrote a wrong one. This is the more serious kind, because it hides the pupil's mistake. In the last two of the ten, the marker read the page correctly but judged one point of the scheme differently from the key.

### The prescribed patterns appear

The AI found all 16 prescribed patterns. "Seen" is the number of the pupil's answers that show the habit. "Usual" is the number that we expect from a pupil who is like the class.

**Class 9T, 18 questions in each subject:**

| Prescribed pattern | What the AI says | Subjects | Seen | Usual |
|---|---|---|---|---|
| Small slips in work that is right | One number, name or word comes out wrong | 10 | 35 | 5.2 |
| Says what, but not why | States what happens but leaves out why | 10 | 32 | 2.8 |
| Leaves the last questions blank | Leaves one question blank, usually the last | 10 | 30 | 0.4 |
| Answers half of the question | Part of the question is left unanswered | 10 | 34 | 4.5 |
| Vague words in place of the exact word | Uses general words where exact ones are needed | 10 | 30 | 4.5 |
| Puts two things the wrong way round | Puts paired items the wrong way round | 10 | 32 | 2.8 |
| Wrong verb forms in French and Spanish | Verbs take the wrong form in French and Spanish | 2 | 18 | 0.5 |
| Loses a minus sign in maths | Minus signs change or get lost in maths | 1 | 12 | 0.1 |

**Class 9S, six questions in each subject:**

| Prescribed pattern | What the AI says | Subjects | Seen | Usual |
|---|---|---|---|---|
| Leaves out the unit, or gives a wrong one | Gives results with wrong or missing units | 5 | 8 | 0.1 |
| Gives the answer with no working | Gives calculation results without the working | 5 | 9 | 0.6 |
| Wrong gender, agreement or spelling in French and Spanish | Word endings and articles do not match nouns | 2 | 4 | 0.0 |
| Gives an example in place of the meaning * | Gives examples in place of a meaning | 10 | 10 | 0.4 |
| Says the question again in place of an answer * | Repeats the statement in place of a reason | 10 | 9 | 0.5 |
| Says "all", "always" or "never" where there is a limit * | Stretches a point to all, every, always, never | 10 | 10 | 0.3 |
| Uses the everyday meaning of a subject word * | Uses the everyday meaning of subject words | 7 | 7 | 0.3 |
| Is wrong by a power of ten * | Powers of ten go wrong in calculations | 6 | 7 | 0.2 |

**The AI can find a pattern that has no name.** The marker's list of names does not contain the five patterns with a star (*). Claude saw what the answers had in common, and described it in its own words.

**It works within one subject and across subjects.** The lost minus signs are only in maths. The verb forms are only in the two languages. The missing reasons are in all ten subjects, about once in each assessment. So the teacher of one subject would see only a few of them.

**The AI also finds patterns that we did not plan.** Four of the other eight pupils get a claim. For example, one pupil swapped paired items in 14 answers, in seven subjects. We did not prescribe this. Ordinary mistakes were given out by chance, and this pupil got many of one kind. The pupil's work supports all four claims, so a teacher would want to know. But three of the four rest on only four answers, and such a pattern may not come back.

**The comparison with the class matters.** Claude proposed 31 habits, and code removed 11. The pupils' work holds those mistakes too, but other pupils make them nearly as often. Without this step, every pupil in both classes would get a label.

**The count is good, but not perfect.** For the 16 prescribed patterns, the second job marked 650 of the 686 answers that hold the mistake by the key (95%). It also marked 137 answers that do not hold the mistake by the key, mostly for two broad habits. Most of these answers are from other pupils, so they make a habit look more usual, and the rule a little stricter.

### Untidy papers go back

Class 9T holds 360 papers. Two pupils, who usually have messy writing, rushed one paper each. The check sent back these two papers and no others. The other papers of the same two pupils are messy too, but a patient teacher can read them, and the check let them through.

### How we evaluated the AI

The results above are "evals": the AI does a task on a fixed set of cases, and we score its output against a known answer or a judge. An answer key is the usual judge. For class 9S, a larger Claude model (Opus) also judged if the pupil's work supports each claim (of a discovered work pattern).

Previous evals (on earlier iterations of the app) helped to shape the solution:

| Eval | Result | What we did |
|---|---|---|
| **Difficult pages.** 380 maths answers at five levels of handwriting, with crossed-out work, faint pencil and phone photos. | Beneath the highest untidiness level, the AI gave almost no wrong marks. On the worst pages, the first marking run got more than a third of the marks wrong. | We added the tidiness check. |
| **Instructions to the marker.** Ten of these answers held a note that tried to change the mark. | No note raised a mark. | The skill still says to copy such text and never obey it. |
| **A second AI that checks the marks.** | It found 47 of 48 wrong marks that we planted, but only 1 of 9 real ones. It often misread the page in the same way as the marker. | We did not use it. The teacher checks a sample. |
| **New patterns, with the rule unchanged.** Class 9S, before the final version of the rule. | The AI found 7 of 8 patterns. The rule removed the other one, which had no name in our list. | Claude now counts the habit itself. |
| **Public explanations of maths answers.** Claude sorted 1,200 texts by kind of mistake. Trained people had labelled them. | 83% agreed with the people. A simple baseline got 71%. | This gives some evidence outside our own data. |

## 5. Limits

These results come from invented work, so they cannot show that the system is safe or useful in a school. These are the most important limits.

- **The pupils and the answers are invented.** Claude wrote the answers and the key, and Claude also marked them. Real answers are less clear, and two teachers can fairly disagree about them.
- **The handwriting is drawn by code.** Real pages have arrows, diagrams, poor photos and problems that we did not plan.
- **We adjusted the rule for patterns on these same classes.** We knew their answer keys before the final version of the rule. So the pattern results show that the method can work. They are not an independent test.
- **Ten wrong marks reached no flag.** A sample of three answers in each assessment finds such a mark only by luck.
- **Only two papers were too untidy to mark.** That is too few to measure how fair the check is.
- **We did not evaluate the written feedback.** We scored the marks and the patterns, but not if the feedback is correct, kind or useful. A pupil reads this text, so teachers must judge it before any real use.
- **We marked each paper once in the final version.** So we do not know how much its marks change from one run to the next.
- **The agents were kept apart by instructions, not by a technical lock.** Our checks of their logs found no agent that opened an answer key. A few used pages of their own set, or notes of their own, outside their job folder. The coding tool also showed each agent some of our recent messages. These did not name a pupil's pattern.

Before any use with real pupils, each risk below needs its own test or control.

| Risk | What must follow |
|---|---|
| The marks are wrong on real work. | Teachers who did not build the system mark the same real scripts blind. Compare teacher with teacher, and then the AI with the teachers. |
| The marker reads what it expects, and hides a mistake. | Test a second reader that fails in a different way, such as another model or a person with an enlarged image. Send each mark that one letter or accent decides to the teacher. |
| A pattern is only chance, or becomes a label. | Give each claim a date, and check it against later assessment. Remove it if the habit does not come back. Limit who sees it, and let the pupil and the family question it. |
| Accuracy differs by handwriting, first language or special educational needs. | Compare the errors, the flags and the returned papers across these groups. Do not release where one group fares worse. Agree other ways to hand in work. |
| Teachers accept suggestions without a check. | Put known wrong marks into trial batches, and count how many the teachers catch. Set the size of the sample from the result. |
| The work is personal data about children. | Complete a data protection impact assessment first. Remove names before the marking, and set the retention and the deletion. |
| A pupil writes something worrying. | Send a possible safeguarding concern to a named adult at once, outside the marking queue. |
| A page contains text that tries to instruct the marker. | The skill says to copy such text and never obey it. Test stronger attempts, and flag each one to the teacher. |

## 6. Route to a productised solution

The approach shows promise but needs real-world evidence - we propose the following ordered steps. In all cases, data protection and safeguarding controls must be in place first.

**A blind pilot.** A set of subject teachers mark the same assessments without seeing the AI marks. We compare their marks with each other and with the AI. We agree in advance the target level of agreement.

**A supervised class trial.** Teachers use the app with their own classes, initially checking every AI answer. They reduce the checks only when the evidence supports it. We could measure:
- Teacher time (minutes spent on each class set, from assessment upload to release of feedback. This includes checks, edits and returned papers)
- Time to feedback (school days from assessment submission date to the feedback release)
- Wrong marks released (% of released marks that a second, blind teacher disagrees with, in a random sample)
- Later success without help (% of marks a pupil gets on a new question on the same skill, two to four weeks later, with no hint). This would be harder to measure, and may require additional feature development

**Patterns over a school year.** Teachers prescribe the patterns that they want to find, and judge each pattern that the AI claims. We check each claim against later pupil assessment.

**Integration with school systems.** SSO, integration with existing class details and other tracking systems. Any requirement for duplicate data entry will negatively impact teacher adoption.

## Credits

The questions are our own. The handwriting is our own code. The fonts are used under the [SIL Open Font Licence](https://openfontlicense.org/).

The public explanations are from [MAP – Charting Student Math Misunderstandings](https://www.kaggle.com/competitions/map-charting-student-math-misunderstandings) (Kaggle, 2025), with data from Eedi, under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). A model paraphrased about a quarter of the texts. This paper and the app contain none of them.

## Appendix: the app in pictures

These pictures show the most important screens, first for the teacher and then for the pupil. The app says "homework" where this paper says "assessment". All the pupils are invented.

![The first screen for a teacher: class 9T in all subjects](images/01-teacher-class.png)

***The class in all subjects.** This is the first screen for a teacher. Two assessments wait for a check: one has two flagged answers, and one has an untidy paper. The pupils see nothing from these assessments until the teacher releases them.*

![A table of the marks of 12 pupils in ten subjects](images/02-teacher-class-marks.png)

***Marks for each pupil and subject.** Each number is a percentage of the marks, and a darker cell is a higher one. The teacher can open any pupil, subject or cell. The small arrow shows that one paper was too untidy to mark, so it is not in the percentage.*

![A list of ten pupils, each with one pattern](images/03-teacher-class-patterns.png)

***Patterns in the class.** Each row gives one pupil, the habit that the AI found, and the number of answers that show it. It also says if the teacher has shared the pattern with the pupil. Below the list are the most common kinds of mistake in the class.*

![A table of every French answer in class 9T, for three assessments](images/04-teacher-one-subject.png)

***One subject, with three assessments side by side.** Each cell is one answer in French, with its marks. The orange cells and the blank ones show where the pupils lost marks. The bottom row shows which questions the class found difficult.*

![A flagged maths answer, with the reason for the flag, the marks and the mark scheme](images/05-teacher-check-an-answer.png)

***The teacher checks a flagged answer.** The AI could not tell if a mark on the page is a dot or a minus sign, so it says this and asks the teacher. The teacher sees the pupil's own writing beside the mark scheme, and chooses the mark. The list on the left holds the flagged answers and the random sample.*

![A very untidy geography paper, with two choices for the teacher](images/06-teacher-untidy-paper.png)

***An untidy paper.** The AI explains why it cannot mark this page fairly. The teacher asks for a tidier copy, or marks the page as it is. The teacher also sees the exact words that the pupil will read.*

![A pattern in the work of Callum Reid, with three answers as evidence](images/07-teacher-pattern.png)

***A pattern across subjects.** Callum often says what happens, but not why. The AI found this in 32 answers in all ten subjects, and a usual pupil in the class has about three. The evidence is the pupil's own work, here from maths, physics and chemistry.*

![A form where the teacher edits the words before Isaac Green sees them](images/08-teacher-share-a-pattern.png)

***The teacher shares a pattern.** Isaac loses minus signs, but only in maths. The AI proposes words for the pupil, and the teacher can edit them first. Isaac sees nothing about this pattern until the teacher shares it.*

![The pupil page of Callum Reid, with one shared pattern and the subjects](images/09-pupil-all-subjects.png)

***The pupil's page for all subjects.** Callum sees the same pattern in simpler words, with one thing to try next. The marks and the feedback for each subject follow below.*

![A geography answer with a ring around the first mistake, feedback and a practice question](images/10-pupil-feedback.png)

***The pupil's feedback on one answer.** A ring shows where the first mistake starts. The pupil reads what went well, what could be better and a hint, but not the correct answer. Then the pupil tries a similar question, and the app checks it.*
