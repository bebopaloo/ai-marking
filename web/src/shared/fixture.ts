import raw from '../../../fixtures/results.json';
import type { Results } from './types';

/** Sample results for tests: 30 pupils, 5 flagged answers, 3 sample answers and 2 extra sample answers. */
export const fixture = raw as unknown as Results;
