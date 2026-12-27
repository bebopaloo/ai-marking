import { useState } from 'react';
import { Evidence, where } from '../shared/Evidence';
import type { ClassView } from '../shared/model';
import { answerHref } from '../shared/route';
import { useApp } from '../shared/store';
import type { Claim } from '../shared/types';
import { count } from './common';

/** One pattern across the subjects: the evidence, a next step, and the choice to share it. */
export function Pattern({ view, claim, pupil, mark }: { view: ClassView; claim: Claim; pupil: { id: string; name: string }; mark: number }) {
  const usual = claim.expected < 1 ? 'fewer than 1' : `about ${Math.round(claim.expected)}`;
  return (
    <article className="card stack" aria-label={claim.title}>
      <div className="row"><span className="t-mark" aria-hidden="true">{mark}</span><h3 className="t-claim">{claim.title}</h3></div>
      <p>{claim.text}</p>
      <p><strong>{count(claim.seen, 'answer')} in {where(view, claim.subjects)}.</strong> <span className="muted">A usual pupil in this class has {usual}.</span></p>
      <Evidence view={view} pupil={pupil} evidence={claim.evidence} hrefOf={(e) => answerHref(e.subject, pupil.id, e.question_id)} notes first={3} />
      <div className="t-try"><h4>Try next</h4><p>{claim.try_next}</p></div>
      <Share view={view} claim={claim} name={pupil.name.split(' ')[0]!} />
    </article>
  );
}

/** The teacher decides if the pupil sees the pattern, and can change the words first. */
function Share({ view, claim, name }: { view: ClassView; claim: Claim; name: string }) {
  const { share } = useApp();
  const shared = view.shared(claim.id);
  const [draft, setDraft] = useState<typeof shared>(null);
  if (draft) return (
    <form className="t-try stack" aria-label={`Share with ${name}`} onSubmit={(e) => { e.preventDefault(); share(claim.id, draft); setDraft(null); }}>
      <h4>{name} will read these words, with the answers above from released homework</h4>
      <label className="t-field">What the pattern is<textarea rows={3} value={draft.text} onChange={(e) => setDraft({ ...draft, text: e.target.value })} /></label>
      <label className="t-field">What to try next<textarea rows={3} value={draft.try_next} onChange={(e) => setDraft({ ...draft, try_next: e.target.value })} /></label>
      <div className="row"><button className="btn btn-primary" type="submit">Share with {name}</button><button className="btn" type="button" onClick={() => setDraft(null)}>Cancel</button></div>
    </form>
  );
  return (
    <div className="row">
      {shared ? (
        <><span role="status"><strong>Shared with {name}.</strong> {name} sees this pattern and your words.</span>
          <button className="btn" onClick={() => setDraft(shared)}>Change the words</button><button className="btn" onClick={() => share(claim.id, null)}>Stop sharing</button></>
      ) : <><button className="btn btn-primary" onClick={() => setDraft(claim.for_pupil)}>Share with {name}</button><span className="muted">Only the teachers see this pattern now.</span></>}
    </div>
  );
}
