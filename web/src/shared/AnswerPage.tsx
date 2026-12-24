import type { Pupil, Question, ResultAnswer } from './types';

/** The pupil's page for one answer: the worksheet image when there is one, or the text in a handwriting font. */
export function AnswerPage({ question, pupil, answer, note, small }: { question: Question; pupil: Pupil; answer: ResultAnswer; note?: string; small?: boolean }) {
  const line = answer.error_line;
  const label = `${pupil.name}'s answer to question ${question.number}: ${answer.transcription.join('; ') || 'blank'}`;
  if (answer.crop) {
    const box = line === null ? undefined : answer.line_boxes[line - 1];
    return (
      <figure className="paper paper-image">
        <img src={`./data/${answer.crop}`} alt={label} />
        {box && <span className="ring" data-testid="error-ring" style={{ left: `${box.x * 100}%`, top: `${box.y * 100}%`, width: `${box.w * 100}%`, height: `${box.h * 100}%` }}>{note && <b>{note}</b>}</span>}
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
