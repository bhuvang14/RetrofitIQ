import { hasScene } from '../scene/useScene'
import { lazy, Suspense } from 'react'
import ImpactHero from '../components/ImpactHero'
import Safe3D, { NO_3D } from '../components/Safe3D'
import ProvenanceBadge from '../components/ProvenanceBadge'
import { number } from '../format'
import type { Provenance, SimulateResponse } from '../types'
import { activeHazards, metric, nameOf } from './shared'

const LEGEND: [Provenance, string][] = [
  ['REAL_SOURCE_GEOMETRY', 'Geometry from a documented source, such as OpenStreetMap.'],
  ['ESTIMATED_ATTRIBUTE', 'Derived estimate, not field-verified.'],
  ['SYNTHETIC_ASSET', 'Invented asset, identity or location.'],
  ['USER_ASSUMPTION', 'A parameter or input someone chose.'],
  ['MODELLED_OUTPUT', 'Calculated by the model from the inputs above.'],
]

// the 3D library is large, so it loads only when the view can be drawn
const City3D = lazy(() => import('../components/City3D'))
const CAN_DRAW_3D = typeof WebGL2RenderingContext !== 'undefined'

const TILES = ['service_loss', 'lost_facility_count', 'blocked_road_count', 'overflow_volume_m3']

interface Props {
  result: SimulateResponse
  busy: boolean
  onScenario: (preset: string | null) => void
  onUpgrades: (ids: string[] | null) => void
  onRain: (mm: number) => void
  onBudget: (inr: number) => void
  onArea: (areaId: string) => Promise<void>
}

export default function Dashboard({ result, busy, onScenario, onUpgrades, onRain, onBudget, onArea }: Props) {
  const name = nameOf(result.network.assets)
  const counts = ['road', 'drain', 'power', 'facility'].map(
    (kind) => [kind, result.network.assets.filter((a) => a.kind === kind).length] as const,
  )
  const risks = result.choke_points.filter((c) => c.score > 0).slice(0, 5)

  return (
    <>
      <ImpactHero result={result} busy={busy} onRain={onRain} onBudget={onBudget} />
      {hasScene(result.request.area_id) && (
        <div id="view-3d">
          {CAN_DRAW_3D ? (
            <Safe3D>
              <Suspense fallback={<p className="notice" role="status">Loading the 3D view…</p>}>
                <City3D result={result} busy={busy} onScenario={onScenario} onUpgrades={onUpgrades} onArea={onArea} />
              </Suspense>
            </Safe3D>
          ) : <p className="notice" role="status">{NO_3D}</p>}
        </div>
      )}
      <h2>Urban Intelligence Dashboard</h2>
      <p>
        Active hazards: <strong>{activeHazards(result)}</strong> <ProvenanceBadge value="USER_ASSUMPTION" /> ·{' '}
        {counts.map(([kind, count]) => `${count} ${kind} asset${count === 1 ? '' : 's'}`).join(', ')}
      </p>
      <div className="tiles">
        {TILES.map((key) => {
          const m = metric(result, key)
          return (
            <div className="tile" key={key}>
              <span>{m.label}{m.unit ? ` (${m.unit})` : ''}</span>
              <strong>{number(m.baseline)}</strong>
              <span>baseline · {number(m.after)} with selected upgrades</span>{' '}
              <ProvenanceBadge value={m.provenance} />
            </div>
          )
        })}
      </div>
      <p className="hint">
        Upgrades are chosen to reduce service loss. Total overflow can still rise, because a protected
        drain passes more water downstream.
      </p>
      <div className="pair">
        <div>
          <section className="card">
            <h2>Risk indicators</h2>
            <p className="hint">Service lost if this asset alone fails (priority points).</p>
            <ol>
              {risks.map((c) => (
                <li key={c.asset_id}>{name(c.asset_id)}: {number(c.score)} <ProvenanceBadge value={c.provenance} /></li>
              ))}
            </ol>
          </section>
        </div>
        <div>
          <section className="card">
            <h2>Scenario summary</h2>
            <p>Baseline: {result.affected_assets.baseline.length} assets affected.</p>
            <p>With selected upgrades: {result.affected_assets.after.length} assets affected.</p>
            {result.indicators.air_quality && (
              <p>
                Air quality: {result.indicators.air_quality.band} (AQI {result.indicators.air_quality.aqi}),
                clinic demand ×{result.indicators.air_quality.clinic_demand_factor}{' '}
                <ProvenanceBadge value="USER_ASSUMPTION" />
              </p>
            )}
          </section>
          <section className="card" aria-label="Provenance legend">
            <h2>Provenance legend</h2>
            <ul>
              {LEGEND.map(([value, meaning]) => (
                <li key={value}><ProvenanceBadge value={value} /> {meaning}</li>
              ))}
            </ul>
          </section>
        </div>
      </div>
    </>
  )
}
