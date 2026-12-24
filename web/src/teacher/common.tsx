import { useEffect, useRef, type ReactNode } from 'react';
import { keyOf, type ClassModel } from '../shared/model';
import { href } from '../shared/route';
import type { ResultAnswer } from '../shared/types';

export const count = (n: number, word: string) => `${n} ${word}${n === 1 ? '' : 's'}`;
export const reviewHref = (a: ResultAnswer) => href('teacher', 'review', a.pupil_id, a.question_id);
export const answerHref = (pupilId: string, questionId: string) => href('teacher', 'answer', pupilId, questionId);
export const answerName = (model: ClassModel, a: ResultAnswer) => `${model.pupil(a.pupil_id).name}, Q${model.question(a.question_id).number}`;
export const findAnswer = (model: ClassModel, pupilId = '', questionId = '') =>
  model.results.answers.find((a) => keyOf(a.pupil_id, a.question_id) === keyOf(pupilId, questionId));

/** How one answer looks in the grid and in the pupil's list. */
export function look(model: ClassModel, a: ResultAnswer) {
  const max = model.question(a.question_id).marks;
  if (model.needsDecision(a)) return { kind: 't-open', text: '?', score: 'Decide', spoken: 'needs your decision' };
  const got = model.marks(a);
  const blank = a.transcription.length === 0 && got === 0;
  const kind = blank ? 't-blank' : got === max ? 't-full' : got === 0 ? 't-none' : 't-some';
  return { kind, text: String(got), score: `${got} of ${max}`, spoken: `${blank ? 'blank, ' : ''}${got} of ${max}` };
}

/** Scrolls a short list in its own box, so that the current item is in view. */
export function useShowCurrent(current: string) {
  const list = useRef<HTMLElement>(null);
  useEffect(() => {
    const box = list.current;
    const item = box?.querySelector<HTMLElement>('[aria-current]');
    if (!box || !item) return;
    const top = item.offsetTop;
    if (top < box.scrollTop || top + item.offsetHeight > box.scrollTop + box.clientHeight) box.scrollTop = Math.max(0, top - item.offsetHeight);
  }, [current]);
  return list;
}

export function Heading({ children, sub, aside }: { children: ReactNode; sub?: ReactNode; aside?: ReactNode }) {
  return (
    <div className="row between t-heading">
      <div>
        <h1 tabIndex={-1}>{children}</h1>
        {sub && <p className="muted">{sub}</p>}
      </div>
      {aside}
    </div>
  );
}
