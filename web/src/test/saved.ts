// The tests use the saved results that the app shows.
import first from '../../public/data/class-9T.json';
import second from '../../public/data/class-9S.json';
import geography from '../../public/data/geography-3.json';
import { ClassView, type Saved } from '../shared/model';
import type { ClassData, Results } from '../shared/types';

export const results = geography as unknown as Results;
export const classes = { '9T': first as unknown as ClassData, '9S': second as unknown as ClassData };
export const nothing: Saved = { homeworks: {}, shared: {} };
export const view = (saved: Partial<Saved> = {}, group: '9T' | '9S' = '9T') => new ClassView(classes[group], { ...nothing, ...saved });
