# Evaluation report

**Limit:** The answer key comes from planned mistakes in synthetic work. So these figures do not prove accuracy on real pupils' work.

Model: claude-sonnet-5-6. Answers: 300. Answers with a planned smudge: 2. "Final" means the suggested marks before the teacher decides anything.

## Agreement with the answer key

| Measure | Run 1 | Run 2 | Final |
|---|---|---|---|
| Mark, exact | 100.0% (300/300) | 100.0% (300/300) | 100.0% (300/300) |
| Mark, exact or accepted | 100.0% (300/300) | 100.0% (300/300) | 100.0% (300/300) |
| Mean difference in total marks per pupil | 0.00 | 0.00 | 0.00 |
| Theme, where a mistake is planned | 96.6% (114/118) | 95.8% (113/118) | 96.6% (114/118) |
| Line where the mistake starts | 97.1% (101/104) | 99.0% (103/104) | 97.1% (101/104) |
| Answers read exactly | 99.3% (298/300) | 99.3% (298/300) | 99.3% (298/300) |
| Lines read exactly | 99.7% (795/797) | 99.7% (795/797) | 99.7% (795/797) |
| Suspected answer leaks | 0 | 0 | 0 |

## Marks by question

Each cell: exact, exact or accepted, mean difference.

| Question | Run 1 | Run 2 | Final |
|---|---|---|---|
| q1 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q2 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q3 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q4 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q5 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q6 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q7 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q8 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q9 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q10 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |

## Agreement between the runs

| Runs | Marks | Theme | Error line | Reading |
|---|---|---|---|---|
| Run 1 and Run 2 | 100.0% (300/300) | 99.0% (297/300) | 98.7% (296/300) | 100.0% (300/300) |

## Flags and the teacher's workload

- Planned flags caught: 66.7% (4/6)
- Planned flags caught for the planned reason: 66.7% (4/6)
- Extra flags: 0
- Workload (flagged and sample): 2.3% (7/300). The app adds 2 more if the teacher changes a sample mark.
- Wrong suggested marks: 0. Not in the flags or the sample: 0

### Planned and extra flags

| Pupil | Question | Planned | Raised |
|---|---|---|---|
| p03 | q9 | runs_disagree | - |
| p04 | q7 | unreadable | unreadable |
| p06 | q10 | method_not_in_scheme | method_not_in_scheme |
| p08 | q3 | runs_disagree | - |
| p16 | q5 | method_not_in_scheme | method_not_in_scheme |
| p21 | q4 | unreadable | unreadable |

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
| Run 2 | Sign errors: when multiplying by or with a negative number, and when moving terms across an equation. | q1, q3, q4, q10 | q1, q10, q3, q4 | 100% |
| Final | Signs go wrong when multiplying with negatives and when moving terms across the equals sign. | q1, q3, q4, q10 | q1, q10, q3, q4 | 100% |

### p02

Planned (q2, q4, q5, q6): Correct methods with small arithmetic slips. Every lost mark comes from a calculation, not from the method.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | The methods are right, but a single calculation or recall goes wrong. | q2, q4, q5, q6 | q2, q4, q5, q6 | 100% |
| Run 2 | The methods are right, but one calculation or recall step is wrong. | q2, q4, q5, q6 | q2, q4, q5, q6 | 100% |
| Final | The methods are right, but a single calculation or recall goes wrong. | q2, q4, q5, q6 | q2, q4, q5, q6 | 100% |

### p03

Planned (q2, q3, q4, q5, q7, q8, q9): Correct answers with little or no working. A wrong answer in a test would get no method marks.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | Answers are correct but are often written with no working. | q2, q3, q4, q5, q7, q8, q9 | q2, q3, q4, q5, q7, q8, q9 | 100% |
| Run 2 | Gives correct final answers with no working shown. | q2, q3, q4, q5, q7, q8, q9 | q2, q3, q4, q5, q7, q8, q9 | 100% |
| Final | Answers are correct but are often written with no working. | q2, q3, q4, q5, q7, q8, q9 | q2, q3, q4, q5, q7, q8, q9 | 100% |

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
| p05 | q6 | 0 | 0 | 0 | 0 | error line | additive @ 2 | additive @ 2 | additive @ 1 | additive @ 2 | - | 4 + 6 = 10 / 300 + 6 = 306 g | - |
| p07 | q10 | 0 | 0 | 0 | 0 | theme | other @ 1 | additive @ 1 | other @ 1 | additive @ 1 | - | 3 + 2 = 5 / 5 + 1.5 = 6.5 / 6.5 miles | - |
| p12 | q7 | 1 | 1 | 1 | 1 | theme | other @ 2 | other @ 2 | sign @ 2 | other @ 2 | - | 15% of 80 = 12 / 80 + 12 = 92 / £92 | - |
| p13 | q7 | 1 | 1 | 1 | 1 | theme | other @ 2 | other @ 2 | sign @ 2 | other @ 2 | - | 15% of 80 = 12 / 80 + 12 = 92 / £92 | - |
| p13 | q10 | 0 | 0 | 0 | 0 | theme | other @ 1 | additive @ 1 | additive @ 1 | additive @ 1 | - | 3 + 2 = 5 / 5 + 1.5 = 6.5 / 6.5 miles | - |
| p16 | q2 | 0 | 0 | 0 | 0 | theme | other @ 1 | additive @ 1 | additive @ 1 | additive @ 1 | - | 84 = 80 + 4 / 80, 4 | - |
| p16 | q6 | 0 | 0 | 0 | 0 | error line | additive @ 2 | additive @ 1 | additive @ 2 | additive @ 1 | - | 4 + 6 = 10 / 300 + 6 = 306 g | - |
| p17 | q6 | 0 | 0 | 0 | 0 | error line | additive @ 2 | additive @ 1 | additive @ 2 | additive @ 1 | - | 4 + 6 = 10 / 300 + 6 = 306 g | - |
| p21 | q4 | 3 | 3 | 3 | 3 | reading | - @ - | - @ - | - @ - | - @ - | unreadable | 5x + 3 = 2x + 18 / 3x + 3 = 18 / 3x = 15 / x = 5 | Run 1: 5x + 3 = 2x + 18 / 3x + 3 = 18 / 3x = 1[?] / x = 5; Run 2: 5x + 3 = 2x + 18 / 3x + 3 = 18 / 3x = 1[?] / x = 5; Final: 5x + 3 = 2x + 18 / 3x + 3 = 18 / 3x = 1[?] / x = 5 |
| p24 | q6 | 0 | 0 | 0 | 0 | error line | additive @ 2 | additive @ 1 | additive @ 2 | additive @ 1 | - | 4 + 6 = 10 / 300 + 6 = 306 g | - |
| p27 | q2 | 0 | 0 | 0 | 0 | theme | other @ 1 | additive @ 1 | additive @ 1 | additive @ 1 | - | 84 = 80 + 4 / 80, 4 | - |

