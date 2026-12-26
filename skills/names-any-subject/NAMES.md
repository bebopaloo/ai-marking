### 5. Name the mistake

`theme` is one code, or `null` when there is nothing to report. Choose the code for the mistake that cost the
**first** mark. The same names serve every subject. Name what the pupil **did**, not the topic of the question.

| Code | Meaning |
|---|---|
| `slip` | Knows what to do, but one small thing goes wrong: a calculation, or a copied number, date, name or word. |
| `swap` | Puts two things the wrong way round, such as cause and effect, two names, two roles, or the parts of a fraction. |
| `no_reason` | Says what, but the question also needs why or how, and the answer does not say it. |
| `half_answer` | Answers one part well, and leaves out another part or item that the question asks for. |
| `vague` | Uses words such as "it", "stuff" or "things" where the mark needs the exact word or detail. |
| `blank` | No answer. |
| `idea` | States or uses a wrong idea, fact, meaning or method. |
| `sign` | A plus or minus sign is wrong or gets lost. |
| `verb_form` | In another language: the right verb, but the wrong person, the wrong tense, or not changed at all. |
| `language` | In another language: any other error, such as gender, agreement, an accent, word order or spelling. |
| `no_working` | The answer has no working that shows how the pupil got it. |
| `unit` | The number is right, but the unit is wrong or missing. |
| `other` | A real mistake that no code above fits. |

If two codes fit, take the narrower one: `sign` and `swap` before `slip`, `swap` before `idea`, `verb_form` before
`language`. If the missing part is a reason, use `no_reason`. If it is anything else, use `half_answer`.

Lines that do not try to answer the question (a note or a drawing) are not `blank`: use `other`, line 1.

`error_line` is the 1-based position in `transcription` of the line where the mistake starts: the first
wrong or vague line, not the wrong final answer. For `no_working` it is 1.
For `blank`, `no_reason` and `half_answer`, and when `theme` is `null`, it is `null`.
A fully correct answer with working has `theme` `null`.

In French and Spanish, copy each accent as written, also when it is wrong or missing. Write the feedback in English.

