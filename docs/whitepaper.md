# AI marking with the teacher in charge

A short paper about a prototype. AI marks homework in ten subjects, and finds patterns in the mistakes of each pupil. The teacher decides what the pupil sees. The prototype illustrates a possible solution and a route to build it. It does not prove that the approach works in a school.

The pupils, their answers and their handwriting are invented. No real pupil's work appears here.

## 1. The problem

> DRAFT: Tim to rewrite in his own words.

Marking takes teachers' time. In a Department for Education survey in 2026, full-time teachers in England reported a [working week of 49.9 hours on average](https://www.gov.uk/government/publications/working-lives-of-teachers-and-leaders-wave-5). That figure covers all their work, not only marking. In the same survey, [37% of teachers and middle leaders](https://www.gov.uk/government/publications/working-lives-of-teachers-and-leaders-wave-5) said they spent too much time on marking and correcting pupils' work.

Feedback can help pupils to learn, but not all feedback helps equally. A [review of 435 studies](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2019.03087/full) found a medium positive effect on average. It also found large differences between studies. Feedback that carried more information tended to work better. A [government review group on marking](https://www.gov.uk/government/publications/reducing-teacher-workload-marking-policy-review-group-report) said marking should be meaningful, manageable and motivating.

We think prompt and specific feedback is the most useful kind. It arrives while the pupil still remembers the work, and it says what to do next. It is also slow to write by hand for a whole class.

A mark alone does not show a pattern. Two pupils can both score 15 out of 21. One says what happens, but never why. The other leaves the last question blank. They need different help, and a list of totals hides the difference.

In a secondary school, the pattern can also hide between subjects. One missing reason in history is a small thing. The same gap in history, biology and geography in the same month is a habit. But three different teachers mark those three pages, and nobody sees them together.

## 2. The solution

AI does the first mark. The teacher decides and releases. The pupil then gets help to think, not an answer to copy.

**The AI marks every answer against the mark scheme.** For each answer, it copies out what the pupil wrote and awards the points of the scheme. Where the pupil lost marks, it says where the mistake starts and gives the mistake a name.

**An untidy paper goes back.** Some pages are too untidy to mark fairly. The app shows these to the teacher first. The teacher can ask the pupil for a tidier copy, or choose to mark the page as it is. The pupil then reads a short request, with a tidy example answer to a different question. This choice stays with the teacher, because some pupils find handwriting hard for reasons that they cannot help.

**The teacher checks and releases.** Some answers carry a flag, and the teacher chooses the mark for each one. The teacher also checks a small random sample of the others. The teacher can edit the feedback. No pupil sees a homework before its release.

**The AI finds patterns, and the teacher decides who sees them.** A pattern is a habit that repeats in one pupil's work, and that is unusual for the class. It can be in one subject or in all ten. Each pattern shows its evidence: images of the pupil's own answers. The teacher can change the words, and then share the pattern with the pupil.

**The pupil gets a next step.** For an answer that needs work, the pupil sees what went well, where the mistake starts, a hint and a similar question. The pupil screens do not show the correct answer. Fixed code checks the answer to the similar question.

The app has six views of the same work:

| Who | All subjects | One subject |
|---|---|---|
| Teacher, whole class | Marks for each pupil and subject, homework that waits for a check, patterns, common mistakes | Every answer in the class, the homeworks side by side, the patterns that show in this subject |
| Teacher, one pupil | The pupil's patterns with their evidence, and marks in each subject | Each homework, with what went well, what to work on, and every answer |
| Pupil | Progress in each subject, and the patterns that a teacher shared | Each homework, with feedback, practice questions and a plan for each kind of mistake |

## 3. How it works

```mermaid
flowchart TB
    A[Homework pages] --> B[Tidiness check]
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

### The homework and the pupils

The subjects are maths, physics, chemistry, biology, computer science, history, geography, religious studies, French and Spanish, for Year 9. Each homework has six questions, and most end with a longer answer worth six marks. Each question has a mark scheme.

There are two invented classes of 12 pupils. Class 9T has three homeworks in each subject. Class 9S has one. That is 40 homeworks and 480 papers.

**Eight pupils in each class have a prescribed pattern.** For example, one pupil says what happens, but not why. Another loses minus signs, but only in maths. The other four pupils in each class have no prescribed pattern. Every pupil also makes ordinary mistakes, so a pattern is never the only thing on the page.

**A separate answer key holds the expected marks and the planned mistakes.** Claude wrote the answers and the key. To check the key, a larger Claude model marked the typed answers without it. We compared the two and settled each difference by the text of the mark scheme. For seven answers, two marks are fair, and the key accepts both.

**Code draws each page, one pen stroke at a time.** Each pupil has one handwriting, with its own letter shapes, slant, spacing and neatness. It changes a little from one homework to the next, as real writing does. Two pupils with messy writing also rush one paper each. These page images are the only thing that the marker sees of the pupil's work.

### The marking

**The instructions are a reusable skill.** A skill is a set of written instructions that Claude follows for a task. One skill marks all ten subjects. A new homework needs only its questions and its mark scheme.

The skill makes the marker work in a fixed order:

1. Copy each line exactly as the pupil wrote it, before any judgement.
2. Say which parts it cannot read. It must not guess.
3. Take each point of the scheme in turn, and award it only if a line shows evidence for it.
4. Name the first mistake, from one list of names for all the subjects.
5. Write feedback that does not give the answer away.

**A name says what the pupil did, not the topic.** "Gives no reason" is the same mistake in history and in physics. This is what lets the work of ten subjects join up.

**Two things send an answer to the teacher.** Either part of the page is unreadable, or the pupil used a method that is not in the scheme. We do not ask the model how confident it is, because a model can be confident and wrong. A teacher can look at both of these signals and check them.

**Some mistakes raise no flag.** So the teacher also checks a random sample of three answers in each homework. If the teacher changes a mark in the sample, the app adds more answers to check.

**The jobs are isolated.** Claude Sonnet 5.6 marked every page once, with six papers in each job. A job folder holds the pages, the scheme and the instructions. It never holds the answer key.

### The patterns

One homework shows a mistake. Many homeworks can show a habit. But everybody makes some mistakes of every kind, and a wrong claim can follow a child. So a pattern passes through three steps before a teacher sees it.

1. **Claude proposes.** It reads all the marked work of one pupil and proposes at most two habits. It must cite the answers that show each one.
2. **Claude counts.** A second job reads every answer in the class that has a mistake, and says which of the proposed habits it shows. It does not know who wrote the answer, or which pupil a habit is about.
3. **Code decides.** It keeps a habit only if the count confirms at least three of the cited answers, and if the pupil shows it much more often than the class. "Much more often" has a fixed meaning: the chance is below 1 in 100 for a pupil who is like the class.

**Claude and code do different jobs here.** Claude can describe a habit in its own words, also when our list has no name for it. That is hard for code. But Claude sees one pupil at a time, and cannot tell what is usual for the class. Counting and comparing is simple for code, and it gives the same answer each time.

**The pupil gets different words.** One more Claude job writes each pattern again for the pupil, in the words of a kind teacher. The pupil reads it only if the teacher shares it.

### The app

The results go into data files, and a web app reads them. It has no server and makes no live AI calls. The changes of a visitor stay in their own browser tab. Three homeworks wait for a check, so that a visitor can do the teacher's part. In the demo, the teacher has already shared each pattern that crosses subjects. The patterns in one subject wait for the visitor.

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

**It works in every subject.** The lowest result is 98% and the highest is 100%.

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

**Half of the wrong marks carry a flag.** There are 20 wrong marks, and 10 of them went to the teacher. The teacher looks at 26 flagged answers in place of 2,868.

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

**It works within one subject and across subjects.** The lost minus signs are only in maths. The verb forms are only in the two languages. The missing reasons are in all ten subjects, about once in each homework. So the teacher of one subject would see only a few of them.

**The AI also finds patterns that we did not plan.** Four of the other eight pupils get a claim. For example, one pupil swapped paired items in 14 answers, in seven subjects. We did not prescribe this. Ordinary mistakes were given out by chance, and this pupil got many of one kind. The pupil's work supports all four claims, so a teacher would want to know. But three of the four rest on only four answers, and such a pattern may not come back.

**The comparison with the class matters.** Claude proposed 31 habits, and code removed 11. The pupils' work holds those mistakes too, but other pupils make them nearly as often. Without this step, every pupil in both classes would get a label.

**The count is good, but not perfect.** For the 16 prescribed patterns, the second job marked 650 of the 686 answers that hold the mistake by the key (95%).

### Untidy papers go back

Class 9T holds 360 papers. Two pupils, who usually have messy writing, rushed one paper each. The check sent back these two papers and no others. The other papers of the same two pupils are messy too, but a patient teacher can read them, and the check let them through.

## 5. Limits

These results come from invented work, so they cannot show that the system is safe or useful in a school. These are the most important limits.

- **The pupils and the answers are invented.** Claude wrote the answers and the key, and Claude also marked them. Real answers are less clear, and two teachers can fairly disagree about them.
- **The handwriting is drawn by code.** Real pages have arrows, diagrams, poor photos and problems that we did not plan.
- **We adjusted the rule for patterns on these same classes.** We knew their answer keys before the final version of the rule. So the pattern results show that the method can work. They are not an independent test.
- **Ten wrong marks reached no flag.** A sample of three answers in each homework finds such a mark only by luck.
- **Only two papers were too untidy to mark.** That is too few to measure how fair the check is.
- **The agents were kept apart by instructions, not by a technical lock.** Our checks of their logs found no agent that opened an answer key. A few used pages of their own set, or notes of their own, outside their job folder. The coding tool also showed each agent some of our recent messages. These did not name a pupil's pattern.

Before any use with real pupils, each risk below needs its own test or control.

| Risk | What must follow |
|---|---|
| The marks are wrong on real work. | Teachers who did not build the system mark the same real scripts blind. Compare teacher with teacher, and then the AI with the teachers. |
| The marker reads what it expects, and hides a mistake. | Test a second reader that fails in a different way, such as another model or a person with an enlarged image. Send each mark that one letter or accent decides to the teacher. |
| A pattern is only chance, or becomes a label. | Give each claim a date, and check it against later homework. Remove it if the habit does not come back. Limit who sees it, and let the pupil and the family question it. |
| Accuracy differs by handwriting, first language or special educational needs. | Compare the errors, the flags and the returned papers across these groups. Do not release where one group fares worse. Agree other ways to hand in work. |
| Teachers accept suggestions without a check. | Put known wrong marks into trial batches, and count how many the teachers catch. Set the size of the sample from the result. |
| The work is personal data about children. | Complete a data protection impact assessment first. Remove names before the marking, and set the retention and the deletion. |
| A pupil writes something worrying. | Send a possible safeguarding concern to a named adult at once, outside the marking queue. |
| A page contains text that tries to instruct the marker. | The skill says to copy such text and never obey it. Test stronger attempts, and flag each one to the teacher. |

## 6. Route to a product

> DRAFT: Tim to rewrite in his own words.

The next step is evidence, not more features. Each stage below should start only when the one before it has passed.

**A blind pilot.** A few teachers mark the same scripts without seeing the AI marks. We compare their marks with each other and with the AI. We agree in advance what result would stop the work. Data protection and safeguarding controls must be in place first.

**A supervised class trial.** Teachers use the app with their own classes, and check every answer at first. They reduce the checks only where the evidence supports it. We measure the teacher's total time, and whether pupils can solve a later question without help.

**Patterns over a school year.** Teachers prescribe the patterns that they want to find, and judge each claim. We check each claim against later homework. A habit that comes back is worth a teacher's time.

**Links to school systems.** Class lists should come in, and released marks should go out, without retyping. This needs the school's agreement, secure sign-in and the least data that will do the job.

## How Claude was used

Claude helped with the design of the prototype. Claude agents wrote the code, the questions, the answers and the mark schemes. Claude Sonnet 5.6 did the marking, the search for patterns, the count and the words for the pupils. A larger model, Claude Opus, checked the answer key. It also judged the claims about class 9S, where some patterns have no name in our list. Claude wrote the drafts of this paper.

A person made the decisions on the product and its rules. These include that the teacher releases the feedback, and that pupils do not get the answer.

## Credits

The questions are our own. The handwriting is our own code. The fonts are used under the [SIL Open Font Licence](https://openfontlicense.org/).
