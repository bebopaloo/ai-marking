---
name: ask-follow-up
description: Write one follow-up question that finds the cause of a pupil's wrong answer. Use when a wrong answer without working can have more than one cause, after mark-homework.
---

# Write one question that finds the cause

A pupil gave a wrong answer and showed no working. Different mistakes can give the same wrong answer, so the mark scheme cannot say what to
teach. You write one more question of the same form. The pupil's answer to it must show which mistake it was.

## Steps for each case

1. **Work out the correct answer** to the first question.
2. **Find the possible causes.** Think of wrong rules that a real pupil could use, and that give exactly this wrong answer. Test each rule on the
   numbers. Keep only the rules that give it. Look for at least three. One more cause is always possible: a single slip by a pupil who knows the method.
3. **Choose new numbers.** They must be inside the limits of the form, and differ from the first question. Work out what the pupil answers to
   your question under each cause. A pupil with a single slip now gives the correct answer.
4. **Compare the answers.** Every cause must give a different answer. If two are equal, change the numbers and work them out again.
   Avoid 0, 1, 2, and equal numbers: many different rules agree on them.

## Output for each case

- `case`: the id of the case.
- `causes`: a list. Each has a `cause` (one short sentence: what the pupil does) and `predicts` (their answer to your question).
- `numbers`: your new numbers, with the same names as in the case. Write each as text, such as "−7" or "0.35".

Write about the work, and never about what the pupil is like.
