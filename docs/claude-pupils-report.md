# Report on Claude as pupils

Made by `python -m marking.claude_pupils report`. claude-sonnet-5-6 played 89 pupils and named the causes.
Code played 89 regular pupils with the same causes and questions.
Each pupil answered three homework questions. Only pupils with at least one wrong answer count.

**Pass rule:** Claude with answers only does not pass. The loss against regular pupils is +12.5 points (95% interval +4.6 to +20.5).
The limit is 10 points.

| Way to find the cause | Regular pupils | Claude's pupils | Loss | Later answers predicted |
|---|---|---|---|---|
| code, strict | 83 of 89 (93%) | 46 of 88 (52%) | +41.0 points (95% interval +29.6 to +52.4) | 49% |
| code, weighing | 83 of 89 (93%) | 75 of 88 (85%) | +8.0 points (95% interval -1.0 to +17.1) | 60% |
| answers only | 87 of 89 (98%) | 75 of 88 (85%) | +12.5 points (95% interval +4.6 to +20.5) | 61% |
| answers and working | — | 80 of 88 (91%) | — | 62% |

The last column is for the pupils that Claude plays.
With the working, Claude finds more causes than without it: +5.7 points (95% interval -1.1 to +12.5).
Answers that an agent had to correct: 0.

## Cause found, for each character

| Way | steady | mixed | unsure | careless |
|---|---|---|---|---|
| code, strict | 16 of 21 (76%) | 7 of 21 (33%) | 1 of 21 (5%) | 22 of 25 (88%) |
| code, weighing | 18 of 21 (86%) | 19 of 21 (90%) | 17 of 21 (81%) | 21 of 25 (84%) |
| answers only | 21 of 21 (100%) | 20 of 21 (95%) | 18 of 21 (86%) | 16 of 25 (64%) |
| answers and working | 20 of 21 (95%) | 20 of 21 (95%) | 20 of 21 (95%) | 20 of 25 (80%) |

## How the pupils play

Only answers where the wrong idea does not give the correct answer.

| Character | Pupils | Follows the idea | Correct | Something else | No wrong homework answer |
|---|---|---|---|---|---|
| steady | 21 | 96% | 0% | 4% | 0 |
| mixed | 21 | 72% | 23% | 5% | 0 |
| unsure | 21 | 50% | 32% | 17% | 0 |
| careless | 26 | — | 61% | 39% | 1 |

## Checks added after the run

For Claude's pupils: the ideas that each way finds, and the careless pupils that get a wrong idea.
The last three columns use one more rule: one wrong answer in three is always a slip.

| Way | Ideas found | False ideas | Ideas, one more rule | False, one more rule | Cause found |
|---|---|---|---|---|---|
| code, strict | 24 of 63 | 3 of 25 | 22 of 63 | 0 of 25 | 53% |
| code, weighing | 54 of 63 | 4 of 25 | 51 of 63 | 0 of 25 | 86% |
| answers only | 59 of 63 | 9 of 25 | 56 of 63 | 0 of 25 | 92% |
| answers and working | 60 of 63 | 5 of 25 | 57 of 63 | 0 of 25 | 93% |

Later answers that we predict if we know the true cause: 65%.
If we always say the correct answer: 32%.
