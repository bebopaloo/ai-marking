import { Evidence, where } from '../shared/Evidence';
import type { ClassView } from '../shared/model';
import { parts, pupilHref } from '../shared/route';
import type { ClassData } from '../shared/types';

/** The patterns that a teacher shares, with the pupil's own answers. An answer shows only after its release. */
export function SharedPatterns({ view, pupil, subject }: { view: ClassView; pupil: ClassData['pupils'][number]; subject?: string }) {
  const claims = pupil.claims.flatMap((c) => {
    const words = view.shared(c.id);
    const evidence = c.evidence.filter((e) => view.released(e.subject) && !view.sentBack(pupil.id, e.subject) && (!subject || parts(e.subject).subject === subject));
    return words && evidence.length ? [{ claim: c, words, evidence }] : [];
  });
  if (!claims.length) return null;
  return (
    <section className="stack" aria-labelledby="noticed">
      <h2 id="noticed">What your teacher noticed</h2>
      {claims.map(({ claim, words, evidence }) => (
        <article key={claim.id} className="card stack" aria-label={claim.title}>
          <h3>{claim.title}</h3>
          {!subject && <p><strong>Seen in {where(view, view.subjects.map((s) => s.id).filter((id) => evidence.some((e) => parts(e.subject).subject === id)))}.</strong></p>}
          <p>{words.text}</p>
          <Evidence view={view} pupil={pupil} evidence={evidence} hrefOf={(e) => pupilHref(pupil.id, parts(e.subject).subject, e.subject, e.question_id)} first={subject ? 2 : 3} />
          <div className="try-next"><h4>Try this next</h4><p>{words.try_next}</p></div>
        </article>
      ))}
    </section>
  );
}
