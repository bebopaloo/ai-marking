# Report on wrong rules as code

Made by `python -m marking.rules_as_code report`. claude-sonnet-5-6 did the work, in one run.
156 new wrong answers to 13 kinds of maths question. 52 are slips. For 78, two or more of our wrong rules give the answer.
Code plays the pupils. A cause is found if it gives all three next answers of the pupil.

**Pass rule:** rules as code passes. After name or ask gets as many questions, the difference
in false names is -4.4 points (95% interval -8.9 to -0.1).

| Cases | Way to work | Pupils asked | Cause found | False name | Number of false names |
|---|---|---|---|---|---|
| All | name or ask | 49% | 87% | 13% | 20 |
| All | rules as code | 56% | 93% | 7% | 11 |
| All | code alone | 51% | 92% | 8% | 12 |
| In doubt | name or ask | 71% | 79% | 21% | 16 |
| In doubt | rules as code | 87% | 86% | 14% | 11 |
| In doubt | code alone | 88% | 88% | 12% | 9 |
| Clear | name or ask | 27% | 95% | 5% | 4 |
| Clear | rules as code | 24% | 100% | 0% | 0 |
| Clear | code alone | 13% | 96% | 4% | 3 |

With as many questions as rules as code, name or ask has 11% false names over all cases.

## The lists

Claude wrote 128 different wrong rules. They hold 58 of our 63 rules. Code removed 2 that repeat another rule or the correct method.
No rule fits 26 of the wrong answers, one rule fits 51, and two or more fit 79.
Lines or questions that an agent had to correct: 0.

## Checks added after the run

- Rules as code, if we draw whole kinds of question again: -4.4 points (95% interval -8.3 to +0.6).
- Code alone in place of rules as code: -4.8 points (95% interval -10.3 to +1.1).

Code alone, if it can ask one pupil more than one question:

| Questions for each pupil, at most | Pupils asked | Questions | Number of false names |
|---|---|---|---|
| 1 | 79 | 79 | 12 |
| 2 | 79 | 91 | 8 |
| 3 | 79 | 93 | 8 |
