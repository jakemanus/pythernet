// The study plan: a few units in the order to do them, and which one you're on. The big button at the bottom follows it.
import type { Course, Unit } from '../course/course'
import type { Progress } from '../engine/engine'
import './PlanCard.css'

type Props = {
  plan: NonNullable<Course['plan']>
  units: Unit[]
  progress: NonNullable<Progress['plan']>
  /** title of the lesson or lab the big button opens */
  next?: string
  onFollow: (following: boolean) => void
}

export function PlanCard({ plan, units, progress, next, onFollow }: Props) {
  const { following, parts } = progress
  const now = parts.findIndex((p) => p.done < p.total)
  const finished = now < 0
  return (
    <section className={`plan${following && !finished ? ' is-on' : ''}`} aria-label="Study plan">
      <p className="plan__kind">{finished ? 'Study plan: done' : following ? `Study plan: part ${now + 1} of ${parts.length}` : 'Study plan'}</p>
      <h2>{plan.title}</h2>
      {!following && !finished && <p className="plan__note">{plan.about}</p>}
      <ol className="plan__parts">
        {parts.map((p, i) => {
          const done = p.done === p.total
          return (
            <li key={p.unitId} className={done ? 'is-done' : following && i === now ? 'is-now' : undefined} aria-current={following && i === now ? 'step' : undefined}>
              <span>{units.find((u) => u.id === p.unitId)?.title}</span>
              <span className="plan__count">{done ? 'done' : `${p.done} of ${p.total}`}</span>
            </li>
          )
        })}
      </ol>
      {!finished && !following && (
        <>
          <button type="button" className="secondary secondary--wide" onClick={() => onFollow(true)}>
            Follow this plan
          </button>
          <p className="plan__note">Opens all of these now, whatever you've finished. You keep your place in the course.</p>
        </>
      )}
      {!finished && following && (
        <>
          <p className="plan__note">Up next: <b>{next}</b>. Tap the green button at the bottom.</p>
          <button type="button" className="plan__leave" onClick={() => onFollow(false)}>
            Go back to the course order
          </button>
        </>
      )}
    </section>
  )
}
