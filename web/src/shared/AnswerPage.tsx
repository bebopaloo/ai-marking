import type { CSSProperties } from 'react';
import type { Pupil, Question, ResultAnswer } from './types';

/** The pupil's page for one answer: the worksheet image when there is one, or the text in a handwriting font. */
export function AnswerPage({ question, pupil, answer, note, small }: { question: Question; pupil: Pupil; answer: ResultAnswer; note?: string; small?: boolean }) {
  const line = answer.error_line;
  const label = `${pupil.name}'s answer to question ${question.number}: ${answer.transcription.join('; ') || 'blank'}`;
  if (answer.crop) {
    // The image holds the printed question and the pupil's writing, so the note goes under it, not on it.
    const box = line === null ? undefined : answer.line_boxes[line - 1];
    return (
      <figure className="paper paper-image">
        <div className="paper-shot">
          <img src={`./data/${answer.crop}`} alt={`${label}. The question: ${question.text}`} />
          {box && <span className="ring" data-testid="error-ring" style={{ '--x': `${box.x * 100}%`, '--y': `${box.y * 100}%`, '--w': `${box.w * 100}%`, '--h': `${box.h * 100}%` } as CSSProperties} />}
        </div>
        {box && note && <figcaption className="ring-note"><span aria-hidden="true" />{note}</figcaption>}
      </figure>
    );
  }
  return (
    <figure className={small ? 'paper paper-small' : 'paper'}>
      {!small && <figcaption><strong>Q{question.number}</strong> {question.text}</figcaption>}
      <div className={`hand font-${pupil.font}`}>
        {answer.transcription.length === 0 && <p className="blank">This question is blank.</p>}
        {answer.transcription.map((t, i) => (
          <div key={i}><span className={i + 1 === line ? 'line ring-line' : 'line'}>{t}</span>{i + 1 === line && note && <b className="note">{note}</b>}</div>
        ))}
      </div>
    </figure>
  );
}
