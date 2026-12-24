# Report on the rules for a profile

Made by `python -m marking.year_group`. Code only: no AI made or read these records.

Each result covers 20 invented year groups of 300 pupils. Other groups set the limits.
The rule passes if at most 5% of the mixed records get a claim, and it finds at least 80% of the medium habits.
We added the rule "Class, and three answers" after we saw the results of the others. The app uses it.
"No habit" and "Habit in one subject" show pupils who should get no claim.
"Comes back" compares the claimed mistake in the hidden homeworks with the class. Chance gives 1.0.

## Conditions: main

| Rule | Homeworks in each subject | Mixed records with a claim | No habit | Habit in one subject | Weak found | Medium found | Strong found | True claims | Comes back | Comes back, false claims | Passes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Three answers | 1 | 38% | 34% | 40% | 24% | 41% | 61% | 40% | 1.8 | 1.1 | no |
| Three answers | 2 | 75% | 69% | 76% | 50% | 70% | 84% | 28% | 1.4 | 1.0 | no |
| Three answers | 3 | 89% | 83% | 89% | 64% | 81% | 94% | 26% | 1.3 | 0.9 | no |
| Three answers | 4 | 94% | 90% | 92% | 69% | 85% | 95% | 24% | 1.3 | 0.9 | no |
| Class, together | 1 | 5% | 1% | 6% | 3% | 15% | 38% | 90% | 3.8 | 2.9 | no |
| Class, together | 2 | 5% | 0% | 9% | 3% | 20% | 50% | 93% | 4.1 | 3.7 | no |
| Class, together | 3 | 4% | 0% | 9% | 3% | 22% | 59% | 94% | 4.2 | 3.8 | no |
| Class, together | 4 | 5% | 0% | 10% | 3% | 22% | 58% | 93% | 4.3 | 3.6 | no |
| Class, each subject | 1 | 4% | 2% | 5% | 5% | 16% | 33% | 82% | 3.3 | 1.7 | no |
| Class, each subject | 2 | 5% | 2% | 5% | 8% | 28% | 53% | 90% | 3.5 | 1.6 | no |
| Class, each subject | 3 | 4% | 1% | 3% | 11% | 34% | 63% | 95% | 3.6 | 1.7 | no |
| Class, each subject | 4 | 4% | 1% | 4% | 12% | 39% | 68% | 95% | 3.6 | 1.5 | no |
| Class, seen again | 2 | 5% | 0% | 8% | 4% | 18% | 46% | 92% | 4.0 | 3.1 | no |
| Class, seen again | 3 | 4% | 0% | 8% | 3% | 20% | 51% | 94% | 4.0 | 3.5 | no |
| Class, seen again | 4 | 4% | 0% | 9% | 2% | 19% | 53% | 93% | 4.4 | 3.6 | no |
| Class, and three answers | 1 | 4% | 2% | 5% | 5% | 16% | 33% | 83% | 3.3 | 1.6 | no |
| Class, and three answers | 2 | 5% | 2% | 5% | 8% | 28% | 53% | 90% | 3.5 | 1.6 | no |
| Class, and three answers | 3 | 4% | 1% | 3% | 11% | 34% | 63% | 95% | 3.6 | 1.7 | no |
| Class, and three answers | 4 | 4% | 1% | 4% | 12% | 39% | 68% | 95% | 3.6 | 1.5 | no |

## Conditions: twice as many wrong names

| Rule | Homeworks in each subject | Mixed records with a claim | No habit | Habit in one subject | Weak found | Medium found | Strong found | True claims | Comes back | Comes back, false claims | Passes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Three answers | 1 | 34% | 28% | 34% | 21% | 35% | 52% | 41% | 1.7 | 1.1 | no |
| Three answers | 2 | 72% | 67% | 68% | 44% | 62% | 77% | 28% | 1.3 | 1.0 | no |
| Three answers | 3 | 89% | 82% | 85% | 56% | 73% | 87% | 24% | 1.3 | 0.9 | no |
| Three answers | 4 | 94% | 89% | 91% | 61% | 79% | 92% | 23% | 1.2 | 0.9 | no |
| Class, together | 1 | 5% | 1% | 5% | 3% | 14% | 33% | 88% | 3.7 | 2.2 | no |
| Class, together | 2 | 5% | 0% | 6% | 2% | 16% | 42% | 93% | 4.1 | 3.4 | no |
| Class, together | 3 | 5% | 0% | 8% | 2% | 16% | 45% | 93% | 4.2 | 4.0 | no |
| Class, together | 4 | 5% | 0% | 9% | 2% | 17% | 47% | 93% | 4.4 | 3.8 | no |
| Class, each subject | 1 | 5% | 3% | 5% | 5% | 14% | 30% | 78% | 3.2 | 1.5 | no |
| Class, each subject | 2 | 5% | 2% | 4% | 6% | 22% | 44% | 88% | 3.5 | 1.3 | no |
| Class, each subject | 3 | 5% | 2% | 3% | 9% | 30% | 53% | 92% | 3.4 | 1.3 | no |
| Class, each subject | 4 | 5% | 1% | 4% | 11% | 34% | 54% | 93% | 3.5 | 1.4 | no |
| Class, seen again | 2 | 5% | 1% | 6% | 3% | 14% | 40% | 91% | 4.0 | 2.8 | no |
| Class, seen again | 3 | 5% | 0% | 7% | 3% | 16% | 44% | 93% | 4.0 | 3.6 | no |
| Class, seen again | 4 | 5% | 0% | 9% | 2% | 16% | 45% | 92% | 4.4 | 3.6 | no |
| Class, and three answers | 1 | 5% | 3% | 5% | 5% | 14% | 30% | 78% | 3.2 | 1.5 | no |
| Class, and three answers | 2 | 5% | 2% | 4% | 6% | 22% | 44% | 88% | 3.5 | 1.3 | no |
| Class, and three answers | 3 | 5% | 2% | 3% | 9% | 30% | 53% | 92% | 3.4 | 1.3 | no |
| Class, and three answers | 4 | 5% | 1% | 4% | 11% | 34% | 54% | 93% | 3.5 | 1.4 | no |

## Conditions: each pupil has their own mix of mistakes

| Rule | Homeworks in each subject | Mixed records with a claim | No habit | Habit in one subject | Weak found | Medium found | Strong found | True claims | Comes back | Comes back, false claims | Passes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Three answers | 1 | 33% | 27% | 32% | 22% | 43% | 65% | 46% | 2.1 | 1.3 | no |
| Three answers | 2 | 70% | 64% | 68% | 49% | 69% | 87% | 32% | 1.6 | 1.1 | no |
| Three answers | 3 | 86% | 80% | 85% | 62% | 83% | 95% | 28% | 1.5 | 1.1 | no |
| Three answers | 4 | 93% | 88% | 92% | 66% | 87% | 97% | 25% | 1.4 | 1.1 | no |
| Class, together | 1 | 6% | 2% | 8% | 5% | 16% | 43% | 85% | 3.9 | 2.5 | no |
| Class, together | 2 | 6% | 1% | 7% | 4% | 18% | 48% | 91% | 4.4 | 3.2 | no |
| Class, together | 3 | 5% | 1% | 8% | 2% | 17% | 51% | 91% | 4.6 | 3.5 | no |
| Class, together | 4 | 5% | 1% | 8% | 3% | 19% | 49% | 92% | 4.9 | 3.8 | no |
| Class, each subject | 1 | 5% | 3% | 5% | 5% | 17% | 38% | 82% | 3.6 | 1.8 | no |
| Class, each subject | 2 | 5% | 2% | 6% | 8% | 24% | 50% | 87% | 3.8 | 2.2 | no |
| Class, each subject | 3 | 5% | 2% | 5% | 9% | 32% | 60% | 90% | 3.9 | 2.1 | no |
| Class, each subject | 4 | 5% | 2% | 6% | 10% | 34% | 63% | 91% | 4.0 | 2.2 | no |
| Class, seen again | 2 | 6% | 1% | 7% | 3% | 14% | 45% | 89% | 4.4 | 2.9 | no |
| Class, seen again | 3 | 5% | 1% | 8% | 4% | 17% | 49% | 91% | 4.4 | 3.2 | no |
| Class, seen again | 4 | 5% | 1% | 9% | 2% | 17% | 46% | 90% | 5.0 | 3.6 | no |
| Class, and three answers | 1 | 5% | 3% | 5% | 5% | 17% | 39% | 81% | 3.5 | 1.8 | no |
| Class, and three answers | 2 | 5% | 2% | 6% | 8% | 24% | 50% | 87% | 3.8 | 2.2 | no |
| Class, and three answers | 3 | 5% | 2% | 5% | 9% | 32% | 60% | 90% | 3.9 | 2.1 | no |
| Class, and three answers | 4 | 5% | 2% | 6% | 10% | 34% | 63% | 91% | 4.0 | 2.2 | no |

## Conditions: the limits come from pupils with no habit

We added this check after we saw the main result.

| Rule | Homeworks in each subject | Mixed records with a claim | No habit | Habit in one subject | Weak found | Medium found | Strong found | True claims | Comes back | Comes back, false claims | Passes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Three answers | 1 | 34% | 27% | 38% | 24% | 43% | 60% | 45% | 1.9 | 1.2 | no |
| Three answers | 2 | 73% | 67% | 75% | 52% | 72% | 86% | 30% | 1.4 | 1.0 | no |
| Three answers | 3 | 89% | 84% | 86% | 63% | 83% | 94% | 26% | 1.3 | 1.0 | no |
| Three answers | 4 | 95% | 90% | 92% | 70% | 87% | 96% | 25% | 1.3 | 0.9 | no |
| Class, together | 1 | 12% | 5% | 18% | 12% | 29% | 52% | 76% | 3.0 | 1.8 | no |
| Class, together | 2 | 16% | 5% | 24% | 18% | 47% | 77% | 82% | 3.1 | 1.9 | no |
| Class, together | 3 | 19% | 5% | 24% | 22% | 61% | 88% | 85% | 3.1 | 2.0 | no |
| Class, together | 4 | 20% | 5% | 31% | 28% | 65% | 91% | 85% | 3.1 | 2.1 | no |
| Class, each subject | 1 | 9% | 5% | 8% | 8% | 22% | 43% | 75% | 3.0 | 1.3 | no |
| Class, each subject | 2 | 8% | 4% | 8% | 14% | 35% | 62% | 87% | 3.2 | 1.4 | no |
| Class, each subject | 3 | 9% | 4% | 10% | 16% | 46% | 76% | 88% | 3.2 | 1.5 | no |
| Class, each subject | 4 | 8% | 3% | 10% | 18% | 50% | 80% | 90% | 3.3 | 1.6 | no |
| Class, seen again | 2 | 14% | 5% | 20% | 13% | 39% | 68% | 80% | 3.1 | 1.8 | no |
| Class, seen again | 3 | 16% | 4% | 21% | 17% | 48% | 77% | 84% | 3.2 | 1.9 | no |
| Class, seen again | 4 | 17% | 5% | 28% | 20% | 54% | 85% | 82% | 3.2 | 1.9 | no |
| Class, and three answers | 1 | 8% | 5% | 8% | 8% | 22% | 43% | 76% | 3.0 | 1.3 | no |
| Class, and three answers | 2 | 8% | 4% | 8% | 14% | 35% | 62% | 87% | 3.2 | 1.4 | no |
| Class, and three answers | 3 | 9% | 4% | 10% | 16% | 46% | 76% | 88% | 3.2 | 1.5 | no |
| Class, and three answers | 4 | 8% | 3% | 10% | 18% | 50% | 80% | 90% | 3.3 | 1.6 | no |

## Conditions: more homeworks

We added this check after we saw the main result.

| Rule | Homeworks in each subject | Mixed records with a claim | No habit | Habit in one subject | Weak found | Medium found | Strong found | True claims | Comes back | Comes back, false claims | Passes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Three answers | 6 | 98% | 95% | 97% | 74% | 89% | 98% | 23% | 1.2 | 0.9 | no |
| Three answers | 9 | 100% | 98% | 100% | 76% | 92% | 99% | 23% | 1.2 | 0.9 | no |
| Three answers | 12 | 100% | 99% | 100% | 76% | 92% | 99% | 22% | 1.2 | 0.9 | no |
| Class, together | 6 | 5% | 0% | 8% | 1% | 22% | 63% | 94% | 4.5 | 4.1 | no |
| Class, together | 9 | 5% | 0% | 10% | 1% | 23% | 65% | 94% | 4.7 | 3.9 | no |
| Class, together | 12 | 5% | 0% | 10% | 1% | 23% | 65% | 94% | 4.8 | 3.6 | no |
| Class, each subject | 6 | 4% | 1% | 3% | 17% | 48% | 80% | 98% | 3.7 | 1.9 | no |
| Class, each subject | 9 | 5% | 1% | 4% | 21% | 54% | 87% | 98% | 3.6 | 2.0 | no |
| Class, each subject | 12 | 5% | 1% | 2% | 24% | 60% | 90% | 99% | 3.6 | 1.7 | no |
| Class, seen again | 6 | 5% | 0% | 10% | 2% | 22% | 62% | 93% | 4.4 | 3.8 | no |
| Class, seen again | 9 | 5% | 0% | 9% | 1% | 21% | 64% | 94% | 4.6 | 3.8 | no |
| Class, seen again | 12 | 5% | 0% | 10% | 1% | 22% | 57% | 93% | 5.1 | 3.6 | no |
| Class, and three answers | 6 | 4% | 1% | 3% | 17% | 48% | 80% | 98% | 3.7 | 1.9 | no |
| Class, and three answers | 9 | 5% | 1% | 4% | 21% | 54% | 87% | 98% | 3.6 | 2.0 | no |
| Class, and three answers | 12 | 5% | 1% | 2% | 24% | 60% | 90% | 99% | 3.6 | 1.7 | no |

## Conditions: more homeworks, limits from pupils with no habit

We added this check after we saw the main result.

| Rule | Homeworks in each subject | Mixed records with a claim | No habit | Habit in one subject | Weak found | Medium found | Strong found | True claims | Comes back | Comes back, false claims | Passes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Three answers | 6 | 98% | 96% | 95% | 74% | 91% | 99% | 24% | 1.2 | 0.9 | no |
| Three answers | 9 | 100% | 98% | 98% | 77% | 92% | 100% | 23% | 1.2 | 0.9 | no |
| Three answers | 12 | 100% | 99% | 99% | 77% | 92% | 99% | 23% | 1.2 | 0.9 | no |
| Class, together | 6 | 22% | 5% | 25% | 44% | 81% | 96% | 88% | 3.1 | 2.0 | no |
| Class, together | 9 | 22% | 5% | 30% | 50% | 86% | 98% | 88% | 3.1 | 2.0 | no |
| Class, together | 12 | 23% | 5% | 31% | 56% | 90% | 98% | 88% | 3.0 | 2.0 | no |
| Class, each subject | 6 | 10% | 5% | 8% | 34% | 68% | 88% | 91% | 3.2 | 1.4 | no |
| Class, each subject | 9 | 11% | 5% | 9% | 41% | 75% | 94% | 91% | 3.1 | 1.5 | no |
| Class, each subject | 12 | 10% | 5% | 11% | 45% | 78% | 95% | 91% | 3.1 | 1.5 | no |
| Class, seen again | 6 | 20% | 5% | 23% | 37% | 71% | 94% | 87% | 3.1 | 1.9 | no |
| Class, seen again | 9 | 21% | 5% | 28% | 41% | 80% | 96% | 87% | 3.1 | 1.9 | no |
| Class, seen again | 12 | 20% | 5% | 29% | 44% | 77% | 90% | 87% | 3.3 | 2.0 | no |
| Class, and three answers | 6 | 10% | 5% | 8% | 34% | 68% | 88% | 91% | 3.2 | 1.4 | no |
| Class, and three answers | 9 | 11% | 5% | 9% | 41% | 75% | 94% | 91% | 3.1 | 1.5 | no |
| Class, and three answers | 12 | 10% | 5% | 11% | 45% | 78% | 95% | 91% | 3.1 | 1.5 | no |

## Medium and strong habits found, by the kind of mistake

| Conditions | Rule | Homeworks | slip | blank | stopped_early | additive | sign |
|---|---|---|---|---|---|---|---|
| main | Class, each subject | 1 | 23% | 55% | 19% | 16% | 9% |
| main | Class, each subject | 2 | 40% | 80% | 36% | 27% | 20% |
| main | Class, each subject | 3 | 46% | 88% | 42% | 38% | 29% |
| main | Class, each subject | 4 | 50% | 92% | 48% | 42% | 35% |
| main | Class, and three answers | 1 | 24% | 56% | 19% | 14% | 10% |
| main | Class, and three answers | 2 | 40% | 80% | 36% | 27% | 20% |
| main | Class, and three answers | 3 | 46% | 88% | 42% | 38% | 29% |
| main | Class, and three answers | 4 | 50% | 92% | 48% | 42% | 35% |
| twice as many wrong names | Class, each subject | 1 | 14% | 58% | 18% | 10% | 10% |
| twice as many wrong names | Class, each subject | 2 | 26% | 78% | 27% | 20% | 13% |
| twice as many wrong names | Class, each subject | 3 | 34% | 88% | 36% | 25% | 24% |
| twice as many wrong names | Class, each subject | 4 | 35% | 89% | 36% | 31% | 28% |
| twice as many wrong names | Class, and three answers | 1 | 14% | 58% | 18% | 9% | 10% |
| twice as many wrong names | Class, and three answers | 2 | 26% | 78% | 27% | 20% | 13% |
| twice as many wrong names | Class, and three answers | 3 | 34% | 88% | 36% | 25% | 24% |
| twice as many wrong names | Class, and three answers | 4 | 35% | 89% | 36% | 31% | 28% |
| each pupil has their own mix of mistakes | Class, each subject | 1 | 24% | 58% | 24% | 17% | 16% |
| each pupil has their own mix of mistakes | Class, each subject | 2 | 30% | 76% | 34% | 23% | 22% |
| each pupil has their own mix of mistakes | Class, each subject | 3 | 39% | 87% | 37% | 36% | 30% |
| each pupil has their own mix of mistakes | Class, each subject | 4 | 40% | 88% | 43% | 39% | 33% |
| each pupil has their own mix of mistakes | Class, and three answers | 1 | 24% | 60% | 24% | 15% | 16% |
| each pupil has their own mix of mistakes | Class, and three answers | 2 | 30% | 76% | 34% | 23% | 22% |
| each pupil has their own mix of mistakes | Class, and three answers | 3 | 39% | 87% | 37% | 36% | 30% |
| each pupil has their own mix of mistakes | Class, and three answers | 4 | 40% | 88% | 43% | 39% | 33% |
| the limits come from pupils with no habit | Class, each subject | 1 | 30% | 62% | 27% | 27% | 17% |
| the limits come from pupils with no habit | Class, each subject | 2 | 46% | 84% | 46% | 40% | 27% |
| the limits come from pupils with no habit | Class, each subject | 3 | 58% | 92% | 60% | 56% | 41% |
| the limits come from pupils with no habit | Class, each subject | 4 | 64% | 92% | 63% | 61% | 45% |
| the limits come from pupils with no habit | Class, and three answers | 1 | 32% | 63% | 27% | 25% | 15% |
| the limits come from pupils with no habit | Class, and three answers | 2 | 46% | 84% | 46% | 40% | 27% |
| the limits come from pupils with no habit | Class, and three answers | 3 | 58% | 92% | 60% | 56% | 41% |
| the limits come from pupils with no habit | Class, and three answers | 4 | 64% | 92% | 63% | 61% | 45% |
| more homeworks | Class, each subject | 6 | 59% | 98% | 61% | 56% | 42% |
| more homeworks | Class, each subject | 9 | 66% | 99% | 68% | 68% | 52% |
| more homeworks | Class, each subject | 12 | 72% | 98% | 71% | 71% | 61% |
| more homeworks | Class, and three answers | 6 | 59% | 98% | 61% | 56% | 42% |
| more homeworks | Class, and three answers | 9 | 66% | 99% | 68% | 68% | 52% |
| more homeworks | Class, and three answers | 12 | 72% | 98% | 71% | 71% | 61% |
| more homeworks, limits from pupils with no habit | Class, each subject | 6 | 78% | 99% | 78% | 72% | 62% |
| more homeworks, limits from pupils with no habit | Class, each subject | 9 | 84% | 100% | 84% | 84% | 71% |
| more homeworks, limits from pupils with no habit | Class, each subject | 12 | 85% | 100% | 88% | 85% | 76% |
| more homeworks, limits from pupils with no habit | Class, and three answers | 6 | 78% | 99% | 78% | 72% | 62% |
| more homeworks, limits from pupils with no habit | Class, and three answers | 9 | 84% | 100% | 84% | 84% | 71% |
| more homeworks, limits from pupils with no habit | Class, and three answers | 12 | 85% | 100% | 88% | 85% | 76% |
