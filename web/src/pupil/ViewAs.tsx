import { go, href } from '../shared/route';
import { useStore } from '../shared/store';
import type { Pupil } from '../shared/types';

/** The demo only: choose whose screens to see. */
export function ViewAs({ pupil, screen }: { pupil: Pupil; screen: string }) {
  const { model } = useStore();
  return (
    <div className="row pupil-view-as" role="group" aria-label="View as">
      <span className="muted">View as</span>
      {[...new Set([...model.pupils.slice(0, 6), ...model.suggestedHandBacks.map((s) => s.pupil)])].map((p) => (
        <a key={p.id} className={p.id === pupil.id ? 'btn btn-primary' : 'btn'} href={href('pupil', p.id, screen)} aria-current={p.id === pupil.id ? 'true' : undefined}>
          {p.name.split(' ')[0]}
        </a>
      ))}
      <label className="row">
        <span className="muted">All pupils</span>
        <select value={pupil.id} onChange={(e) => go('pupil', e.target.value, screen)}>
          {model.pupils.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
        </select>
      </label>
    </div>
  );
}
