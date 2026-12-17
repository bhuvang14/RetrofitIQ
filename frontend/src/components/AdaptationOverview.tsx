import { useEffect, useState } from 'react'
import { simulate, USE_MOCK } from '../api/simulate'
import { costRange, money, number } from '../format'
import type { SimulateResponse } from '../types'
import CategoryTag from './CategoryTag'

const RAIN_MM = [10, 15, 20, 25, 30, 35, 40]
const lossOf = (r: SimulateResponse) => r.comparison.find((m) => m.key === 'service_loss')!

type Point = { rain: number; today: number; upgraded: number }

/** The same plan tried in lighter and heavier rain, each point a full backend run. */
function useSweep(result: SimulateResponse, wanted: boolean) {
  const [points, setPoints] = useState<Point[] | null>(null)
  useEffect(() => {
    let current = true
    setPoints(null)
    // seven extra runs, so only when asked for
    if (!wanted || USE_MOCK) return
    Promise.all(RAIN_MM.map(async (rain) => {
      const run = await simulate({
        ...result.request,
        rainfall: { ...result.request.rainfall, rain_depth_mm: rain },
        upgrade_ids: result.after.upgrade_ids,
      })
      return { rain, today: lossOf(run).baseline, upgraded: lossOf(run).after }
    })).then((found) => current && setPoints(found)).catch(() => current && setPoints([]))
    return () => { current = false }
  }, [result.run_id, wanted])
  return points
}

function Chart({ points }: { points: Point[] }) {
  const top = Math.max(1, ...points.flatMap((p) => [p.today, p.upgraded]))
  const x = (i: number) => 45 + (i * 520) / (points.length - 1)
  const y = (value: number) => 190 - (value / top) * 165
  const path = (key: 'today' | 'upgraded') => points.map((p, i) => `${x(i)},${y(p[key])}`).join(' ')
  return (
    <svg viewBox="0 0 600 225" role="img" aria-label="Service loss at different rainfall depths">
      {[0, top / 2, top].map((value) => (
        <g key={value} className="grid">
          <line x1={45} x2={565} y1={y(value)} y2={y(value)} />
          <text x={36} y={y(value) + 4} textAnchor="end">{+value.toFixed(0)}</text>
        </g>
      ))}
      {points.map((p, i) => <text key={p.rain} x={x(i)} y={212} textAnchor="middle">{p.rain} mm</text>)}
      <polyline className="today" points={path('today')} />
      <polyline className="upgraded" points={path('upgraded')} />
      {points.map((p, i) => (
        <g key={p.rain}>
          <circle className="today" cx={x(i)} cy={y(p.today)} r={4}><title>{`${p.rain} mm today: ${p.today}`}</title></circle>
          <circle className="upgraded" cx={x(i)} cy={y(p.upgraded)} r={4}><title>{`${p.rain} mm upgraded: ${p.upgraded}`}</title></circle>
        </g>
      ))}
    </svg>
  )
}

interface Props {
  result: SimulateResponse
  busy: boolean
  onUpgrades: (ids: string[] | null) => void
  onEquity: (on: boolean) => void
}

export default function AdaptationOverview({ result, busy, onUpgrades, onEquity }: Props) {
  const [wanted, setWanted] = useState(false)
  const points = useSweep(result, wanted)
  const { options, budget_inr, spent_inr } = result.intervention
  const loss = lossOf(result)
  const flip = (id: string) => {
    const next = new Set(options.filter((o) => o.selected).map((o) => o.upgrade_id))
    if (!next.delete(id)) next.add(id)
    onUpgrades([...next])
  }
  return (
    <section className="adapt" aria-label="Adaptation overview">
      <div className="card measures">
        <h2>Adaptation measures</h2>
        {options.map((o) => (
          <label key={o.upgrade_id} className="switch">
            <span>{o.label} <CategoryTag category={o.category} /><small title={o.cost_basis}>{money(o.cost_inr)} {costRange(o) && `(${costRange(o)})`}</small></span>
            <input type="checkbox" role="switch" checked={o.selected} onChange={() => flip(o.upgrade_id)}
              disabled={busy || (!o.selected && spent_inr + o.cost_inr > budget_inr)} />
          </label>
        ))}
        <p>{money(spent_inr)} of {money(budget_inr)} used (estimated costs)</p>
        {result.equity.available && (
          <label className="check">
            <input type="checkbox" checked={result.equity.enabled} disabled={busy}
              onChange={(e) => onEquity(e.target.checked)} />
            Weight by people affected (assumed numbers)
          </label>
        )}
        <button type="button" disabled={busy} onClick={() => onUpgrades(null)}>Use the best plan</button>
      </div>
      <div>
        <div className="figures">
          <div><span>Loss today</span><strong>{number(loss.baseline)}</strong></div>
          <div><span>With upgrades</span><strong>{number(loss.after)}</strong></div>
          <div><span>Loss avoided</span><strong className="good">{number(loss.baseline - loss.after)}</strong></div>
        </div>
        <div className="card chart">
          <h2>Service loss as the rain gets heavier</h2>
          <p className="legend"><span className="dot today" /> Today <span className="dot upgraded" /> With the switched-on upgrades</p>
          {!wanted ? <button type="button" onClick={() => setWanted(true)}>Compare 10 to 40 mm of rain</button>
            : !points ? <p role="status">Trying each rainfall…</p>
              : points.length ? <Chart points={points} /> : <p>The rainfall comparison could not be run.</p>}
          <p className="hint">Priority points lost, over one hour. A what-if on assumed capacities, not a climate projection.</p>
        </div>
      </div>
    </section>
  )
}
