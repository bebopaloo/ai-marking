# Report on name the mistake or ask

Made by `python -m marking.name_or_ask report`. claude-sonnet-5-6 did the work, in 2 runs.
84 wrong answers from the maths homework of the class, in 47 different forms. 32 are slips.
Code plays the pupils. A cause is found if Claude predicts all three next answers of the pupil.

**Pass rule:** both parts hold, so name or ask passes.

- At most half as many false names as name at once: yes. The difference is -11 points (95% interval -22 to -3).
- More causes than the same number of questions at random: yes. The gain is +7 points (95% interval +1 to +13).

## The answer only

| Way to work | Pupils asked | Cause found | False name |
|---|---|---|---|
| name at once | 0% | 82% | 18% |
| name or ask | 29% | 93% | 7% |
| always ask | 100% | 97% | 3% |

When it chose to name, name or ask found 94%. When it asked, it found 90%.
For the same pupils, name at once found 93% and 52%.

## With the working

| Way to work | Pupils asked | Cause found | False name |
|---|---|---|---|
| name at once | 0% | 97% | 3% |
| name or ask | 31% | 98% | 2% |

Extra questions that an agent had to correct: 0.
