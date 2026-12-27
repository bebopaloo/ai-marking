import type { ReactNode } from 'react';
import type { ClassView } from './model';
import { homeworkLabel, parts } from './route';
import type { Cited } from './types';

export const count = (n: number, word: string) => `${n} ${word}${n === 1 ? '' : 's'}`;
const number = (id: string) => id.slice(1);
/** "French, homework 2". Class 9S has one homework in each subject, so the name of the subject is enough. */
export const placeName = (view: ClassView, homework: string) => {
  const { subject, number: n } = parts(homework), name = view.subject(subject)?.name ?? subject;
  return n === 4 ? name : `${name}, ${homeworkLabel(homework).toLowerCase()}`;
};
/** "all ten subjects", or the names when there are only a few. */
export const where = (view: ClassView, subjects: string[]) =>
  subjects.length === view.subjects.length ? 'all ten subjects' : subjects.length > 3 ? `${subjects.length} subjects` : subjects.map((s) => view.subject(s)?.name ?? s).join(', ').replace(/, ([^,]*)$/, ' and $1');

/** The first examples to show: different homeworks and different subjects, where the claim has them. */
export function spread(evidence: Cited[], size: number): Cited[] {
  const picked: Cited[] = [], left = [...evidence];
  const used = (e: Cited) => {
    const at = parts(e.subject), before = picked.map((p) => parts(p.subject));
    return 10 * before.filter((p) => p.number === at.number).length + before.filter((p) => p.subject === at.subject).length;
  };
  while (left.length && picked.length < size) {
    const next = left.reduce((best, e) => (used(e) < used(best) ? e : best));
    picked.push(next);
    left.splice(left.indexOf(next), 1);
  }
  return picked;
}

/** The pupil's own answers that show a pattern: a few first, and the others on request. */
export function Evidence({ view, pupil, evidence, hrefOf, notes, first }: { view: ClassView; pupil: { id: string; name: string }; evidence: Cited[]; hrefOf: (e: Cited) => string; notes?: boolean; first: number }) {
  const top = spread(evidence, first), rest = evidence.filter((e) => !top.includes(e));
  const shown = (list: Cited[]): ReactNode => (
    <div className="evidence">
      {list.map((e) => {
        const homework = view.homework(e.subject)!;
        const cell = view.cells(pupil.id, [homework]).find((c) => c.questionId === e.question_id)!;
        return (
          <figure key={`${e.subject}/${e.question_id}`}>
            <figcaption><a href={hrefOf(e)}>{placeName(view, e.subject)}, question {number(e.question_id)}: {cell.marks} of {cell.of}</a>{notes && ` ${e.note}`}</figcaption>
            <img src={`./data/${e.subject}/crops/${pupil.id}-${e.question_id}.webp`} loading="lazy" alt={`${pupil.name}'s answer to ${placeName(view, e.subject)}, question ${number(e.question_id)}`} />
          </figure>
        );
      })}
    </div>
  );
  return (
    <>
      {shown(top)}
      {rest.length > 0 && <details><summary>Show {count(rest.length, 'more answer')}</summary>{shown(rest)}</details>}
    </>
  );
}
