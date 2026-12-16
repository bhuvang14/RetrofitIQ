import { useState } from 'react'
import scene3d from '../scene/koramangala.json'
import type { SimulateResponse } from '../types'
import { BUILDINGS, exposure } from './City3D'

const [LAT0, LON0] = scene3d.origin
const line = (points: number[][]) => points.map((p) => p.join(',')).join(' ')

/** Every mapped building, coloured by what reaches it, with the counts beside it. */
export default function RiskMap({ result }: { result: SimulateResponse }) {
  const [upgraded, setUpgraded] = useState(false)
  const frame = (upgraded ? result.after : result.baseline).frames[3]
  const threshold = result.request.thresholds?.road_overflow_m3 ?? 30
  const kinds = BUILDINGS.map((b) => exposure(b, frame, threshold) ?? 'clear')
  const count = (kind: string) => kinds.filter((k) => k === kind).length
  const places = result.network.assets.filter((a) => a.kind === 'facility')
  const down = (id: string) => (frame.assets[id]?.state ?? 'normal') !== 'normal'
  return (
    <section className="card riskmap" aria-label="Building risk map">
      <div className="riskmap-head">
        <h2>Which buildings are near trouble</h2>
        <div>
          <button type="button" aria-pressed={!upgraded} onClick={() => setUpgraded(false)}>Today</button>
          <button type="button" aria-pressed={upgraded} onClick={() => setUpgraded(true)}>With upgrades</button>
        </div>
      </div>
      <div className="riskmap-body">
        <div className="scores">
          <div className="score road"><strong>{count('road')}</strong>On a blocked road</div>
          <div className="score water"><strong>{count('water')}</strong>By an overflowing drain</div>
          <div className="score clear"><strong>{count('clear')}</strong>Not near the flooding</div>
          <ul>
            {places.map((p) => (
              <li key={p.asset_id} className={down(p.asset_id) ? 'down' : ''}>
                {p.label.split(',')[0]}<b>{down(p.asset_id) ? 'without service' : 'served'}</b>
              </li>
            ))}
          </ul>
        </div>
        <svg viewBox="-430 -900 860 1520" role="img" aria-label="Map of buildings by exposure">
          {scene3d.streets.map((s, i) => <polyline key={i} className="street" points={line(s.p)} strokeWidth={s.w} />)}
          {scene3d.drains.map((d, i) => <polyline key={i} className="drain" points={line(d)} />)}
          {BUILDINGS.map((b, i) => <polygon key={i} className={kinds[i]} points={line(b.p)} />)}
          {places.map((p) => {
            const x = (p.lon! - LON0) * 108_500
            const y = (LAT0 - p.lat!) * 110_900
            return (
              <g key={p.asset_id} className={down(p.asset_id) ? 'place down' : 'place'} transform={`translate(${x} ${y})`}>
                <circle r={16} />
                <text y={-24}>{p.label.split(',')[0]}</text>
              </g>
            )
          })}
        </svg>
      </div>
      <p className="hint">
        Counts buildings near a drain overflowing by {threshold} m³ or more, or on a blocked road. It is not a
        household survey or a finding that a building floods. {scene3d.attribution}
      </p>
    </section>
  )
}
