import type { ClassModel } from './model';
import type { Pupil } from './types';

/** What a pupil reads when the paper comes back unmarked. It shows how to set out an answer, and gives no homework answer away. */
export function Rewrite({ model, pupil }: { model: ClassModel; pupil: Pupil }) {
  const { teacher } = model.results.assignment;
  const example = model.results.tidy_example;
  // The pupil's own page, at a place that the AI could not read.
  const own = model.questions.map((q) => model.answer(pupil.id, q.id)).filter((a) => a.crop && a.transcription.length > 1);
  const page = own.find((a) => a.flag?.reason === 'unreadable') ?? own[0];
  return (
    <div className="rewrite stack">
      <p>We could not read enough of your page to mark it fairly. This is about the writing, not about your answers.</p>
      <p><strong>Please write your answers again on a new sheet, and give it to {teacher}.</strong></p>
      <div className="rewrite-pair">
        {page && (
          <figure>
            <figcaption>Your page</figcaption>
            <div className="rewrite-shot"><img src={`./data/${page.crop}`} alt={`Your answer to question ${model.question(page.question_id).number}. It is hard to read.`} /></div>
          </figure>
        )}
        {example && (
          <figure>
            <figcaption>A tidy answer to a different question</figcaption>
            {example.image
              ? <div className="rewrite-shot"><img src={`./data/${example.image}`} alt={`A tidy answer. The question: ${example.question} The answer, one step on each line: ${example.lines.join('; ')}.`} /></div>
              : <div className="rewrite-shot hand">{example.lines.map((line) => <div key={line}>{line}</div>)}</div>}
          </figure>
        )}
      </div>
      {example && <ul>{example.tips.map((tip) => <li key={tip}>{tip}</li>)}</ul>}
      <p>If handwriting is hard for you, tell {teacher}. You can agree another way to show your work.</p>
    </div>
  );
}
