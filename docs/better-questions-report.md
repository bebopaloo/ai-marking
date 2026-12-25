# Report on better homework questions

Made by `python -m marking.better_questions report`. claude-sonnet-5-6 chose the numbers and named the causes.
13 kinds of maths question, with 3 questions of each kind for each way.
Code works out the answer of each of our wrong rules. A cause shows if the answer is not correct, and no other rule gives it.

**Pass rule:** Claude and code does not pass. Against normal questions, the gain is +3.7 points (95% interval +0.0 to +10.4).

| Numbers chosen by | Cause shows | Clash or no answer | Mistake hides | Largest number |
|---|---|---|---|---|
| normal numbers drawn by code | 86% | 8% | 6% |  |
| normal | 90% | 8% | 2% | 11 |
| Claude alone | 91% | 7% | 2% | 10 |
| Claude and code | 94% | 6% | 0% | 11 |
| code alone | 92% | 5% | 3% |  |
| pair, normal | 94% | 5% | 1% |  |
| pair, code alone | 97% | 3% | 0% |  |

The largest number is the middle value over the 39 questions.
Questions outside the limits that a writer had to correct: 1.

## Each kind of question: the share of our rules that show

| Kind | Our rules | normal | Claude alone | Claude and code | code alone |
|---|---|---|---|---|---|
| order | 4 | 50% | 58% | 50% | 50% |
| add_fractions | 4 | 100% | 100% | 100% | 100% |
| subtract | 4 | 42% | 42% | 50% | 58% |
| equation | 5 | 100% | 100% | 100% | 100% |
| volume | 5 | 100% | 100% | 100% | 100% |
| ratio | 5 | 100% | 100% | 100% | 73% |
| recipe | 6 | 100% | 100% | 100% | 100% |
| triangle | 5 | 100% | 100% | 100% | 100% |
| squares | 5 | 100% | 100% | 100% | 100% |
| substitute | 5 | 100% | 100% | 100% | 100% |
| mean | 5 | 60% | 67% | 100% | 100% |
| nth_term | 5 | 100% | 100% | 100% | 100% |
| gradient | 5 | 100% | 100% | 100% | 100% |

## Claude names the cause at once

One question of each kind. The pupils have each of our rules once, and two have a slip.

| Questions | Pupils | Cause found | False name | Mistake hides |
|---|---|---|---|---|
| normal | 89 | 73 (82%) | 15 | 1 |
| Claude and code | 89 | 79 (89%) | 10 | 0 |

## Checks added after the run

- Causes that Claude names at once, Claude and code against normal: +6.7 points (95% interval +1.1 to +13.3).
- Numbers that a writer changed after code showed the clashes: 0 questions.

How many rules of Claude's own list show with one question (mean of three writers)?
The last column is the best of 1000 questions that code draws.

| Kind | Rules in the list | normal | Claude alone | Claude and code | best drawn |
|---|---|---|---|---|---|
| order | 10 | 6 | 5.33 | 6 | 6 |
| add_fractions | 10 | 8 | 10 | 10 | 10 |
| subtract | 10 | 0.333 | 0.333 | 0 | 1 |
| equation | 10 | 10 | 10 | 10 | 10 |
| volume | 10 | 10 | 10 | 10 | 10 |
| ratio | 10 | 8 | 10 | 10 | 10 |
| recipe | 10 | 8 | 9.33 | 10 | 10 |
| triangle | 10 | 10 | 10 | 10 | 10 |
| squares | 10 | 10 | 10 | 10 | 10 |
| substitute | 10 | 10 | 10 | 10 | 10 |
| mean | 9 | 7 | 7.33 | 9 | 9 |
| nth_term | 10 | 7 | 8 | 8 | 9 |
| gradient | 9 | 7.67 | 7.33 | 7 | 8 |
| all | 128 | 80% | 84% | 86% | 88% |
