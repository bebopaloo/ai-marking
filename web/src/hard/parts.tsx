import type { HardAnswer, HardGroup, Question } from '../shared/types';
import { plural } from './model';

export const OUTCOMES = [
  { key: 'right', name: 'Right mark' },
  { key: 'flagged', name: 'Sent to the teacher' },
  { key: 'missed', name: 'Wrong mark, not noticed' },
  { key: 'returned', name: 'Too messy, so the pupil writes it again' },
] as const;

export function Legend() {
  return (
    <ul className="h-legend" aria-label="Key to the bars">
      {OUTCOMES.map((o) => <li key={o.key}><span aria-hidden="true" className={`h-swatch h-${o.key}`} />{o.name}</li>)}
    </ul>
  );
}

/** One group as a bar of shares, with the counts in words below it. */
export function Bar({ group }: { group: HardGroup }) {
  return (
    <div>
      <div className="h-bar" aria-hidden="true">
        {OUTCOMES.map((o) => group[o.key] > 0 && <span key={o.key} className={`h-${o.key}`} style={{ flexGrow: group[o.key] }} />)}
      </div>
      <ul className="h-counts" aria-label={`${group.name}: ${plural(group.total, 'answer')}`}>
        {OUTCOMES.filter((o) => o.key !== 'returned' || group.returned > 0).map((o) => (
          <li key={o.key} className={o.key === 'missed' && group.missed > 0 ? 'h-alarm' : undefined}>
            <span aria-hidden="true" className={`h-swatch h-${o.key}`} />{o.name}: {group[o.key]}
          </li>
        ))}
      </ul>
    </div>
  );
}

/** What the pupil wrote, as text. */
export function Written({ answer }: { answer: Pick<HardAnswer, 'lines' | 'crossed_out'> }) {
  if (answer.lines.length === 0) return <p className="muted">Left blank.</p>;
  return (
    <ol className="h-lines">
      {answer.lines.map((line, i) => (
        <li key={i}>
          {answer.crossed_out.includes(i + 1) ? <><span className="h-sr">Struck out: </span><s>{line}</s></> : line}
        </li>
      ))}
    </ol>
  );
}

export const questionName = (questions: Question[], id: string) => {
  const q = questions.find((x) => x.id === id);
  return q ? `Question ${q.number}` : `Question ${id}`;
};

/** The image of the answer. The box keeps its shape while the image loads. */
export function Shot({ answer, label }: { answer: Pick<HardAnswer, 'lines' | 'crossed_out' | 'crop'>; label: string }) {
  const struck = (line: string, i: number) => (answer.crossed_out.includes(i + 1) ? `struck out: ${line}` : line);
  const text = answer.lines.length ? `It reads: ${answer.lines.map(struck).join('; ')}` : 'It is blank';
  return (
    <div className="h-shot">
      <img src={`./data/${answer.crop}`} alt={`${label}. ${text}.`} loading="lazy" width={900} height={450} />
    </div>
  );
}
