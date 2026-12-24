import { useState } from 'react';
import { AnswerPage } from '../shared/AnswerPage';
import { ClassModel } from '../shared/model';
import { hrefIn, useRoute, type Subject } from '../shared/route';
import { loadSession, PROFILE_SAVE } from '../shared/store';
import type { Cited, Profiles, Results } from '../shared/types';
import { useData } from '../shared/useData';
import { count, Heading, useShowCurrent } from '../teacher/common';
import '../teacher/teacher.css';
import { claimsOf, emptyProfileSession, type Models, type ProfileSession, type ShownClaim } from './model';
import './profile.css';

const NAMES: Record<Subject, string> = { maths: 'Maths', science: 'Science' };
const load = (): ProfileSession => {
  try { const raw = sessionStorage.getItem(PROFILE_SAVE); return raw ? { ...emptyProfileSession, ...JSON.parse(raw) } : emptyProfileSession; } catch { return emptyProfileSession; }
};

export function ProfileScreen({ homeworks }: { homeworks: Record<Subject, Results> }) {
  const { data, error } = useData<Profiles>('profile.json');
  if (error) return <Heading sub={`The data file is missing. (${error})`}>The profiles did not load</Heading>;
  return data ? <Loaded data={data} homeworks={homeworks} /> : <Heading>Both subjects</Heading>;
}

export function Loaded({ data, homeworks }: { data: Profiles; homeworks: Record<Subject, Results> }) {
  const [, asked] = useRoute();
  // The teacher's marks in both homeworks decide which answers still count as evidence.
  const [models] = useState<Models>(() => ({
    maths: new ClassModel(homeworks.maths, loadSession('maths')), science: new ClassModel(homeworks.science, loadSession('science')),
  }));
  const [session, setSession] = useState(load);
  const update = (next: ProfileSession) => { setSession(next); try { sessionStorage.setItem(PROFILE_SAVE, JSON.stringify(next)); } catch { /* the app still works without storage */ } };

  const claims = new Map(data.profiles.map((p) => [p.pupil_id, claimsOf(models, session, p.pupil_id, p.claims)]));
  const live = (id: string) => (claims.get(id) ?? []).filter((c) => c.state === 'shown').length;
  const { pupils } = models.maths;
  const pupil = pupils.find((p) => p.id === asked) ?? pupils.find((p) => live(p.id) > 0) ?? pupils[0]!;
  const list = useShowCurrent(pupil.id);
  const mine = claims.get(pupil.id);
  const counts = data.profiles.find((p) => p.pupil_id === pupil.id)?.class_count ?? [];
  const { test } = data;
  const teachers = [homeworks.maths, homeworks.science].map((r) => r.assignment.teacher).join(' and ');

  return (
    <div className="t-root">
      <Heading sub={`What the maths and the science homework show together. Only ${teachers} can see this.`}>Profiles across both subjects</Heading>
      <div className="card tint p-care">
        <h2>Read each claim as a question</h2>
        <p>
          Two homeworks are little evidence. To test the AI, we also joined the maths of one pupil with the science of a different pupil, {test.mixed} times.
          {' '}{data.can_be_chance
            ? <>The AI still found something to work on in <strong>{test.mixed_with_need} of these {test.mixed} mixed records</strong>, and in {test.real_with_need} of the {test.real} real ones. So a claim can be chance.</>
            : <>The AI found something to work on in {test.mixed_with_need} of these {test.mixed} mixed records, and in {test.real_with_need} of the {test.real} real ones.</>}
        </p>
      </div>
      <div className="columns">
        <nav aria-label="Pupils" className="t-list t-pupils" ref={list}>
          {pupils.map((p) => {
            const n = live(p.id);
            return (
              <a key={p.id} href={`#/profile/${p.id}`} aria-current={p.id === pupil.id ? 'page' : undefined}>
                <span className="t-grow">{p.name}</span><span className={n ? 'p-count' : 'muted'}>{claims.has(p.id) ? (n ? count(n, 'claim') : 'none') : 'no profile'}</span>
              </a>
            );
          })}
        </nav>
        <section className="t-detail" aria-label="Profile">
          <h2 className="t-name">{pupil.name}</h2>
          {!mine && <p className="card">The AI made no profile, because one of the papers was too messy to mark. A profile needs marks in both subjects.</p>}
          {mine?.length === 0 && <p className="card">The AI makes no claim about this pupil. It needs at least three answers that show the same thing, from both subjects, in two separate runs.</p>}
          {mine?.map((c) => (
            <ClaimCard key={c.key} shown={c} models={models} pupilId={pupil.id} classCount={counts[c.index] ?? null} classSize={data.profiles.length} chance={data.can_be_chance}
              onWords={(words) => update({ ...session, words: { ...session.words, [c.key]: words } })}
              onDelete={() => update({ ...session, deleted: [...session.deleted, c.key] })}
              onRestore={() => update({ ...session, deleted: session.deleted.filter((k) => k !== c.key) })} />
          ))}
        </section>
      </div>
    </div>
  );
}

interface CardProps {
  shown: ShownClaim; models: Models; pupilId: string; classCount: number | null; classSize: number; chance: boolean;
  onWords: (words: { title: string; text: string }) => void; onDelete: () => void; onRestore: () => void;
}

function ClaimCard({ shown, models, pupilId, classCount, classSize, chance, onWords, onDelete, onRestore }: CardProps) {
  const [draft, setDraft] = useState<{ title: string; text: string } | null>(null);
  const { claim, evidence, state, title, text, changed } = shown;
  const need = claim.kind === 'need';

  if (state === 'deleted') {
    return <div className="card row between"><p className="muted">You deleted the claim “{title}”.</p><button className="btn" onClick={onRestore}>Bring it back</button></div>;
  }
  if (state === 'unproven') {
    return <div className="card"><p className="muted">The app took away the claim “{title}”. After your changes to the marks, fewer than three answers show it, or only one subject does.</p></div>;
  }
  return (
    <article className="card p-claim" aria-label={title}>
      <div className="row between">
        <span className={need ? 'p-kind p-need' : 'p-kind'}>{need ? 'To work on' : 'Strength'}</span>
        {changed && <span className="muted">You changed the words</span>}
      </div>
      {draft ? (
        <form className="stack" onSubmit={(e) => { e.preventDefault(); onWords({ title: draft.title.trim() || title, text: draft.text.trim() || text }); setDraft(null); }}>
          <label className="t-field">Claim<textarea rows={1} value={draft.title} onChange={(e) => setDraft({ ...draft, title: e.target.value })} /></label>
          <label className="t-field">Details<textarea rows={3} value={draft.text} onChange={(e) => setDraft({ ...draft, text: e.target.value })} /></label>
          <div className="row"><button className="btn btn-primary" type="submit">Save</button><button className="btn" type="button" onClick={() => setDraft(null)}>Cancel</button></div>
        </form>
      ) : <div><h3 className="p-title">{title}</h3><p>{text}</p></div>}
      {need && chance && <p className="p-chance"><strong>This can be chance.</strong> Look for it in the next homework before you act on it.</p>}

      <div className="p-sides">
        {(['maths', 'science'] as const).map((subject) => (
          <section key={subject} aria-label={`Evidence in ${subject}`}>
            <h4>{NAMES[subject]}: {count(evidence.filter((c) => c.subject === subject).length, 'answer')}</h4>
            {evidence.filter((c) => c.subject === subject).map((c) => <Evidence key={c.question_id} cited={c} models={models} pupilId={pupilId} ring={need} />)}
          </section>
        ))}
      </div>
      {claim.against.length === 0 ? <p>The AI found no answer that speaks against it.</p> : <details className="p-against">
        <summary>What speaks against it: {count(claim.against.length, 'answer')}</summary>
        <ul>{claim.against.map((c) => <li key={c.subject + c.question_id}><AnswerLink cited={c} models={models} pupilId={pupilId} /> {c.note}</li>)}</ul>
      </details>}
      {classCount !== null && <p className="muted">{classCount} of {classSize} pupils make {claim.mistakes.length === 1 ? 'this kind of mistake' : 'these kinds of mistakes'} at least three times across both subjects.</p>}
      <div className="p-try"><h4>Try next</h4><p>{claim.try_next}</p></div>
      {!draft && <div className="row"><button className="btn" onClick={() => setDraft({ title, text })}>Change the words</button><button className="btn" onClick={onDelete}>Delete this claim</button></div>}
    </article>
  );
}

function AnswerLink({ cited, models, pupilId }: { cited: Cited; models: Models; pupilId: string }) {
  const model = models[cited.subject];
  const q = model.question(cited.question_id);
  return <a href={hrefIn(cited.subject, 'teacher', 'answer', pupilId, q.id, 'profile')}>{NAMES[cited.subject]} Q{q.number}, {model.marks(model.answer(pupilId, q.id))} of {q.marks}</a>;
}

function Evidence({ cited, models, pupilId, ring }: { cited: Cited; models: Models; pupilId: string; ring: boolean }) {
  const model = models[cited.subject];
  const answer = model.answer(pupilId, cited.question_id);
  return (
    <div className="p-evidence">
      <p><AnswerLink cited={cited} models={models} pupilId={pupilId} /> {cited.note}</p>
      <AnswerPage question={model.question(cited.question_id)} pupil={model.pupil(pupilId)} answer={ring ? answer : { ...answer, error_line: null }} small />
    </div>
  );
}
