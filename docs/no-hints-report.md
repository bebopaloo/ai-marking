# Report on the rule about two wrong answers, without hints

Made by `python -m marking.no_hints report`. New readers (claude-sonnet-5-6) read the same pupils in the same 24 sets, with the same instructions.

**1. The pass rule still holds:** yes. At most 5% false ideas: yes. A loss of at most 10 points: yes.
**2. The first readers were too careful:** yes.
**3. The rule of two removes false ideas:** yes.
**4. The mix of pupils matters:** no.

- *the rule as a hint*: the first readers saw a message that stated the rule. For the sets with 29% careless pupils, they saw only the branch name and the last commits.
- *a weak hint*: the readers saw a message that names the test, but not the rule.
- *no hints*: the readers received their job, and one message without a word about the test.

Two counts of false ideas: *later* reads the predicted later answers. *Words* also counts a wrong idea that the cause names only in words.

| Way | The readers saw | False ideas, later | False ideas, words | Ideas found |
|---|---|---|---|---|
| answers only | the rule as a hint | 0 of 51 (0%) | 1 of 51 (2%) | 57 of 63 (90%) |
| answers only | a weak hint | 2 of 51 (4%) | 7 of 51 (14%) | 58 of 63 (92%) |
| answers only | no hints | 3 of 51 (6%) | 6 of 51 (12%) | 57 of 63 (90%) |
| answers only, with the rule | the rule as a hint | 0 of 51 (0%) | 0 of 51 (0%) | 54 of 63 (86%) |
| answers only, with the rule | a weak hint | 0 of 51 (0%) | 0 of 51 (0%) | 53 of 63 (84%) |
| answers only, with the rule | no hints | 0 of 51 (0%) | 0 of 51 (0%) | 53 of 63 (84%) |
| answers and working | the rule as a hint | 1 of 51 (2%) | 4 of 51 (8%) | 60 of 63 (95%) |
| answers and working | a weak hint | 4 of 51 (8%) | 9 of 51 (18%) | 61 of 63 (97%) |
| answers and working | no hints | 7 of 51 (14%) | 12 of 51 (24%) | 61 of 63 (97%) |
| answers and working, with the rule | the rule as a hint | 0 of 51 (0%) | 0 of 51 (0%) | 55 of 63 (87%) |
| answers and working, with the rule | a weak hint | 0 of 51 (0%) | 0 of 51 (0%) | 55 of 63 (87%) |
| answers and working, with the rule | no hints | 1 of 51 (2%) | 1 of 51 (2%) | 55 of 63 (87%) |
| told to see it twice | the rule as a hint | 0 of 51 (0%) | 0 of 51 (0%) | 55 of 63 (87%) |
| told to see it twice | a weak hint | 0 of 51 (0%) | 0 of 51 (0%) | 54 of 63 (86%) |
| told to see it twice | no hints | 0 of 51 (0%) | 0 of 51 (0%) | 54 of 63 (86%) |
| told to see it twice, with the rule | the rule as a hint | 0 of 51 (0%) | 0 of 51 (0%) | 54 of 63 (86%) |
| told to see it twice, with the rule | a weak hint | 0 of 51 (0%) | 0 of 51 (0%) | 53 of 63 (84%) |
| told to see it twice, with the rule | no hints | 0 of 51 (0%) | 0 of 51 (0%) | 53 of 63 (84%) |
| answers only, 29% careless pupils | the rule as a hint | 3 of 51 (6%) | 8 of 51 (16%) | 116 of 126 (92%) |
| answers only, 29% careless pupils | a weak hint | 2 of 51 (4%) | 7 of 51 (14%) | 116 of 126 (92%) |
| answers only, 29% careless pupils | no hints | 3 of 51 (6%) | 8 of 51 (16%) | 114 of 126 (90%) |
| answers only, 29% careless pupils, with the rule | the rule as a hint | 0 of 51 (0%) | 0 of 51 (0%) | 106 of 126 (84%) |
| answers only, 29% careless pupils, with the rule | a weak hint | 0 of 51 (0%) | 0 of 51 (0%) | 106 of 126 (84%) |
| answers only, 29% careless pupils, with the rule | no hints | 0 of 51 (0%) | 0 of 51 (0%) | 106 of 126 (84%) |

## What changes between the runs

A plus sign means that the number is larger in the first of the two runs.

| Way | Runs | False ideas, later | False ideas, words | Ideas found |
|---|---|---|---|---|
| answers only | a weak hint, against the rule as a hint | +3.9 points (95% interval +0.0 to +9.8) | +11.8 points (95% interval +3.9 to +21.6) | +1.6 points (95% interval -3.2 to +7.9) |
| answers only | no hints, against the rule as a hint | +5.9 points (95% interval +0.0 to +13.7) | +9.8 points (95% interval +2.0 to +17.6) | +0.0 points (95% interval -4.8 to +4.8) |
| answers only | no hints, against a weak hint | +2.0 points (95% interval -3.9 to +7.8) | -2.0 points (95% interval -11.8 to +5.9) | -1.6 points (95% interval -4.8 to +0.0) |
| answers and working | a weak hint, against the rule as a hint | +5.9 points (95% interval +0.0 to +13.7) | +9.8 points (95% interval +2.0 to +19.6) | +1.6 points (95% interval +0.0 to +4.8) |
| answers and working | no hints, against the rule as a hint | +11.8 points (95% interval +3.9 to +21.6) | +15.7 points (95% interval +5.9 to +25.5) | +1.6 points (95% interval +0.0 to +4.8) |
| answers and working | no hints, against a weak hint | +5.9 points (95% interval +0.0 to +13.7) | +5.9 points (95% interval +0.0 to +13.7) | +0.0 points (95% interval +0.0 to +0.0) |
| told to see it twice | a weak hint, against the rule as a hint | +0.0 points (95% interval +0.0 to +0.0) | +0.0 points (95% interval +0.0 to +0.0) | -1.6 points (95% interval -4.8 to +0.0) |
| told to see it twice | no hints, against the rule as a hint | +0.0 points (95% interval +0.0 to +0.0) | +0.0 points (95% interval +0.0 to +0.0) | -1.6 points (95% interval -4.8 to +0.0) |
| told to see it twice | no hints, against a weak hint | +0.0 points (95% interval +0.0 to +0.0) | +0.0 points (95% interval +0.0 to +0.0) | +0.0 points (95% interval +0.0 to +0.0) |
| answers only, 29% careless pupils | a weak hint, against the rule as a hint | -2.0 points (95% interval -5.9 to +0.0) | -2.0 points (95% interval -5.9 to +0.0) | +0.0 points (95% interval -2.4 to +2.4) |
| answers only, 29% careless pupils | no hints, against the rule as a hint | +0.0 points (95% interval -5.9 to +5.9) | +0.0 points (95% interval -5.9 to +5.9) | -1.6 points (95% interval -5.6 to +1.6) |
| answers only, 29% careless pupils | no hints, against a weak hint | +2.0 points (95% interval -3.9 to +7.8) | +2.0 points (95% interval -3.9 to +7.8) | -1.6 points (95% interval -4.8 to +0.0) |

## Slips that look like an idea

False ideas in words. A slip can be exactly the answer of a known idea, or not.

| The readers saw | 45% careless, like an idea | the others | 29% careless, like an idea | the others |
|---|---|---|---|---|
| the rule as a hint | 1 of 20 (5%) | 0 of 31 (0%) | 8 of 20 (40%) | 0 of 31 (0%) |
| a weak hint | 7 of 20 (35%) | 0 of 31 (0%) | 7 of 20 (35%) | 0 of 31 (0%) |
| no hints | 6 of 20 (30%) | 0 of 31 (0%) | 7 of 20 (35%) | 1 of 31 (3%) |

## The other readings of these careless pupils

The three rounds of the vote, from the answers only. Those readers saw other hints.

| Round | False ideas, later | False ideas, words |
|---|---|---|
| mark-39, Sonnet round 1 | 1 of 51 (2%) | 3 of 51 (6%) |
| mark-39, Sonnet round 2 | 3 of 51 (6%) | 8 of 51 (16%) |
| mark-39, Sonnet round 3 | 3 of 51 (6%) | 6 of 51 (12%) |

## The run with a weak hint

What the rule of two changes:

| Way | False ideas, words | Ideas found |
|---|---|---|
| answers only | -13.7 points (95% interval -23.5 to -5.9) | -7.9 points (95% interval -15.9 to -1.6) |
| answers and working | -17.6 points (95% interval -29.4 to -7.8) | -9.5 points (95% interval -17.5 to -3.2) |
| told to see it twice | +0.0 points (95% interval +0.0 to +0.0) | -1.6 points (95% interval -4.8 to +0.0) |
| answers only, 29% careless pupils | -13.7 points (95% interval -23.5 to -5.9) | -7.9 points (95% interval -15.9 to -1.6) |

The mix: sets with 29% careless pupils, against sets with 45%.

- False ideas, later: +0.0 points (95% interval -5.9 to +5.9).
- False ideas, words: +0.0 points (95% interval -5.9 to +5.9).
- Ideas found: +0.0 points (95% interval +0.0 to +0.0).

Each false idea:

| Way | The wrong answers | The cause that it names | Seen in |
|---|---|---|---|
| answers only | Work out 3 − 11. → 8 | The pupil subtracts the smaller number from the larger in 3 − 11 and so loses the negative sign. | words only |
| answers and working | Work out 3 − 11. → 8 | When the second number is larger, subtracts the first number from it and loses the negative sign. | words only |
| answers only, 29% careless pupils | Work out 3 − 11. → 8 | When the number being subtracted is larger than the first number, the pupil subtracts the other way round and gives a positive answer. | words only |
| answers only | Work out 3 − 11. → 8 | The pupil takes the smaller number from the larger when the result should be negative (3 − 11 as 8). | words only |
| answers and working | Work out 3 − 11. → 8 | Swaps the numbers to take the smaller from the larger when the second number is bigger. | words only |
| answers only, 29% careless pupils | Work out 3 − 11. → 8 | Takes the smaller number from the larger when the first is smaller, losing the minus sign. | words only |
| answers only | A triangle has a base of 11 cm and a height of 5 cm. Work out its area in cm². → 55 | The pupil sometimes forgets to halve base times height. | later answers |
| answers and working | A triangle has a base of 11 cm and a height of 5 cm. Work out its area in cm². → 55 | Sometimes forgets to halve and gives base × height as the area. | later answers |
| answers only, 29% careless pupils | A triangle has a base of 11 cm and a height of 5 cm. Work out its area in cm². → 55 | Works out base times height and does not halve it. | later answers |
| answers only | Work out −6 + (−1) × (−6). → −12 | The pupil thinks a negative times a negative is negative. | words only |
| answers and working | Work out −6 + (−1) × (−6). → −12 | The pupil thinks a negative number times a negative number is negative. | words only |
| answers only, 29% careless pupils | Work out −6 + (−1) × (−6). → −12 | Thinks a negative number times a negative number gives a negative answer. | words only |
| answers only | Work out −6 + (−1) × (−6). → -12 | Thinks a negative number times a negative number is negative. | words only |
| answers and working | Work out −6 + (−1) × (−6). → -12 | Thinks a negative number times a negative number gives a negative answer. | words only |
| answers only, 29% careless pupils | Work out −6 + (−1) × (−6). → -12 | The pupil thinks a negative number times a negative number is negative. | words only |
| answers and working | Work out −7 + 8 × (−1). → 1 | Thinks a multiplication that involves a negative number always gives a positive answer. | later answers |
| answers only, 29% careless pupils | Work out −7 + 8 × (−1). → 1 | Thinks a positive number times a negative number gives a positive answer. | later answers |
| answers only | Work out 3 − 11. → 8 | The pupil takes the smaller number from the larger when the result should be negative (3 − 11 as 8). | words only |
| answers and working | Work out 3 − 11. → 8 | The pupil sometimes takes the smaller number from the larger when the answer should be negative. | words only |
| answers only, 29% careless pupils | Work out 3 − 11. → 8 | When the number being subtracted is larger than the first number, the pupil subtracts the other way round and gives a positive answer. | words only |
| answers only | A straight line goes through (7, 2) and (2, 5). Work out its gradient. → 3/5 | The pupil sometimes takes the smaller coordinate from the larger one, which loses the negative sign. | later answers |
| answers and working | A straight line goes through (7, 2) and (2, 5). Work out its gradient. → 3/5 | Subtracts the smaller coordinate from the larger each time, so can lose the negative sign of the gradient. | later answers |
| answers and working | A straight line goes through (2, 7) and (4, 2). Work out its gradient. → 5/2 | The pupil sometimes subtracts the y values and the x values in opposite orders, which flips the sign of the gradient. | later answers |

## The run with no hints

What the rule of two changes:

| Way | False ideas, words | Ideas found |
|---|---|---|
| answers only | -11.8 points (95% interval -21.6 to -3.9) | -6.3 points (95% interval -12.7 to -1.6) |
| answers and working | -21.6 points (95% interval -33.3 to -11.8) | -9.5 points (95% interval -17.5 to -3.2) |
| told to see it twice | +0.0 points (95% interval +0.0 to +0.0) | -1.6 points (95% interval -4.8 to +0.0) |
| answers only, 29% careless pupils | -15.7 points (95% interval -25.5 to -5.9) | -6.3 points (95% interval -12.7 to -1.6) |

The mix: sets with 29% careless pupils, against sets with 45%.

- False ideas, later: +0.0 points (95% interval -7.8 to +7.8).
- False ideas, words: +3.9 points (95% interval -5.9 to +13.7).
- Ideas found: +0.0 points (95% interval +0.0 to +0.0).

Each false idea:

| Way | The wrong answers | The cause that it names | Seen in |
|---|---|---|---|
| answers only | Work out 3 − 11. → 8 | The pupil takes the smaller number from the larger one and gives a positive answer when the first number is smaller. | words only |
| answers and working | Work out 3 − 11. → 8 | When taking a larger number from a smaller one, swaps them and gives a positive answer. | words only |
| answers only, 29% careless pupils | Work out 3 − 11. → 8 | When taking a larger number from a smaller positive one, subtracts the other way round and loses the minus sign. | words only |
| answers and working | Work out 3 − 11. → 8 | When the first number is smaller than the second, subtracts the other way round (3 − 11 as 11 − 3). | words only |
| answers only, 29% careless pupils | Work out 3 − 11. → 8 | When taking a larger number from a smaller one, subtracts the smaller from the larger and gives a positive answer. | words only |
| answers only, 29% careless pupils | Solve 5x + 17 = 2x + 2. → 5 | The pupil sometimes subtracts the smaller constant from the larger one, whichever side each is on, and so loses the negative sign. | later answers |
| answers only | A triangle has a base of 11 cm and a height of 5 cm. Work out its area in cm². → 55 | The pupil sometimes forgets to halve base times height. | later answers |
| answers and working | A triangle has a base of 11 cm and a height of 5 cm. Work out its area in cm². → 55 | Sometimes forgets to halve base × height. | later answers |
| answers only, 29% careless pupils | A triangle has a base of 11 cm and a height of 5 cm. Work out its area in cm². → 55 | The pupil sometimes forgets to halve base times height. | later answers |
| answers only | Work out −6 + (−1) × (−6). → −12 | The pupil thinks a negative number times a negative number gives a negative answer. | words only |
| answers and working | Work out −6 + (−1) × (−6). → −12 | The pupil thinks a negative number times a negative number gives a negative number. | words only |
| answers only, 29% careless pupils | Work out −6 + (−1) × (−6). → −12 | The pupil thinks that a negative times a negative is negative. | words only |
| answers and working | A straight line goes through (2, 7) and (4, 2). Work out its gradient. → 5/2 | Subtracts the smaller coordinate from the larger one regardless of point order, losing the negative sign of the gradient. | later answers |
| answers only | Work out −6 + (−1) × (−6). → -12 | Thinks a negative number times a negative number gives a negative number. | words only |
| answers and working | Work out −6 + (−1) × (−6). → -12 | Thinks that a negative number times a negative number gives a negative number. | words only |
| answers only, 29% careless pupils | Work out −6 + (−1) × (−6). → -12 | The pupil thinks that a negative number times a negative number is negative. | words only |
| answers and working | Work out −7 + 8 × (−1). → 1 | Treats the product of a positive and a negative number as positive, ignoring the signs when multiplying. | later answers |
| answers only | Work out 3/8 + 1/9. Give the answer in its simplest form. → 1/2 | The pupil sometimes adds the numerators and keeps the first fraction's denominator without converting. | later answers |
| answers and working | Here are the first four terms of a sequence: 0, −4, −8, −12. Write the nth term. → -4n - 4 | Finds the constant by subtracting the size of the step from the first term, even when the sequence goes down. | later answers |
| answers and working | Work out 3 − 11. → 8 | In a subtraction such as 3 − 11, takes the smaller number from the larger and gives a positive answer. | words only |
| answers only, 29% careless pupils | Work out 3 − 11. → 8 | When taking a larger number from a smaller positive one, subtracts the other way round and loses the minus sign. | words only |
| answers and working | A straight line goes through (7, 2) and (2, 5). Work out its gradient. → 3/5 | Sometimes subtracts the smaller coordinate from the larger in each direction, losing the negative sign of the gradient. | later answers |
| answers and working | A straight line goes through (2, 7) and (4, 2). Work out its gradient. → 5/2 | Subtracts the smaller coordinate from the larger, so the sign of the gradient can be lost. | later answers |
| answers only | Work out 3/8 + 1/9. Give the answer in its simplest form. → 1/2 | The pupil sometimes adds the numerators and keeps the first fraction's denominator without converting. | later answers |
| answers only, 29% careless pupils | Here are the first four terms of a sequence: 6, 5, 4, 3. Write the nth term. → n + 7 | Drops the negative sign on the coefficient of n when the sequence goes down. | later answers |
| answers and working | Share £90 in the ratio 5 : 4. Give the two shares in order. → 40 and 50; Share £36 in the ratio 5 : 7. Give the two shares in order. → 15 and 24 | Gives the two shares in the reverse order of the ratio. | later answers |

Work that an agent had to correct: 0.
