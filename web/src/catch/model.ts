import type { CatchItem } from '../shared/types';

export type Guess = 'right' | 'wrong';

export const truth = (item: CatchItem): Guess => (item.fair_marks.includes(item.marks) ? 'right' : 'wrong');

/** The verifier is correct if it lets a right mark stand, or sends a wrong mark to a person. */
export const verifierCorrect = (item: CatchItem) => (item.verdict === 'stands') === (truth(item) === 'right');

const plain = (lines: string[]) => lines.map((line) => line.replace(/\s+/g, '').replace(/−/g, '-'));

/** The first line that the AI read in a different way. */
export function misread(item: CatchItem): { wrote: string; read: string } | null {
  const wrote = plain(item.lines);
  const read = plain(item.read_lines);
  const i = wrote.findIndex((line, n) => line !== read[n]);
  return i < 0 ? null : { wrote: item.lines[i]!, read: item.read_lines[i] ?? 'nothing' };
}

/** What is true about the mark, in one or two sentences. */
export function explain(item: CatchItem): string {
  if (truth(item) === 'right') return 'The mark follows the mark scheme.';
  const slip = misread(item);
  if (slip) return `The pupil wrote "${slip.wrote}". The AI read "${slip.read}".`;
  return item.marks > item.fair_marks[0]!
    ? 'The AI read the page well, but it gave a point that the pupil did not earn.'
    : 'The AI read the page well, but it took away a point that the pupil earned.';
}

export const SAID = {
  stands: 'It accepted the mark.',
  wrong: 'It said that the mark is wrong.',
  cannot_tell: 'It could not tell, so it asked for a teacher.',
} as const;
