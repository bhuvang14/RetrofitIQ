import { lazy, Suspense, useEffect, useState } from 'react'
import { getCityCatchments, SimulateError, simulateCity, USE_MOCK } from '../api/simulate'
import ProvenanceShare from '../components/ProvenanceShare'
import Safe3D from '../components/Safe3D'
import { number } from '../format'
import type { CityCatalogue, CityResult } from '../types'

const CityMap = lazy(() => import('../components/CityMap'))
const CAN_DRAW_MAP = typeof WebGL2RenderingContext !== 'undefined'
const SHOWN = 15
const message = (error: unknown) => (error instanceof SimulateError ? error.message : 'Something went wrong.')

/** The whole drain network on a map, simulated one catchment at a time. */
export default function City({ onOpen }: { onOpen?: (areaId: string) => Promise<void> }) {
  const [catalogue, setCatalogue] = useState<CityCatalogue | null>(null)
  const [id, setId] = useState('c001')
  const [rain, setRain] = useState('30')
  const [upstream, setUpstream] = useState<string | null>(null)
  const [result, setResult] = useState<CityResult | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [focus, setFocus] = useState<{ lat: number; lon: number } | null>(null)

  const load = () => {
    setError(null)
    getCityCatchments().then(setCatalogue, (e) => setError(message(e)))
  }
  useEffect(() => { if (!USE_MOCK) load() }, [])

  const select = (next: string, drain: string | null = null) => {
    setId(next)
    setUpstream(drain)
    setResult(null)
    setFocus(null)
  }

  const run = async () => {
    setBusy(true)
    setError(null)
    try {
      setResult(await simulateCity({ catchment_id: id, rain_depth_mm: Number(rain), ...(upstream ? { upstream_of: upstream } : {}) }))
    } catch (e) {
      setResult(null)
      setError(message(e))
    } finally {
      setBusy(false)
    }
  }

  const open = async () => {
    setBusy(true)
    setError(null)
    try {
      await onOpen!(`area_${upstream}`)
    } catch (e) {
      setError(message(e))
      setBusy(false)
    }
  }

  const catchment = catalogue?.catchments.find((c) => c.catchment_id === id)
  const summary = result?.summary
  const rainOk = rain.trim() !== '' && Number(rain) >= 0 && Number(rain) <= 500

  return (
    <>
      <div className="page-head">
        <h1>The city's drains, one catchment at a time</h1>
        <p>Pick a catchment, set the rain and run it. Click a drain on the map to simulate only what flows into it, or to open its neighbourhood in the dashboard with a 3D view.</p>
      </div>
      <p className="notice warning">
        Screening only. Catchments are derived from connected drain lines, and capacities and flow direction are
        assumed, so these results do not say which streets really flood.
      </p>
      {USE_MOCK && <p className="notice">The city screen needs the backend; it is not available in mock mode.</p>}
      {!catalogue && !error && !USE_MOCK && <p className="notice" role="status">Loading catchments…</p>}
      {error && (
        <div className="notice warning" role="alert">
          <p>{error}</p>
          <button type="button" onClick={() => (catalogue ? void run() : load())}>{catalogue ? 'Run the catchment' : 'Try again'}</button>
        </div>
      )}
      {catalogue && catchment && (
        <>
          <form className="card city-controls" onSubmit={(e) => { e.preventDefault(); void run() }}>
            <label>Catchment
              <select value={id} disabled={busy} onChange={(e) => select(e.target.value)}>
                {catalogue.catchments.map((c) => <option key={c.catchment_id} value={c.catchment_id}>{c.catchment_id}: {c.name}</option>)}
              </select>
            </label>
            <label>Rain in one hour (mm)
              <input type="number" min={0} max={500} step={5} value={rain} disabled={busy} onChange={(e) => { setRain(e.target.value); setResult(null) }} />
            </label>
            <button type="submit" className="primary-cta" disabled={busy || !rainOk}>{busy ? 'Running…' : 'Run catchment'}</button>
            {upstream && <button type="button" disabled={busy} onClick={() => select(id)}>Only what flows into {upstream} ✕</button>}
            {onOpen && <button type="button" className="primary-cta" disabled={busy || !upstream} onClick={() => void open()}>Open in dashboard (3D)</button>}
            {onOpen && !upstream && <p className="hint">To see one neighbourhood in 3D, click a drain on the map first.</p>}
          </form>
          <p className="hint">
            {number(catchment.drains)} drain reaches, {number(catchment.roads)} road points and {number(catchment.facilities)} facilities.
            Its {number(catchment.tertiary_km)} km of tertiary drains are shown when zoomed in but not simulated.
          </p>

          <p className="hint">Zoom in to see buildings in 3D anywhere in the city. Right-drag to tilt and turn. Many building heights are placeholders, not measured.</p>

          {CAN_DRAW_MAP ? (
            <Safe3D>
              <Suspense fallback={<p className="notice" role="status">Loading the map…</p>}>
                <CityMap catchment={catchment} result={result} focus={focus}
                  onDrain={(drain, owner) => select(owner, drain)} />
              </Suspense>
            </Safe3D>
          ) : (
            <p className="notice">This browser cannot draw the map. The figures and tables below still work.</p>
          )}

          {summary && result && (
            <>
              <ul className="city-figures" aria-label="Impact">
                <li><strong>{number(summary.overflowing_drains)}</strong>drain reaches overflowing</li>
                <li><strong>{number(summary.blocked_roads)}</strong>road points disrupted</li>
                <li><strong>{number(summary.facilities_lost)}</strong>facilities cut off</li>
                <li><strong>{number(summary.people_affected)}</strong>people relying on them (assumed)</li>
              </ul>
              <ProvenanceShare summary={result.provenance_summary} />
              <section className="card" aria-label="Choke points">
                <h2>Assets whose failure alone loses the most</h2>
                <p className="hint">Modelled with no storm. Select one to see it on the map.</p>
                {result.choke_points.length === 0 ? <p>No single asset failure loses a service here.</p> : (
                  <ol>
                    {result.choke_points.slice(0, SHOWN).map((c) => (
                      <li key={c.asset_id}>
                        <button type="button" onClick={() => setFocus({ lat: c.lat, lon: c.lon })}>{c.label}</button> {number(c.score)}
                      </li>
                    ))}
                  </ol>
                )}
              </section>
              <details className="card">
                <summary>Assumptions and limitations of this run</summary>
                <ul>{[...result.limitations, ...result.assumptions].map((text) => <li key={text}>{text}</li>)}</ul>
              </details>
              <p className="hint">Run {result.run_id}, dataset {result.dataset_version}.</p>
            </>
          )}
        </>
      )}
    </>
  )
}
