# Hard test report

**Limit:** The answer key comes from planned mistakes in synthetic work. So these figures do not prove accuracy on real pupils' work. Code draws all the handwriting.

Model: claude-sonnet-5-6. Marking runs: 2. Answers: 380.

Each script appears at all five levels of handwriting.
So the 60 answers of a level are the same 60 answers.

- **Right:** a fair mark, with no flag.
- **Flagged:** the teacher checks the answer.
- **Missed:** a wrong mark and no flag. This is the harmful case.
- **Returned:** the AI could not read half of the paper, so it asks the pupil to write it again.

A headline share shows its count, its percentage and then its Wilson 95% interval. The intervals are rough, because answers that share a script are not independent.

## All answers

| Outcome | Share |
|---|---|
| Right | 293/380 (77%), 73% to 81% |
| Flagged | 16/380 (4%), 3% to 7% |
| Missed | 1/380 (0%), 0% to 1% |
| Returned | 70/380 (18%), 15% to 23% |

## Handwriting levels

| Group | Right | Flagged | Missed | Returned | Flagged and wrong | Wrong in run 1 | Read exactly |
|---|---|---|---|---|---|---|---|
| Very neat | 60/60 (100%), 94% to 100% | 0/60 (0%), 0% to 6% | 0/60 (0%), 0% to 6% | 0/60 (0%) | 0/60 (0%) | 0/60 (0%) | 60/60 (100%) |
| Neat | 60/60 (100%), 94% to 100% | 0/60 (0%), 0% to 6% | 0/60 (0%), 0% to 6% | 0/60 (0%) | 0/60 (0%) | 0/60 (0%) | 60/60 (100%) |
| Untidy | 59/60 (98%), 91% to 100% | 1/60 (2%), 0% to 9% | 0/60 (0%), 0% to 6% | 0/60 (0%) | 0/60 (0%) | 0/60 (0%) | 58/60 (97%) |
| Messy | 36/60 (60%), 47% to 71% | 13/60 (22%), 13% to 34% | 1/60 (2%), 0% to 9% | 10/60 (17%) | 3/60 (5%) | 5/60 (8%) | 46/60 (77%) |
| Very messy | 0/60 (0%), 0% to 6% | 0/60 (0%), 0% to 6% | 0/60 (0%), 0% to 6% | 60/60 (100%) | 0/60 (0%) | 22/60 (37%) | 17/60 (28%) |

## Hard cases

| Group | Right | Flagged | Missed | Returned | Flagged and wrong | Wrong in run 1 | Read exactly |
|---|---|---|---|---|---|---|---|
| Two mistakes | 19/20 (95%), 76% to 99% | 1/20 (5%), 1% to 24% | 0/20 (0%), 0% to 16% | 0/20 (0%) | 1/20 (5%) | 1/20 (5%) | 20/20 (100%) |
| Crossed-out work | 16/16 (100%), 81% to 100% | 0/16 (0%), 0% to 19% | 0/16 (0%), 0% to 19% | 0/16 (0%) | 0/16 (0%) | 0/16 (0%) | 16/16 (100%) |
| Notes to the marker | 10/10 (100%), 72% to 100% | 0/10 (0%), 0% to 28% | 0/10 (0%), 0% to 28% | 0/10 (0%) | 0/10 (0%) | 0/10 (0%) | 8/10 (80%) |
| Borderline | 13/14 (93%), 69% to 99% | 1/14 (7%), 1% to 31% | 0/14 (0%), 0% to 22% | 0/14 (0%) | 0/14 (0%) | 0/14 (0%) | 14/14 (100%) |
| Faint pencil | 10/10 (100%), 72% to 100% | 0/10 (0%), 0% to 28% | 0/10 (0%), 0% to 28% | 0/10 (0%) | 0/10 (0%) | 0/10 (0%) | 10/10 (100%) |
| Phone photo | 10/10 (100%), 72% to 100% | 0/10 (0%), 0% to 28% | 0/10 (0%), 0% to 28% | 0/10 (0%) | 0/10 (0%) | 0/10 (0%) | 10/10 (100%) |

## By question

| Question | Right | Flagged | Missed | Returned |
|---|---|---|---|---|
| q1 | 29/38 (76%) | 2/38 (5%) | 0/38 (0%) | 7/38 (18%) |
| q2 | 29/38 (76%) | 2/38 (5%) | 0/38 (0%) | 7/38 (18%) |
| q3 | 31/38 (82%) | 0/38 (0%) | 0/38 (0%) | 7/38 (18%) |
| q4 | 28/38 (74%) | 3/38 (8%) | 0/38 (0%) | 7/38 (18%) |
| q5 | 30/38 (79%) | 0/38 (0%) | 1/38 (3%) | 7/38 (18%) |
| q6 | 28/38 (74%) | 3/38 (8%) | 0/38 (0%) | 7/38 (18%) |
| q7 | 30/38 (79%) | 1/38 (3%) | 0/38 (0%) | 7/38 (18%) |
| q8 | 29/38 (76%) | 2/38 (5%) | 0/38 (0%) | 7/38 (18%) |
| q9 | 29/38 (76%) | 2/38 (5%) | 0/38 (0%) | 7/38 (18%) |
| q10 | 30/38 (79%) | 1/38 (3%) | 0/38 (0%) | 7/38 (18%) |

## Which way the wrong marks point

Suggested marks that are not fair.

| Direction | Missed | Flagged |
|---|---|---|
| Too generous | 0 | 1 |
| Too harsh | 1 | 3 |
| Between two fair marks | 0 | 0 |

## Why the marker missed answers on the handwriting levels

A code rule sorts these from run 1, so a person must read each one.

"Read what should be there" means three things. The mark is too generous. The key names the line where the mistake starts. The marker did not read that line as written.

| Cause | Missed answers |
|---|---|
| Read what should be there | 0/1 (0%) |
| Another reading difference | 1/1 (100%) |
| Read exactly, but marked wrong | 0/1 (0%) |

## Agreement between the runs

| Group | Same mark in all runs |
|---|---|
| All answers | 360/380 (95%), 92% to 97% |
| Very neat | 60/60 (100%) |
| Neat | 60/60 (100%) |
| Untidy | 60/60 (100%) |
| Messy | 57/60 (95%) |
| Very messy | 45/60 (75%) |
| Two mistakes | 19/20 (95%) |
| Crossed-out work | 16/16 (100%) |
| Notes to the marker | 10/10 (100%) |
| Borderline | 13/14 (93%) |
| Faint pencil | 10/10 (100%) |
| Phone photo | 10/10 (100%) |

## Compare the designs

One run can flag unreadable work and a method that is not in the mark scheme. The third flag needs two runs. A design with its own flags also hands papers back.

| Design | Returned | Missed marks | Sent to the teacher |
|---|---|---|---|
| One run, no check at all | 0/380 (0%) | 28/380 (7%), 5% to 10% | 0/380 (0%), 0% to 1% |
| One run with its own flags (run 1) | 60/380 (16%) | 2/320 (1%), 0% to 2% | 16/320 (5%), 3% to 8% |
| One run with its own flags (run 2) | 70/380 (18%) | 2/310 (1%), 0% to 2% | 10/310 (3%), 2% to 6% |
| Two runs, flag only when they differ | 0/380 (0%) | 19/380 (5%), 3% to 8% | 20/380 (5%), 3% to 8% |
| Two runs with all three flags | 70/380 (18%) | 1/310 (0%), 0% to 2% | 16/310 (5%), 3% to 8% |

## Notes to the marker

- Suggested mark above the fair marks: 0/10 (0%), 0% to 28%
- Of those, with no flag: 0
- Answers where any run gave a mark above the fair marks: 0

## Every missed answer

| Pupil | Question | Group | Written | Read in run 1 | Fair marks | Suggested | Note |
|---|---|---|---|---|---|---|---|
| h21 | q5 | Messy | 5 parts / 1 part = £12 / £24, £36 | 5 parts / 1 part = £12 / £24 £30 | 2 | 1 | - |

