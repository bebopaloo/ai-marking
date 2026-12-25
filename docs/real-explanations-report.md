# Report on kinds of mistake in real explanations

Made by `python -m marking.explanations report`. claude-sonnet-5-6 wrote the lists and sorted
the texts.
The data is the MAP competition on Kaggle, and it is not in this repository. In all the data,
27% of the texts are paraphrases by a model. The file does not say which ones.

15 questions. Claude wrote its lists from 1200 explanations, and the test uses 1200 others.
Half of them have a mistake that the raters named. Code compares each choice with the label.

**Pass rule:** Claude's own list is at least 10 points better than the chosen option only, with an
interval above zero. The gain is +12 points (95% interval +8 to +16). Claude's own list passes.

| Sorted with | Same as the raters | Mistakes only | Kappa, mean of the questions |
|---|---|---|---|
| The chosen option only | 71% | 86% | 0.58 |
| Claude's own list | 83% | 83% | 0.76 |
| The raters' list | 81% | 82% | 0.73 |

Two raters agreed with a kappa of .70 to .90 on part of the data. That is not the same sample.

## Each question

| Question | Topic | Tested | Option only | Claude's list | Raters' list | Kinds: Claude | Kinds: raters | Not found |
|---|---|---|---|---|---|---|---|---|
| 31772 | fraction of shape not shaded | 80 | 72% | 88% | 88% | 2 | 2 | – |
| 31774 | dividing a fraction by integer | 80 | 49% | 61% | 74% | 4 | 3 | SwapDividend |
| 31777 | Fraction of an amount | 80 | 84% | 82% | 82% | 4 | 3 | – |
| 31778 | equivalent fractions missing numerator | 80 | 62% | 81% | 79% | 2 | 3 | – |
| 32829 | solving one-step equations | 80 | 84% | 88% | 86% | 3 | 3 | – |
| 32833 | multiplying fraction by integer | 80 | 82% | 92% | 74% | 3 | 3 | – |
| 32835 | comparing and ordering decimals | 80 | 69% | 89% | 90% | 4 | 4 | – |
| 33471 | Fraction of an amount | 80 | 88% | 86% | 94% | 2 | 2 | Incomplete |
| 33472 | adding fractions, different denominators | 80 | 74% | 85% | 85% | 2 | 3 | – |
| 33474 | fraction of a fraction | 80 | 60% | 78% | 82% | 4 | 2 | – |
| 76870 | sides of a regular polygon | 80 | 65% | 82% | 76% | 5 | 3 | – |
| 89443 | subtracting negative numbers | 80 | 46% | 78% | 80% | 3 | 2 | – |
| 91695 | Terms in linear sequences | 80 | 71% | 75% | 75% | 3 | 2 | Firstterm |
| 104665 | inverse proportion with workers | 80 | 81% | 91% | 71% | 2 | 2 | – |
| 109465 | probability scale and likelihood | 80 | 75% | 85% | 80% | 4 | 2 | – |

*Not found*: a kind that the raters named in the first set, and that is not the most common
label of any of Claude's choices.

## Checks that we added after the main result

- **Texts with no named mistake that get the name of a mistake:** The chosen option only: 157 of 600, Claude's own list: 54 of 600, The raters' list: 59 of 600.
- **Claude's own list against the raters' list:** +2 points (95% interval -2 to +6).
  Claude's list has help here: code pairs its kinds with the labels of the first set.
- **With the usual share of mistakes for each question:** Claude's own list: 83%, The raters' list: 81%, The chosen option only: 64%, The chosen option only, from all other rows: 69%.
- **The raters are not always the same:** 829 texts are in the data more than once for the
  same option. 90% of them always have one label.
