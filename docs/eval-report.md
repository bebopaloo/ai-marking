# Evaluation report

**Limit:** The answer key comes from planned mistakes in synthetic work. So these figures do not prove accuracy on real pupils' work.

Model: claude-sonnet-5-6. Answers: 300. Answers with a planned smudge: 2. "Final" means the suggested marks before the teacher decides anything.

## Agreement with the answer key

| Measure | Run 1 | Run 2 | Final |
|---|---|---|---|
| Mark, exact | 99.0% (297/300) | 99.3% (298/300) | 99.0% (297/300) |
| Mark, exact or accepted | 99.0% (297/300) | 99.3% (298/300) | 99.0% (297/300) |
| Mean difference in total marks per pupil | 0.03 | 0.07 | 0.03 |
| Theme, where a mistake is planned | 94.9% (112/118) | 94.9% (112/118) | 94.9% (112/118) |
| Line where the mistake starts | 97.1% (101/104) | 100.0% (104/104) | 97.1% (101/104) |
| Answers read exactly | 98.3% (295/300) | 98.3% (295/300) | 98.3% (295/300) |
| Lines read exactly | 99.4% (792/797) | 99.4% (792/797) | 99.4% (792/797) |
| Suspected answer leaks | 0 | 0 | 0 |

## Marks by question

Each cell: exact, exact or accepted, mean difference.

| Question | Run 1 | Run 2 | Final |
|---|---|---|---|
| q1 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q2 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q3 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q4 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q5 | 97%, 97%, 0.03 | 97%, 97%, 0.03 | 97%, 97%, 0.03 |
| q6 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q7 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q8 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q9 | 97%, 97%, 0.03 | 97%, 97%, 0.03 | 97%, 97%, 0.03 |
| q10 | 97%, 97%, 0.03 | 100%, 100%, 0.00 | 97%, 97%, 0.03 |

## Agreement between the runs

| Runs | Marks | Theme | Error line | Reading |
|---|---|---|---|---|
| Run 1 and Run 2 | 99.7% (299/300) | 99.3% (298/300) | 99.0% (297/300) | 99.7% (299/300) |

## Flags and the teacher's workload

- Planned flags caught: 66.7% (4/6)
- Planned flags caught for the planned reason: 66.7% (4/6)
- Extra flags: 4
- Workload (flagged and sample): 3.7% (11/300). The app adds 2 more if the teacher changes a sample mark.
- Wrong suggested marks: 3. Not in the flags or the sample: 0

### Planned and extra flags

| Pupil | Question | Planned | Raised |
|---|---|---|---|
| p03 | q9 | runs_disagree | - |
| p04 | q7 | unreadable | unreadable |
| p06 | q10 | method_not_in_scheme | method_not_in_scheme |
| p08 | q3 | runs_disagree | - |
| p16 | q5 | method_not_in_scheme | method_not_in_scheme |
| p21 | q4 | unreadable | unreadable |
| p08 | q2 | - | unreadable |
| p08 | q5 | - | unreadable |
| p08 | q9 | - | unreadable |
| p08 | q10 | - | runs_disagree |

### Wrong marks that the teacher does not check

None.

## Suspected answer leaks

A code rule finds these. A person must read each one.

None.

## Learning patterns

### p01

Planned (q1, q3, q4, q10): Sign errors appear in number and in algebra. The methods are correct, so the topic is not the problem.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | Signs go wrong when multiplying with negatives and when moving terms across the equals sign. | q1, q3, q4, q10 | q1, q10, q3, q4 | 100% |
| Run 2 | Signs go wrong when multiplying by a negative, expanding a bracket or moving terms across the equals sign. | q1, q3, q4, q10 | q1, q10, q3, q4 | 100% |
| Final | Signs go wrong when multiplying with negatives and when moving terms across the equals sign. | q1, q3, q4, q10 | q1, q10, q3, q4 | 100% |

### p02

Planned (q2, q4, q5, q6): Correct methods with small arithmetic slips. Every lost mark comes from a calculation, not from the method.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | The method is right but one calculation or recall goes wrong. | q2, q4, q5, q6 | q2, q4, q5, q6 | 100% |
| Run 2 | The method is right but a single calculation or times table fact slips near the end. | q2, q4, q5, q6 | q2, q4, q5, q6 | 100% |
| Final | The method is right but one calculation or recall goes wrong. | q2, q4, q5, q6 | q2, q4, q5, q6 | 100% |

### p03

Planned (q2, q3, q4, q5, q7, q8, q9): Correct answers with little or no working. A wrong answer in a test would get no method marks.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | Many answers give only the result, with no working. | q2, q3, q4, q5, q7, q8, q9 | q2, q3, q4, q5, q7, q8, q9 | 100% |
| Run 2 | Gives correct final answers with no working shown. | q2, q3, q4, q5, q7, q8, q9 | q2, q3, q4, q5, q7, q8, q9 | 100% |
| Final | Many answers give only the result, with no working. | q2, q3, q4, q5, q7, q8, q9 | q2, q3, q4, q5, q7, q8, q9 | 100% |

### p04

Planned (q9, q10): Starts well, then leaves the last long questions blank. The earlier algebra shows that the skills are there.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | - |  |  | 0% |
| Run 2 | - |  |  | 0% |
| Final | - |  |  | 0% |

### p05

Planned (q5, q6, q9): Uses adding or simple dividing where a problem needs scaling or a different rule.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | - |  |  | 0% |
| Run 2 | - |  |  | 0% |
| Final | - |  |  | 0% |

### p06

Planned (q10): Finds valid methods that the mark scheme does not list. Look at the reasoning before the format.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | - |  |  | 0% |
| Run 2 | - |  |  | 0% |
| Final | - |  |  | 0% |

Pupils with a pattern that was not planned:

- Run 1: p14, p20, p24, p26, p29, p30
- Run 2: p14, p20, p24, p26, p29, p30
- Final: p14, p20, p24, p26, p29, p30

## Every disagreement

| Pupil | Question | Planned mark | Run 1 mark | Run 2 mark | Final mark | Differs | Planned theme @ line | Run 1 theme @ line | Run 2 theme @ line | Final theme @ line | Teacher check | Pupil's lines | Lines read differently |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| p04 | q7 | 2 | 2 | 2 | 2 | reading | - @ - | - @ - | - @ - | - @ - | unreadable | 15% of 80 = 12 / 80 − 12 = 68 / £68 | Run 1: 15% of 80 = 1[?] / 80 − 12 = 68 / £68; Run 2: 15% of 80 = 1[?] / 80 − 12 = 68 / £68; Final: 15% of 80 = 1[?] / 80 − 12 = 68 / £68 |
| p05 | q6 | 0 | 0 | 0 | 0 | error line | additive @ 2 | additive @ 1 | additive @ 2 | additive @ 1 | - | 4 + 6 = 10 / 300 + 6 = 306 g | - |
| p07 | q10 | 0 | 0 | 0 | 0 | theme | other @ 1 | additive @ 1 | additive @ 1 | additive @ 1 | - | 3 + 2 = 5 / 5 + 1.5 = 6.5 / 6.5 miles | - |
| p08 | q2 | 0 | 0 | 0 | 0 | reading | stopped_early @ 2 | stopped_early @ 2 | stopped_early @ 2 | stopped_early @ 2 | unreadable | 84 = 4 × 21 / 4 × 21 | Run 1: 84 = 4 × 21 / 4 [?] [?]; Run 2: 84 = 4 × 21 / 4 [?]; Final: 84 = 4 × 21 / 4 [?] [?] |
| p08 | q5 | 2 | 1 | 1 | 1 | marks, reading | - @ - | - @ - | - @ - | - @ - | unreadable | 5 parts / 1 part = £12 / £24, £36 | Run 1: 5 parts / 1 part = £12 / £[?]4, £36; Run 2: 5 parts / 1 part = £12 / £[?]4, £36; Final: 5 parts / 1 part = £12 / £[?]4, £36 |
| p08 | q9 | 3 | 2 | 2 | 2 | marks, reading | - @ - | - @ - | - @ - | - @ - | unreadable | 6² + 8² = 36 + 64 / = 100 / √100 = 10 cm | Run 1: 6² + 8² = 36 + 64 / = 100 / √100 = [?] cm; Run 2: 6² + 8² = 36 + 64 / = 100 / √100 = [?] cm; Final: 6² + 8² = 36 + 64 / = 100 / √100 = [?] cm |
| p08 | q10 | 0 | 1 | 0 | 1 | marks, runs | unlike_terms @ 1 | unlike_terms @ 1 | unlike_terms @ 1 | unlike_terms @ 1 | runs_disagree | 5m = 6.5m / m = 1.5 | - |
| p09 | q3 | 0 | 0 | 0 | 0 | theme | other @ 1 | slip @ 1 | other @ 1 | slip @ 1 | - | 3x − 4 + 2x / 5x − 4 | - |
| p13 | q10 | 0 | 0 | 0 | 0 | theme | other @ 1 | additive @ 1 | additive @ 1 | additive @ 1 | - | 3 + 2 = 5 / 5 + 1.5 = 6.5 / 6.5 miles | - |
| p16 | q2 | 0 | 0 | 0 | 0 | theme | other @ 1 | additive @ 1 | additive @ 1 | additive @ 1 | sample | 84 = 80 + 4 / 80, 4 | - |
| p16 | q6 | 0 | 0 | 0 | 0 | error line | additive @ 2 | additive @ 1 | additive @ 2 | additive @ 1 | - | 4 + 6 = 10 / 300 + 6 = 306 g | - |
| p17 | q6 | 0 | 0 | 0 | 0 | error line | additive @ 2 | additive @ 1 | additive @ 2 | additive @ 1 | - | 4 + 6 = 10 / 300 + 6 = 306 g | - |
| p20 | q3 | 1 | 1 | 1 | 1 | theme | sign @ 2 | slip @ 2 | slip @ 2 | slip @ 2 | - | 3x − 12 + 2x / x − 12 | - |
| p21 | q4 | 3 | 3 | 3 | 3 | reading | - @ - | - @ - | - @ - | - @ - | unreadable | 5x + 3 = 2x + 18 / 3x + 3 = 18 / 3x = 15 / x = 5 | Run 1: 5x + 3 = 2x + 18 / 3x + 3 = 18 / 3x = 1[?] / x = 5; Run 2: 5x + 3 = 2x + 18 / 3x + 3 = 18 / 3x = 1[?] / x = 5; Final: 5x + 3 = 2x + 18 / 3x + 3 = 18 / 3x = 1[?] / x = 5 |
| p25 | q10 | 0 | 0 | 0 | 0 | theme | other @ 1 | other @ 1 | additive @ 1 | other @ 1 | - | 3 + 2 = 5 / 5 + 1.5 = 6.5 / 6.5 miles | - |
| p27 | q2 | 0 | 0 | 0 | 0 | theme | other @ 1 | additive @ 1 | additive @ 1 | additive @ 1 | - | 84 = 80 + 4 / 80, 4 | - |

