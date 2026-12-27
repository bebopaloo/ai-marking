import type { CSSProperties } from 'react';
import type { Pupil, Question, ResultAnswer } from './types';

/** The pupil's page for one answer. The image holds the printed question and the writing, so the note goes under it. */
export function AnswerPage({ question, pupil, answer, note, tags }: { question: Question; pupil: Pupil; answer: ResultAnswer; note?: string; tags?: boolean }) {
  const box = answer.error_line === null ? undefined : answer.line_boxes[answer.error_line - 1];
  return (
    <figure className="paper">
      <div className="paper-shot">
        <img src={`./data/${answer.crop}`} alt={`${pupil.name}'s answer to question ${question.number}: ${answer.transcription.join('; ') || 'blank'}. The question: ${question.text}`} />
        {/* The teacher sees where a long answer earns each point. */}
        {tags && answer.line_boxes.map((at, i) => {
          const points = (answer.evidence ?? []).filter((e) => e.line === i + 1);
          return points.length > 0 && <span key={i} className="point-tag" aria-hidden="true" style={{ top: `${(at.y + at.h / 2) * 100}%` }}>{points.map((p) => p.code).join(' ')}</span>;
        })}
        {box && <span className="ring" data-testid="error-ring" style={{ '--x': `${box.x * 100}%`, '--y': `${box.y * 100}%`, '--w': `${box.w * 100}%`, '--h': `${box.h * 100}%` } as CSSProperties} />}
      </div>
      {box && note && <figcaption className="ring-note"><span aria-hidden="true" />{note}</figcaption>}
    </figure>
  );
}
