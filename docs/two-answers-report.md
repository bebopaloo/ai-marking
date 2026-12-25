# Report on the rule about two wrong answers

Made by `python -m marking.two_answers report`. claude-sonnet-5-6 played 115 new pupils and named the causes.
The rule: a wrong idea needs at least two wrong answers in three. With one, code says a slip.
Only pupils with at least one wrong homework answer count.

**Pass rule:** the rule passes for answers only.
At most 5% of careless pupils get a false idea: yes.
The rule loses at most 10 points of the ideas: yes.

| Way to find the cause | False ideas | Ideas found | Cause found, all pupils |
|---|---|---|---|
| code, weighing | 8 of 51 (16%) | 56 of 63 (89%) | 99 of 114 (87%) |
| code, weighing, with the rule | 0 of 51 (0%) | 51 of 63 (81%) | 102 of 114 (89%) |
| answers only | 0 of 51 (0%) | 57 of 63 (90%) | 108 of 114 (95%) |
| answers only, with the rule | 0 of 51 (0%) | 54 of 63 (86%) | 105 of 114 (92%) |
| answers and working | 1 of 51 (2%) | 60 of 63 (95%) | 110 of 114 (96%) |
| answers and working, with the rule | 0 of 51 (0%) | 55 of 63 (87%) | 106 of 114 (93%) |
| told to see it twice | 0 of 51 (0%) | 55 of 63 (87%) | 106 of 114 (93%) |

## What the rule changes

| Way | False ideas | Ideas found | Cause found, all pupils |
|---|---|---|---|
| code, weighing | -15.7 points (95% interval -25.5 to -5.9) | -7.9 points (95% interval -14.3 to -1.6) | +2.6 points (95% interval -3.5 to +8.8) |
| answers only | +0.0 points (95% interval +0.0 to +0.0) | -4.8 points (95% interval -11.1 to +0.0) | -2.6 points (95% interval -6.1 to +0.0) |
| answers and working | -2.0 points (95% interval -5.9 to +0.0) | -7.9 points (95% interval -15.9 to -1.6) | -3.5 points (95% interval -7.9 to +0.0) |

## How many of the three homework answers are wrong

| Pupils | One | Two | Three |
|---|---|---|---|
| Pupils with a wrong idea | 7 | 29 | 27 |
| Careless pupils | 49 | 2 | 0 |

## The ideas that the rule loses, for answers only

| Character | Wrong idea | The one wrong answer | The pupil wrote |
|---|---|---|---|
| unsure | divides the total by each number | Share £90 in the ratio 5 : 4. Give the two shares in order. | 18 and 22.5 |
| mixed | gives the median | Work out the mean of these numbers: 5, 13, 15, 5, 7. | 7 |
| steady | ignores the minus sign of the second number | Work out 11 − (−14). | -3 |

## The mix of pupils that a reader sees (added after the first score)

The same answers and the same instructions, in sets with fewer careless pupils.
Each pupil with an idea has two readings here. An exact slip is exactly the answer of a known idea.

| Answers only | False ideas | False ideas, exact slips | Ideas found |
|---|---|---|---|
| Mark-38, 28% careless pupils | 9 of 25 (36%) | 8 of 12 (67%) | 59 of 63 (94%) |
| Sets with 45% careless pupils | 0 of 51 (0%) | 0 of 20 (0%) | 57 of 63 (90%) |
| Sets with 29% careless pupils | 3 of 51 (6%) | 3 of 20 (15%) | 116 of 126 (92%) |
| The same, with the rule | 0 of 51 (0%) | 0 of 20 (0%) | 106 of 126 (84%) |

- Fewer careless pupils change the false ideas by +5.9 points (95% interval +0.0 to +13.7), and the ideas found by +1.6 points (95% interval -2.4 to +6.3).
- In these sets, the rule changes the false ideas by -5.9 points (95% interval -13.7 to +0.0), and the ideas found by -7.9 points (95% interval -15.9 to -1.6).

## How the pupils play

Only answers where the wrong idea does not give the correct answer.

| Character | Pupils | Follows the idea | Correct | Something else | No wrong homework answer |
|---|---|---|---|---|---|
| steady | 21 | 94% | 0% | 6% | 0 |
| mixed | 21 | 77% | 23% | 0% | 0 |
| unsure | 21 | 52% | 34% | 14% | 0 |
| careless | 52 | — | 66% | 34% | 1 |

Answers that an agent had to correct: 0.
