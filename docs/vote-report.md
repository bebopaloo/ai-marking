# Report on a vote of three readers

Made by `python -m marking.vote report`. Three new claude-sonnet-5-6 readers named the cause for each of 202 pupils.
The pupils are those of mark-38 and mark-39 that Claude played, with a wrong homework answer.
A vote keeps an idea if enough readers predict the same later answers. If not, it says a slip.

**Pass rule:** the vote of all three does not pass.
At most 5% of careless pupils get a false idea: no.
The vote loses at most 10 points of the ideas: yes.
The vote removes false ideas, and the interval does not include zero: yes.

| Way to decide | False ideas | Ideas found |
|---|---|---|
| one reader | 9.7 of 76 (13%) | 110 of 126 (87%) |
| one reader, with the rule of two | 0 of 76 (0%) | 104.7 of 126 (83%) |
| two of three | 10 of 76 (13%) | 109 of 126 (87%) |
| all three | 6 of 76 (8%) | 103 of 126 (82%) |

For one reader, each number is the mean of the three readers.

## The changes

| Change | False ideas | Ideas found |
|---|---|---|
| two of three, against one reader | +0.4 points (95% interval -2.2 to +3.1) | -0.8 points (95% interval -2.6 to +0.8) |
| all three, against one reader | -4.8 points (95% interval -8.8 to -1.3) | -5.6 points (95% interval -8.7 to -2.6) |
| one reader, with the rule of two, against one reader | -12.7 points (95% interval -19.7 to -6.1) | -4.2 points (95% interval -7.7 to -1.3) |
| all three, against one reader, with the rule of two | +7.9 points (95% interval +2.6 to +14.5) | -1.3 points (95% interval -5.3 to +2.9) |
| two of three, against one reader, with the rule of two | +13.2 points (95% interval +6.6 to +21.1) | +3.4 points (95% interval +0.0 to +7.4) |

## Each test

### mark-38

| Way to decide | False ideas | Ideas found |
|---|---|---|
| one reader | 7.3 of 25 (29%) | 53.7 of 63 (85%) |
| one reader, with the rule of two | 0 of 25 (0%) | 52 of 63 (83%) |
| two of three | 8 of 25 (32%) | 54 of 63 (86%) |
| all three | 6 of 25 (24%) | 48 of 63 (76%) |

### mark-39

| Way to decide | False ideas | Ideas found |
|---|---|---|
| one reader | 2.3 of 51 (5%) | 56.3 of 63 (89%) |
| one reader, with the rule of two | 0 of 51 (0%) | 52.7 of 63 (84%) |
| two of three | 2 of 51 (4%) | 55 of 63 (87%) |
| all three | 0 of 51 (0%) | 55 of 63 (87%) |

## Each round of readers

| Readings | False ideas | Ideas found |
|---|---|---|
| mark-38, old readings | 9 of 25 (36%) | 59 of 63 (94%) |
| mark-38, round 1 | 6 of 25 (24%) | 53 of 63 (84%) |
| mark-38, round 2 | 8 of 25 (32%) | 55 of 63 (87%) |
| mark-38, round 3 | 8 of 25 (32%) | 53 of 63 (84%) |
| mark-39, old readings | 0 of 51 (0%) | 57 of 63 (90%) |
| mark-39, old readings, fewer careless pupils | 3 of 51 (6%) | 116 of 126 (92%) |
| mark-39, round 1 | 1 of 51 (2%) | 58 of 63 (92%) |
| mark-39, round 2 | 3 of 51 (6%) | 55 of 63 (87%) |
| mark-39, round 3 | 3 of 51 (6%) | 56 of 63 (89%) |

## Do the readers share their mistakes?

The last column is for readers who make mistakes by chance, at the same rate in each test.

| Readers who give a careless pupil a false idea | Pupils | Expected by chance |
|---|---|---|
| 0 | 64 | 53.1 |
| 1 | 1 | 17.4 |
| 2 | 5 | 4.9 |
| 3 | 6 | 0.6 |

## Do the same pupils get a false idea again? (added after the first score)

The careless pupils, by what the old reading said, and how many new readers give a false idea.

| Old reading | Pupils | None | One | Two | Three |
|---|---|---|---|---|---|
| mark-38, a false idea | 9 | 1 | 0 | 2 | 6 |
| mark-38, no false idea | 16 | 16 | 0 | 0 | 0 |
| mark-39, a false idea | 0 | 0 | 0 | 0 | 0 |
| mark-39, no false idea | 51 | 47 | 1 | 3 | 0 |

## How far can we trust a named idea?

| Readers who name this idea | Ideas named | True idea | Another idea | Careless pupil |
|---|---|---|---|---|
| 1 | 14 | 9 (64%) | 2 | 3 |
| 2 | 13 | 6 (46%) | 3 | 4 |
| 3 | 113 | 103 (91%) | 4 | 6 |

The three readers do not all agree for 19 of 202 pupils: 13 with a wrong idea and 6 careless.
Readings that an agent had to correct: 0.
