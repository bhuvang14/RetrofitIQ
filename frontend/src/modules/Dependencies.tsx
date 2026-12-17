import { useState } from 'react'
import AssetDetail from '../components/AssetDetail'
import CorridorView from '../components/CorridorView'
import ProvenanceBadge from '../components/ProvenanceBadge'
import Replay from '../components/Replay'
import StepImpacts from '../components/StepImpacts'
import { number } from '../format'
import type { SimulateResponse } from '../types'
import { nameOf } from './shared'

export default function Dependencies({ result }: { result: SimulateResponse }) {
  // open on the outcome: the first stage is always empty; Play starts again from it
  const [step, setStep] = useState(result.baseline.frames.length - 1)
  const [selected, setSelected] = useState<string | null>(null)
  const name = nameOf(result.network.assets)
  const before = result.baseline.frames[step]
  const after = result.after.frames[step]
  const asset = result.network.assets.find((a) => a.asset_id === selected)
  const reached = result.baseline.frames.slice(0, step + 1).map((f) => f.step)
  const events = result.cascade_events.baseline.filter((e) => reached.includes(e.step))
  const fired = new Set(events.map((e) => `${e.source}|${e.destination}|${e.type}`))
  const chokes = result.choke_points.filter((c) => c.score > 0)

  return (
    <>
      <h2>Infrastructure Dependency Engine</h2>
      <p className="hint">
        t0 to t3 are model stages (baseline, direct stress, cascade, service impact), not real timings.
      </p>
      <Replay frames={result.baseline.frames} step={step} onStep={setStep} />
      <div className="pair">
        <CorridorView title="Before (no upgrades)" assets={result.network.assets} links={result.network.links}
          frame={before} selected={selected} onSelect={setSelected} />
        <CorridorView title="After (selected upgrades)" assets={result.network.assets} links={result.network.links}
          frame={after} selected={selected} onSelect={setSelected} />
      </div>
      <p className="legend">
        Lines: <span className="key road">road</span> <span className="key drain">drain flow</span>{' '}
        <span className="key dependency">dependency</span> · assets <ProvenanceBadge value={result.network.assets[0].provenance} /> ·
        states <ProvenanceBadge value={before.provenance} />. Select an asset for details.
      </p>
      {asset && <AssetDetail asset={asset} before={before} after={after} />}
      <div className="pair">
        <StepImpacts title="Before" assets={result.network.assets} frame={before} />
        <StepImpacts title="After" assets={result.network.assets} frame={after} />
      </div>

      <section className="card" aria-label="Ranked choke points">
        <h2>Ranked choke points</h2>
        <p className="hint">Cascade score: service lost when that asset alone fails, with no storm.</p>
        {chokes.length === 0 ? <p>No single asset failure loses a service.</p> : (
          <ol>
            {chokes.map((c) => (
              <li key={c.asset_id}>
                <strong>{name(c.asset_id)}</strong>: {number(c.score)} <ProvenanceBadge value={c.provenance} />
              </li>
            ))}
          </ol>
        )}
      </section>

      <section className="card scroll" aria-label="Cascade events">
        <h2>Cascade events up to {before.label} (before upgrades)</h2>
        {events.length === 0 ? <p>Nothing has been triggered at this stage.</p> : (
          <ul>
            {events.map((e) => (
              <li key={`${e.source}-${e.destination}-${e.type}`}>
                {name(e.source)} → {name(e.destination)}: {e.effect} ({e.trigger}){' '}
                <ProvenanceBadge value={e.provenance} />
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="card scroll" aria-label="Dependencies">
        <h2>Directed dependencies ({result.dependencies.length})</h2>
        <p className="hint">Highlighted rows were triggered by the stage shown above.</p>
        <table>
          <thead>
            <tr><th>Source</th><th>Destination</th><th>Type</th><th>Trigger</th><th>Effect</th>
              <th>Provenance</th><th>Assumption</th></tr>
          </thead>
          <tbody>
            {result.dependencies.map((d) => {
              const key = `${d.source}|${d.destination}|${d.type}`
              return (
                <tr key={key} className={fired.has(key) ? 'fired' : undefined}>
                  <td>{name(d.source)}</td><td>{name(d.destination)}</td><td>{d.type.replace('_', ' ')}</td>
                  <td>{d.trigger}</td><td>{d.effect}</td>
                  <td><ProvenanceBadge value={d.provenance} /></td><td>{d.assumption}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </section>
    </>
  )
}
