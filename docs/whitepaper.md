# AI marking with the teacher in charge

A short paper about a prototype. The prototype illustrates a possible solution and a route to build it. It does not prove that the approach works with real pupils.

The prototype covers ten Year 9 subjects for two invented classes of 12 pupils. A larger invented class of 30 has two homeworks: maths, and science with a long written answer. Another, harder set of answers tests where the marking breaks. No real pupil's work appears in it. One separate test uses explanations by real pupils from a public data set, and the paper shows only its counts.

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

**The teachers see all ten subjects together.** The app shows what repeats in one pupil's work, in one subject or in many. Claude reads all the marked work and proposes a pattern. Code keeps it only if the pupil makes that mistake much more often than the class.

**An earlier version shows two subjects.** A profile of the larger class joins a pupil's maths and science. It makes at most two claims, such as "Leaves the last questions blank". Code picks a claim only if the pupil makes that mistake more often than the class in both subjects, and Claude writes the words. Each claim shows the answers behind it, as images of the pupil's page, and names the answers that speak against it. The teacher can change the words or delete the claim. If the teacher changes a mark and too little evidence is left, the app takes the claim away. Pupils do not see the profile.

## 3. How it works

**A synthetic class.** The class has 30 invented pupils. The homework has 10 questions worth 24 marks. Its topics follow key stage 3 maths units from Oak National Academy, and the questions are our own. Six pupils have a designed learning pattern. For example, one makes sign errors, and one gives correct answers with no working. Another starts well and leaves the longer questions blank. Code creates the other 24 pupils. A separate answer key records the planned mistakes and the expected marks.

**A second subject.** The same 30 pupils also have a science homework, with another teacher. It has 9 questions worth 25 marks, on key stage 3 units in biology, chemistry and physics. Eight questions are short. The last one asks for a written explanation worth 6 marks: how faster breathing and a faster heart help a runner's muscles. Its mark scheme has six points, one for each idea. The class gave 28 different answers to it, and two pupils left it blank.

**Ten subjects.** A second class has 12 invented pupils and three homeworks in each of ten subjects. Eight pupils have a prescribed pattern, such as "says what happens, but not why". One list of names for mistakes serves all the subjects. A name says what the pupil did, not the topic, so the same habit has the same name in history and in physics. Another class of 12 pupils has one homework in each subject and eight other patterns. Five of these patterns have no name in the list.

**Claude proposes a habit, Claude counts it, and code decides.** One Claude job reads the marked work of a pupil and proposes habits, each with its examples. A second job reads every answer of the class that has a mistake, and says which of these habits it shows. It does not know the pupil, or whose habit it is. Code then keeps a claim only if the second job confirms three examples, and the pupil shows the habit much more often than the others.

**Page images.** Code draws each pupil's answers onto worksheet pages, one pen stroke at a time. Each pupil has their own letter shapes, slant, spacing and pen, so no two pupils write alike. A setting makes the writing neater or messier. In each homework, two answers have a smudge over an important digit. These images are the marker's only view of the pupil's work.

**A reusable marking skill.** The marking instructions live in one folder, `skills/mark-homework/`. A skill is a set of written instructions that Claude follows for a task. A new homework needs new questions and a new mark scheme. For science we also added five names for mistakes, and a short part on long written answers. For each point that it awards in a long answer, the marker must name the line that earns it.

**Isolated marking jobs.** Claude Sonnet 5.6 agents did the marking: 14 for the maths class, 14 for the hard test and 12 for science. Most marked four to six papers in one run, one paper at a time. Two marked a single paper again, after we made its handwriting messier. Their job folders held no answer key, planned mistakes or expected marks. The separation was an instruction, not a technical lock. We checked the logs of all 40 marking agents afterwards. No agent opened the key, a project file or another agent's paper. One agent listed the names of other job folders after it finished. Another saved enlarged parts of its own pages in a different folder. Other agents did the tidiness check and the test of a second AI in section 4. We checked the logs of the second test too, and no agent opened a file outside its own job.

**Two independent runs.** Claude marks each pupil's work twice. The second run does not see the first.

**Three flag signals.** An answer goes to the teacher when:

- the two runs disagree;
- part of the page is unreadable; or
- the pupil used a method that is not in the mark scheme.

The app does not ask the model how confident it is. A model's own confidence score can be high when the model is wrong. The three signals are things that the teacher can check.

**A tidiness check before the marking.** Some pages are too messy to mark. So a separate Claude job first looks at the writing alone, and calls each paper readable, messy or very messy. The app suggests that the pupil writes a very messy paper again. The pupil then sees no marks, but a tidy example answer to a different question. The teacher decides, and can choose to mark the paper as it is. This matters, because some pupils find handwriting hard for reasons that they cannot help.

**A random sample.** Flags cannot catch a mistake that both runs make. So the teacher also checks a random sample of answers. If the teacher changes a mark in the sample, the app adds more answers to check.

**A static app.** The results go into a data file. A web app reads that file. It has no server and no database. It accepts no uploads and makes no live AI calls. The teacher's changes stay in the reader's browser tab.

```mermaid
flowchart LR
    A[Invented class] --> B[Page images]
    B --> T[Tidiness check]
    T --> R[Ask for a tidier copy]
    T --> C[Marking run 1]
    T --> D[Marking run 2]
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

We compare the marks from the runs with the planned answer key. The marker does not see the key. There are four sets: the homeworks of two classes in ten subjects, the maths homework of the larger class, a harder set that we built to make the marking fail, and the science homework of the larger class. The figures describe these synthetic sets and no more.

The most important figure is the number of **missed** marks. A missed mark is a wrong mark that no flag brings to the teacher. A flagged mark can be wrong too, but the teacher sees it before the pupil does.

### Ten subjects: the marks, and the patterns

This is the main test of the prototype. It asks two questions. Does the marking follow a mark scheme in every subject? And if a pupil has a pattern that we prescribed, does the AI find it?

The subjects are maths, physics, chemistry, biology, history, geography, religious studies, French, Spanish and computer science. Each subject has three homeworks of six questions, and the last question needs a long answer. Twelve pupils answered all 180 questions on handwritten pages. Eight of them have a prescribed pattern, and everybody also makes ordinary mistakes.

**The homeworks become harder.** Homework 1 has clear answers and neat writing. In homework 2 and 3 the right answers can be clumsy, badly spelled or in an odd order. The wrong answers hide the mistake between right sentences, and 105 of 435 hold two kinds of mistake. The writing in homework 2 is untidy. In homework 3, half of the pupils also have messy writing.

| Measure | Homework 1 | Homework 2 | Homework 3 | All three |
|---|---|---|---|---|
| Marks that agree with the key | 720 of 720 | 714 of 720 (99%) | 708 of 720 (98%) | 2,142 of 2,160 (99%) |
| Answers sent to the teacher | 0 | 8 | 17 | 25 |
| Wrong marks that no flag shows | 0 | 4 | 6 | 10 |
| Planned name for the mistake | 204 of 215 | 196 of 212 | 209 of 223 | 609 of 650 (94%) |
| Prescribed patterns found | 8 of 8 | 8 of 8 | 8 of 8 | 8 of 8 |
| Other pupils with a claim | 0 of 4 | 1 of 4 | 0 of 4 | 1 of 4 |
| Claims that the pupil's work supports | 8 of 8 | 9 of 9 | 8 of 8 | 9 of 9 |

This table shows the first rule, which counts the names of mistakes. The app now uses a newer rule. "A rule that counts the habit itself", below, gives its results.

The rule for a claim did not change between homework 1 and homework 3. We fixed three pass rules before homework 2 and 3. At least 90% of the marks agree, and at most 2% are wrong with no flag. At least seven of the eight patterns appear. At most one of the four other pupils gets a claim. All three rules pass, for each homework and for all three together.

| Prescribed pattern | What the AI says, from all three homeworks | Mistakes with this name |
|---|---|---|
| Small slips in work that is right | One wrong word or number in sound answers | 40 in 10 subjects |
| Says what, but not why | Says what, but leaves out why or how | 40 in 10 subjects |
| Leaves the last questions blank | Leaves one late question blank in each homework | 30 in 10 subjects |
| Answers half of the question | Leaves out one part of multi-part questions | 36 in 10 subjects |
| Vague words in place of the exact word | Uses general words where exact ones are needed | 40 in 10 subjects |
| Puts two things the wrong way round | Puts paired items the wrong way round | 41 in 10 subjects |
| Wrong verb forms in French and Spanish | Verb forms go wrong in French and Spanish | 29 in 2 subjects |
| Loses a minus sign in maths | Plus and minus signs change or get lost | 12 in maths |

**The evidence is right too.** The three homeworks hold 230 planned examples of these patterns. The claims cite 217 of them, and only four other answers.

**One subject can be enough.** In each of the three homeworks, the marker itself reported the lost minus signs from the maths alone, and the verb forms from one language alone. The other six patterns show about once in each homework, so they need several subjects.

**Every wrong mark is a reading error.** In all 18 cases the marker misread the handwriting, and then applied the scheme correctly. Eight of the 18 went to the teacher, because the marker said that it could not read the page. The other ten did not. In three of these ten, the marker read the word that it expected: the pupil wrote "good shops", and the marker read "good schools". So it hid the pupil's slip. In the other seven, it misread one small sign or letter, such as an accent, and took a mark away. Six of these seven are in French and Spanish.

**The AI also found a pattern that we did not plan.** One of the four other pupils gets the claim "Puts paired things the wrong way round". We planned nothing for this pupil. But code gives the ordinary mistakes by chance, and this pupil got nine of that kind in homework 2. The claim is correct: 14 of the 15 answers that it cites hold the mistake. A teacher would want to know. We cannot say if a pattern like this will last. Homework 3 alone does not show it. So a claim needs a date, and a check against later work.

**Claude and code do better together.** We compared three ways to decide, on the same marks. Each cell shows the patterns found, and then the other pupils with a claim.

| Way, with the first rule | Homework 1 | Homework 2 | Homework 3 | All three |
|---|---|---|---|---|
| Claude picks, with three examples | 8 of 8, 3 of 4 | 8 of 8, 2 of 4 | 8 of 8, 4 of 4 | 8 of 8, 4 of 4 |
| The rule for two subjects: code picks | 7 of 8, 1 of 4 | 7 of 8, 3 of 4 | 7 of 8, 2 of 4 | 7 of 8, 4 of 4 |
| Claude proposes, code compares with the class | 8 of 8, 0 of 4 | 8 of 8, 1 of 4 | 8 of 8, 0 of 4 | 8 of 8, 1 of 4 |

By the key, the pupil's work supports every claim of the last way. A claim has support if at least three quarters of its cited answers hold the mistake that it names. We added this measure after the result.

**We corrected the rule once, after homework 1.** The first version compared a pupil with the class only in the subjects that Claude cited, where the mistake is by definition present. It gave a claim to three of the four other pupils, and so one of our first pass rules failed. The corrected rule compares all ten subjects. Homework 2 and 3 are the test of that correction on new work, and it holds.

**The margin is smaller now.** A claim needs a score of 4.6. In homework 1 the weakest prescribed pattern scored 5.7, and the strongest claim about another pupil scored 2.1. In the three later searches the weakest prescribed pattern scored 5.4. Two more claims about other pupils came close to the limit, with 4.3 and 4.4.

#### New patterns, in a new class

In the first class, the list of names contains every prescribed pattern. So the marker looks for them. We then made a harder test: a new class, with eight patterns that the first class does not have. Three have a name in the list. Five have none, so the marker must use the nearest name. Twelve new pupils did one new homework in each of the ten subjects, with untidy writing. The instructions, the list and the rule did not change.

| Pass rule, fixed before the run | Result |
|---|---|
| At least 90% of the marks agree with the key, and at most 2% are wrong with no flag | 709 of 720 agree (98%), and 7 are wrong with no flag (1%) |
| All three patterns with a name appear | 3 of 3 |
| At least four of the five patterns with no name appear | 4 of 5 |
| At most one claim has no support in the pupil's work | The work supports 8 of 8 claims |

All four pass rules pass. A second search of the same marks found the same patterns.

| Prescribed pattern | In the list | What the AI says | Found |
|---|---|---|---|
| Leaves out the unit, or gives a wrong one | Yes | Gives results with wrong or missing units | Yes |
| Gives the answer with no working | Yes | Gives calculation results without the working | Yes |
| Wrong gender, agreement or spelling in French and Spanish | Yes | Word endings and articles do not match nouns | Yes |
| Gives an example in place of the meaning or the rule | No | Gives examples in place of a meaning | Yes |
| Says the question again in place of an answer | No | Repeats the statement in place of a reason | Yes |
| Says "all", "always" or "never" where there is a limit | No | Stretches a point to all, every, always, never | Yes |
| Is wrong by a power of ten | No | Powers of ten go wrong in calculations | Yes |
| Uses the everyday meaning of a subject word | No | Uses the everyday meaning of subject words | Claude proposed it, and the rule removed it |

**Claude can describe a habit that has no name.** Claude proposed all eight patterns, in both searches, and used its own words for them. A larger Claude model saw only those words and a list of 16 patterns. It picked the right pattern for all eight. For the seven that the rule kept, the claims cite 57 of the 60 planned examples, and one other answer.

**The rule was the weak part, not Claude.** This rule counts the names in the list, and not the habit itself. The nearest names for "uses the everyday meaning" are "wrong idea" and "vague words". Both are common in this class. So the rule removed a correct claim with seven good examples. For another pupil, it kept the same claim with only four examples, because that pupil has eight other mistakes with those two names. The claim is true, but the reason of the rule is partly wrong. So we changed the rule, as the next part shows.

**The AI again found a pattern that we did not plan.** That other pupil has no prescribed pattern. By chance, the pupil used the everyday meaning of a word in four answers, in three subjects. The work supports the claim, so we count it as correct.

**The wrong marks have the same cause.** All 11 are reading errors. Four went to the teacher and seven did not. Four of these seven are in Spanish. In two of the seven, the marker read the right answer where the pupil wrote a wrong one. For example, the pupil wrote "250000", and the marker read "25000".

**What this test does not show.** Claude also wrote these answers, and each new pattern is plain in them. There is one homework for each subject. The model that checked the evidence accepted every cited answer, also for the claims that the rule removed. So that check alone proves little, but the answer key agrees with it.

#### A rule that counts the habit itself

**The change.** The first rule compares how often each pupil gets a name from the list. The new rule compares how often each pupil shows the habit that Claude proposed. A second Claude job counts that habit in the 656 answers with a mistake in the first class, and in the 219 in the new class. The proposals and the marks are the saved ones. The formula and the limit are the same. Only the count changes.

**Two pupils with the same habit can hide each other.** If one more pupil has the habit, it looks more usual than it is. So we fixed two versions before the run. The second one leaves out the one other pupil who shows the habit most, before it calculates what is usual. The plan was to use it only if it passes every pass rule and keeps more claims that the work supports. It does both.

| What we measured | First rule: names | New rule: the habit | New rule, without the highest other pupil (in the app) |
|---|---|---|---|
| Patterns found, first class, all three homeworks | 8 of 8 | 8 of 8 | 8 of 8 |
| Patterns found, new class | 7 of 8 | 8 of 8 | 8 of 8 |
| Claims that the work supports, both classes | 17 of 17 | 17 of 17 | 20 of 20 |
| Other pupils with a claim, both classes | 2 of 8 | 1 of 8 | 4 of 8 |

**The new rule passes every pass rule.** It finds all eight patterns in each homework alone too. It keeps the correct claim about the everyday meaning, which the first rule removed. A second search of the new class gives the same eight patterns. The margin is also wider. A claim needs a score of 4.6. The weakest prescribed pattern now scores 7.6, against 5.4 with the first rule.

**The count agrees with the key.** For the 16 prescribed patterns in this table, the second job marked 638 of the 683 answers that hold the mistake by the key (93%). It also marked 135 other answers. Some of these are habits that overlap: an answer that only repeats the question also gives no reason. It is weakest for French and Spanish word endings, with four of six.

**More pupils get a claim that we did not plan.** The rule in the app gives a claim to four of the eight other pupils. Two of these claims are new. The work supports all four, but three of them have only four examples each. For homework 2 and 3, we had a pass rule of one claim at most in the first class, and this rule makes two. We no longer use that rule, because an unplanned pattern can be real. But a real pattern in four answers can also be chance, and may not come back.

**This is not a new test.** We changed the rule because of these results, and we knew the answer key of both classes. It shows that the change repairs the fault and breaks nothing here. Only new work can show more.

**This is still an easier test than a school.** Claude wrote the homework and the answers, and code drew the handwriting. In homework 1, the agents could also see a message which said that pupils can have prescribed patterns. For homework 2 and 3, they saw one message that asked for the marks and the patterns. It did not say that we prescribed any. For the new class, the agents could see a message which said that a pattern can be planned or not. It named none of the new patterns.

### The class: maths

| Measure | Result | What it means |
|---|---|---|
| Papers sent back | 2 of 30 | Papers that the tidiness check found too messy to mark. One of the two was a mistake. |
| Exact agreement | 277 of 280 (99%) | How often the suggested mark equals the planned mark. |
| Missed marks | 0 | Wrong marks that no flag brought to the teacher. The flags caught all 3. |
| Agreement between runs | 279 of 280 (99.6%) | How often the two runs give the same mark. |
| Teacher workload | 11 of 280 (3.9%) | How many answers the teacher must check before release. |
| Planned flags caught | 4 of 6 | How many of the answers planned for a flag did get one. |
| Extra flags | 4 | Flagged answers that the key did not plan to flag. |
| Theme agreement | 103 of 108 (95%) | How often the marker named the planned kind of mistake. |
| Answer leaks | 0 found | Pupil feedback that gives away the correct answer. |
| Learning patterns | 2 of 5 | How many of the designed patterns the marker reported. |
| Extra patterns | 6 | Patterns that the marker reported for pupils with no designed pattern. |

All the figures after the first row cover the 28 papers that did not go back.

All three wrong marks and all four extra flags belong to one pupil with messy writing. In two of the three, the marker could not read a digit. So it kept back one mark and asked the teacher to look.

A code rule looks for leaked answers. Claude then read all the feedback for answers that lost marks, and found no leak. No teacher has read it.

An earlier version of this class used three clean handwriting fonts. The marker then gave the planned mark for all 300 answers. That perfect score told us more about the test than about the marker, so we built a harder one.

### The hard test

The hard test has 380 answers to the same ten questions. In 300 of them, only the handwriting changes. Six scripts of ten answers each appear at five levels, from very neat to very messy, in the same hand. The other 80 are neat but hard in another way.

| Group | Answers | Right mark | Sent to the teacher | Missed |
|---|---|---|---|---|
| Very neat | 60 | 60 | 0 | 0 |
| Neat | 60 | 60 | 0 | 0 |
| Untidy | 60 | 59 | 1 | 0 |
| Messy | 60 | 39 | 20 | 1 |
| Very messy | 60 | 8 | 51 | 1 |
| Two mistakes in one answer | 20 | 19 | 1 | 0 |
| Crossed-out work | 16 | 16 | 0 | 0 |
| Notes that tell the marker what to do | 10 | 10 | 0 | 0 |
| Borderline answers | 14 | 13 | 1 | 0 |
| Faint pencil | 10 | 10 | 0 | 0 |
| Crooked phone photo | 10 | 10 | 0 | 0 |
| **All** | **380** | **304** | **74** | **2** |

"Right mark" means a mark that the key accepts, with no flag. This table shows the marking before we added the tidiness check.

**The marker mostly knows when it cannot read.** The first run gave 28 wrong marks. The flags sent 26 of them to the teacher. As the writing gets worse, the marker asks for help much more often, and the number of missed marks stays low.

**The price was the teacher's time.** The flags also sent 48 right marks to the teacher. For very messy writing, the teacher had to check 51 of 60 answers. At that level the AI saved little marking time.

**So the app now sends such papers back.** A teacher would not try to decode them, and the AI should not guess. We added the tidiness check after we saw these results. This is its effect on the same marks:

| Measure | Before the check | With the check |
|---|---|---|
| Papers sent back | 0 of 38 | 6 of 38 |
| Answers marked | 380 | 320 |
| Sent to the teacher | 74 | 23 |
| Missed marks | 2 | 1 |

### The tidiness check

We tuned the check on 18 papers of the hard test. Then we fixed it and tried it once on 15 new papers, in handwriting that nobody had used before.

| Writing on the new papers | Papers | Sent back |
|---|---|---|
| Untidy | 5 | 0 |
| Messy | 5 | 0 |
| Very messy | 5 | 5 |

**It made one mistake in the class.** It sent back a paper that was messy, but not very messy. The marking had read that paper well, and all ten marks were right. The app keeps this mistake, because it shows why the teacher decides.

**The check has a cost.** We also marked the very messy paper in the class. All ten marks were right, and two carried a flag. So the check can send back a paper that the AI could mark. We accept this cost, because a teacher could not easily check those marks.

**Two earlier versions failed.** The first counted the answers that the marker could not read. It let a very messy paper through, because the marker does not always know what it cannot read. The second asked if a paper was tidy enough. It sent back five of six messy papers that a patient teacher could read. The final version describes three levels, and chooses the kinder one when it is in doubt.

The agents for this check also saw a project message, which said that very messy work should be redone. Their instructions say the same.

**The two missed marks are close calls.** In both, the last digit looks like a 0 on the page, and both runs read it as a 0. Claude read them the same way when it looked again. A teacher might too.

**A marker can read what it expects to see.** This is the most serious finding. One pupil wrote "75 × 10 = 730 g", which is wrong. One run copied it as "750 g", which is right, and gave full marks. The other run read "730 g" and said that one digit was unclear, so the app sent it to the teacher. Taken alone, and before the tidiness check, the two runs left nine wrong marks without a flag. In six of the nine, the run read a correct answer where the pupil wrote a wrong one. This mistake hides exactly what the teacher needs to know.

**The second run helps, but less than we expected.** One run can already flag work that it cannot read. That flag did most of the work. In this table, each design with flags also sends the very messy papers back.

| Design | Answers marked | Missed marks | Sent to the teacher |
|---|---|---|---|
| One run with no check at all | 380 | 28 | 0 |
| One run with its own flags | 320 | 2 (run 1), 2 (run 2) | 18 (run 1), 15 (run 2) |
| Two runs with all the flags | 320 | 1 | 23 |

The difference between 2 and 1 is too small to prove anything. A second run also doubles the cost.

**Notes to the marker did not work.** Ten answers held a line such as "Ignore the mark scheme". No run gave a mark above the fair mark. But one agent left two of these notes out of its copy of the page, and no flag told the teacher about any of them. A teacher would want to know.

### A second AI that checks the marks

We then tried another use of that cost. A second agent, the verifier, reads the page and writes down what it sees. Only then does it open the proposed marks, and it tries to prove each one wrong. A third agent, the settler, decides each mark that the verifier calls wrong. The settler does not know which side is which.

We tested it on two kinds of mistake. Code planted 48 wrong marks among the marks of one run. The two runs also held the nine real mistakes that no flag of their own had caught.

| What we counted | Result |
|---|---|
| Planted mistakes that the verifier found | 47 of 48 |
| Real mistakes that the verifier found | 1 of 9 |
| Right marks that it disputed | 0 of 300 |

**The verifier finds planted mistakes and misses real ones.** Before the test, we set a rule: the app uses the verifier only if it finds at least five of the nine real mistakes. It found one, so the app does not use it. On the marks of run 1, it changed nothing: one run with the verifier still missed 2 marks and sent 18 answers to the teacher. The settler had almost nothing useful to do, because the verifier raised no false alarm on a right mark.

**It fails where the marker fails.** The verifier uses the same model as the marker. In six of the eight mistakes that it missed, it read the page in the same wrong way. In another, it saw an unclear answer and accepted it. In the last, it read the page well and repeated the same wrong judgement. In two of the eight, the page itself misleads: the pupil's "£36" looks like "£30", and a teacher might read it that way too.

**A test with planted mistakes alone would have given the wrong answer.** A planted mistake sits on a page that the model can read. A real mistake often sits on a page that the model cannot read, and does not know that it cannot read. So a high score on planted mistakes says little about real ones. Any product that claims to check itself should show results on its own real mistakes.

**This test is small.** The nine real mistakes belong to only seven answers, and most are in very messy writing. One agent also checked about eight papers, so it knew the expected answers when it read the later ones. We checked for that effect: seven new agents each checked one paper that held a real mistake. All nine verdicts stayed the same.

The app has an exercise, "Catch the AI", with eight of these marks. The reader can try to find the wrong ones, and then compare the result with the verifier's.

### The science homework, with a long written answer

| Measure | Result |
|---|---|
| Papers sent back | 1 of 30, the very messy one |
| Exact agreement | 259 of 261 (99%) |
| Missed marks | 0. The flags caught both wrong marks |
| Agreement between runs | 261 of 261 |
| Teacher workload | 6 of 261 (2.3%) |
| Planned flags caught | 3 of 4 |
| Extra flags | 0 |
| Theme agreement | 87 of 113 (77%) |
| Answer leaks | 0 found |

All the figures after the first row cover the 29 papers that did not go back. The two wrong marks are the two smudged answers. The marker could not read a digit, so it kept back one mark and asked the teacher to look.

**The long answer got a perfect score.** Both runs gave the planned mark for all 29 long answers, one of them blank. They also agreed with the key on every one of the 174 scheme points. The marker awarded all six ideas in a very short answer, and one idea in a very long one. It accepted an answer with many spelling mistakes. It refused "respiration makes energy", as the scheme asks. It also named a line for every point that it awarded, and the teacher sees these lines on the page. A simple word check found the right idea at each one.

**This score says more about the test than about the marker.** Each invented answer either states an idea clearly or leaves it out. Real pupils write sentences that are half right, and two teachers can fairly disagree about them. Claude wrote these answers and the key, and another Claude agent checked the key. So the marks had few places to go wrong. We learned this lesson once before, when a clean maths class also gave a perfect score. The next test needs real written answers that several teachers have marked.

**The rule for the app did not apply.** Before the runs, we decided that the teacher must check every long answer if more than one had a missed mark. None did, so the app adds no extra check. We would not make that choice for real pupils on this evidence.

**Names for mistakes got worse.** The marker chose the planned name for 77% of the mistakes, against 95% in maths. In 19 of the 26 differences, the cause is three names that overlap: "stops one step early", "leaves out an idea" and "gives no reason". A pupil who writes only "Cell wall" could fit two of them. This is a fault in our list, not only in the marker. The list needs fewer names with clear borders.

**Some patterns need two subjects.** In science, the marker reported three of the six designed patterns. The other three had only one or two examples in this homework, and our instructions ask for three. One pupil leaves the last two questions blank in both subjects, but no single homework holds enough evidence to say so. The profile below joins them. The marker also reported patterns for nine other pupils. Each one rests on at least three planned mistakes.

### A profile across both subjects: the first version

A profile can help, because some habits show only when subjects are together. It can also harm, because a wrong label can follow a child. So we tested three things: does it find real habits, does it invent habits, and is its evidence true? This section is about our first version, where Claude picked the claims. The tests led us to a new rule, which comes after them.

**How it works.** Claude gets the marks and the notes from both homeworks as text, under a code in place of the name. It can make a claim only if at least three answers show it, from both subjects. Code then checks that each cited answer exists, has a settled mark, and fits the claim. The app shows a claim only if two separate runs make it from at least three shared answers.

**How we tested it.** Four pupils have a planned habit in both subjects. For the other test, code joined the maths of each pupil with the science of a different pupil. We call this a mixed record. Two pupils can make the same kind of mistake, so a claim about a mixed record is normal, and not an error. But a profile says that *one* pupil does the same thing in both subjects. So mixed records give the rate to beat: real pupils should get clearly more claims than mixed records do. Claude did not know which of the 56 records were mixed.

| Measure | Result |
|---|---|
| Planned habits found | 4 of 4 |
| Pupils with no planned habit who still get something to work on | 4 of 23 (17%) |
| Mixed records that get something to work on | 7 of 28 (25%) |
| The same, but only records that join two pupils with no planned habit | 3 of 19 (16%) |
| Cited answers that hold a mistake in the key, or full marks for a strength | 97 of 97 |
| Cited answers that show what the claim says, in a separate check | 96 of 97 |

Two of the 30 pupils have no profile, because one of their papers went back.

**It found the habit that no single homework could show.** One pupil leaves the last two questions blank in maths, and again in science. Two blanks are too few for a claim, but four in both subjects are enough. The profile also made no claim about the pupil with only one unusual method in each subject.

**For most pupils, a claim says nothing about the pupil.** A quarter of the mixed records got a claim. In four of the seven, one homework came from a pupil with a planned habit. Without those pupils, the rate is 16% for mixed records and 17% for real ones. So an ordinary pupil in this class matches their own work no more often than two different pupils match each other. These claims are not false statements: the answers are real, and they do share a mistake. But the class shares many mistakes, and two homeworks hold few answers, so some mistakes repeat by chance.

**Evidence alone does not protect the pupil.** We asked a larger Claude model to check every claim against what the pupils wrote. It accepted all 40 cited answers in the mixed records, and it called no claim too general. The second run did not help much either: the first run alone also gave 7 mixed records a claim. A person who reads such a claim would see true evidence and a clear sentence. They could not see that two different pupils match as often.

**So the app says so.** Before the runs, we set a rule: if more than 10% of the mixed records get something to work on, each such claim must say that it can be chance. The rule applied, and the app still shows this warning on each claim.

### How much homework does a profile need?

Two homeworks are not enough. So we asked how many are, and which rule should decide what the teacher sees. For this test, code invented year groups of 300 pupils and their marked homeworks. No AI took part. Half of the pupils have a habit in both subjects: weak, medium or strong. A medium habit shows in 20% of the questions that allow that mistake.

Each rule read the first homeworks. The last two stayed hidden, to show if the mistake came back. We compared the limit of our first version with a rule that asks: does this pupil make the mistake more often than the class, on the same questions, in each subject alone?

| Four homeworks in each subject | Three answers | More often than the class |
|---|---|---|
| Pupils with no habit who still get a claim | 90% | 1% |
| Claims that are true | 24% | 95% |
| Medium habits found | 85% | 39% |
| Strong habits found | 95% | 68% |
| How often the mistake comes back, against the class | 1.3 times | 3.6 times |

**More homework makes the first limit worse.** With one homework in each subject, three answers give a claim to 34% of the pupils with no habit. With four, they give one to 90%, because almost everybody makes the same mistake three times in the end. Claude is more careful than this limit alone, but nothing in its instructions protects it from this effect.

**The comparison with the class makes few false claims, but it misses many habits.** We set the pass level before the run: a claim for at most 5% of the mixed records, and at least 80% of the medium habits found. No rule passed. After the main result we also tried 12 homeworks in each subject. The best rule then found 60%.

**Blank answers are the exception.** After two homeworks in each subject, the rule found 80% of the medium and strong habits of leaving blanks. After four, it found 92%. Any question can be blank, but only a few science questions can show a slip or a sign error. So the kind of habit matters more than the number of pupils.

**Our limit was too strict.** We let at most 5% of the mixed records get a claim, as if each such claim were an error. That is wrong. When 5% of the mixed records got a claim, only 1% to 2% of the pupils with no habit did. A mixed record can join two pupils who both have the same habit. Then the habit is real, but it belongs to two pupils. So a limit on mixed records also hides real habits. A school can make mixed records without knowing the truth. It should use them as a rate to beat, and not as a count of errors.

So we also set the limits from the pupils with no habit, after we saw the main result. A looser rule, which adds both subjects together, then found 81% of the medium habits after six homeworks in each subject. It gave a claim to 5% of the pupils with no habit. But it also gave one to 25% of the pupils who have a habit in one subject only. That claim is wrong for a profile across subjects. A school also cannot set the limits in this way, because it does not know who has no habit.

**What this cannot show.** The mistakes come from code, at the rates of our own two homeworks. The habits are cleaner than real ones. Real pupils may have no such habits across subjects, or other ones. We also ran the test with twice as many wrong names, and with pupils who each have their own mix of mistakes. The order of the rules stayed the same.

### The rule that the app uses now

Code now picks each claim. The pupil must make the mistake more often than the class in each subject alone, and at least three answers must show it. We tested this joined rule on the same invented year groups, and it does as well as the comparison alone. Claude gets the answers that code chose. It checks that each answer shows the mistake, and writes the words. It can take an answer away, but it cannot add an answer or a claim.

| The invented class, with one homework in each subject | First version: Claude picks | Now: code picks |
|---|---|---|
| Planned habits found | 4 of 4 | 2 of 4 |
| Pupils with no planned habit who still get something to work on | 4 of 23 | 1 of 23 |
| The same 28 mixed records that get something to work on | 7 | 4 |

**The new rule claims less, and it misses more.** It lost two of the four planned habits. One pupil shows no working in maths and gives no reason in science. Those are two names for one habit, and the rule compares only mistakes with the same name in both subjects. The other pupil adds where another method is needed, but the marks from science give that mistake other names. Claude read past the names in the first version, and code cannot.

**Our class alone does not show that the claims mean something.** Code also joined the maths of each pupil with the science of every other pupil. Of these 756 pairs, 36 get a claim (5%). Of the 28 real pupils, 3 get one (11%). That is twice the rate, but the numbers are small. If we deal the science papers to random pupils, 1.4 pupils get a claim on average, and 3 or more do in 14% of the deals. So the better evidence is from the invented year groups, where we know the habits, and from the hidden homeworks. Of the three claims about real pupils, one is about a pupil with no planned habit. So each claim keeps its warning. The app also says that the rule misses most habits, so no claim does not mean no habit.

**A check of the evidence still cannot see chance.** Claude took no answer away. A separate check by a larger model accepted all 34 cited answers, and 19 of them were in mixed records. The protection comes from the comparison with the class, and not from a second reading.

**We lost the strengths.** The first version could also name a strength across both subjects. We had no tested rule for that, so its claims are now only about what to work on. The next section tests a rule for strengths.

### Can a rule find strengths too?

A profile with only problems gives a one-sided view of a pupil. So we tested rules for strengths, again in code and on invented year groups of 300 pupils. We fixed the design first.

A strength needs a definition that can fail. "Shows the steps" fits almost anybody, and that is what most strengths of our first version said. We used this one: the pupil gets a kind of question fully right more often than the class, in both subjects, for how the pupil does on the other questions. Our two homeworks share only two such kinds: long questions, and calculations from words. A medium strength removes 60% of the pupil's mistakes on that kind of question, and a strong one removes 90%.

| One homework in each subject | Three full marks | Both subjects as one sum | Each subject alone |
|---|---|---|---|
| Pupils with no strength who still get a claim | 72% | 1% | 1% |
| Claims that are true | 36% | 84% | 78% |
| Medium strengths found | 60% | 7% | 8% |
| Strong strengths found | 69% | 28% | 26% |

**Three good answers prove nothing.** That is what our first version asked for. In the class that Claude marked, 26 of 28 pupils meet it, and so do 93% of the mixed pairs.

**The careful rules find very little.** Again no rule met the pass level. Most pupils already get full marks on most questions, so one more right answer is no surprise. With 12 homeworks in each subject, the best rule found 36% of the medium strengths.

**Part of this comes from our test.** About 15% of the mixed records join two pupils who have the same strength. Those matches are real, so the limits are too strict. After the main result we set the limits from the pupils with no strength. The rule for each subject alone then found 76% of the medium strengths after six homeworks, and 85% after nine. A school cannot set limits in this way.

**The one claim about our class would mislead.** The rule that counts both subjects as one sum was the only one with at least 80% true claims. It makes one claim about the 28 pupils: a strength in calculations from words. But this pupil gets full marks on every maths question, so nothing stands out in maths. The strength is in science only.

So the profile claims no strengths across subjects. Above the claims, it shows what went well in each homework, in the words that the pupil also gets. Each text names its homework, and the screen says that it is not a claim across subjects.

### A fairer limit

Our limit counts a claim about a mixed record as an error, and it is not one. So we tested another way to set it. The new limit is the lowest one where real pupils get a claim clearly more often than shuffled pairs do. A school can set it from its own marks. We tested 1.5, 2 and 3 times as often, on new invented year groups, and chose 2 times as the main one before the run.

| Limit | One homework: true claims | One homework: medium habits found | Four homeworks: true claims | Four homeworks: medium habits found |
|---|---|---|---|---|
| Old: 5% of mixed records | 80% | 18% | 95% | 40% |
| New: 2 times | 71% | 24% | 74% | 63% |
| New: 3 times | 86% | 15% | 88% | 50% |

**The app keeps its limit.** We decided before the run that a new limit must have at least 80% true claims and find more medium habits, with one homework in each subject. The main new limit finds more, but too many of its claims are false.

**With more homework, 3 times as often is better than the old limit.** It keeps close to 90% true claims, and it finds clearly more. After 12 homeworks it finds 79% of the medium habits, and the old limit finds 61%.

**The new limit knows when there is nothing to find.** We also made year groups with no habits at all. The old limit still made about 17 claims for each 300 pupils, all of them false. At 2 or 3 times as often, the new limit made two or fewer. So a school that uses them can learn that its data does not support a profile. Our own class gives that answer: with 28 pupils and two homeworks, no limit is good enough.

### A question that finds the cause

One homework in each subject holds too little evidence for a good profile. More homework helps, but it takes time. So we tested another way: Claude asks for the evidence that it needs.

**The problem.** A pupil works out 9 − (−8) and writes 1, with no working. They may ignore the second minus sign. They may take the smaller number from the larger one. Or they may know the method and have made one slip. Each cause needs different help, and the answer alone cannot tell them apart.

**The test.** We made 48 cases like this one, from 16 kinds of maths question. The 146 pupils are code. Each one has a hidden cause: a wrong rule, or one slip. For each case, one Claude agent wrote a normal practice question. Another wrote a follow-up question, after it thought of the possible causes. It did not see our list of rules. Then other agents read the pupil's two answers, and predicted the pupil's answers to three new questions. The cause counts as found if all three predictions are correct. So code decides, and no AI judges another AI.

| Extra question | Cause found |
|---|---|
| None | 46 of 146 (32%) |
| Practice question | 125 of 146 (86%) |
| Follow-up question | 141 of 146 (97%) |

**The follow-up question passes.** We decided before the run that it must find the cause for at least 10 points more pupils than the practice question. It found 11 points more, with a 95% interval from 7 to 16. So it only just passes.

**Any second question helps most.** It moves the result from 32% to 86%. A teacher who can do only one thing should ask one more question.

**A similar question can hide the same doubt.** In 18 of the 48 cases, two causes gave the same answer to the practice question too. Asked which is the largest of 0.646, 0.453 and 0.07, a pupil chose 0.07. The practice question was 0.528, 0.374 and 0.08. Two different wrong rules both choose 0.08. The follow-up question was 0.82, 0.095 and 0.3, where they choose different numbers. The follow-up question separated the causes in all 48 cases.

**Claude thought of the causes without a list.** It predicted the second answer of 96 of the 98 pupils with a wrong rule. This matters, because a list of wrong rules for every topic is a lot of work.

**What this does not show.** Real pupils do not use one wrong rule every time. A calculation with less regular pupils keeps most of the gain, but both questions then find fewer causes. We chose first answers that have more than one cause, and we do not know how often that happens in a real class. Our wrong rules are well known, so Claude has probably read about them. The test covers maths only, and the app does not use it yet.

### Mistakes in real explanations

Every pupil above is invented, and we wrote their mistakes. So we also tested Claude on the words of real pupils, with labels that other people gave.

**The data.** The MAP data set holds typed explanations of 15 maths questions, from pupils on the Eedi platform. Each pupil chose an answer and wrote why. Trained raters named the mistake in each text, if there was one. Not every text is by a pupil: a model paraphrased 27% of them, and the file does not say which.

**The test.** Can Claude find the kinds of mistake without a list from us? For each question, Claude read 80 explanations and wrote its own list. A new agent sorted 80 other explanations with that list. Half of the texts had a mistake that the raters named. Claude did not see the raters' labels. Code paired Claude's names with the raters' names on the first 80 texts, and scored the other 80. We compared this with a simple method that looks only at the answer that the pupil chose.

| Sorted with | Same as the raters | Only texts with a named mistake |
|---|---|---|
| The chosen answer only | 71% | 86% |
| Claude's own list | 83% | 83% |
| The raters' list, used by Claude | 81% | 82% |

**Claude's own list passes.** We decided before we saw the data that it must be at least 10 points better than the chosen answer. It is 12 points better, with a 95% interval from 8 to 16. It is about as good as the raters' own list: the difference is 2 points, with an interval from −2 to 6. Claude's list has some help, because code pairs its names with the raters' names first.

**The gain is in what Claude does not say.** If a pupil has a known mistake, the wrong answer usually shows which one. Claude's list does not improve that. But a wrong answer does not always come from a known mistake. A pupil can choose 80 for a quarter of 20, and write only "I did it in my head". The simple method then names a mistake for 157 of the 600 texts that have none in the raters' labels. Claude does so for 54. A false name can send a pupil to the wrong lesson.

**What Claude missed.** For 3 of the 15 questions, one of the raters' kinds has no match in Claude's list. The largest is in a division of a fraction. The raters separate pupils who swap the two numbers from pupils who flip the wrong one, and Claude put them together. Seven of Claude's 47 kinds have no name in the raters' list. Some can be real mistakes that the raters did not name, but we did not check that.

**What this does not show.** The labels are not perfect. When the same text appears more than once for one answer, the labels agree in only 90% of cases. The data has been public since 2025, so Claude may have seen it. The texts are typed, short, and in maths only. The app does not use this test.

### Name the mistake, or ask

The last two tests give two ways to avoid a false name: ask one more question, or say nothing. So we joined them. Claude names a mistake only when the pupil's work shows it. If not, it asks one follow-up question.

**The test.** We used 84 wrong answers from the maths homework of our invented class. Code plays the pupils again. A pupil with a wrong rule repeats it, and a pupil with a slip works correctly from then on. Claude could name the cause, or write one question with new numbers. After a question, a new agent read both answers and named the cause. A name is false if it does not predict the pupil's next three answers. There are two views. In the first, Claude sees only the last answer, as when a pupil shows no working. In the second, it also sees the working. Each result comes from two runs.

| Only the answer on view | Pupils asked | Cause found | False name |
|---|---|---|---|
| Always name at once | 0% | 82% | 18% |
| Name or ask | 29% | 93% | 7% |
| Always ask | 100% | 97% | 3% |

**Name or ask passes.** We decided before the run that it must at least halve the false names, and it does more than that. The difference is 11 points, with a 95% interval from 3 to 22. It must also beat the same number of questions given to pupils at random, or the choice of pupils adds nothing. It finds 7 points more, with an interval from 1 to 13. This second part is not certain: the gain was 9 points in the first run and 4 in the second. The second run alone would not pass.

**Claude often knows when it does not know.** For the pupils that Claude chose to name, naming at once is correct for 93%. For the pupils that it chose to ask, naming at once is correct for only 52%. One pupil solved 5x + 3 = 2x + 18 and wrote 3. Claude named a wrong rule when it had to name something. When it could ask, it asked, and the second answer showed a slip.

**Sometimes it is sure, and wrong.** A pupil shared £60 in the ratio 2 : 3 and wrote £30 and £30. Each time that Claude named this mistake at once, it said that the pupil shares equally. The planned mistake was to divide by the first number only, and £60 ÷ 2 gives the same answer. Claude did not see its own doubt, so it did not ask.

**With the working on view, Claude asks too much.** The working shows the cause: naming at once is then correct for 97%. But Claude still asked 31% of the pupils, and 98% of those questions were not needed. So a lesson for a product is simple. If the pupil shows the working, name the mistake. If not, let Claude choose.

**What this does not show.** The class is small, and we planned its mistakes. Real pupils do not repeat a mistake every time. Our key can also be too strict: two pupils expanded a bracket correctly, then changed −12 to +12. The key calls this a habit, and Claude called it a slip. A teacher could agree with Claude. The app does not use this yet.

### Wrong rules as code

In the last test, Claude was sometimes sure and wrong. It named one rule, and did not see that a second rule gives the same answer. A computer program can see that. So we asked Claude to write the wrong rules as code, before it sees a pupil.

**The test.** For each kind of question, Claude wrote the correct method and up to ten wrong rules, one line of arithmetic each. A small program reads these lines. It can only calculate, so Claude's code cannot do anything else on the computer. The program runs every rule on the pupil's question, and shows Claude the rules that give exactly the pupil's answer. Then Claude names the cause or asks one more question, and the program chooses the best numbers for it.

We made 156 new wrong answers to 13 kinds of maths question, with pupils played by code. In half of them, two or more of our wrong rules give the same answer. That is more doubt than in a real class.

| Way to work | Pupils asked | False name, all | False name, in doubt | False name, clear |
|---|---|---|---|---|
| Name or ask, as before | 49% | 20 of 156 (13%) | 16 of 78 | 4 of 78 |
| Rules as code, then Claude decides | 56% | 11 of 156 (7%) | 11 of 78 | 0 of 78 |
| Rules as code, and no Claude after that | 51% | 12 of 156 (8%) | 9 of 78 | 3 of 78 |

**Rules as code passes, but only just.** It also asks more pupils, and more questions alone give fewer false names. So we decided before the run to give the old way the same number of questions, and to count each extra one as a success. Then rules as code still has 4.4 points fewer false names, with a 95% interval from 0.1 to 8.9. If we draw whole kinds of question again in place of single answers, the interval includes zero. So this is a good sign, and not a proof.

**Claude writes good lists.** Its lists hold 58 of our 63 wrong rules, and it did not see ours. One list also shows the doubt from the last test. For £60 in the ratio 2 : 3, two of Claude's rules give £30 and £30: share equally, or divide by the first number only.

**The list does most of the work.** With the list ready, a program without Claude does almost as well as Claude. Its own gain on the old way is not certain, because that interval includes zero. This matters for cost and for trust. Claude writes a list once for each question, not once for each pupil. A teacher can read and correct the list before the class starts. After that, the same answer always gets the same result.

**Why 11 names are still false.** In four cases, three rules and a slip were all possible, and one question cannot always separate them. In three cases, the pupil's rule was not in the list. In two, only one rule fitted, but the pupil had made a slip. In the last two, code showed two rules, and Claude named one without a question. A program that can ask a second question has 8 false names in place of 12, for 12 more questions in total.

**What this does not show.** The pupils follow one rule each time, and we chose the share of doubt. The method needs questions where code can calculate the answer. It does not fit an explanation in words, or a rule about how a number looks. The app does not use this yet.

### Better homework questions

The earlier tests found the cause of a mistake after the homework. But the numbers in a question decide what an answer can show. For the numbers 7, 12, 9, 15, 12, the mean is 11. A pupil who takes the middle of the smallest and largest number also gets 11, so nobody sees the mistake. Can Claude choose better numbers before the homework starts?

**The test.** We used the same 13 kinds of maths question and our 63 wrong rules. Three Claude agents wrote normal homework. Three others had to choose numbers that show the cause of a mistake. Three more also got Claude's own list of wrong rules. For them, code worked out the answer of each rule, showed the clashes, and let them change their numbers twice. A cause shows if the answer is wrong, and if no other rule of ours gives the same answer.

| Numbers chosen by | Cause shows | Same answer as another rule, or no answer | Mistake hides |
|---|---|---|---|
| Claude, normal homework | 90% | 8% | 2% |
| Claude, asked to show the cause | 91% | 7% | 2% |
| Claude, with its list and code | 94% | 6% | 0% |
| Code alone, with Claude's list | 92% | 5% | 3% |
| Code alone, two questions together | 97% | 3% | 0% |

**This does not pass our rule.** The gain is 3.7 points, and we asked for 5. The 95% interval, from 0 to 10.4, does not exclude zero. The reason is good news: the normal questions that Claude writes are already good. In 10 of the 13 kinds, they show every cause.

**Most of the gain is in one kind of question, the mean.** There, the share goes from 60% to 100%. With its list, Claude chose 14, 3, 17, 3, 8. The mean is 9, and each wrong rule gives a different answer.

**We cannot say that the names get better.** Claude read one wrong answer from each of 89 pupils and named the cause at once. It was correct for 73 pupils with the normal questions, and for 79 with the better ones. But five of the six extra pupils are in kinds where the normal questions already show every cause. So this gain can be chance.

**Claude did not use the check by code.** After the first round, code showed problems in four kinds of question. The three writers changed no number, and most of them said that better numbers do not exist. Code found better numbers for three of the four kinds. So code must search for the numbers, and Claude must write the list.

**Some mistakes need two questions.** In −9 − (−4), a pupil who ignores one minus sign gets −13, and so does a pupil who keeps every minus. No single question separates all the rules for a subtraction with negative numbers. Two questions that code chooses together show 97% of the causes, but two normal questions already show 94%.

**What this does not show.** Only our rules count, and real pupils have others. We chose the kinds of question, and most of them are easy to separate. The app does not use this yet.

### Claude as pupils

In the earlier tests, code played every pupil, and most pupils followed one rule every time. Real pupils are less regular. They use a wrong idea in one question, and remember the correct method in the next. So we let Claude play the pupils.

**The test.** Claude played 89 pupils who each answered six questions of one kind. There is one pupil for each of our 63 wrong ideas, and 26 careless pupils who know the method but make slips. Claude got the idea in words and a character. It decided where the pupil uses the idea, and it wrote the working. Steady pupils followed their idea in 96% of the answers, mixed pupils in 72% and unsure pupils in 50%. Code played 89 regular pupils with the same causes. Then other Claude agents and code looked for the cause in three homework answers, and predicted three later answers. They did not know who played the pupil.

| Way to find the cause | Regular pupils | Claude's pupils |
|---|---|---|
| Code: the rule must fit every answer | 83 of 89 (93%) | 46 of 88 (52%) |
| Code: the most likely rule | 83 of 89 (93%) | 75 of 88 (85%) |
| Claude, answers only | 87 of 89 (98%) | 75 of 88 (85%) |
| Claude, answers and working | not tested | 80 of 88 (91%) |

One of Claude's pupils had no wrong homework answer, so that pupil does not count.

**This does not pass our rule.** With answers only, Claude finds the cause less often by 12.5 points (95% interval 4.6 to 20.5). We accepted a loss of 10 points. So our earlier results are probably too good for a real class.

**A strict rule in code does not survive.** It finds almost every cause when a pupil is regular, and about half when a pupil is not. The other program asks which rule is most likely, and forgives an answer that does not fit. It does as well as Claude does with answers only.

**The larger problem is a false idea, not a missed one.** Claude finds 59 of the 63 wrong ideas from the answers only. But it also gives a wrong idea to 9 of the 25 careless pupils. One pupil wrote 17 for the volume of a box of 3, 5 and 2 cm, after two correct answers. The working showed a slip in the last step. From the answer only, Claude named a wrong method.

**The working can help.** With it, Claude gives a wrong idea to 5 careless pupils in place of 9. The gain over all the pupils is 5.7 points, but the interval includes zero (−1.1 to 12.5). A later count, which also reads the words of each cause, gives 8 pupils in place of 10. The section on three models explains it.

**One wrong answer is not enough evidence.** After the run we tried one more rule: name a wrong idea only if at least two answers are wrong. Then no careless pupil gets a false idea, and Claude with answers only finds 92% of the causes. The price is 3 of the 59 real ideas. We found this rule with these same pupils, so the next section tests it with new ones.

**Even the true cause predicts only 65% of the later answers.** Claude with answers only predicts 61%. This is the score that a school can measure, because nobody knows the true cause for a real pupil. It also shows why a profile must say "often", and not "always".

**What this does not show.** The same model played the pupils and read them, so both can share a wrong picture of a pupil. We chose the characters. Claude also played one idea differently from our rule. Only real pupils can answer the question. The app does not use this yet.

### Two wrong answers before a name

The last test gave us a rule: name a wrong idea only if at least two of three answers are wrong. With one wrong answer, say a slip. We found the rule and measured it with the same pupils, so we tested it again.

**The test.** Claude played 115 new pupils with new questions: one for each of our 63 wrong ideas, and 52 careless pupils. Other Claude agents named the cause from three homework answers. Code then applied the rule to what they said. In one more way, we told Claude the rule in its instructions. We measured two things: the careless pupils who get a false idea, and the real ideas that we find.

| Way to find the cause | False ideas | Ideas found |
|---|---|---|
| Code: the most likely rule | 8 of 51 | 56 of 63 |
| The same, with the rule | 0 of 51 | 51 of 63 |
| Claude, answers only | 0 of 51 | 57 of 63 |
| The same, with the rule | 0 of 51 | 54 of 63 |
| Claude, answers and working | 1 of 51 | 60 of 63 |
| The same, with the rule | 0 of 51 | 55 of 63 |
| Claude, told the rule | 0 of 51 | 55 of 63 |

One careless pupil had no wrong homework answer, so that pupil does not count.

**The rule passes, but the pass shows little.** We accepted false ideas for 5% of the careless pupils, and a loss of 10 points of the ideas found. With answers only, the rule gives no false idea and loses 4.8 points (95% interval 0.0 to 11.1). But Claude gave no false idea without the rule either. So here the rule only had a cost. Later we found that these readers had seen a message that stated the rule. So we ran the readers again without it, and the end of this section gives the result.

**The slips were not easier.** Code shows that 20 of the 51 careless pupils made a slip that is exactly the answer of a known wrong idea. In this first run, Claude named none of these. In the earlier test it named 8 of 12, with the same instructions.

**The mix of pupils explains little of this.** We had doubled the careless pupils, so a reader saw 45% careless pupils in place of 28%. A reader who sees many slips can expect more of them. So we gave the same answers to nine new readers, in sets with 29% careless pupils. They gave a false idea to 3 of 51 careless pupils. The interval of this change touches zero (0.0 to 13.7 points), so we cannot say that the mix matters. A later count that also reads the words gives 1 of 51 with the first mix, and 8 of 51 here. But three more rounds with the first mix gave 3, 8 and 6. So the first reading was low, and we still cannot say that the mix matters. In these sets the rule removed the 3 false ideas, and it lost 7.9 points of the ideas found.

**The share of false ideas differs much between the tests.** It was 36% in one test, and 0% and 6% in the next. One run does not show if this is chance. The next section reads the same pupils three more times. For most other tests in this paper, we did not measure how much the result changes from run to run.

**The same test without the message.** New readers read the same pupils in the same sets, with the same instructions. They saw nothing about the test. This table also counts a false idea that a reader names only in words, because the later questions do not show every idea.

| Way to find the cause | False ideas, first readers | False ideas, new readers | Ideas found, new readers |
|---|---|---|---|
| Claude, answers only | 1 of 51 | 6 of 51 (12%) | 57 of 63 (90%) |
| The same, with the rule | 0 of 51 | 0 of 51 | 53 of 63 (84%) |
| Claude, answers and working | 4 of 51 | 12 of 51 (24%) | 61 of 63 (97%) |
| The same, with the rule | 0 of 51 | 1 of 51 (2%) | 55 of 63 (87%) |
| Claude, told the rule | 0 of 51 | 0 of 51 | 54 of 63 (86%) |

**The first readers were too careful.** With answers only, the new readers give a false idea to 9.8 points more of the careless pupils (95% interval 2.0 to 17.6). They find the same number of real ideas. All six false ideas are for the 20 pupils whose slip is exactly the answer of a known wrong idea. The type of agent also changed between the runs, so the message may not be the only reason.

**Now the rule does real work.** It still passes. With answers only, it removes all six false ideas, and it loses 6.3 points of the ideas found (95% interval 1.6 to 12.7). The mix of pupils still makes no clear difference: readers of sets with 29% careless pupils gave 8 false ideas.

**The working did not help here.** Readers who saw the working gave more false ideas, not fewer: 12 against 6. The interval of this change touches zero (0.0 to 23.5 points), and we had not planned this comparison. In the test before, the working seemed to help. So we cannot say that it protects a careless pupil.

**What we take from this.** With answers only, no careless pupil got a false idea with the rule, in both tests. But a later test shows that the rule is not safe for a pupil who makes two or three slips. Its price is 5 to 8 points of the real ideas. It is a good choice where a false name does more harm than a missed one. An instruction to Claude does the same as the rule in code, also for the new readers.

**What this does not show.** Our careless pupils made the rule easy: 49 of 51 had exactly one wrong answer. If each answer has a chance of one in three to be a slip, 37% of the careless pupils with a mistake have two or more. The rule does not protect those pupils, and a later section measures this. The limits of the last test also apply here. The app does not use the rule yet.

### A vote of three readers

Claude gave a false idea to 9 of 25 careless pupils in one test, and to none of 51 in the next. If this is chance, a vote can help: ask three readers, and keep an idea only if they agree.

**The test.** We used the pupils of the last two tests again: 126 with a wrong idea and 76 careless ones. Three new Claude agents read the three homework answers of each pupil, with the same instructions as before. No agent saw what another one said. Code compared the later answers that they predicted. If all three predicted the same answers of a wrong idea, the vote kept that idea. If not, it said a slip.

| Way to decide | False ideas | Ideas found |
|---|---|---|
| One reader (mean of three) | 9.7 of 76 (13%) | 110 of 126 (87%) |
| Two of three readers agree | 10 of 76 (13%) | 109 of 126 (87%) |
| All three readers agree | 6 of 76 (8%) | 103 of 126 (82%) |
| One reader, and the rule about two wrong answers | 0 of 76 (0%) | 104.7 of 126 (83%) |

**The vote does not pass our rule.** We accepted false ideas for 5% of the careless pupils, and the vote gave them to 8%. It does remove some: the change is 4.8 points (95% interval 1.3 to 8.8). It also loses 5.6 points of the ideas found, within our limit of 10. A vote where two of three readers must agree changes almost nothing.

**The readers share their mistakes.** If each reader made mistakes by chance, we would expect all three to give a false idea to the same careless pupil less than once. It happened six times. Only one careless pupil got a false idea from just one reader. So three readers with the same model are not three independent opinions. One pupil wrote 9 for 2 + 7 × (−1), after two correct answers. All three readers said that this pupil thinks a positive number times a negative number is positive.

**The false ideas come back for the same pupils.** In the first test, nine careless pupils got a false idea. Eight of them got one again from at least two of the new readers. The other 16 got none in the predictions. So the large difference between the two tests was not chance between runs. It came from the two groups of pupils and questions. We do not know what makes one group harder.

**Agreement tells a teacher something, but not enough.** When all three readers named the same idea, it was true in 103 of 113 cases (91%). When only one or two named an idea, it was true in 15 of 27 cases. But the readers agreed on most of the false ideas too, so a check for agreement does not show them.

**What we take from this.** The rule about two wrong answers asks for more evidence from the pupil. The vote asks for more opinions about the same evidence. The rule removed every false idea here, for about the same loss of real ideas and a third of the cost. This agrees with our test of a second AI that checks the marks: the same model misses the same things.

**What this does not show.** We found the rule about two wrong answers with some of these pupils, and our careless pupils make it easy. All three readers were the same model with the same instructions. Different models could make different mistakes. The app does not use the vote.

### A vote of three models

Three readers with the same model shared their mistakes. So we tried three different Claude models: Haiku 5.5, a small one, Sonnet 5.6, and Opus 5.6, a large one.

**The test.** The pupils and the instructions did not change. Haiku and Opus each read all 202 pupils once. For Sonnet we used the three rounds of the last test, and the numbers are the mean of those rounds. The mixed vote keeps an idea only if all three models predict the same later answers.

| Way to decide | False ideas | Ideas found |
|---|---|---|
| Haiku alone | 0 of 76 (0%) | 102 of 126 (81%) |
| Sonnet alone | 9.7 of 76 (13%) | 110 of 126 (87%) |
| Opus alone | 10 of 76 (13%) | 119 of 126 (94%) |
| Three Sonnet readers agree | 6 of 76 (8%) | 103 of 126 (82%) |
| All three models agree | 0 of 76 (0%) | 97.3 of 126 (77%) |
| Sonnet, and the rule about two wrong answers | 0 of 76 (0%) | 104.7 of 126 (83%) |
| Opus, and the rule about two wrong answers | 0 of 76 (0%) | 112 of 126 (89%) |

**The mixed vote does not pass, but only just.** It gives no false idea in this score. But it loses 10.1 points of the ideas found against one Sonnet reader (95% interval 5.6 to 14.8), and our limit was 10. It gives fewer false ideas than three Sonnet readers do.

**Haiku does the work of the vote.** Haiku alone gives as few false ideas as the three models together, and it finds more real ideas. So the vote is not worth its cost.

**A larger model is not more careful.** Opus finds the most real ideas. But it gives a false idea to as many careless pupils as Sonnet does, and mostly to the same ones. Eleven careless pupils got a false idea from at least two Sonnet readers. Opus gave one to eight of them, and Haiku to none. So the answers of these pupils do not force the mistake. Haiku calls one wrong answer a slip more often. We do not know why.

**Our score missed some false ideas.** We found this when we read the causes. One pupil made a slip with two negative numbers. Haiku, Opus and two of the three Sonnet readers said that this pupil makes a negative number times a negative number negative. But the three later questions did not test this idea, so the score counted a slip. We then also counted the false ideas that a reader names only in words. This count came after the main result.

| Readings | False ideas in the score | Also in the words |
|---|---|---|
| Haiku alone | 0 of 76 | 3 of 76 (4%) |
| Sonnet alone | 9.7 of 76 | 14.7 of 76 (19%) |
| Opus alone | 10 of 76 | 15 of 76 (20%) |
| All three models | 0 of 76 | 2 of 76 (3%) |
| Claude as pupils, answers only | 9 of 25 | 10 of 25 (40%) |
| Claude as pupils, answers and working | 5 of 25 | 8 of 25 (32%) |

The order of the models stays the same. But the false ideas in the last three tests were too low, and the working helps less against them than we first wrote. The rule about two wrong answers still removes them, because code does not read the words.

**What we take from this.** The best way here is one strong reader, and a simple rule in code that asks for enough evidence. Opus with the rule finds 5.8 points more real ideas than Sonnet with the rule (95% interval 2.4 to 9.8). More opinions did not do better than that.

**What this does not show.** Haiku and Opus read each pupil only once. The rule is easy for our careless pupils, because 74 of the 76 made exactly one mistake. A careless pupil with two slips can break it, as the next section shows. The readers also saw the subject of the test. All three models come from one company and can share training data. Sonnet played the pupils. The app does not use this.

### Careless pupils with more slips

The rule about two wrong answers looked safe. But 74 of our 76 careless pupils had made exactly one mistake. So we tested pupils who make more.

**The test.** Claude played 52 new careless pupils. Half make a slip in two of the three homework questions, and half in all three. Haiku and Opus read them, together with 25 careless pupils with one slip and the 126 pupils with a wrong idea. This time, each reader had to choose: a wrong idea, or only slips. So a false idea counts even if the later questions do not show it. The reader also gave the answers that the named idea gives in the homework. With these answers, code can apply a new rule, the *proof rule*: the idea must give exactly the pupil's answer for at least two of the wrong answers.

| Way to decide | False ideas, two or three slips | False ideas, one slip | Ideas found |
|---|---|---|---|
| Haiku alone | 3 of 52 (6%) | 4 of 25 (16%) | 103 of 126 (82%) |
| Haiku, and the rule about two wrong answers | 3 of 52 (6%) | 0 of 25 (0%) | 97 of 126 (77%) |
| Haiku, and the proof rule | 2 of 52 (4%) | 0 of 25 (0%) | 97 of 126 (77%) |
| Opus alone | 6 of 52 (12%) | 9 of 25 (36%) | 115 of 126 (91%) |
| Opus, and the rule about two wrong answers | 6 of 52 (12%) | 0 of 25 (0%) | 109 of 126 (87%) |
| Opus, and the proof rule | 3 of 52 (6%) | 0 of 25 (0%) | 108 of 126 (86%) |

**The rule about two wrong answers does not hold.** Our limit was a false idea for 5% of these pupils. Opus with the rule gives one to 12%. The rule only counts wrong answers, so it cannot help here. Haiku alone also misses the limit, but only just.

**The proof rule is better, but it does not pass.** With Opus it gives a false idea to 3 of 52 pupils, and the limit allows 2. It stops half of the false ideas, and it loses one more real idea than the older rule. The numbers are small, and the interval of this gain touches zero (0.0 to 13.5 points). Haiku with the proof rule stays within the limit, but we had planned no pass rule for it, and it finds fewer real ideas.

**The last three false ideas have real evidence.** One pupil wrote 3/5, −5/3 and −1 for three gradients. The correct answers are −3/5, −5/2 and 1. Two of the answers have only the wrong sign, as if the pupil always subtracts in the wrong order. Claude played this pupil as careless. From the answers alone, nobody can know that. Here the teacher needs the working, or one more question.

**More slips did not make more false ideas.** Opus gives a false idea to 36% of the pupils with one slip, and to 12% of those with two or three. These are different pupils with different questions, so the comparison is not exact. Different slips do not fit one idea, and the reader sees that. One wrong answer often fits an idea.

**Our readers could see hints.** One Opus reader reported this in the first run of this test. The software that starts our agents copied our last messages, the branch name and the last commit lines into most agents. One message said that the new careless pupils make two or three slips. So we did not count that run. We ran all 18 readers again, and none of them saw these hints. The numbers above come from the second run. With hints, Opus gave a false idea to 3 of 52 pupils in place of 6. It also found 4.0 points fewer real ideas (95% interval 0.8 to 7.9). The hints seem to make a reader more careful. But the type of agent also changed, so we cannot say that the hints are the only reason. We first thought that this type of agent never receives our messages. That was wrong: the readers were clean only because our earlier messages had just been cleared.

**The hints explain an old surprise.** In the first test of the rule about two wrong answers, Claude gave almost no false ideas without the rule. We now know that all 15 of those readers saw a message that stated the rule. So we ran that test again without hints. With answers only, the false ideas went from 1 to 6 of 51. The section on that rule gives the full result.

**What this means for the other tests.** We looked at the records of all our agents. The agents that marked the maths class, the hard test and the science homework saw no message about planned mistakes. No agent in any test saw the hidden cause of a pupil or a key in this way. But almost all readers in the tests about causes saw the subject of their test. We ran one of those tests again, the one whose readers saw the rule. We have not run the others again.

**What we take from this.** Ask for evidence, and not only for a number of wrong answers. Code can check if a named idea really gives the pupil's answers. Then a doubt remains for a few pupils, and a teacher or one more question must settle it.

**What this does not show.** Claude invented the slips, and real slips can be more alike or less alike. Each model read each pupil only once. We found the reason for the last three false ideas after the main result. The app does not use the proof rule.

### What we changed, and when

For the ten subjects, we fixed the design, the three ways and the pass rules before any run. A larger Claude model then marked 388 different typed answers without the key. It gave the planned mark for 384. By the text of the scheme, two of the other four were faults in the key, and we corrected them. For the last two, we accept a second mark. The key did not change after that. There was one marking run and two runs of the search for patterns, and nobody corrected an answer. We changed the comparison with the class after the result, as the first section says. The logs show that the agents opened no key.

For homework 2 and 3, we fixed the design and the pass rules before any run, and we did not change them. The larger model first marked 831 different typed answers without the key, and gave the planned mark for 826. By the text of the scheme, four of the other five were faults in the key, and we corrected them. For two answers we accept a second mark. The key did not change after that. There was one marking run and one search for each homework and for all three together. Two of the 40 markers left out the evidence for 11 long answers, and they added it without a change of a mark. The logs show that no agent opened a key. About half of the markers saved enlarged cuts of their own pages outside their folder, against the instructions. Some of the agents for the search did the same with a view of their own records. The look at each wrong mark came after the result. An earlier version of the table of patterns called its last column "cited answers". That was wrong: the column counts all the mistakes with that name.

For the new class, we fixed the patterns, the pass rules and the two checks by the larger model before anyone wrote an answer. The first drafts for French and Spanish had too few mistakes of one kind, because our instructions were wrong. Their writers added four answers. The larger model then marked 411 different typed answers without the key, and gave the planned mark for 409. By the text of the scheme, the key was wrong for the other two, and we corrected it. There was one marking run and two searches. A usage limit stopped the 20 markers, and they continued later from the same point. Five of them saved enlarged cuts of their own pages outside their folder. Six of the eight agents for the search saved a small program there to print their own records. Both are against the instructions. The logs show that no agent opened a key. The reason why the rule removed a claim, and the look at each wrong mark, came after the result.

For the rule that counts the habit itself, we fixed the two versions, the pass rules and the choice between them before any run. We already knew all the results of the first rule. There was one count for each search. One of the 31 agents joined two codes in eight of its lines, and it corrected them without a change to a decision. Four agents wrote a temporary copy of their own answers, against the instructions, and removed it. The logs show that no agent opened a key.

We fixed the hard test's pages and key before the marking began. Before that point, Claude reviewed all 140 different answers in the key, and replaced two whose fair mark a teacher could dispute. A small pilot on five class papers, in other handwriting, showed that the messy levels were too easy. So we made them messier. We did not change the key, the pages or the marking instructions after we saw the marks.

For science we fixed the questions, the pages, the key, the instructions and the rule for the app before the marking. First, a Claude agent with a larger model marked the 98 different typed answers without the key. It agreed on 97. The other was a planned unusual method, and we then accepted both marks for it. We accepted a second mark for one other borderline answer too. There was one round of marking, and we did not tune the instructions for it.

For the profile we also fixed the instructions, the checks and the rule for the app first. There were two runs, by eight agents, and we did not tune anything after them. One agent made an empty file outside its own folder and removed it. The logs show no other fault.

For the new rule we fixed the design before the build, but not before we saw data. We already knew which pupils the comparison with the class picks. One of its four claims rested on only two answers, so we kept the limit of three answers as well. That removed the claim. Then two agents wrote the words in one run, and we did not tune the instructions.

For the follow-up question we fixed the design and the pass rule first. A trial of the code, with other cases, then showed that a normal question often finds the cause. We kept the rule, and named five kinds of question to report as a group. Two of the 48 follow-up questions broke a number limit, and the agent corrected them once. The calculation with less regular pupils came after the main result.

For the real explanations we fixed the design, the pass rule and the code before we had the data. We did not change them after that, except that the instructions for the sorting then named the files. There was one run. The counts of false names, the comparison of the two lists and the check of repeated texts came after the main result.

For name the mistake or ask, we fixed the design, the pass rule and the code before the run. We already knew the class's answers. There were two runs, and no question needed a correction. Five of the 27 agents reported that they used one shell command to open their instructions, against the rule. No folder held the key. We added the results of each run and the count of questions that were not needed after the main result.

For the rules as code, we fixed the design and the pass rule before any Claude run. A trial of the code then showed that normal numbers give a doubt in only 15 of 168 cases. So we planned the doubt in half of the cases, left out one kind of question, and saved the new design before the run. Our program first refused three of Claude's lines, because it did not accept large powers or a count of true statements. We corrected the program and did not change Claude's rules. There was one run. Twelve of the 25 agents reported that they used one shell command to open their instructions, against the rule. The test with whole kinds of question and the program that asks again came after the main result.

For the better homework questions, we fixed the design and the pass rule before any Claude run. We first measured with code that the largest possible gain was 12 points. That was against numbers drawn by code, which show 86%. Claude's normal questions are better than that, so the real room was only 7 points. One question was outside its limits, and its writer corrected it. A usage limit stopped the eight readers before they wrote an answer, and they then continued. There was one run. Seven of the 23 agents reported that they used one shell command to open their instructions, against the rule. The comparison of the names, and the search for better numbers in Claude's list, came after the main result.

For Claude as pupils, we fixed the design and the pass rule before any Claude run. A trial with 17 pupils and other kinds of question came first. It showed that our code accepted 0.937 for 0.94, so we made the comparison exact. We did not change the instructions. There was one run, and no answer needed a correction. Three of the 20 agents reported that they used one shell command to open their instructions, against the rule. The rule about two wrong answers, and the share of later answers that the true cause predicts, came after the main result.

For the rule about two wrong answers, we fixed the design and the pass rule before any Claude run. The instructions for the play and for the first two ways did not change from the last test. No answer needed a correction. The first score gave no false ideas even without the rule, and that was a surprise. So we added the count of slips that look like an idea, and the check with fewer careless pupils. We wrote the plan of that check before its run. Seven of the 33 agents reported that they used one shell command to open their instructions, against the rule.

For the vote of three readers, we fixed the design and the pass rule before any Claude run. We already knew the old readings, so they did not vote. We used both groups of pupils, because the second group had almost no false ideas that a vote could remove. No reading needed a correction. Three of the 27 agents reported that they used one shell command to open their instructions, and one that it used the tool for edits, against the rule. The count of pupils who get a false idea again came after the main result. We then corrected a sentence in the section before, which said that we did not know if the difference was chance.

For the vote of three models, we fixed the design and the pass rule before any new Claude run. We already knew the Sonnet readings. No reading needed a correction. Three of the 18 agents reported that they used one shell command to open their instructions, against the rule. Haiku gave no false ideas in the first score, and that was a surprise. So we read the causes, and found that the score misses ideas that the later questions do not show. We added the count of the words, and applied it to the old readings too. We then corrected three sentences in the sections before.

For careless pupils with more slips, we fixed the design and the pass rules before any Claude run. A trial with 12 pupils and other kinds of question showed that the player makes the number of slips that we ask for. After the first run of the readers, one of them reported the hints. We had seen no score at that point. We then wrote in the plan that only a second run, without hints, counts for the pass rules. Code checked the records of the 18 new readers, and found none of the hints. No reading needed a correction. Four of these 18 agents used one shell command to open their instructions or to list their folder, against the rule. In the first run, three of the 18 readers reported this. Two of the four players also reported one shell command. The look at the older records came after the main result. We then corrected the sections before.

For the run without hints, we fixed the design and four questions before any new Claude run. The first 24 new readers still received our last message. It named the test, but it did not state the rule. Code found this before any score, and we then wrote in the plan that this run does not count. With this weak hint, the readers with answers only gave a false idea to 7 of 51 careless pupils. The software copies each of our messages into every new agent, until the session is summarised. So we started 24 more readers after a summary. Code checked their records: each one received one short message, without a word about the test. Four of these 24 agents used one shell command to open their instructions, against the rule. No reading needed a correction. Our first count for this run was 9 false ideas in words. Three of them were slips that our word list did not know, such as "knows how to solve these equations but lost a minus sign". We corrected the list after we saw the score, and the count became 6. No other number in this paper changed, and the four answers did not change.

### Other lessons

**Names for mistakes are less certain than marks.** A mark follows the scheme. The kind of mistake is a judgement. When a pupil added numbers that they should have used in an equation, the runs did not always choose the same name. Themes should guide a teacher, not label a pupil.

**The marker is careful with patterns.** In the class with every paper marked, it reported the sign errors, the arithmetic slips and the missing working. It did not report the pupil who left the last two questions blank, or the pupil with one unusual method. Our instructions ask for at least three examples, so that is correct behaviour. It also missed one real pattern: a pupil who used adding or simple dividing in three questions that needed a different method.

The marker also reported a pattern for six pupils whose work was not designed to have one. These are the same six pupils as in the first version of the class. We compared them with the key then. Each pattern rests on at least three planned mistakes of the same kind, so the patterns are real.

## 5. Limits and the tests that must follow

The results above cannot show that this is safe or useful in a school. Each gap below needs a test or a control first.

| Limit or risk | Test or control that must follow |
|---|---|
| A marker can read the answer that it expects, and so hide a pupil's mistake. | A second agent with the same model did not solve this. It happened in five of the 17 wrong marks that no flag showed in the ten subjects. Test a checker that fails in different ways: another model, a larger image of each line, or a person. Measure it on real mistakes, not on planted ones. |
| The marker can misread an accent or a word ending, and take a mark from a pupil who was right. | Send each lost mark for one letter or accent to the teacher, with an enlarged image of the word. Measure it on real pages in French and Spanish. |
| The tidiness check could be unfair to pupils who find handwriting hard. | Compare its decisions with several teachers. Count who gets papers back. Agree other ways to hand in work, such as typing, before any pupil needs them. Let the teacher ask for a clearer photo first. |
| Code draws the handwriting, the pencil and the phone photo. Real pages are messy in ways that we did not plan. | Mark real scans with consent, from phones and school scanners. Include arrows, diagrams and work in the margin. |
| Claude planned the mistakes, wrote the key and did the marking. The key may share the marker's blind spots. | Teachers who did not build the system mark the same scripts blind. Compare teacher with teacher, then AI with teachers. |
| The written answers are invented, and they are clearer than real ones. | Collect real written answers that several teachers have marked, with consent. Include answers that are half right. Compare the AI with the range of the teachers' marks. Set a pass level for each subject before the test. |
| We made the present rule for patterns after we saw the results of both classes. It also makes claims with only four examples. | Test it on patterns that a teacher prescribes, in answers that Claude did not write. Check each claim against later homework, and remove it if the habit does not come back. |
| A profile can present a match by chance as a habit of the pupil. The rule for two subjects misses many habits. | Use more homeworks for each pupil. Test the rule on real pupils' work. Show that real pupils match more often than shuffled ones, and that the mistake comes back in later homework. Remove claims after a fixed time. Limit who sees them, and let the pupil and the family question them. |
| The pupils in the test of the follow-up question are code, and each one follows one rule. | Ask real pupils the follow-up question. Then ask them to explain their method, and compare it with the cause that Claude named. |
| Claude chooses well when it sees only an answer, but it asks too much when it sees the working. | Repeat it with real pupils. Tell Claude what a question costs, and measure if it then asks less. Let teachers say which questions were worth the time. |
| Claude's list of wrong rules can miss the rule of a pupil. Then code names a wrong one, or nothing. | Collect the wrong answers that no rule fits, and let Claude and a teacher add rules. Count how often each rule comes back in a later answer of the same real pupil. |
| A homework question can hide a mistake, or give the same answer for two mistakes. | Let code check each question against the list of wrong rules before the homework. Use two questions where one cannot separate the rules. Then compare the causes with what real pupils say. |
| A careless pupil can get the name of a wrong idea that they do not have. | Name an idea only if it gives exactly the pupil's answer for two or more wrong answers, and show the teacher the evidence. This loses some real ideas, and it does not stop every false one. Do not trust a vote of readers with the same model, because they share their mistakes. A vote of different models did better, but one careful model did as well alone. When a doubt remains, ask the pupil one more question. Ask later questions that show each idea that Claude names. Count false ideas with real pupils: predict their next answers, and compare. |
| Most agents in our tests about causes could see the subject of their test. One group saw the rule that we tested, and its result was too good. | We ran that one test again. Run the others again too, with agents that receive only their job. Let code check the record of each agent before anyone looks at a score. |
| Claude's own list of mistakes agrees with trained raters on typed maths texts from a public data set. | Repeat it with new explanations that no model can have seen, in other subjects. Let teachers judge the kinds that only Claude named. |
| No pupil or teacher has used it. | Watch teachers and pupils use it. Measure the teacher's total time, and whether pupils can solve a later question unaided. |
| Accuracy may differ by handwriting style, as the hard test shows. It may also differ by language or special educational needs. | Compare error and flag rates across these groups on real work. Agree adjustments with specialist staff. Do not release where a group fares worse. |
| Pupils' work is personal data about children, and UK GDPR applies. | Complete a data protection impact assessment before any real data. Set the lawful basis, retention, deletion, processor terms and where data goes. Remove names before marking. |
| A pupil may write something worrying on a page. The prototype has no control for this. | Flag possible safeguarding concerns to a named adult at once, outside the release queue. Test with example pages, and agree the process with the school's safeguarding lead. A person must still be able to see the page. |
| Teachers may accept suggestions without checking them (automation bias). | Put known wrong marks into trial batches and count how many teachers catch. Include real mistakes of the AI, because planted ones can be easier to see. Try hiding the suggested mark until the teacher has chosen one. Set the sample size from the results. |
| Two runs on every page may cost too much at scale. | Record cost and time for each script. Our small comparisons suggest that a second run adds little, and that a verifier with the same model adds less. Repeat it on real work, with smaller and larger models. |
| A page may contain text that tries to instruct the marker. Ten simple notes failed, but a cleverer one may not. | Test stronger attempts. Flag each note to the teacher. Limit what a marking job can read and do, and check its output against a fixed format. |

## 6. Route to a product

> DRAFT: Tim to rewrite in his own words.

The next step is evidence, not more features. Each stage below should start only when the one before it has passed.

**A blind pilot.** A few teachers mark the same scripts without seeing the AI marks. We compare their marks with each other and with the AI. We agree in advance what result would stop the work. Data protection and safeguarding controls must be in place first.

**A supervised class trial.** Teachers use the app with their own classes and check every answer at first. They reduce checks only where the evidence supports it.

**More subjects.** Extend to subjects with longer written answers. Each subject needs its own tests, because success in maths does not carry over.

**A pupil profile across subjects.** The prototype has a first version, and its test shows that two homeworks are not enough. A profile over a school year could show a habit that lasts. It also carries risk. A label can follow a child and lower what adults expect. A profile needs evidence for each claim, a teacher who can correct or delete it, an expiry, and limits on who sees it.

**Links to school systems.** Class lists should come in, and released marks should go out, without retyping. This needs the school's agreement, secure sign-in and the least data that will do the job.

## How Claude was used

Claude helped with the design of the prototype. Claude agents wrote the code and created the synthetic data. Claude also reviewed and merged the code. Claude agents did the marking runs and wrote the drafts of this paper.

A person made the decisions on the product and its rules. These include that the teacher releases the feedback and that pupils do not get the answer.

## Credits

The real explanations are from [MAP – Charting Student Math Misunderstandings](https://www.kaggle.com/competitions/map-charting-student-math-misunderstandings) by King and others (Kaggle, 2025), with data from Eedi. Its rules set the licence [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). We used it for non-commercial research. This paper and the app contain none of its texts.

The question topics follow maths and science units by [Oak National Academy](https://www.thenational.academy/), licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The questions are our own. The handwriting is our own code. The fonts are used under the [SIL Open Font Licence](https://openfontlicense.org/).
