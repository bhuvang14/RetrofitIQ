import { useState } from 'react'
import { MOCK, simulate, USE_MOCK } from './api/simulate'
import AssetDetail from './components/AssetDetail'
import Comparison from './components/Comparison'
import CorridorView from './components/CorridorView'
import InputForm from './components/InputForm'
import ProvenanceBadge from './components/ProvenanceBadge'
import Replay from './components/Replay'
import { inr } from './format'
import type { SimulateRequest, SimulateResponse } from './types'

function sameInputs(a: SimulateRequest, b: SimulateRequest) {
  return (
    a.rainfall.rain_depth_mm === b.rainfall.rain_depth_mm &&
    a.rainfall.duration_hours === b.rainfall.duration_hours &&
    a.budget_inr === b.budget_inr
  )
}

export default function App() {
  const [result, setResult] = useState<SimulateResponse | null>(null)
  const [submitted, setSubmitted] = useState<SimulateRequest | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [step, setStep] = useState(0)
  const [selected, setSelected] = useState<string | null>(null)

  async function run(request: SimulateRequest) {
    setBusy(true)
    setError(null)
    try {
      setResult(await simulate(request))
      setSubmitted(request)
      setStep(0)
    } catch (e) {
      setResult(null)
      setError(e instanceof Error ? e.message : 'Simulation failed')
    } finally {
      setBusy(false)
    }
  }

  const asset = result?.network.assets.find((a) => a.asset_id === selected)
  const ignored = USE_MOCK && result && submitted && !sameInputs(submitted, result.request)

  return (
    <main>
      <header>
        <h1>RetrofitIQ</h1>
        <p>Rainfall stress on a drainage and road corridor, before and after upgrades.</p>
      </header>

      <InputForm defaults={MOCK.request} busy={busy} onRun={run} />

      {USE_MOCK && (
        <p className="notice">
          <strong>Mock mode.</strong> Results are a fixed example for {MOCK.request.rainfall.rain_depth_mm} mm
          over {MOCK.request.rainfall.duration_hours} h with a budget of {inr(MOCK.request.budget_inr)}.
        </p>
      )}
      {ignored && (
        <p className="notice warning" role="alert">
          Your inputs were not simulated. The results below are still for the example values above.
        </p>
      )}
      {error && <p className="notice warning" role="alert">{error}</p>}

      {result && (
        <>
          <Replay frames={result.baseline.frames} step={step} onStep={setStep} />
          <p className="hint">
            Schematic corridor, not a map. Assets <ProvenanceBadge value="SYNTHETIC_ASSET" /> · states{' '}
            <ProvenanceBadge value="MODELLED_OUTPUT" />. Select an asset for details.
          </p>
          <div className="pair">
            <CorridorView title="Before (no upgrades)" assets={result.network.assets}
              links={result.network.links} frame={result.baseline.frames[step]}
              selected={selected} onSelect={setSelected} />
            <CorridorView title="After (selected upgrades)" assets={result.network.assets}
              links={result.network.links} frame={result.after.frames[step]}
              selected={selected} onSelect={setSelected} />
          </div>
          <p className="legend">
            Lines: <span className="key road">road</span> <span className="key drain">drain flow</span>{' '}
            <span className="key dependency">dependency</span>
          </p>
          {asset && (
            <AssetDetail asset={asset} before={result.baseline.frames[step]}
              after={result.after.frames[step]} />
          )}
          <Comparison result={result} />
          <section className="card">
            <h2>Assumptions and limitations</h2>
            <ul>
              {[...result.warnings, ...result.assumptions].map((text) => <li key={text}>{text}</li>)}
            </ul>
            <p className="hint">
              Run {result.run_id} · model {result.model_version} · dataset {result.dataset_version}
            </p>
          </section>
        </>
      )}
    </main>
  )
}
