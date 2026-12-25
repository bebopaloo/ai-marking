---
name: write-wrong-rules
description: Write the wrong rules that pupils use for one kind of maths question, as one line of code each. Use before the class answers the question, so that code can test which rules give a pupil's wrong answer.
---

# Write the wrong rules as code

Code runs your rules on a pupil's question. A rule that gives exactly the pupil's answer is a possible cause of the mistake. If two rules give the same
answer, the teacher must ask one more question. So a rule that is not in your list is a doubt that nobody sees.

## Steps for each kind of question

1. **Write the correct method** as one line of code.
2. **Think of what real pupils do.** Look at each step of the method. A pupil can leave the step out, do it in the wrong order, use the wrong
   operation, use the wrong number, stop too soon or drop a sign. Include rules that ignore a part of the question.
3. **Write at most 10 wrong rules**, the most common first. Each one must be a thing that a pupil does again on the next question. Leave out
   single slips, such as 6 × 7 = 41.
4. **Check each rule** on two sets of numbers. It must not always give the correct answer, and no two rules can always agree.

## The language

One line that gives the answer. It can use:

- the names of the numbers in the question, and whole or decimal numbers;
- `+ - * / // % **`, brackets, and comparisons such as `a > b`;
- `x if a > b else y`, `and`, `or`, `not`;
- `abs min max sum len sorted round floor ceil median mode`, and lists such as `sorted([a, b, c])[0]`.

It has no other functions, no names of your own and no text. All division is exact.
