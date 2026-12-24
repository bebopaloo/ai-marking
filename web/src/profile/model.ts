// Pure rules for the claims of a profile. No React here.
import type { ClassModel } from '../shared/model';
import type { Subject } from '../shared/route';
import type { Cited, Claim } from '../shared/types';

export type Models = Record<Subject, ClassModel>;
/** What the teacher did with the claims. The key is the pupil and the place of the claim. */
export interface ProfileSession { words: Record<string, { title: string; text: string }>; deleted: string[] }
export const emptyProfileSession: ProfileSession = { words: {}, deleted: [] };
export const claimKey = (pupilId: string, index: number) => `${pupilId}/${index}`;

export const MIN_EVIDENCE = 3;

/** An answer stays evidence only while it still has a mistake, after the teacher's decisions. */
export function supports(models: Models, pupilId: string, cited: Cited) {
  const model = models[cited.subject];
  return !model.handBack(pupilId) && model.themeOf(model.answer(pupilId, cited.question_id)) !== null;
}
/** Minus the log of the chance to see this many or more, if the pupil is like the class. */
export function surprise(seen: number, expected: number) {
  let term = Math.exp(-expected), below = 0;
  for (let k = 0; k < seen; k++) { below += term; term *= expected / (k + 1); }
  return -Math.log(Math.max(1e-12, 1 - below));
}
/** The same rule as in src/marking/class_rule.py: three answers, and more than the class in each subject. */
export function holds(evidence: Cited[], expected: Claim['expected'], limit: number) {
  return evidence.length >= MIN_EVIDENCE && (['maths', 'science'] as const).every((s) => {
    const seen = evidence.filter((c) => c.subject === s).length;
    return seen > expected[s] && surprise(seen, expected[s]) > limit;
  });
}

export function claimsOf(models: Models, session: ProfileSession, pupilId: string, claims: Claim[], limit: number) {
  return claims.map((claim, index) => {
    const key = claimKey(pupilId, index);
    const evidence = claim.evidence.filter((c) => supports(models, pupilId, c));
    const state = session.deleted.includes(key) ? 'deleted' as const : holds(evidence, claim.expected, limit) ? 'shown' as const : 'unproven' as const;
    return { key, index, claim, evidence, state, changed: key in session.words, ...(session.words[key] ?? { title: claim.title, text: claim.text }) };
  });
}
export type ShownClaim = ReturnType<typeof claimsOf>[number];
