// What a question's code is made of: what every variable holds, then what every function and symbol does.
// Nobody should have to guess whether something is a list, text or a number.
import type { Explained } from '../course/course'

export function CodeGuide({ step }: { step: Explained }) {
  const names = step.names ?? []
  const pieces = step.pieces ?? []
  const heading = step.names_heading ?? 'What each name holds'
  return (
    <>
      {names.length > 0 && (
        <section className="holds" aria-label={heading}>
          <p className="holds__head">{heading}</p>
          <dl>
            {names.map((n, i) => (
              <div key={i} className="holds__row">
                <dt>{n.name}</dt>
                <dd>
                  {n.what}
                  {n.value && !n.value.includes('\n') && <>: <code>{n.value}</code></>}
                  {n.value.includes('\n') && <pre tabIndex={0}>{n.value}</pre>}
                  {n.more && <span className="holds__more">{n.more}</span>}
                </dd>
              </div>
            ))}
          </dl>
        </section>
      )}
      {pieces.length > 0 && (
        <details className="pieces">
          <summary>What each piece of code does ({pieces.length})</summary>
          <ul className="prose">
            {/* trusted, authored HTML from our own content pipeline */}
            {pieces.map((p) => (
              <li key={p} dangerouslySetInnerHTML={{ __html: p }} />
            ))}
          </ul>
        </details>
      )}
    </>
  )
}
