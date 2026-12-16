import type { Frame, SimulateResponse } from '../types'

const failed = (frame: Frame, id: string) => {
  const entry = frame.assets[id]
  return (entry?.state ?? 'normal') !== 'normal' || (entry?.overflow_m3 ?? 0) > 0
}

function Net({ result, frame, title }: { result: SimulateResponse; frame: Frame; title: string }) {
  const { assets, links } = result.network
  const byId = new Map(assets.map((a) => [a.asset_id, a]))
  const width = Math.max(...assets.map((a) => a.x)) + 50
  const height = Math.max(...assets.map((a) => a.y)) + 50
  const count = assets.filter((a) => failed(frame, a.asset_id)).length
  return (
    <figure>
      <svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label={`${title}: ${count} failed`}>
        {links.map((l) => {
          const from = byId.get(l.from)
          const to = byId.get(l.to)
          if (!from || !to) return null
          const hit = failed(frame, l.from) && failed(frame, l.to)
          return (
            <line key={`${l.kind}-${l.from}-${l.to}`} x1={from.x} y1={from.y} x2={to.x} y2={to.y}
              className={hit ? 'edge hit' : 'edge'} />
          )
        })}
        {assets.map((a) => (
          <g key={a.asset_id} className={failed(frame, a.asset_id) ? 'unit hit' : 'unit'}
            transform={`translate(${a.x} ${a.y})`}>
            <title>{a.label}</title>
            <circle r={19} />
            <text y={5}>{a.code.length > 3 ? a.code[0] : a.code}</text>
          </g>
        ))}
      </svg>
      <figcaption>{count} of {assets.length} failed</figcaption>
    </figure>
  )
}

/** The failure spreading through the network, one row for each model stage. */
export default function CascadeStages({ result }: { result: SimulateResponse }) {
  const frames = result.baseline.frames
  return (
    <section className="card cascade" aria-label="Cascading failure stages">
      <h2>Cascading failure process</h2>
      {([
        ['1. Initial stage', frames[0], frames[1]],
        ['2. Expansion stage', frames[1], frames[3]],
        ['3. With upgrades', frames[3], result.after.frames[3]],
      ] as [string, Frame, Frame][]).map(([name, from, to]) => (
        <div className="cascade-row" key={name}>
          <Net result={result} frame={from} title={`Before: ${name}`} />
          <div className="cascade-arrow"><strong>{name}</strong><span aria-hidden="true">➜</span></div>
          <Net result={result} frame={to} title={`After: ${name}`} />
        </div>
      ))}
      <p className="legend">
        <span className="dot hit" /> Failed, blocked or overflowing <span className="dot" /> Normal. These are model
        stages, not clock time.
      </p>
    </section>
  )
}
