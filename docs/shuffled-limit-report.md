# Report on a limit from shuffled pairs

Made by `python -m marking.shuffled_limit`. Code only: no AI made or read these records.

Each result covers 20 invented year groups of 300 pupils. The rule stays the same:
more than the class in each subject, and three answers. Only the limit changes.
The new limits are the lowest ones where real pupils get a claim 1.5, 2 or 3 times as often
as shuffled pairs. The main one is 2.
"No habit" and "Habit in one subject" show pupils who should get no claim.

**The rule for the app** needs at least 80% true claims and more medium habits found, with one homework in each subject. The new limit has 71% true claims and finds 24% of the medium habits. The old limit has 80% and 18%. So the new limit does not meet the rule for the app.

## Conditions: main

| Homeworks in each subject | Limit | Set from | Claims for 300 pupils | True claims | No habit | Habit in one subject | Weak found | Medium found | Strong found | Mixed records with a claim | Comes back |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | old, 5% of mixed records | other year groups | 36.3 | 80% | 3% | 5% | 4% | 18% | 36% | 5% | 3.3 |
| 1 | new, 1.5 times | other year groups | 89.8 | 56% | 15% | 22% | 15% | 33% | 53% | 19% | 2.3 |
| 1 | new, 2 times | other year groups | 53.0 | 71% | 6% | 9% | 8% | 24% | 44% | 9% | 2.9 |
| 1 | new, 3 times | other year groups | 29.1 | 86% | 2% | 2% | 4% | 15% | 32% | 3% | 3.6 |
| 1 | old, 5% of mixed records | own year group | 37.4 | 79% | 3% | 5% | 5% | 18% | 36% | 5% | 3.3 |
| 1 | new, 1.5 times | own year group | 85.7 | 57% | 14% | 20% | 15% | 32% | 51% | 17% | 2.4 |
| 1 | new, 2 times | own year group | 49.5 | 73% | 6% | 8% | 7% | 22% | 43% | 8% | 3.0 |
| 1 | new, 3 times | own year group | 25.6 | 87% | 2% | 2% | 4% | 13% | 28% | 2% | 3.6 |
| 2 | old, 5% of mixed records | other year groups | 46.4 | 91% | 2% | 4% | 9% | 27% | 48% | 5% | 3.6 |
| 2 | new, 1.5 times | other year groups | 132.5 | 58% | 23% | 28% | 28% | 53% | 73% | 28% | 2.3 |
| 2 | new, 2 times | other year groups | 83.2 | 72% | 10% | 14% | 18% | 41% | 62% | 14% | 2.8 |
| 2 | new, 3 times | other year groups | 52.8 | 87% | 3% | 6% | 10% | 30% | 51% | 6% | 3.5 |
| 2 | old, 5% of mixed records | own year group | 47.2 | 91% | 2% | 4% | 9% | 28% | 48% | 5% | 3.6 |
| 2 | new, 1.5 times | own year group | 126.5 | 60% | 22% | 26% | 27% | 52% | 72% | 26% | 2.4 |
| 2 | new, 2 times | own year group | 77.5 | 75% | 8% | 12% | 16% | 39% | 60% | 12% | 2.9 |
| 2 | new, 3 times | own year group | 45.8 | 90% | 2% | 4% | 9% | 26% | 48% | 5% | 3.7 |
| 3 | old, 5% of mixed records | other year groups | 53.9 | 95% | 1% | 3% | 10% | 35% | 57% | 5% | 3.7 |
| 3 | new, 1.5 times | other year groups | 161.3 | 59% | 29% | 32% | 40% | 67% | 84% | 34% | 2.3 |
| 3 | new, 2 times | other year groups | 109.2 | 74% | 13% | 18% | 27% | 57% | 77% | 18% | 2.8 |
| 3 | new, 3 times | other year groups | 73.0 | 88% | 4% | 7% | 15% | 45% | 67% | 8% | 3.3 |
| 3 | old, 5% of mixed records | own year group | 56.0 | 94% | 2% | 4% | 10% | 36% | 59% | 5% | 3.6 |
| 3 | new, 1.5 times | own year group | 149.7 | 62% | 25% | 28% | 37% | 64% | 83% | 30% | 2.4 |
| 3 | new, 2 times | own year group | 103.5 | 75% | 12% | 16% | 24% | 55% | 75% | 16% | 2.8 |
| 3 | new, 3 times | own year group | 65.5 | 89% | 3% | 6% | 13% | 42% | 62% | 7% | 3.4 |
| 4 | old, 5% of mixed records | other year groups | 61.1 | 95% | 1% | 4% | 12% | 40% | 64% | 5% | 3.7 |
| 4 | new, 1.5 times | other year groups | 177.8 | 58% | 32% | 35% | 45% | 72% | 90% | 37% | 2.2 |
| 4 | new, 2 times | other year groups | 119.0 | 74% | 14% | 17% | 32% | 63% | 83% | 20% | 2.7 |
| 4 | new, 3 times | other year groups | 82.5 | 88% | 5% | 8% | 21% | 50% | 74% | 9% | 3.3 |
| 4 | old, 5% of mixed records | own year group | 62.4 | 94% | 2% | 4% | 12% | 41% | 64% | 5% | 3.7 |
| 4 | new, 1.5 times | own year group | 164.9 | 61% | 28% | 31% | 42% | 70% | 89% | 33% | 2.3 |
| 4 | new, 2 times | own year group | 111.2 | 77% | 12% | 16% | 30% | 61% | 81% | 17% | 2.8 |
| 4 | new, 3 times | own year group | 78.1 | 89% | 4% | 8% | 19% | 48% | 72% | 8% | 3.4 |

## Conditions: more homeworks

| Homeworks in each subject | Limit | Set from | Claims for 300 pupils | True claims | No habit | Habit in one subject | Weak found | Medium found | Strong found | Mixed records with a claim | Comes back |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 6 | old, 5% of mixed records | other year groups | 74.5 | 97% | 1% | 3% | 18% | 50% | 78% | 5% | 3.7 |
| 6 | new, 1.5 times | other year groups | 202.1 | 59% | 38% | 36% | 61% | 84% | 96% | 40% | 2.2 |
| 6 | new, 2 times | other year groups | 143.2 | 75% | 18% | 20% | 48% | 76% | 93% | 23% | 2.7 |
| 6 | new, 3 times | other year groups | 104.0 | 90% | 5% | 8% | 34% | 66% | 88% | 12% | 3.2 |
| 6 | old, 5% of mixed records | own year group | 74.7 | 98% | 1% | 2% | 18% | 50% | 78% | 5% | 3.6 |
| 6 | new, 1.5 times | own year group | 201.9 | 59% | 38% | 36% | 61% | 84% | 96% | 40% | 2.2 |
| 6 | new, 2 times | own year group | 140.2 | 76% | 17% | 19% | 46% | 76% | 93% | 22% | 2.7 |
| 6 | new, 3 times | own year group | 100.7 | 91% | 4% | 8% | 32% | 65% | 87% | 11% | 3.2 |
| 9 | old, 5% of mixed records | other year groups | 83.8 | 98% | 1% | 3% | 22% | 57% | 85% | 5% | 3.7 |
| 9 | new, 1.5 times | other year groups | 221.8 | 58% | 44% | 37% | 70% | 89% | 98% | 44% | 2.2 |
| 9 | new, 2 times | other year groups | 159.8 | 75% | 20% | 21% | 60% | 84% | 97% | 26% | 2.6 |
| 9 | new, 3 times | other year groups | 119.2 | 89% | 6% | 10% | 44% | 74% | 94% | 13% | 3.1 |
| 9 | old, 5% of mixed records | own year group | 83.5 | 98% | 1% | 3% | 22% | 57% | 85% | 5% | 3.7 |
| 9 | new, 1.5 times | own year group | 214.8 | 60% | 41% | 36% | 69% | 89% | 98% | 42% | 2.2 |
| 9 | new, 2 times | own year group | 155.9 | 76% | 19% | 20% | 59% | 82% | 96% | 24% | 2.6 |
| 9 | new, 3 times | own year group | 116.8 | 90% | 6% | 9% | 43% | 74% | 94% | 12% | 3.1 |
| 12 | old, 5% of mixed records | other year groups | 87.7 | 99% | 0% | 2% | 26% | 61% | 86% | 5% | 3.7 |
| 12 | new, 1.5 times | other year groups | 236.0 | 57% | 48% | 42% | 76% | 93% | 99% | 47% | 2.1 |
| 12 | new, 2 times | other year groups | 166.5 | 74% | 22% | 24% | 64% | 86% | 97% | 26% | 2.6 |
| 12 | new, 3 times | other year groups | 126.4 | 89% | 7% | 12% | 51% | 79% | 95% | 14% | 3.1 |
| 12 | old, 5% of mixed records | own year group | 89.7 | 98% | 0% | 2% | 27% | 62% | 87% | 5% | 3.7 |
| 12 | new, 1.5 times | own year group | 228.7 | 58% | 45% | 39% | 74% | 92% | 98% | 44% | 2.2 |
| 12 | new, 2 times | own year group | 165.8 | 75% | 22% | 25% | 64% | 86% | 97% | 26% | 2.6 |
| 12 | new, 3 times | own year group | 126.5 | 89% | 8% | 12% | 50% | 78% | 95% | 13% | 3.1 |

## Conditions: twice as many wrong names

| Homeworks in each subject | Limit | Set from | Claims for 300 pupils | True claims | No habit | Habit in one subject | Weak found | Medium found | Strong found | Mixed records with a claim | Comes back |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | old, 5% of mixed records | other year groups | 31.7 | 77% | 3% | 5% | 5% | 15% | 29% | 5% | 3.4 |
| 1 | new, 1.5 times | other year groups | 70.3 | 57% | 12% | 16% | 12% | 25% | 43% | 16% | 2.4 |
| 1 | new, 2 times | other year groups | 36.0 | 74% | 4% | 5% | 6% | 16% | 31% | 6% | 3.2 |
| 1 | new, 3 times | other year groups | 19.1 | 89% | 1% | 1% | 2% | 10% | 22% | 2% | 4.0 |
| 1 | old, 5% of mixed records | own year group | 32.8 | 76% | 3% | 5% | 5% | 15% | 30% | 5% | 3.3 |
| 1 | new, 1.5 times | own year group | 60.1 | 60% | 9% | 12% | 11% | 22% | 39% | 12% | 2.5 |
| 1 | new, 2 times | own year group | 33.5 | 75% | 3% | 5% | 5% | 15% | 30% | 5% | 3.3 |
| 1 | new, 3 times | own year group | 17.3 | 88% | 1% | 1% | 2% | 9% | 20% | 2% | 3.9 |
| 2 | old, 5% of mixed records | other year groups | 45.0 | 87% | 3% | 4% | 6% | 26% | 45% | 5% | 3.6 |
| 2 | new, 1.5 times | other year groups | 107.3 | 62% | 17% | 21% | 22% | 45% | 65% | 22% | 2.4 |
| 2 | new, 2 times | other year groups | 66.6 | 77% | 7% | 10% | 13% | 34% | 54% | 11% | 3.0 |
| 2 | new, 3 times | other year groups | 42.0 | 88% | 2% | 4% | 6% | 24% | 44% | 4% | 3.7 |
| 2 | old, 5% of mixed records | own year group | 44.0 | 88% | 2% | 4% | 7% | 26% | 45% | 5% | 3.6 |
| 2 | new, 1.5 times | own year group | 108.5 | 61% | 18% | 22% | 23% | 46% | 65% | 22% | 2.4 |
| 2 | new, 2 times | own year group | 68.1 | 76% | 7% | 10% | 13% | 35% | 55% | 11% | 2.9 |
| 2 | new, 3 times | own year group | 41.5 | 89% | 2% | 3% | 6% | 24% | 44% | 4% | 3.7 |
| 3 | old, 5% of mixed records | other year groups | 53.1 | 92% | 2% | 4% | 10% | 34% | 53% | 5% | 3.6 |
| 3 | new, 1.5 times | other year groups | 139.1 | 60% | 23% | 30% | 33% | 59% | 76% | 29% | 2.3 |
| 3 | new, 2 times | other year groups | 87.5 | 77% | 10% | 13% | 20% | 48% | 66% | 14% | 2.8 |
| 3 | new, 3 times | other year groups | 59.4 | 89% | 2% | 6% | 13% | 37% | 56% | 7% | 3.4 |
| 3 | old, 5% of mixed records | own year group | 52.0 | 91% | 2% | 4% | 10% | 34% | 52% | 5% | 3.6 |
| 3 | new, 1.5 times | own year group | 134.9 | 61% | 22% | 29% | 32% | 58% | 75% | 28% | 2.3 |
| 3 | new, 2 times | own year group | 86.0 | 78% | 9% | 13% | 20% | 47% | 66% | 14% | 2.9 |
| 3 | new, 3 times | own year group | 56.5 | 89% | 2% | 5% | 12% | 35% | 54% | 6% | 3.5 |
| 4 | old, 5% of mixed records | other year groups | 55.5 | 93% | 2% | 4% | 11% | 36% | 56% | 5% | 3.6 |
| 4 | new, 1.5 times | other year groups | 149.4 | 61% | 26% | 29% | 37% | 65% | 80% | 30% | 2.3 |
| 4 | new, 2 times | other year groups | 100.5 | 75% | 11% | 15% | 25% | 55% | 72% | 16% | 2.8 |
| 4 | new, 3 times | other year groups | 64.4 | 89% | 3% | 6% | 13% | 41% | 60% | 7% | 3.4 |
| 4 | old, 5% of mixed records | own year group | 55.0 | 93% | 1% | 4% | 10% | 36% | 56% | 5% | 3.7 |
| 4 | new, 1.5 times | own year group | 150.8 | 60% | 26% | 30% | 38% | 64% | 80% | 31% | 2.3 |
| 4 | new, 2 times | own year group | 99.8 | 75% | 11% | 16% | 25% | 54% | 71% | 16% | 2.8 |
| 4 | new, 3 times | own year group | 62.8 | 90% | 2% | 6% | 13% | 40% | 59% | 6% | 3.4 |

## Conditions: each pupil has their own mix of mistakes

| Homeworks in each subject | Limit | Set from | Claims for 300 pupils | True claims | No habit | Habit in one subject | Weak found | Medium found | Strong found | Mixed records with a claim | Comes back |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | old, 5% of mixed records | other year groups | 37.5 | 77% | 4% | 6% | 5% | 16% | 36% | 5% | 3.6 |
| 1 | new, 1.5 times | other year groups | 82.0 | 59% | 14% | 20% | 14% | 30% | 53% | 18% | 2.7 |
| 1 | new, 2 times | other year groups | 49.7 | 72% | 5% | 10% | 7% | 22% | 43% | 8% | 3.3 |
| 1 | new, 3 times | other year groups | 27.9 | 84% | 2% | 4% | 4% | 12% | 31% | 3% | 3.9 |
| 1 | old, 5% of mixed records | own year group | 36.0 | 78% | 3% | 6% | 5% | 16% | 35% | 5% | 3.6 |
| 1 | new, 1.5 times | own year group | 77.0 | 61% | 12% | 18% | 13% | 29% | 52% | 16% | 2.7 |
| 1 | new, 2 times | own year group | 44.0 | 75% | 4% | 8% | 7% | 20% | 39% | 7% | 3.3 |
| 1 | new, 3 times | own year group | 18.9 | 89% | 1% | 2% | 2% | 9% | 24% | 2% | 4.3 |
| 2 | old, 5% of mixed records | other year groups | 44.9 | 87% | 3% | 5% | 6% | 24% | 49% | 5% | 3.9 |
| 2 | new, 1.5 times | other year groups | 131.4 | 58% | 23% | 29% | 26% | 51% | 74% | 29% | 2.5 |
| 2 | new, 2 times | other year groups | 76.8 | 72% | 9% | 15% | 14% | 36% | 61% | 13% | 3.2 |
| 2 | new, 3 times | other year groups | 46.8 | 86% | 3% | 6% | 6% | 24% | 50% | 6% | 3.9 |
| 2 | old, 5% of mixed records | own year group | 44.9 | 87% | 3% | 5% | 6% | 24% | 48% | 5% | 3.9 |
| 2 | new, 1.5 times | own year group | 114.2 | 62% | 18% | 25% | 23% | 47% | 71% | 24% | 2.7 |
| 2 | new, 2 times | own year group | 67.2 | 76% | 7% | 12% | 11% | 32% | 58% | 11% | 3.3 |
| 2 | new, 3 times | own year group | 39.6 | 90% | 2% | 4% | 5% | 22% | 44% | 4% | 4.1 |
| 3 | old, 5% of mixed records | other year groups | 51.4 | 91% | 2% | 6% | 8% | 28% | 57% | 5% | 4.0 |
| 3 | new, 1.5 times | other year groups | 149.9 | 59% | 25% | 33% | 34% | 61% | 83% | 31% | 2.6 |
| 3 | new, 2 times | other year groups | 97.0 | 75% | 11% | 16% | 21% | 49% | 75% | 16% | 3.1 |
| 3 | new, 3 times | other year groups | 58.5 | 89% | 3% | 7% | 10% | 33% | 61% | 6% | 3.8 |
| 3 | old, 5% of mixed records | own year group | 51.6 | 91% | 2% | 6% | 8% | 29% | 57% | 5% | 4.0 |
| 3 | new, 1.5 times | own year group | 144.7 | 61% | 24% | 31% | 32% | 60% | 83% | 30% | 2.6 |
| 3 | new, 2 times | own year group | 88.6 | 77% | 9% | 15% | 19% | 46% | 72% | 14% | 3.2 |
| 3 | new, 3 times | own year group | 55.1 | 90% | 2% | 6% | 10% | 31% | 59% | 6% | 3.9 |
| 4 | old, 5% of mixed records | other year groups | 55.3 | 92% | 2% | 6% | 8% | 31% | 62% | 5% | 4.2 |
| 4 | new, 1.5 times | other year groups | 169.4 | 58% | 31% | 36% | 40% | 70% | 88% | 36% | 2.5 |
| 4 | new, 2 times | other year groups | 108.0 | 74% | 13% | 18% | 24% | 56% | 80% | 18% | 3.1 |
| 4 | new, 3 times | other year groups | 67.1 | 87% | 4% | 9% | 12% | 38% | 67% | 8% | 3.8 |
| 4 | old, 5% of mixed records | own year group | 53.8 | 92% | 2% | 5% | 8% | 30% | 60% | 5% | 4.2 |
| 4 | new, 1.5 times | own year group | 159.2 | 60% | 28% | 32% | 36% | 67% | 87% | 32% | 2.6 |
| 4 | new, 2 times | own year group | 97.0 | 78% | 10% | 16% | 22% | 52% | 77% | 15% | 3.3 |
| 4 | new, 3 times | own year group | 61.6 | 89% | 3% | 7% | 10% | 35% | 64% | 6% | 3.9 |

## Conditions: half as many habits

| Homeworks in each subject | Limit | Set from | Claims for 300 pupils | True claims | No habit | Habit in one subject | Weak found | Medium found | Strong found | Mixed records with a claim | Comes back |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | old, 5% of mixed records | other year groups | 28.9 | 61% | 4% | 7% | 9% | 20% | 43% | 5% | 2.8 |
| 1 | new, 1.5 times | other year groups | 43.5 | 49% | 8% | 12% | 11% | 25% | 50% | 9% | 2.4 |
| 1 | new, 2 times | other year groups | 23.4 | 67% | 3% | 6% | 7% | 17% | 39% | 4% | 3.1 |
| 1 | new, 3 times | other year groups | 13.4 | 85% | 1% | 3% | 4% | 10% | 32% | 2% | 4.0 |
| 1 | old, 5% of mixed records | own year group | 28.1 | 63% | 4% | 8% | 9% | 19% | 43% | 5% | 2.8 |
| 1 | new, 1.5 times | own year group | 38.2 | 51% | 7% | 11% | 11% | 22% | 46% | 8% | 2.4 |
| 1 | new, 2 times | own year group | 22.9 | 64% | 3% | 7% | 6% | 15% | 37% | 3% | 3.0 |
| 1 | new, 3 times | own year group | 8.6 | 86% | 0% | 2% | 2% | 6% | 21% | 1% | 4.0 |
| 2 | old, 5% of mixed records | other year groups | 34.0 | 74% | 3% | 7% | 13% | 31% | 56% | 5% | 3.1 |
| 2 | new, 1.5 times | other year groups | 64.0 | 51% | 12% | 17% | 21% | 42% | 68% | 14% | 2.3 |
| 2 | new, 2 times | other year groups | 38.0 | 70% | 4% | 8% | 15% | 34% | 58% | 6% | 2.9 |
| 2 | new, 3 times | other year groups | 26.1 | 82% | 2% | 4% | 8% | 27% | 51% | 3% | 3.5 |
| 2 | old, 5% of mixed records | own year group | 35.1 | 73% | 3% | 7% | 13% | 32% | 58% | 5% | 3.1 |
| 2 | new, 1.5 times | own year group | 61.2 | 52% | 11% | 15% | 19% | 41% | 66% | 12% | 2.4 |
| 2 | new, 2 times | own year group | 38.8 | 67% | 5% | 9% | 13% | 33% | 59% | 6% | 2.9 |
| 2 | new, 3 times | own year group | 24.6 | 82% | 2% | 4% | 7% | 25% | 49% | 2% | 3.5 |
| 3 | old, 5% of mixed records | other year groups | 42.6 | 77% | 4% | 8% | 17% | 43% | 71% | 5% | 3.0 |
| 3 | new, 1.5 times | other year groups | 82.8 | 51% | 15% | 19% | 30% | 59% | 79% | 18% | 2.2 |
| 3 | new, 2 times | other year groups | 55.0 | 67% | 7% | 12% | 23% | 50% | 75% | 9% | 2.7 |
| 3 | new, 3 times | other year groups | 39.0 | 80% | 3% | 7% | 15% | 41% | 69% | 4% | 3.1 |
| 3 | old, 5% of mixed records | own year group | 41.4 | 78% | 3% | 8% | 16% | 42% | 70% | 5% | 3.1 |
| 3 | new, 1.5 times | own year group | 79.9 | 52% | 15% | 18% | 30% | 58% | 78% | 17% | 2.2 |
| 3 | new, 2 times | own year group | 51.4 | 69% | 6% | 12% | 20% | 48% | 73% | 8% | 2.8 |
| 3 | new, 3 times | own year group | 35.5 | 82% | 2% | 7% | 13% | 38% | 66% | 3% | 3.3 |
| 4 | old, 5% of mixed records | other year groups | 43.1 | 82% | 3% | 7% | 20% | 47% | 74% | 5% | 3.2 |
| 4 | new, 1.5 times | other year groups | 92.7 | 51% | 17% | 22% | 39% | 65% | 84% | 20% | 2.2 |
| 4 | new, 2 times | other year groups | 61.1 | 67% | 8% | 12% | 27% | 58% | 80% | 10% | 2.7 |
| 4 | new, 3 times | other year groups | 41.8 | 83% | 3% | 7% | 19% | 46% | 73% | 5% | 3.3 |
| 4 | old, 5% of mixed records | own year group | 41.8 | 83% | 3% | 7% | 18% | 47% | 73% | 5% | 3.3 |
| 4 | new, 1.5 times | own year group | 94.7 | 50% | 18% | 22% | 39% | 66% | 83% | 20% | 2.1 |
| 4 | new, 2 times | own year group | 58.4 | 68% | 7% | 12% | 26% | 56% | 78% | 9% | 2.7 |
| 4 | new, 3 times | own year group | 37.4 | 86% | 2% | 7% | 16% | 42% | 71% | 4% | 3.4 |

## Conditions: no habits at all

| Homeworks in each subject | Limit | Set from | Claims for 300 pupils | True claims | No habit | Habit in one subject | Weak found | Medium found | Strong found | Mixed records with a claim | Comes back |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | old, 5% of mixed records | other year groups | 17.4 | 0% | 6% | 0% | 0% | 0% | 0% | 5% | 1.2 |
| 1 | new, 1.5 times | other year groups | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 1 | new, 2 times | other year groups | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 1 | new, 3 times | other year groups | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 1 | old, 5% of mixed records | own year group | 16.7 | 0% | 5% | 0% | 0% | 0% | 0% | 5% | 1.3 |
| 1 | new, 1.5 times | own year group | 6.8 | 0% | 2% | 0% | 0% | 0% | 0% | 1% | 1.3 |
| 1 | new, 2 times | own year group | 2.1 | 0% | 1% | 0% | 0% | 0% | 0% | 0% | 1.2 |
| 1 | new, 3 times | own year group | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 2 | old, 5% of mixed records | other year groups | 16.5 | 0% | 5% | 0% | 0% | 0% | 0% | 5% | 1.2 |
| 2 | new, 1.5 times | other year groups | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 2 | new, 2 times | other year groups | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 2 | new, 3 times | other year groups | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 2 | old, 5% of mixed records | own year group | 16.3 | 0% | 5% | 0% | 0% | 0% | 0% | 5% | 1.2 |
| 2 | new, 1.5 times | own year group | 3.2 | 0% | 1% | 0% | 0% | 0% | 0% | 1% | 1.2 |
| 2 | new, 2 times | own year group | 0.3 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.9 |
| 2 | new, 3 times | own year group | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 3 | old, 5% of mixed records | other year groups | 16.8 | 0% | 6% | 0% | 0% | 0% | 0% | 5% | 1.2 |
| 3 | new, 1.5 times | other year groups | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 3 | new, 2 times | other year groups | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 3 | new, 3 times | other year groups | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 3 | old, 5% of mixed records | own year group | 15.9 | 0% | 5% | 0% | 0% | 0% | 0% | 5% | 1.2 |
| 3 | new, 1.5 times | own year group | 0.5 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.9 |
| 3 | new, 2 times | own year group | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 3 | new, 3 times | own year group | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 4 | old, 5% of mixed records | other year groups | 16.1 | 0% | 5% | 0% | 0% | 0% | 0% | 5% | 1.2 |
| 4 | new, 1.5 times | other year groups | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 4 | new, 2 times | other year groups | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 4 | new, 3 times | other year groups | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 4 | old, 5% of mixed records | own year group | 15.8 | 0% | 5% | 0% | 0% | 0% | 0% | 5% | 1.2 |
| 4 | new, 1.5 times | own year group | 1.9 | 0% | 1% | 0% | 0% | 0% | 0% | 0% | 1.1 |
| 4 | new, 2 times | own year group | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |
| 4 | new, 3 times | own year group | 0.0 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0 |

## The class that Claude marked

| Limit | Value | Pupils with a claim | Mixed pairs with a claim |
|---|---|---|---|
| in the app now | 1.75 | p02 (slip), p04 (blank), p23 (blank) | 36 of 756 |
| new, 1.5 times, from year groups | 0.84 | p02 (slip), p04 (blank), p20 (slip), p23 (blank), p29 (slip) | 125 of 756 |
| new, 2 times, from year groups | 1.33 | p02 (slip), p04 (blank), p23 (blank) | 53 of 756 |
| new, 3 times, from year groups | 1.93 | p02 (slip), p04 (blank), p23 (blank) | 34 of 756 |
| new, 1.5 times, from this class | no limit is good enough | none | 0 of 756 |
| new, 2 times, from this class | no limit is good enough | none | 0 of 756 |
| new, 3 times, from this class | no limit is good enough | none | 0 of 756 |
