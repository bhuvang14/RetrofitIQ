import { useState, type FormEvent } from 'react'
import type { SimulateRequest } from '../types'
import ProvenanceBadge from './ProvenanceBadge'

interface Props {
  defaults: SimulateRequest
  busy: boolean
  onRun: (request: SimulateRequest) => void
}

export default function InputForm({ defaults, busy, onRun }: Props) {
  const [depth, setDepth] = useState(String(defaults.rainfall.rain_depth_mm))
  const [duration, setDuration] = useState(String(defaults.rainfall.duration_hours))
  const [budget, setBudget] = useState(String(defaults.budget_inr))

  function submit(event: FormEvent) {
    event.preventDefault()
    onRun({
      area_id: defaults.area_id,
      rainfall: {
        ...defaults.rainfall,
        rain_depth_mm: Number(depth),
        duration_hours: Number(duration),
      },
      budget_inr: Number(budget),
    })
  }

  // Bounds match contracts/simulate-request.schema.json
  return (
    <form className="card inputs" onSubmit={submit}>
      <label>
        Rain depth (mm)
        <input type="number" required min="0" max="500" step="any" value={depth}
          onChange={(e) => setDepth(e.target.value)} />
      </label>
      <label>
        Duration (hours)
        <input type="number" required min="0.25" max="24" step="any" value={duration}
          onChange={(e) => setDuration(e.target.value)} />
      </label>
      <label>
        Budget (₹)
        <input type="number" required min="0" step="any" value={budget}
          onChange={(e) => setBudget(e.target.value)} />
      </label>
      <button type="submit" disabled={busy}>
        {busy ? 'Running…' : 'Run simulation'}
      </button>
      <p className="hint">
        Your inputs <ProvenanceBadge value="USER_ASSUMPTION" /> not a forecast.
      </p>
    </form>
  )
}
