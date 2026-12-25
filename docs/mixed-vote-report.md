# Report on a vote of three models

Made by `python -m marking.mixed_vote report`. New readers: claude-haiku-5-5 and claude-opus-5-6. Each read all 202 pupils once.
The three rounds of claude-sonnet-5-6 are those of the vote of three readers.
The mixed vote has one reader of each model. Its numbers are the mean over the Sonnet rounds.

**Pass rule:** the mixed vote of all three does not pass.
At most 5% of careless pupils get a false idea: yes.
The vote loses at most 10 points of the ideas: no.
The vote removes false ideas, and the interval does not include zero: yes.

Mixing helps, against three Sonnet readers: yes.
Single models that do as well as the mixed vote: Haiku alone.

| Way to decide | False ideas | Ideas found |
|---|---|---|
| Haiku alone | 0 of 76 (0%) | 102 of 126 (81%) |
| Sonnet alone | 9.7 of 76 (13%) | 110 of 126 (87%) |
| Opus alone | 10 of 76 (13%) | 119 of 126 (94%) |
| Haiku alone, with the rule of two | 0 of 76 (0%) | 98 of 126 (78%) |
| Sonnet alone, with the rule of two | 0 of 76 (0%) | 104.7 of 126 (83%) |
| Opus alone, with the rule of two | 0 of 76 (0%) | 112 of 126 (89%) |
| three Sonnet readers, all agree | 6 of 76 (8%) | 103 of 126 (82%) |
| three models, two agree | 7.3 of 76 (10%) | 112.3 of 126 (89%) |
| three models, all agree | 0 of 76 (0%) | 97.3 of 126 (77%) |

## The changes

| Change | False ideas | Ideas found |
|---|---|---|
| three models, all agree, against Sonnet alone | -12.7 points (95% interval -19.7 to -6.1) | -10.1 points (95% interval -14.8 to -5.6) |
| three models, all agree, against three Sonnet readers, all agree | -7.9 points (95% interval -14.5 to -2.6) | -4.5 points (95% interval -9.5 to +0.3) |
| three models, all agree, against Opus alone | -13.2 points (95% interval -21.1 to -6.6) | -17.2 points (95% interval -23.8 to -11.1) |
| three models, all agree, against Sonnet alone, with the rule of two | +0.0 points (95% interval +0.0 to +0.0) | -5.8 points (95% interval -10.8 to -0.8) |
| three models, all agree, against Haiku alone | +0.0 points (95% interval +0.0 to +0.0) | -3.7 points (95% interval -6.6 to -1.3) |
| three models, two agree, against Sonnet alone | -3.1 points (95% interval -7.0 to +0.0) | +1.9 points (95% interval +0.0 to +4.2) |
| Opus alone, with the rule of two, against Sonnet alone, with the rule of two | +0.0 points (95% interval +0.0 to +0.0) | +5.8 points (95% interval +2.4 to +9.8) |
| Opus alone, with the rule of two, against Haiku alone | +0.0 points (95% interval +0.0 to +0.0) | +7.9 points (95% interval +1.6 to +14.3) |
| Haiku alone, against Sonnet alone | -12.7 points (95% interval -19.7 to -6.1) | -6.3 points (95% interval -11.9 to -1.1) |
| Opus alone, against Sonnet alone | +0.4 points (95% interval -4.4 to +5.3) | +7.1 points (95% interval +3.4 to +11.6) |

## Each test

### mark-38

| Way to decide | False ideas | Ideas found |
|---|---|---|
| Haiku alone | 0 of 25 (0%) | 46 of 63 (73%) |
| Sonnet alone | 7.3 of 25 (29%) | 53.7 of 63 (85%) |
| Opus alone | 7 of 25 (28%) | 60 of 63 (95%) |
| Haiku alone, with the rule of two | 0 of 25 (0%) | 45 of 63 (71%) |
| Sonnet alone, with the rule of two | 0 of 25 (0%) | 52 of 63 (83%) |
| Opus alone, with the rule of two | 0 of 25 (0%) | 57 of 63 (90%) |
| three Sonnet readers, all agree | 6 of 25 (24%) | 48 of 63 (76%) |
| three models, two agree | 6.3 of 25 (25%) | 54.3 of 63 (86%) |
| three models, all agree | 0 of 25 (0%) | 44 of 63 (70%) |

### mark-39

| Way to decide | False ideas | Ideas found |
|---|---|---|
| Haiku alone | 0 of 51 (0%) | 56 of 63 (89%) |
| Sonnet alone | 2.3 of 51 (5%) | 56.3 of 63 (89%) |
| Opus alone | 3 of 51 (6%) | 59 of 63 (94%) |
| Haiku alone, with the rule of two | 0 of 51 (0%) | 53 of 63 (84%) |
| Sonnet alone, with the rule of two | 0 of 51 (0%) | 52.7 of 63 (84%) |
| Opus alone, with the rule of two | 0 of 51 (0%) | 55 of 63 (87%) |
| three Sonnet readers, all agree | 0 of 51 (0%) | 55 of 63 (87%) |
| three models, two agree | 1 of 51 (2%) | 58 of 63 (92%) |
| three models, all agree | 0 of 51 (0%) | 53.3 of 63 (85%) |

## Do two readers share a false idea?

The number of careless pupils. The last column is for readers who make mistakes by chance.

| Two readers | Both give a false idea | Both give the same one | Expected by chance |
|---|---|---|---|
| Sonnet and Sonnet | 7.7 | 7.3 | 2.2 |
| Haiku and Sonnet | 0.0 | 0.0 | 0.0 |
| Opus and Sonnet | 7.3 | 7.3 | 2.2 |
| Haiku and Opus | 0.0 | 0.0 | 0.0 |

## The careless pupils that Sonnet gets wrong

| Sonnet readers who give a false idea | Pupils | Haiku also | Opus also | Both also |
|---|---|---|---|---|
| 0 | 64 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 | 0 |
| 2 | 5 | 0 | 3 | 0 |
| 3 | 6 | 0 | 5 | 0 |

If all three Sonnet readers name the same idea, it is true in 91% of the cases.
If all three models name the same idea, it is true in 98%.
Readings that an agent had to correct: 0.

## False ideas in the words (added after the first score)

Our score reads only the predictions. Some false ideas give three correct later answers.
This count adds the careless pupils whose cause names an idea in words. For a vote, each reader
must name an idea. We do not check that it is the same one, so the numbers can be too high.

| Way to decide | False ideas, by prediction | By prediction or in words |
|---|---|---|
| Haiku alone | 0 of 76 (0%) | 3 of 76 (4%) |
| Sonnet alone | 9.7 of 76 (13%) | 14.7 of 76 (19%) |
| Opus alone | 10 of 76 (13%) | 15 of 76 (20%) |
| three Sonnet readers, all agree | 6 of 76 (8%) | 6 of 76 (8%) |
| three models, two agree | 7.3 of 76 (10%) | 11.7 of 76 (15%) |
| three models, all agree | 0 of 76 (0%) | 2 of 76 (3%) |
| mark-38, Sonnet round 1 | 6 of 25 (24%) | 8 of 25 (32%) |
| mark-38, Sonnet round 2 | 8 of 25 (32%) | 10 of 25 (40%) |
| mark-38, Sonnet round 3 | 8 of 25 (32%) | 9 of 25 (36%) |
| mark-39, Sonnet round 1 | 1 of 51 (2%) | 3 of 51 (6%) |
| mark-39, Sonnet round 2 | 3 of 51 (6%) | 8 of 51 (16%) |
| mark-39, Sonnet round 3 | 3 of 51 (6%) | 6 of 51 (12%) |
| mark-38, answers only | 9 of 25 (36%) | 10 of 25 (40%) |
| mark-38, answers and working | 5 of 25 (20%) | 8 of 25 (32%) |
| mark-39, answers only | 0 of 51 (0%) | 1 of 51 (2%) |
| mark-39, answers and working | 1 of 51 (2%) | 4 of 51 (8%) |
| mark-39, told to see it twice | 0 of 51 (0%) | 0 of 51 (0%) |
| mark-39, answers only, few careless pupils | 3 of 51 (6%) | 8 of 51 (16%) |

## After only one wrong answer (added after the first score)

| Model | False ideas | Ideas found |
|---|---|---|
| Haiku | 0 of 74 (0%) | 4 of 10 (40%) |
| Sonnet | 9.7 of 74 (13%) | 5.3 of 10 (53%) |
| Opus | 10 of 74 (14%) | 7 of 10 (70%) |
