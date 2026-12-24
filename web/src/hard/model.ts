import type { HardAnswer, HardGroup, HardTest } from '../shared/types';

export const answerKey = (a: HardAnswer) => `${a.pupil_id}-${a.question_id}`;
export const isWrong = (a: HardAnswer) => !a.fair_marks.includes(a.suggested_marks);

/** Every wrong mark. Those that no flag caught come first. */
export const wrongAnswers = (data: HardTest) =>
  data.answers.filter((a) => a.outcome === 'missed' || (a.outcome === 'flagged' && isWrong(a))).sort((a, b) => Number(b.outcome === 'missed') - Number(a.outcome === 'missed'));

export function totals(data: HardTest) {
  const groups = [...data.levels, ...data.kinds];
  const sum = (key: 'total' | 'flagged' | 'missed' | 'returned' | 'flagged_wrong') => groups.reduce((n, g) => n + g[key], 0);
  const papers = new Set(data.answers.map((a) => a.pupil_id)).size;
  const returnedPapers = new Set(data.answers.filter((a) => a.outcome === 'returned').map((a) => a.pupil_id)).size;
  return { total: sum('total'), marked: sum('total') - sum('returned'), papers, returnedPapers, flagged: sum('flagged'), missed: sum('missed'), flaggedWrong: sum('flagged_wrong') };
}

export const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? '' : 's'}`;
const was = (n: number) => (n === 1 ? 'was' : 'were');

export function checkSentences(data: HardTest): string[] {
  const t = totals(data);
  const wrong = t.missed + t.flaggedWrong;
  const spare = t.flagged - t.flaggedWrong;
  return [
    ...(t.returnedPapers ? [`${t.returnedPapers} of ${plural(t.papers, 'paper')} ${was(t.returnedPapers)} too messy to mark, so the app asks the pupil to write ${t.returnedPapers === 1 ? 'it' : 'them'} again.`] : []),
    wrong === 0
      ? `The marking gave no wrong marks in ${plural(t.marked, 'answer')}.`
      : `The marking gave ${plural(wrong, 'wrong mark')}. The check sent ${t.flaggedWrong} of them to the teacher. ${t.missed} ${was(t.missed)} not noticed.`,
    `The check also sent ${plural(spare, 'right mark')} to the teacher.`,
  ];
}

/** How the teacher's work grows from the neatest writing to the messiest. */
export function trendSentence(levels: HardGroup[]): string | null {
  // A level that goes back to the pupils gives the teacher no marks to check.
  const marked = levels.filter((g) => g.returned < g.total);
  const first = marked[0];
  const last = marked[marked.length - 1];
  if (!first || !last || last.flagged <= first.flagged) return null;
  return `${first.name}: the AI sent ${first.flagged} of ${plural(first.total, 'answer')} to the teacher. ${last.name}: it sent ${last.flagged} of ${last.total - last.returned}.`;
}

/** Names the group with the largest share of wrong marks that no flag caught. */
export function worstSentence(groups: HardGroup[]): string {
  const share = (g: HardGroup) => (g.total > g.returned ? g.missed / (g.total - g.returned) : 0);
  const top = Math.max(0, ...groups.map(share));
  if (top === 0) return 'In these groups, every wrong mark went to the teacher, or there was none.';
  return groups.filter((g) => share(g) === top)
    .map((g) => `${g.name}: ${g.missed} of ${plural(g.total - g.returned, 'mark')} ${was(g.missed)} wrong and not noticed.`)
    .join(' ');
}

const plain = (line: string) => line.replace(/\s+/g, '').replace(/−/g, '-');

/**
 * Which of the lines that the AI read differ from the page. It matches lines in order, so that a
 * struck line that the AI left out does not move the other lines.
 */
export function differing(written: string[], read: string[]): boolean[] {
  const a = written.map(plain);
  const b = read.map(plain);
  // best[i][j] is the most lines that match between a from i and b from j.
  const best = Array.from({ length: a.length + 1 }, () => new Array<number>(b.length + 1).fill(0));
  for (let i = a.length - 1; i >= 0; i--) {
    for (let j = b.length - 1; j >= 0; j--) {
      best[i]![j] = a[i] === b[j] ? best[i + 1]![j + 1]! + 1 : Math.max(best[i + 1]![j]!, best[i]![j + 1]!);
    }
  }
  const out = b.map(() => true);
  for (let i = 0, j = 0; i < a.length && j < b.length; ) {
    if (a[i] === b[j]) { out[j] = false; i++; j++; }
    else if (best[i + 1]![j]! >= best[i]![j + 1]!) i++;
    else j++;
  }
  return out;
}
