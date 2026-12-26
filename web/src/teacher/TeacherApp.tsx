import { useEffect, useRef } from 'react';
import { href, useRoute } from '../shared/route';
import { useStore } from '../shared/store';
import { AnswerScreen, ReviewScreen } from './AnswerScreens';
import { ClassScreen } from './ClassScreen';
import { answerName, findAnswer, nextHref } from './common';
import { HandBackScreen } from './HandBackScreen';
import { PupilsScreen } from './PupilsScreen';
import { QuestionsScreen } from './QuestionsScreen';
import { ReleaseScreen } from './ReleaseScreen';
import './teacher.css';

export function TeacherApp() {
  const { model } = useStore();
  const [, section = '', first, second, from] = useRoute();
  const path = [section, first, second].join('/');
  const root = useRef<HTMLDivElement>(null);
  const lastPath = useRef(path);
  const cameFrom = useRef({ href: href('teacher'), label: 'Back to the class' });

  // Remember the list that the teacher was on, so that an answer can link back to it.
  if (section === 'questions') cameFrom.current = { href: href('teacher', 'questions', ...(first ? [first] : [])), label: 'Back to the question' };
  else if (section === 'pupils') cameFrom.current = { href: href('teacher', 'pupils', ...(first ? [first] : [])), label: 'Back to the pupil' };
  else if (section !== 'answer') cameFrom.current = { href: href('teacher'), label: 'Back to the class' };

  // A new screen starts at the top. If the focused control went away, focus moves to the heading.
  useEffect(() => {
    if (lastPath.current === path) return;
    lastPath.current = path;
    document.documentElement.scrollTop = 0;
    if (document.activeElement === document.body) root.current?.querySelector('h1')?.focus({ preventScroll: true });
  }, [path]);

  const next = model.nextToCheck;
  const left = model.queue.length - model.doneCount(model.queue) + model.openHandBacks.length;
  const tabs = [
    ['', 'Class', href('teacher')],
    ['review', left ? `Review (${left})` : 'Review', nextHref(model)],
    ['questions', 'Questions', href('teacher', 'questions')],
    ['pupils', 'Pupils', href('teacher', 'pupils')],
  ] as const;

  let screen = <ClassScreen />;
  let tab: string | null = '';
  if (section === 'review') {
    tab = 'review';
    const asked = findAnswer(model, first, second);
    const answer = asked && model.queue.includes(asked) ? asked : next ?? model.queue[0];
    screen = answer ? <ReviewScreen answer={answer} /> : <ReleaseScreen />;
  } else if (section === 'hand-back') {
    tab = 'review';
    const paper = model.suggestedHandBacks.find((s) => s.pupil.id === first);
    screen = paper ? <HandBackScreen key={paper.pupil.id} paper={paper} /> : <ReleaseScreen />;
  } else if (section === 'release') {
    tab = 'review';
    screen = <ReleaseScreen />;
  } else if (section === 'questions') {
    tab = 'questions';
    screen = <QuestionsScreen questionId={first} />;
  } else if (section === 'pupils') {
    tab = 'pupils';
    screen = <PupilsScreen pupilId={first} />;
  } else if (section === 'answer') {
    const answer = findAnswer(model, first, second);
    const paper = answer && model.handBack(answer.pupil_id) ? model.suggestedHandBacks.find((s) => s.pupil.id === answer.pupil_id) : undefined;
    if (paper) {
      tab = 'review'; // A paper with no marks has one screen, not one for each answer.
      screen = <HandBackScreen key={paper.pupil.id} paper={paper} />;
    } else if (answer) {
      tab = null; // One answer belongs to no tab.
      screen = <AnswerScreen key={answerName(model, answer)} answer={answer} back={from === 'profile' && first ? { href: href('profile', first), label: 'Back to the profile' } : from === 'ten' && first ? { href: `#/ten/patterns/${first}`, label: 'Back to the patterns' } : cameFrom.current} />;
    }
  }

  return (
    <div className="t-root" ref={root}>
      <nav className="tabs" aria-label="Screens">
        {tabs.map(([id, label, to]) => <a key={id} href={to} aria-current={tab === id ? 'page' : undefined}>{label}</a>)}
      </nav>
      {screen}
    </div>
  );
}
