import { hasScene } from '../scene/useScene'
import { useEffect, useRef, useState } from 'react'
import { money, number } from '../format'
import type { SimulateResponse } from '../types'
import AssetMap from './AssetMap'
import Replay from './Replay'
import RetrofitRanking from './RetrofitRanking'

interface Props {
  result: SimulateResponse
  busy: boolean
  onRain: (mm: number) => void
  onBudget: (inr: number) => void
}

/** Comparison measures shown large, in the words a visitor would use. */
const SUMMARY: [key: string, label: string][] = [
  ['blocked_road_count', 'Road segments disrupted'],
  ['lost_facility_count', 'Facilities cut off'],
  ['people_affected', 'People affected (assumed)'],
]
const GUIDE_RAIN_MM = 30
const GUIDE_STEP_MS = 1800

function Slider({ label, value, max, step, show, disabled, onCommit }: {
  label: string
  value: number
  max: number
  step: number
  show: (v: number) => string
  disabled: boolean
  onCommit: (v: number) => void
}) {
  const [draft, setDraft] = useState(value)
  useEffect(() => setDraft(value), [value])
  const commit = () => { if (draft !== value) onCommit(draft) }
  return (
    <label className="hero-slider">
      <span>{label}: <strong>{show(draft)}</strong></span>
      <input type="range" min={0} max={max} step={step} value={draft} disabled={disabled} aria-label={label}
        onChange={(e) => setDraft(Number(e.target.value))} onPointerUp={commit} onKeyUp={commit} onBlur={commit} />
    </label>
  )
}

/** The demo in one place: set the storm and budget, watch the cascade, see what to fix. */
export default function ImpactHero({ result, busy, onRain, onBudget }: Props) {
  const [step, setStep] = useState(3)
  const [upgraded, setUpgraded] = useState(false)
  const [focus, setFocus] = useState<string | null>(null)
  const [guide, setGuide] = useState<number | null>(null)
  const mapBox = useRef<HTMLDivElement>(null)

  const { assets, links } = result.network
  const run = upgraded ? result.after : result.baseline
  const metrics = new Map(result.comparison.map((m) => [m.key, m]))
  const chosen = result.intervention.options.filter((o) => o.selected)
  const show = () => mapBox.current?.scrollIntoView?.({ behavior: 'smooth', block: 'nearest' })

  // in the second part of the guided demo the stages advance by themselves
  useEffect(() => {
    if (guide !== 1 || step >= 3) return
    const timer = setTimeout(() => setStep(step + 1), GUIDE_STEP_MS)
    return () => clearTimeout(timer)
  }, [guide, step])

  const go = (next: number | null) => {
    setGuide(next)
    setFocus(null)
    if (next === null) return
    setUpgraded(next === 2)
    setStep(next === 1 ? 0 : 3)
    if (next === 0 && result.request.rainfall.rain_depth_mm !== GUIDE_RAIN_MM) onRain(GUIDE_RAIN_MM)
    if (next === 2) setFocus(chosen[0]?.target_asset_id ?? null)
    show()
  }

  const value = (key: string) => metrics.get(key)
  const guideText = guide === null ? null : [
    `The storm: ${result.request.rainfall.rain_depth_mm} mm in ${result.request.rainfall.duration_hours} h. With no upgrades the model shows ${number(value('blocked_road_count')?.baseline ?? 0)} road segments disrupted and ${number(value('lost_facility_count')?.baseline ?? 0)} facilities cut off.`,
    'The cascade, stage by stage: drains overflow, roads are blocked, then places lose their service. These are model stages, not clock time.',
    chosen.length
      ? `The fix: ${chosen.map((o) => o.label).join(' + ')}. Facilities cut off go from ${number(value('lost_facility_count')?.baseline ?? 0)} to ${number(value('lost_facility_count')?.after ?? 0)} in this model.`
      : 'No affordable upgrade reduces the service loss in this scenario. Try a larger budget.',
  ][guide]

  return (
    <section className="hero" aria-label="Scenario and impact summary">
      <div className="card hero-controls">
        <Slider label="Rain in one hour" value={result.request.rainfall.rain_depth_mm} max={60} step={5}
          show={(v) => `${v} mm`} disabled={busy} onCommit={onRain} />
        <Slider label="Budget" value={result.intervention.budget_inr}
          max={Math.max(100_000_000, result.intervention.budget_inr)} step={2_500_000} show={money}
          disabled={busy} onCommit={onBudget} />
        <button type="button" className="primary-cta" disabled={busy} onClick={() => go(0)}>▶ Start guided demo</button>
        {hasScene(result.request.area_id) && (
          <button type="button"
            onClick={() => document.getElementById('view-3d')?.scrollIntoView?.({ behavior: 'smooth' })}>Open the 3D view</button>
        )}
        {busy && <p role="status">Recalculating…</p>}
      </div>

      {guide !== null && (
        <div className="card guide" role="group" aria-label="Guided demo">
          <strong>Step {guide + 1} of 3</strong>
          <p>{guideText}</p>
          <button type="button" disabled={guide === 0} onClick={() => go(guide - 1)}>Back</button>{' '}
          <button type="button" disabled={busy} onClick={() => go(guide === 2 ? null : guide + 1)}>
            {guide === 2 ? 'Finish' : 'Next'}
          </button>{' '}
          <button type="button" onClick={() => go(null)}>Close</button>
        </div>
      )}

      <div className="tiles hero-figures" aria-label="Impact before and after upgrades">
        {SUMMARY.map(([key, label]) => {
          const metric = value(key)
          if (!metric) return null
          return (
            <div className="tile" key={key}>
              <span>{label}</span>
              <strong>{number(metric.baseline)} → {number(metric.after)}</strong>
              <span>today → with upgrades</span>
            </div>
          )
        })}
      </div>

      <div ref={mapBox}>
        <div className="map-switch" role="group" aria-label="Before or after">
          <button type="button" aria-pressed={!upgraded} onClick={() => setUpgraded(false)}>Today</button>
          <button type="button" aria-pressed={upgraded} onClick={() => setUpgraded(true)}>With upgrades</button>
        </div>
        <Replay frames={run.frames} step={step} onStep={setStep} />
        <AssetMap assets={assets} links={links} frame={run.frames[step]} focus={focus} />
      </div>

      <RetrofitRanking result={result} onSelect={(id) => { setFocus(id); show() }} />
    </section>
  )
}
