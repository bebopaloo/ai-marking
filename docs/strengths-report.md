# Report on a rule for strengths

Made by `python -m marking.strengths`. Code only: no AI made or read these records.

Each result covers 20 invented year groups of 300 pupils. Other groups set the limits.
A rule passes if at most 5% of the mixed records get a claim, and it finds at least 80% of the medium strengths.
"No strength" and "Strength in one subject" show pupils who should get no claim.
"Mistakes in hidden homeworks" compares the pupil with the class, on the claimed kind of question.
Chance gives 1.0, and a real strength gives less.

## Conditions: main

| Rule | Homeworks in each subject | Mixed records with a claim | No strength | Strength in one subject | Weak found | Medium found | Strong found | True claims | Mistakes in hidden homeworks | Passes |
|---|---|---|---|---|---|---|---|---|---|---|
| Three full marks | 1 | 81% | 72% | 85% | 47% | 60% | 69% | 36% | 0.90 | no |
| Three full marks | 2 | 98% | 96% | 99% | 57% | 65% | 74% | 33% | 0.95 | no |
| Three full marks | 3 | 100% | 99% | 100% | 59% | 69% | 81% | 35% | 0.95 | no |
| Three full marks | 4 | 100% | 100% | 100% | 57% | 68% | 81% | 34% | 0.94 | no |
| Class, together | 1 | 5% | 1% | 4% | 2% | 7% | 28% | 84% | 0.49 | no |
| Class, together | 2 | 4% | 0% | 3% | 0% | 5% | 41% | 93% | 0.44 | no |
| Class, together | 3 | 5% | 0% | 2% | 0% | 4% | 51% | 98% | 0.41 | no |
| Class, together | 4 | 5% | 0% | 2% | 0% | 5% | 53% | 98% | 0.27 | no |
| Class, each subject | 1 | 5% | 1% | 4% | 2% | 8% | 26% | 78% | 0.53 | no |
| Class, each subject | 2 | 5% | 0% | 2% | 1% | 9% | 44% | 92% | 0.47 | no |
| Class, each subject | 3 | 5% | 0% | 1% | 1% | 11% | 59% | 97% | 0.43 | no |
| Class, each subject | 4 | 5% | 0% | 1% | 1% | 14% | 66% | 97% | 0.32 | no |

## Conditions: more homeworks

| Rule | Homeworks in each subject | Mixed records with a claim | No strength | Strength in one subject | Weak found | Medium found | Strong found | True claims | Mistakes in hidden homeworks | Passes |
|---|---|---|---|---|---|---|---|---|---|---|
| Three full marks | 6 | 100% | 100% | 100% | 56% | 69% | 85% | 35% | 0.95 | no |
| Three full marks | 9 | 100% | 100% | 100% | 53% | 66% | 79% | 33% | 0.95 | no |
| Three full marks | 12 | 100% | 100% | 100% | 52% | 62% | 77% | 32% | 0.96 | no |
| Class, together | 6 | 6% | 0% | 2% | 0% | 6% | 73% | 99% | 0.41 | no |
| Class, together | 9 | 6% | 0% | 2% | 0% | 6% | 68% | 98% | 0.31 | no |
| Class, together | 12 | 6% | 0% | 2% | 0% | 4% | 64% | 98% | 0.21 | no |
| Class, each subject | 6 | 6% | 0% | 0% | 0% | 23% | 86% | 99% | 0.46 | no |
| Class, each subject | 9 | 6% | 0% | 0% | 0% | 30% | 88% | 99% | 0.42 | no |
| Class, each subject | 12 | 6% | 0% | 0% | 0% | 36% | 84% | 99% | 0.37 | no |

## Conditions: pupils are better in one subject

| Rule | Homeworks in each subject | Mixed records with a claim | No strength | Strength in one subject | Weak found | Medium found | Strong found | True claims | Mistakes in hidden homeworks | Passes |
|---|---|---|---|---|---|---|---|---|---|---|
| Three full marks | 1 | 84% | 74% | 87% | 46% | 55% | 63% | 33% | 0.91 | no |
| Three full marks | 2 | 96% | 92% | 96% | 55% | 65% | 72% | 34% | 0.94 | no |
| Three full marks | 3 | 99% | 97% | 99% | 57% | 64% | 76% | 33% | 0.95 | no |
| Three full marks | 4 | 99% | 98% | 99% | 56% | 64% | 75% | 33% | 0.96 | no |
| Class, together | 1 | 5% | 1% | 5% | 2% | 7% | 27% | 79% | 0.49 | no |
| Class, together | 2 | 5% | 0% | 4% | 1% | 4% | 43% | 92% | 0.43 | no |
| Class, together | 3 | 5% | 0% | 3% | 0% | 4% | 50% | 97% | 0.43 | no |
| Class, together | 4 | 5% | 0% | 4% | 0% | 4% | 53% | 96% | 0.29 | no |
| Class, each subject | 1 | 6% | 2% | 6% | 3% | 8% | 31% | 72% | 0.56 | no |
| Class, each subject | 2 | 5% | 0% | 4% | 1% | 8% | 45% | 91% | 0.47 | no |
| Class, each subject | 3 | 5% | 0% | 2% | 1% | 10% | 60% | 95% | 0.45 | no |
| Class, each subject | 4 | 5% | 0% | 2% | 1% | 12% | 63% | 97% | 0.35 | no |

## Conditions: pupils have a natural mix in each subject

| Rule | Homeworks in each subject | Mixed records with a claim | No strength | Strength in one subject | Weak found | Medium found | Strong found | True claims | Mistakes in hidden homeworks | Passes |
|---|---|---|---|---|---|---|---|---|---|---|
| Three full marks | 1 | 86% | 75% | 90% | 48% | 58% | 68% | 34% | 0.89 | no |
| Three full marks | 2 | 97% | 93% | 98% | 58% | 68% | 76% | 35% | 0.92 | no |
| Three full marks | 3 | 99% | 97% | 99% | 59% | 67% | 73% | 34% | 0.94 | no |
| Three full marks | 4 | 99% | 98% | 100% | 58% | 65% | 76% | 34% | 0.93 | no |
| Class, together | 1 | 5% | 1% | 4% | 1% | 6% | 28% | 82% | 0.41 | no |
| Class, together | 2 | 5% | 0% | 3% | 1% | 5% | 43% | 93% | 0.38 | no |
| Class, together | 3 | 5% | 0% | 2% | 0% | 5% | 48% | 96% | 0.39 | no |
| Class, together | 4 | 5% | 0% | 3% | 0% | 5% | 47% | 96% | 0.23 | no |
| Class, each subject | 1 | 4% | 1% | 3% | 1% | 5% | 24% | 81% | 0.42 | no |
| Class, each subject | 2 | 6% | 1% | 5% | 2% | 8% | 46% | 86% | 0.43 | no |
| Class, each subject | 3 | 6% | 0% | 4% | 2% | 10% | 57% | 93% | 0.41 | no |
| Class, each subject | 4 | 5% | 0% | 3% | 1% | 9% | 54% | 94% | 0.28 | no |

## Conditions: the limits come from pupils with no strength

We added this check after we saw the main result.

| Rule | Homeworks in each subject | Mixed records with a claim | No strength | Strength in one subject | Weak found | Medium found | Strong found | True claims | Mistakes in hidden homeworks | Passes |
|---|---|---|---|---|---|---|---|---|---|---|
| Three full marks | 1 | 90% | 81% | 90% | 52% | 61% | 71% | 34% | 0.93 | no |
| Three full marks | 2 | 98% | 96% | 98% | 55% | 63% | 74% | 33% | 0.96 | no |
| Three full marks | 3 | 100% | 99% | 100% | 54% | 62% | 72% | 32% | 0.97 | no |
| Three full marks | 4 | 100% | 100% | 100% | 53% | 63% | 74% | 32% | 0.96 | no |
| Class, together | 1 | 15% | 5% | 15% | 6% | 24% | 61% | 73% | 0.55 | no |
| Class, together | 2 | 23% | 5% | 25% | 7% | 38% | 88% | 77% | 0.53 | no |
| Class, together | 3 | 29% | 4% | 36% | 10% | 55% | 95% | 78% | 0.55 | no |
| Class, together | 4 | 33% | 5% | 48% | 11% | 63% | 96% | 77% | 0.54 | no |
| Class, each subject | 1 | 14% | 5% | 12% | 7% | 22% | 54% | 71% | 0.57 | no |
| Class, each subject | 2 | 16% | 4% | 12% | 7% | 31% | 75% | 80% | 0.54 | no |
| Class, each subject | 3 | 19% | 4% | 13% | 8% | 45% | 89% | 82% | 0.54 | no |
| Class, each subject | 4 | 21% | 5% | 16% | 11% | 56% | 92% | 83% | 0.52 | no |

## Conditions: more homeworks, limits from pupils with no strength

We added this check after we saw the main result.

| Rule | Homeworks in each subject | Mixed records with a claim | No strength | Strength in one subject | Weak found | Medium found | Strong found | True claims | Mistakes in hidden homeworks | Passes |
|---|---|---|---|---|---|---|---|---|---|---|
| Three full marks | 6 | 100% | 100% | 100% | 55% | 65% | 80% | 33% | 0.96 | no |
| Three full marks | 9 | 100% | 100% | 100% | 52% | 61% | 79% | 32% | 0.96 | no |
| Three full marks | 12 | 100% | 100% | 100% | 51% | 60% | 78% | 31% | 0.95 | no |
| Class, together | 6 | 42% | 6% | 66% | 20% | 86% | 99% | 78% | 0.59 | no |
| Class, together | 9 | 46% | 5% | 79% | 24% | 91% | 100% | 77% | 0.59 | no |
| Class, together | 12 | 49% | 4% | 88% | 30% | 90% | 99% | 76% | 0.59 | no |
| Class, each subject | 6 | 25% | 5% | 17% | 18% | 76% | 99% | 86% | 0.58 | no |
| Class, each subject | 9 | 27% | 5% | 17% | 22% | 85% | 99% | 87% | 0.57 | no |
| Class, each subject | 12 | 28% | 5% | 20% | 28% | 86% | 98% | 87% | 0.56 | no |

## The class that Claude marked

| Rule | Pupils with a claim | Mixed pairs with a claim | Claims |
|---|---|---|---|
| Three full marks | 26 of 28 | 704 of 756 (93%) | too many to list |
| Class, together | 1 of 28 | 29 of 756 (4%) | p03: calculations from words |
| Class, each subject | 3 of 28 | 53 of 756 (7%) | p03: calculations from words, p09: calculations from words, p17: long questions |
