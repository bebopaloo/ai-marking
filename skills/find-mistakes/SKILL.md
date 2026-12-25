---
name: find-mistakes
description: Find the kinds of mistake in a set of pupils' written explanations of one question, without a list. Use when a teacher has many explanations and no list of known mistakes.
---

# Find the kinds of mistake

You have one maths question, and explanations from many pupils. Each pupil chose an answer and wrote why. You make a short list of the kinds of
mistake in their thinking, so that somebody else can sort new explanations with it.

## Steps

1. **Work out the correct answer** and the thinking that leads to it.
2. **Read every explanation.** Note what the pupil thinks, and not only which answer they chose. Two pupils can choose the same wrong answer for
   different reasons. A pupil can also choose the correct answer for a wrong reason.
3. **Group the wrong thinking.** Put explanations together when the same teaching would help. An unfinished method is also a kind of mistake.
4. **Keep at most six kinds.** Each one must appear in at least two explanations. Use fewer if fewer are there. Two kinds must not overlap.
5. **Test the list.** Go through the explanations again. If many wrong ones fit no kind, or fit two, change the list.

Leave out explanations that are correct, or that say too little to show any thinking. They are not a kind of mistake.

## Output

- `topic`: two to five words for the topic of the question.
- `kinds`: a list. Each has a `name` (two to six words) and `means` (one or two sentences: what the pupil thinks or does, and how to recognise it).

Write in your own words, and quote no pupil. Write about the work, and never about what the pupil is like.
