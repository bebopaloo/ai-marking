# Evaluation report

**Limit:** The answer key comes from planned mistakes in synthetic work. So these figures do not prove accuracy on real pupils' work.

Model: claude-sonnet-5-6. Answers: 261. Answers with a planned smudge: 2. Papers handed back, and not measured here: p13. "Final" means the suggested marks before the teacher decides anything.

## Agreement with the answer key

| Measure | Run 1 | Run 2 | Final |
|---|---|---|---|
| Mark, exact | 99.2% (259/261) | 99.2% (259/261) | 99.2% (259/261) |
| Mark, exact or accepted | 99.2% (259/261) | 99.2% (259/261) | 99.2% (259/261) |
| Mean difference in total marks per pupil | 0.07 | 0.07 | 0.07 |
| Theme, where a mistake is planned | 77.0% (87/113) | 80.5% (91/113) | 77.0% (87/113) |
| Line where the mistake starts | 94.2% (49/52) | 92.3% (48/52) | 94.2% (49/52) |
| Answers read exactly | 96.9% (253/261) | 97.3% (254/261) | 96.9% (253/261) |
| Lines read exactly | 98.6% (556/564) | 98.8% (557/564) | 98.6% (556/564) |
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
| q7 | 97%, 97%, 0.03 | 97%, 97%, 0.03 | 97%, 97%, 0.03 |
| q8 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |
| q9 | 100%, 100%, 0.00 | 100%, 100%, 0.00 | 100%, 100%, 0.00 |

## Agreement between the runs

| Runs | Marks | Theme | Error line | Reading |
|---|---|---|---|---|
| Run 1 and Run 2 | 100.0% (261/261) | 96.2% (251/261) | 96.9% (253/261) | 98.9% (258/261) |

## The long written answer (29 answers)

| Measure | Run 1 | Run 2 | Runs agree |
|---|---|---|---|
| Mark, exact | 100.0% (29/29) | 100.0% (29/29) | 100.0% (29/29) |
| Mark, exact or accepted | 100.0% (29/29) | 100.0% (29/29) |  |
| Mark, within one | 100.0% (29/29) | 100.0% (29/29) |  |
| Scheme points right | 100.0% (174/174) | 100.0% (174/174) | 100.0% (174/174) |
| Mean difference (more than 0: too generous) | +0.00 | +0.00 |  |

Each cell: points given that the key does not give, and points missed.

| Scheme point | Run 1 | Run 2 |
|---|---|---|
| E1 | 0 extra, 0 missed | 0 extra, 0 missed |
| E2 | 0 extra, 0 missed | 0 extra, 0 missed |
| E3 | 0 extra, 0 missed | 0 extra, 0 missed |
| E4 | 0 extra, 0 missed | 0 extra, 0 missed |
| E5 | 0 extra, 0 missed | 0 extra, 0 missed |
| E6 | 0 extra, 0 missed | 0 extra, 0 missed |

Wrong marks with no flag: none. The rule, fixed before the runs: more than one means that the teacher checks all. The flags stay as they are.

## Flags and the teacher's workload

- Planned flags caught: 75.0% (3/4)
- Planned flags caught for the planned reason: 75.0% (3/4)
- Extra flags: 0
- Workload (flagged and sample): 2.3% (6/261). The app adds 2 more if the teacher changes a sample mark.
- Wrong suggested marks: 2. Not in the flags or the sample: 0

### Planned and extra flags

| Pupil | Question | Planned | Raised |
|---|---|---|---|
| p04 | q7 | unreadable | unreadable |
| p06 | q4 | method_not_in_scheme | method_not_in_scheme |
| p08 | q1 | runs_disagree | - |
| p21 | q5 | unreadable | unreadable |

### Wrong marks that the teacher does not check

None.

## Suspected answer leaks

A code rule finds these. A person must read each one.

None.

## Learning patterns

### p01

Planned (q5, q8): The direction or the sign is lost. The methods are correct.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | - |  |  | 0% |
| Run 2 | - |  |  | 0% |
| Final | - |  |  | 0% |

### p02

Planned (q5, q7, q8): Correct methods with small arithmetic slips in the calculations.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | The method is right but the arithmetic result is wrong in three calculations (subtraction, division, subtraction). | q5, q7, q8 | q5, q7, q8 | 100% |
| Run 2 | The method is correct but the arithmetic goes wrong in three calculation questions. | q5, q7, q8 | q5, q7, q8 | 100% |
| Final | The method is right but the arithmetic result is wrong in three calculations (subtraction, division, subtraction). | q5, q7, q8 | q5, q7, q8 | 100% |

### p03

Planned (q1, q2, q6, q9): Gives correct facts without a reason or a function.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | Explanations often give what happens or the first part only, and leave out the reason or the second idea. | q1, q2, q6, q9 | q1, q2, q6, q9 | 100% |
| Run 2 | Explanation questions get a statement of what happens without the reason or mechanism. | q2, q6, q9 | q2, q6, q9 | 75% |
| Final | Explanations often give what happens or the first part only, and leave out the reason or the second idea. | q1, q2, q6, q9 | q1, q2, q6, q9 | 100% |

### p04

Planned (q8, q9): Starts well, then leaves the last long questions blank.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | - |  |  | 0% |
| Run 2 | - |  |  | 0% |
| Final | - |  |  | 0% |

### p05

Planned (q5, q7, q8): Adds or subtracts where the problem needs another method.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | In three calculations, the values are combined with the wrong operation: masses added, speed found by subtracting, and opposing forces added. | q5, q7, q8 | q5, q7, q8 | 100% |
| Run 2 | In calculations, values are added or subtracted in a way that does not match how the quantities are related. | q5, q7, q8 | q5, q7, q8 | 100% |
| Final | In three calculations, the values are combined with the wrong operation: masses added, speed found by subtracting, and opposing forces added. | q5, q7, q8 | q5, q7, q8 | 100% |

### p06

Planned (q4): Uses a valid method that the mark scheme does not list.

| System | Marker's pattern | Evidence | Shared | Overlap |
|---|---|---|---|---|
| Run 1 | - |  |  | 0% |
| Run 2 | - |  |  | 0% |
| Final | - |  |  | 0% |

Pupils with a pattern that was not planned:

- Run 1: p08, p14, p18, p20, p22, p23, p25, p27, p29
- Run 2: p08, p14, p20, p22, p23, p25, p27, p29
- Final: p08, p14, p18, p20, p22, p23, p25, p27, p29

## Every disagreement

| Pupil | Question | Planned mark | Run 1 mark | Run 2 mark | Final mark | Differs | Planned theme @ line | Run 1 theme @ line | Run 2 theme @ line | Final theme @ line | Teacher check | Pupil's lines | Lines read differently |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| p01 | q8 | 2 | 2 | 2 | 2 | theme | sign @ 1 | idea @ 1 | idea @ 1 | idea @ 1 | - | 500 − 300 = 200 N backwards / The car speeds up | - |
| p03 | q1 | 1 | 1 | 1 | 1 | theme | missing_idea @ - | stopped_early @ 1 | stopped_early @ 1 | stopped_early @ 1 | - | Cell wall | - |
| p03 | q6 | 1 | 1 | 1 | 1 | theme | no_reason @ - | missing_idea @ - | missing_idea @ - | missing_idea @ - | - | The particles go into the air | - |
| p04 | q7 | 3 | 2 | 2 | 2 | marks, reading | - @ - | - @ - | - @ - | - @ - | unreadable | 240 ÷ 20 / = 12 m/s | Run 1: 240 ÷ 20 / = 1[?] m/s; Run 2: 240 ÷ 20 / = 1[?] m/s; Final: 240 ÷ 20 / = 1[?] m/s |
| p05 | q5 | 0 | 0 | 0 | 0 | theme | additive @ 1 | idea @ 1 | additive @ 1 | idea @ 1 | - | 2.4 + 4.0 = 6.4 g | - |
| p05 | q7 | 1 | 1 | 1 | 1 | theme | additive @ 1 | formula @ 1 | formula @ 1 | formula @ 1 | - | 240 − 20 = 220 / 220 m/s | - |
| p05 | q8 | 2 | 2 | 2 | 2 | theme | additive @ 1 | idea @ 1 | additive @ 1 | idea @ 1 | - | 500 + 300 = 800 N forwards / The car speeds up | - |
| p07 | q5 | 1 | 1 | 1 | 1 | reading | sign @ 1 | sign @ 1 | sign @ 1 | sign @ 1 | - | 2.4 − 4.0 = −1.6 g | Run 2: 2.4 − 4.0 > −1.6 g |
| p08 | q1 | 2 (accepts 1) | 2 | 2 | 2 | reading | - @ - | - @ - | - @ - | - @ - | - | Cell wall. It protects the cell | Run 1: Cell wall It protects the cell; Final: Cell wall It protects the cell |
| p08 | q6 | 1 | 1 | 1 | 1 | theme | missing_idea @ - | stopped_early @ 2 | missing_idea @ - | stopped_early @ 2 | - | The particles move faster because / they are warmer | - |
| p08 | q9 | 3 | 3 | 3 | 3 | reading | idea @ 1 | idea @ 1 | idea @ 1 | idea @ 1 | - | Respiration is when you breathe in and out. Her / respiration goes up because her muscles need / more energy. She gets more oxygen in her lungs / when she breathes faster. Her heart goes / faster to push the oxygen in the blood to her / muscles faster. | Run 1: Respiration is when you breathe in and out. Her / respiration goes up because her muscles need / more energy. She gets more oxygen to her lungs / when she breathes faster. Her heart goes / faster to push the oxygen in the blood to her / muscles faster.; Run 2: Respiration is when you breathe in and out. Her / respiration goes up because her muscles need / more energy. She gets more oxygen to her lungs / when she breathes faster. Her heart goes / faster to push the oxygen in the blood to her / muscles faster.; Final: Respiration is when you breathe in and out. Her / respiration goes up because her muscles need / more energy. She gets more oxygen to her lungs / when she breathes faster. Her heart goes / faster to push the oxygen in the blood to her / muscles faster. |
| p11 | q8 | 2 | 2 | 2 | 2 | theme | sign @ 1 | idea @ 1 | idea @ 1 | idea @ 1 | - | 500 − 300 = 200 N backwards / The car speeds up | - |
| p14 | q1 | 1 | 1 | 1 | 1 | theme, reading | missing_idea @ - | stopped_early @ 1 | stopped_early @ 1 | stopped_early @ 1 | - | chloroplasts | Run 1: chlaroplasts; Final: chlaroplasts |
| p14 | q8 | 2 | 2 | 2 | 2 | theme | missing_idea @ - | stopped_early @ 1 | stopped_early @ 1 | stopped_early @ 1 | - | 200 N forwards | - |
| p14 | q9 | 0 | 0 | 0 | 0 | theme, error line | idea @ 1 | missing_idea @ - | missing_idea @ - | missing_idea @ - | - | She is nervous at the start of the race. / When you are nervous your heart goes / faster and you breathe faster. | - |
| p17 | q1 | 2 | 2 | 2 | 2 | reading | - @ - | - @ - | - @ - | - @ - | - | Large vacuole, it is full of cell sap / and keeps the cell firm | Run 1: Large vacuole. it is full of cell sap / and keeps the cell firm; Run 2: Large vacuole. it is full of cell sap / and keeps the cell firm; Final: Large vacuole. it is full of cell sap / and keeps the cell firm |
| p18 | q1 | 1 | 1 | 1 | 1 | theme | missing_idea @ - | stopped_early @ 1 | stopped_early @ 1 | stopped_early @ 1 | - | chloroplasts | - |
| p18 | q8 | 2 | 2 | 2 | 2 | theme | missing_idea @ - | stopped_early @ 1 | stopped_early @ 1 | stopped_early @ 1 | - | 200 N forwards | - |
| p19 | q1 | 2 | 2 | 2 | 2 | reading | - @ - | - @ - | - @ - | - @ - | - | The cell wall. It makes the cell strong | Run 1: The cell wall It makes the cell strong; Run 2: The cell wall It makes the cell strong; Final: The cell wall It makes the cell strong |
| p19 | q6 | 1 | 1 | 1 | 1 | theme | no_reason @ - | missing_idea @ - | missing_idea @ - | missing_idea @ - | - | The particles go into the air | - |
| p19 | q9 | 2 | 2 | 2 | 2 | error line | idea @ 2 | idea @ 3 | idea @ 3 | idea @ 3 | - | Her muscles are working hard. She breathes faster / to get more oxygen into her lungs. Her heart beats / faster because it is making new blood for her. | - |
| p20 | q8 | 2 | 2 | 2 | 2 | reading | idea @ 2 | idea @ 2 | idea @ 2 | idea @ 2 | - | 500 − 300 = 200 N forwards / The car stays at the same speed | Run 1: 500 - 300 < 200 N forwards / The car stays at the same speed; Run 2: 500 - 300 < 200 N forwards / The car stays at the same speed; Final: 500 - 300 < 200 N forwards / The car stays at the same speed |
| p21 | q5 | 2 | 1 | 1 | 1 | marks, reading | - @ - | - @ - | - @ - | - @ - | unreadable | 4.0 − 2.4 = 1.6 g | Run 1: 4.0 − 2.4 = 1.[?] g; Run 2: 4.0 − 2.4 = 1.[?] g; Final: 4.0 − 2.4 = 1.[?] g |
| p21 | q6 | 1 | 1 | 1 | 1 | theme | missing_idea @ - | missing_idea @ - | stopped_early @ 2 | missing_idea @ - | sample | The particles move faster because / they are warmer | - |
| p22 | q1 | 1 | 1 | 1 | 1 | theme | missing_idea @ - | stopped_early @ 1 | stopped_early @ 1 | stopped_early @ 1 | - | Cell wall | - |
| p22 | q6 | 1 | 1 | 1 | 1 | theme | no_reason @ - | missing_idea @ - | missing_idea @ - | missing_idea @ - | - | The particles go into the air | - |
| p23 | q1 | 1 | 1 | 1 | 1 | theme | missing_idea @ - | stopped_early @ 1 | stopped_early @ 1 | stopped_early @ 1 | sample | Cell wall | - |
| p23 | q6 | 1 (accepts 0) | 1 | 1 | 1 | theme | no_reason @ - | missing_idea @ - | missing_idea @ - | missing_idea @ - | - | They turn into a gas | - |
| p23 | q9 | 1 | 1 | 1 | 1 | error line | idea @ 2 | idea @ 2 | idea @ 3 | idea @ 2 | - | Her heart beats faster to pump more blood with / oxygen to her legs. Her breathing goes up / because her heart is pushing on her lungs. | - |
| p24 | q3 | 1 | 1 | 1 | 1 | theme, error line | idea @ 1 | missing_idea @ - | missing_idea @ - | missing_idea @ - | - | salt and water | - |
| p24 | q9 | 1 | 1 | 1 | 1 | theme | no_reason @ - | missing_idea @ - | no_reason @ - | missing_idea @ - | - | This is because when you run in a race your body / is doing a lot more than when you are just sitting / down. Her muscles are working much harder than / normal. You can feel your heart going and you can / feel your breathing going, and both of them go up / a lot. The faster you run the more they go up. / After the race they go back down again when you / have had a rest. | - |
| p25 | q1 | 1 | 1 | 1 | 1 | theme | missing_idea @ - | stopped_early @ 1 | stopped_early @ 1 | stopped_early @ 1 | - | Cell wall | - |
| p26 | q3 | 1 | 1 | 1 | 1 | theme | missing_idea @ - | stopped_early @ 1 | missing_idea @ - | stopped_early @ 1 | - | sodium chloride | - |
| p27 | q8 | 1 | 1 | 1 | 1 | theme | missing_idea @ - | stopped_early @ 1 | stopped_early @ 1 | stopped_early @ 1 | - | 500 − 300 = 200 N | - |
| p28 | q6 | 1 | 1 | 1 | 1 | theme | no_reason @ - | missing_idea @ - | missing_idea @ - | missing_idea @ - | - | The particles go into the air | - |
| p29 | q1 | 1 | 1 | 1 | 1 | theme | missing_idea @ - | stopped_early @ 1 | stopped_early @ 1 | stopped_early @ 1 | - | chloroplasts | - |
| p30 | q6 | 1 (accepts 0) | 1 | 1 | 1 | theme | no_reason @ - | missing_idea @ - | missing_idea @ - | missing_idea @ - | - | They turn into a gas | - |

