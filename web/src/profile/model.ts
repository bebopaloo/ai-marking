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

/** An answer stays evidence only while its mark, after the teacher's decisions, still fits the claim. */
export function supports(models: Models, pupilId: string, claim: Claim, cited: Cited) {
  const model = models[cited.subject];
  const answer = model.answer(pupilId, cited.question_id);
  if (model.handBack(pupilId)) return false;
  return claim.kind === 'strength' ? model.isFull(answer) : model.themeOf(answer) !== null;
}
export const liveEvidence = (models: Models, pupilId: string, claim: Claim) => claim.evidence.filter((c) => supports(models, pupilId, claim, c));
/** The same limit as in src/marking/profile.py: three answers, and both subjects. */
export const enough = (evidence: Cited[]) => evidence.length >= MIN_EVIDENCE && new Set(evidence.map((c) => c.subject)).size === 2;

export function claimsOf(models: Models, session: ProfileSession, pupilId: string, claims: Claim[]) {
  return claims.map((claim, index) => {
    const key = claimKey(pupilId, index);
    const evidence = liveEvidence(models, pupilId, claim);
    const state = session.deleted.includes(key) ? 'deleted' as const : enough(evidence) ? 'shown' as const : 'unproven' as const;
    return { key, index, claim, evidence, state, changed: key in session.words, ...(session.words[key] ?? { title: claim.title, text: claim.text }) };
  });
}
export type ShownClaim = ReturnType<typeof claimsOf>[number];
