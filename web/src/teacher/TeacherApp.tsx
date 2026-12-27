import { useEffect, useRef } from 'react';
import { placeName } from '../shared/Evidence';
import type { ClassModel } from '../shared/model';
import { ALL, GROUPS, go, parts, teacherHref, useRoute } from '../shared/route';
import { SubjectTabs } from '../shared/Choose';
import { HomeworkProvider, useApp, useHomeworks } from '../shared/store';
import type { Group } from '../shared/types';
import { AnswerScreen, ReviewScreen } from './AnswerScreens';
import { ClassScreen } from './ClassScreen';
import { Heading } from './common';
import { HandBackScreen } from './HandBackScreen';
import { PupilScreen } from './PupilScreen';
import { QuestionScreen } from './QuestionScreen';
import { ReleaseScreen } from './ReleaseScreen';
import { SubjectScreen } from './SubjectScreen';
import './teacher.css';

export interface Back { href: string; label: string }
const TASKS = ['question', 'check', 'release'];

/** Four views from two choices: all the subjects or one, and the whole class or one pupil. */
export function TeacherApp() {
  const [, inGroup, inSubject, third = '', homework = '', ...rest] = useRoute();
  const { classes } = useApp();
  const group: Group = inGroup === '9S' ? '9S' : '9T';
  const view = classes[group];
  const subject = view.subject(inSubject);
  const pupil = view.pupil(third);
  const open = subject && view.homework(homework) && parts(homework).subject === subject.id ? homework : null;
  const task = open && (TASKS.includes(third) ? third : pupil && rest[0] ? 'answer' : null);

  // An answer links back to the screen that it came from.
  const here = window.location.hash;
  const back = useRef<Back>({ href: teacherHref(group, subject?.id), label: 'Back to the class' });
  if (!task) back.current = { href: here || teacherHref(group), label: pupil ? `Back to ${pupil.name}` : 'Back to the class' };
  else if (task === 'question') back.current = { href: here, label: 'Back to the question' };

  // A new screen starts at the top. If the focused control went away, focus moves to the heading.
  const root = useRef<HTMLDivElement>(null);
  const last = useRef(here);
  useEffect(() => {
    if (last.current === here) return;
    last.current = here;
    document.documentElement.scrollTop = 0;
    if (document.activeElement === document.body) root.current?.querySelector('h1')?.focus({ preventScroll: true });
  }, [here]);

  return (
    <div className="t-root" ref={root}>
      <div className="stack">
        <div className="row choose-row">
          <nav className="pills" aria-label="Class">
            {GROUPS.map((g) => <a key={g} href={teacherHref(g, subject?.id)} aria-current={g === group ? 'page' : undefined}>Class {g}</a>)}
          </nav>
          <label className="choose">Pupil
            <select value={pupil?.id ?? ''} onChange={(e) => go(teacherHref(group, subject?.id, e.target.value || undefined))}>
              <option value="">Whole class</option>
              {view.pupils.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
            </select>
          </label>
        </div>
        <SubjectTabs view={view} subject={subject?.id ?? ALL} hrefOf={(s) => teacherHref(group, s, pupil?.id)} />
      </div>
      {task ? <Homework name={open} task={task} pupilId={task === 'answer' ? third : rest[0]} questionId={task === 'answer' ? rest[0] : task === 'question' ? rest[0] : rest[1]} back={back.current} />
        : pupil ? <PupilScreen view={view} pupil={pupil} subject={subject} />
          : subject ? <SubjectScreen view={view} subject={subject} /> : <ClassScreen view={view} />}
    </div>
  );
}

/** The screens that need the pages and the feedback of one homework. */
function Homework({ name, ...rest }: { name: string; task: string; pupilId?: string; questionId?: string; back: Back }) {
  const { models, error } = useHomeworks([name]);
  if (error) return <Heading sub={`Reload the page. (${error})`}>The homework did not load</Heading>;
  const model = models?.[0];
  return model ? <HomeworkProvider model={model}><Task model={model} {...rest} /></HomeworkProvider> : <Heading>Homework</Heading>;
}

function Task({ model, task, pupilId, questionId, back }: { model: ClassModel; task: string; pupilId?: string; questionId?: string; back: Back }) {
  const { classes } = useApp();
  const place = placeName(classes[parts(model.name).group], model.name);
  const answer = model.find(pupilId, questionId);
  const paper = (id?: string) => model.suggestedHandBacks.find((s) => s.pupil.id === id);
  if (task === 'question') return <QuestionScreen questionId={questionId} place={place} back={teacherHref(parts(model.name).group, parts(model.name).subject)} />;
  if (task === 'answer') {
    if (!answer) return <Heading>There is no such answer</Heading>;
    const messy = model.handBack(answer.pupil_id) && paper(answer.pupil_id); // A paper with no marks has one screen, not one for each answer.
    return messy ? <HandBackScreen paper={messy} place={place} /> : <AnswerScreen key={`${pupilId}/${questionId}`} answer={answer} place={place} back={back} />;
  }
  if (task === 'check') {
    const messy = !questionId && (paper(pupilId) ?? (pupilId ? undefined : model.openHandBacks[0]));
    if (messy) return <HandBackScreen key={messy.pupil.id} paper={messy} place={place} />;
    const next = answer && model.queue.includes(answer) ? answer : model.nextToCheck;
    if (next) return <ReviewScreen answer={next} place={place} />;
  }
  return <ReleaseScreen place={place} />;
}
