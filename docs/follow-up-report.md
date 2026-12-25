# Report on a follow-up question

Made by `python -m marking.follow_up report`. claude-sonnet-5-6 wrote the questions and read the answers.
The pupils are code. Each one has one hidden cause: a wrong rule, or a slip.

48 cases hold 146 pupils. In a case, all give the same first answer.
A cause is found if the reader predicts all three of the pupil's next answers. Code checks it.

**Pass rule:** at least 10 points more than the practice question, with an interval above zero. The gain is +11 points (95% interval +7 to +16). The follow-up question passes.

| Extra question | Cause found | Pupils with a wrong rule | Pupils with a slip | A perfect reader |
|---|---|---|---|---|
| no extra question | 46 of 146 (32%) | 44 of 98 (45%) | 2 of 48 (4%) | 33% |
| practice question | 125 of 146 (86%) | 80 of 98 (82%) | 45 of 48 (94%) | 87% |
| follow-up question | 141 of 146 (97%) | 94 of 98 (96%) | 47 of 48 (98%) | 100% |
| random question | not run | not run | not run | 89% |
| best question that code finds | not run | not run | not run | 100% |

A perfect reader knows the possible causes of the case. So that column shows the question alone.

## Forms where a random question often leaves doubt

These are largest decimal, mean, ratio, significant, subtract. The group is small.

| Extra question | Cause found | A perfect reader |
|---|---|---|
| practice question | 33 of 47 (70%) | 70% |
| follow-up question | 44 of 47 (94%) | 100% |

## When the second answer belongs to one pupil only

| Extra question | Pupils | Cause found |
|---|---|---|
| practice question | 109 of 146 | 108 of 109 (99%) |
| follow-up question | 146 of 146 | 141 of 146 (97%) |

## Less regular pupils (added after the main result)

Code only. A perfect reader, when a pupil with a wrong rule does not always use it,
and when 1 in 10 second answers holds a new slip.

| The pupil uses the wrong rule | Practice question | Follow-up question |
|---|---|---|
| 100% of the time | 82% | 93% |
| 80% of the time | 72% | 81% |
| 60% of the time | 62% | 69% |

## What the writer expected

- The writer predicted the second answer of 96 of the 98 pupils with a wrong rule (98%). It did not see our list of rules.
- Questions that an agent had to correct, because its numbers broke a limit: 2.

## Each form

| Form | Pupils | No extra question | Practice question | Follow-up question |
|---|---|---|---|---|
| order | 9 | 3 | 8 | 9 |
| add fractions | 9 | 3 | 9 | 9 |
| subtract | 9 | 2 | 6 | 8 |
| largest decimal | 9 | 3 | 6 | 8 |
| percent off | 9 | 3 | 9 | 9 |
| equation | 9 | 3 | 9 | 9 |
| volume | 9 | 3 | 9 | 9 |
| ratio | 9 | 3 | 8 | 9 |
| recipe | 9 | 3 | 8 | 9 |
| triangle | 9 | 3 | 9 | 9 |
| squares | 9 | 3 | 9 | 9 |
| substitute | 9 | 3 | 9 | 9 |
| mean | 11 | 3 | 7 | 11 |
| significant | 9 | 3 | 6 | 8 |
| nth term | 9 | 3 | 7 | 9 |
| gradient | 9 | 2 | 6 | 7 |
