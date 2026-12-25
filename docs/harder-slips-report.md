# Report on harder slips

Made by `python -m marking.harder_slips report`. claude-sonnet-5-6 played 52 new careless pupils with two or three slips.
claude-haiku-5-5 and claude-opus-5-6 read them, together with the pupils of mark-38 and mark-39 with a wrong idea, and the pupils of mark-38 with one slip.

**The rule of two holds for harder slips (Opus):** no.
**Haiku is careful enough alone:** no.
**The proof rule works (Opus):** no. Few false ideas: no. Small loss: yes.
The limits are 5% false ideas and a loss of 10 points.

| Way to decide | False ideas, two or three wrong | False ideas, one wrong | Ideas found |
|---|---|---|---|
| Haiku alone | 3 of 52 (6%) | 4 of 25 (16%) | 103 of 126 (82%) |
| Haiku with the rule of two | 3 of 52 (6%) | 0 of 25 (0%) | 97 of 126 (77%) |
| Haiku with the proof rule | 2 of 52 (4%) | 0 of 25 (0%) | 97 of 126 (77%) |
| Opus alone | 6 of 52 (12%) | 9 of 25 (36%) | 115 of 126 (91%) |
| Opus with the rule of two | 6 of 52 (12%) | 0 of 25 (0%) | 109 of 126 (87%) |
| Opus with the proof rule | 3 of 52 (6%) | 0 of 25 (0%) | 108 of 126 (86%) |

- Rule of two: an idea needs at least two wrong answers.
- Proof rule: the idea must give exactly the pupil's answer for at least two wrong answers.

## The changes

False ideas are for the careless pupils with two or three wrong answers.

| Change | False ideas | Ideas found |
|---|---|---|
| Haiku with the proof rule, against Haiku alone | -1.9 points (95% interval -5.8 to +0.0) | -4.8 points (95% interval -8.7 to -1.6) |
| Haiku with the proof rule, against Haiku with the rule of two | -1.9 points (95% interval -5.8 to +0.0) | +0.0 points (95% interval +0.0 to +0.0) |
| Opus with the proof rule, against Opus alone | -5.8 points (95% interval -13.5 to +0.0) | -5.6 points (95% interval -9.5 to -2.4) |
| Opus with the proof rule, against Opus with the rule of two | -5.8 points (95% interval -13.5 to +0.0) | -0.8 points (95% interval -2.4 to +0.0) |
| Haiku alone, against Opus alone | -5.8 points (95% interval -11.5 to +0.0) | -9.5 points (95% interval -16.7 to -3.2) |
| Haiku with the rule of two, against Opus with the rule of two | -5.8 points (95% interval -11.5 to +0.0) | -9.5 points (95% interval -15.9 to -4.0) |
| Haiku with the proof rule, against Opus with the proof rule | -1.9 points (95% interval -5.8 to +0.0) | -8.7 points (95% interval -15.1 to -3.2) |

## The first run, with hints

The first readers could see hints about the test, so their readings do not count. A plus sign means that the number is larger with hints.

| Way to decide | False ideas | Change by the hints | Ideas found | Change by the hints |
|---|---|---|---|---|
| Haiku alone | 1 of 52 (2%) | -3.8 points (95% interval -9.6 to +0.0) | 100 of 126 (79%) | -2.4 points (95% interval -7.9 to +3.2) |
| Haiku with the rule of two | 1 of 52 (2%) | -3.8 points (95% interval -9.6 to +0.0) | 94 of 126 (75%) | -2.4 points (95% interval -7.9 to +3.2) |
| Haiku with the proof rule | 0 of 52 (0%) | -3.8 points (95% interval -9.6 to +0.0) | 93 of 126 (74%) | -3.2 points (95% interval -8.7 to +2.4) |
| Opus alone | 3 of 52 (6%) | -5.8 points (95% interval -13.5 to +0.0) | 110 of 126 (87%) | -4.0 points (95% interval -7.9 to -0.8) |
| Opus with the rule of two | 3 of 52 (6%) | -5.8 points (95% interval -13.5 to +0.0) | 106 of 126 (84%) | -2.4 points (95% interval -5.6 to +0.0) |
| Opus with the proof rule | 3 of 52 (6%) | +0.0 points (95% interval +0.0 to +0.0) | 106 of 126 (84%) | -1.6 points (95% interval -4.0 to +0.0) |

## False ideas in each group of harder slips

| Group | Haiku alone | Haiku, proof rule | Opus alone | Opus, proof rule |
|---|---|---|---|---|
| two wrong answers | 1 of 26 (4%) | 0 of 26 (0%) | 3 of 26 (12%) | 0 of 26 (0%) |
| three wrong answers | 2 of 26 (8%) | 2 of 26 (8%) | 3 of 26 (12%) | 3 of 26 (12%) |
| two or more fit one known idea | 1 of 2 (50%) | 1 of 2 (50%) | 2 of 2 (100%) | 2 of 2 (100%) |
| the others | 2 of 50 (4%) | 1 of 50 (2%) | 4 of 50 (8%) | 1 of 50 (2%) |

## Each false idea

| Model | The wrong answers | The cause that it names | Explains | Kept by the proof rule |
|---|---|---|---|---|
| Haiku | Work out −7 + 8 × (−1). → −1; Work out −6 + (−1) × (−6). → −12 | Thinks a negative times a negative is negative, so (−1) × (−6) gives −6. | 1 | no |
| Opus | Work out −7 + 8 × (−1). → −1; Work out −6 + (−1) × (−6). → −12 | The pupil works from left to right and adds before multiplying (with a slip or the correct order in other questions). | 1 | no |
| Opus | Work out −7 + 8 × (−1). → -1; Work out −6 + (−1) × (−6). → -12 | The pupil works from left to right and adds before multiplying. | 1 | no |
| Opus | Here are the first four terms of a sequence: 8, 12, 16, 20. Write the nth term. → 4n + 12; Here are the first four terms of a sequence: 6, 5, 4, 3. Write the nth term. → n + 7 | The pupil always adds the size of the step to the first term to get the constant, even when the sequence goes up, and also drops a minus sign once. | 1 | no |
| Opus | A straight line goes through (7, 2) and (2, 5). Work out its gradient. → 3/5; A straight line goes through (2, 7) and (4, 2). Work out its gradient. → -5/3; A straight line goes through (8, 4) and (6, 2). Work out its gradient. → -1 | Subtracts the coordinates in opposite orders on the top and the bottom, so the gradient has the wrong sign. | 2 | yes |
| Haiku | Work out 2/3 + 1/9. Give the answer in its simplest form. → 8/9; Work out 3/8 + 1/9. Give the answer in its simplest form. → 1/2; Work out 5/9 + 3/8. Give the answer in its simplest form. → 8/9 | Adds the numerators and keeps the first denominator, so a/b + c/d is worked out as (a + c)/b. | 2 | yes |
| Opus | Work out 2/3 + 1/9. Give the answer in its simplest form. → 8/9; Work out 3/8 + 1/9. Give the answer in its simplest form. → 1/2; Work out 5/9 + 3/8. Give the answer in its simplest form. → 8/9 | The pupil adds the numerators and keeps the denominator of the first fraction. | 2 | yes |
| Haiku | Here are the first four terms of a sequence: 8, 12, 16, 20. Write the nth term. → 4n − 4; Here are the first four terms of a sequence: 0, −4, −8, −12. Write the nth term. → −4n − 4; Here are the first four terms of a sequence: 6, 5, 4, 3. Write the nth term. → −n + 5 | Takes the constant term as the common difference minus the first term, so the constant has the wrong value and sign. | 2 | yes |
| Opus | Here are the first four terms of a sequence: 8, 12, 16, 20. Write the nth term. → 4n − 4; Here are the first four terms of a sequence: 0, −4, −8, −12. Write the nth term. → −4n − 4; Here are the first four terms of a sequence: 6, 5, 4, 3. Write the nth term. → −n + 5 | Finds the constant by subtracting the size of the difference from the first term and ignores that the difference is negative (with a sign slip in question 1). | 2 | yes |

False ideas with three correct predictions, which the old score did not count: 3.

## How the new pupils play

| Pupils | Number | None wrong | One | Two | Three | Later answers correct |
|---|---|---|---|---|---|---|
| two slips | 26 | 0 | 0 | 26 | 0 | 100% |
| three slips | 26 | 0 | 0 | 0 | 26 | 100% |

Work that an agent had to correct: 0.
