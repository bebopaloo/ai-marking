import { expect, test } from 'vitest';
import { spread } from './TenScreen';

const e = (subject: Parameters<typeof spread>[0][number]['subject']) => ({ subject, question_id: 'q1', note: '' });

test('the first examples come from different homeworks and subjects', () => {
  const list = [e('maths'), e('physics'), e('maths-2'), e('physics-2'), e('maths-3'), e('history-3')];
  expect(spread(list, 4).map((x) => x.subject)).toEqual(['maths', 'physics-2', 'history-3', 'physics']);
  expect(spread(list, 9)).toHaveLength(6);
  expect(spread([], 4)).toEqual([]);
});
