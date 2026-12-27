import { useEffect, useRef, type ReactNode } from 'react';
import type { Cell, ClassModel } from '../shared/model';
import { checkHref, releaseHref } from '../shared/route';
import type { ResultAnswer } from '../shared/types';

export { count } from '../shared/Evidence';
/** A long correct answer ends with a full stop of its own. */
export const sentence = (text: string) => (text.endsWith('.') ? text : `${text}.`);
/** The next thing that blocks the release: a paper to hand back, then a mark to check. */
export function nextHref(model: ClassModel) {
  const paper = model.openHandBacks[0], answer = model.nextToCheck;
  return paper ? checkHref(model.name, paper.pupil.id) : answer ? checkHref(model.name, answer.pupil_id, answer.question_id) : releaseHref(model.name);
}
export const answerName = (model: ClassModel, a: ResultAnswer) => `${model.pupil(a.pupil_id).name}, Q${model.question(a.question_id).number}`;

/** How one answer looks in a grid. */
export function look(c: Cell) {
  if (c.sentBack) return { kind: 't-back', text: '↩', spoken: 'too untidy to mark' };
  if (c.open) return { kind: 't-open', text: '?', spoken: 'needs your decision' };
  const blank = c.theme === 'blank' && c.marks === 0;
  const kind = blank ? 't-blank' : c.marks === c.of ? 't-full' : c.marks === 0 ? 't-none' : 't-some';
  return { kind, text: String(c.marks), spoken: `${blank ? 'blank, ' : ''}${c.marks} of ${c.of}` };
}
export const LEGEND = [['t-full', 'Full marks'], ['t-some', 'Some marks'], ['t-none', 'No marks'], ['t-blank', 'Blank'], ['t-open', 'Needs your decision (?)'], ['t-back', 'Too untidy to mark (↩)']] as const;
export function Legend({ cells }: { cells: Cell[] }) {
  const kinds = new Set(cells.map((c) => look(c).kind));
  return (
    <ul className="t-legend muted">
      {LEGEND.filter(([kind]) => kinds.has(kind)).map(([kind, label]) => <li key={kind}><span aria-hidden="true" className={`t-swatch ${kind}`} />{label}</li>)}
    </ul>
  );
}
/** One colour from light to dark. The number is always in the cell too. */
export const shade = (p: number | null) => (p === null ? '' : p >= 90 ? 's5' : p >= 80 ? 's4' : p >= 70 ? 's3' : p >= 60 ? 's2' : 's1');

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
