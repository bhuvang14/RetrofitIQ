import { useState, type FormEvent } from 'react'
import { inr } from '../format'
import type { Area, SimulateRequest } from '../types'
import ProvenanceBadge from './ProvenanceBadge'

interface Props {
  area: Area
  busy: boolean
  serverErrors: Record<string, string>
  onRun: (request: SimulateRequest) => void
  onEdit: () => void
}

// Keys and bounds match contracts/simulate-request.schema.json
const FIELDS = [
  { key: 'rainfall.rain_depth_mm', label: 'Rain depth (mm)', min: 0, max: 500, required: true },
  { key: 'rainfall.duration_hours', label: 'Duration (hours)', min: 0, max: 24, required: true, aboveMin: true },
  { key: 'rainfall.runoff_coefficient', label: 'Runoff coefficient (0–1, optional)', min: 0, max: 1, required: false },
  { key: 'budget_inr', label: 'Budget (₹)', min: 0, max: Infinity, required: true },
]

function check(field: (typeof FIELDS)[number], text: string): string | null {
  if (text.trim() === '') return field.required ? 'Enter a number.' : null
  const value = Number(text)
  if (!Number.isFinite(value)) return 'Enter a number.'
  if (field.aboveMin ? value <= field.min : value < field.min) {
    return field.aboveMin ? `Must be more than ${field.min}.` : `Must be at least ${field.min}.`
  }
  if (value > field.max) return `Must be at most ${field.max}.`
  return null
}

export default function InputForm({ area, busy, serverErrors, onRun, onEdit }: Props) {
  const [values, setValues] = useState<Record<string, string>>({
    'rainfall.rain_depth_mm': String(area.default_rain_depth_mm),
    'rainfall.duration_hours': '1',
    'rainfall.runoff_coefficient': '',
    budget_inr: String(area.default_budget_inr),
  })
  const [manual, setManual] = useState(false)
  const [chosen, setChosen] = useState<string[]>([])
  const [errors, setErrors] = useState<Record<string, string>>({})

  function submit(event: FormEvent) {
    event.preventDefault()
    const found: Record<string, string> = {}
    for (const field of FIELDS) {
      const message = check(field, values[field.key])
      if (message) found[field.key] = message
    }
    if (manual && !found.budget_inr) {
      const total = area.upgrades
        .filter((u) => chosen.includes(u.upgrade_id))
        .reduce((sum, u) => sum + u.cost_inr, 0)
      if (total > Number(values.budget_inr)) {
        found.upgrade_ids = `Selected upgrades cost ${inr(total)}, more than the budget.`
      }
    }
    setErrors(found)
    if (Object.keys(found).length) return

    const coefficient = values['rainfall.runoff_coefficient'].trim()
    onRun({
      area_id: area.area_id,
      rainfall: {
        rain_depth_mm: Number(values['rainfall.rain_depth_mm']),
        duration_hours: Number(values['rainfall.duration_hours']),
        ...(coefficient && { runoff_coefficient: Number(coefficient) }),
        source_class: 'USER_ASSUMPTION',
      },
      budget_inr: Number(values.budget_inr),
      ...(manual && { upgrade_ids: chosen }),
    })
  }

  function change(update: () => void) {
    update()
    setErrors(({ upgrade_ids: _, ...rest }) => rest)
    onEdit()
  }

  const upgradeError = errors.upgrade_ids ?? serverErrors.upgrade_ids

  return (
    <form className="card inputs" onSubmit={submit} noValidate>
      {FIELDS.map((field) => {
        const error = errors[field.key] ?? serverErrors[field.key]
        const id = `error-${field.key}`
        return (
          <div key={field.key} className="field">
            <label>
              {field.label}
              {/* text input so that bad entries stay visible and get a message */}
              <input type="text" inputMode="decimal" value={values[field.key]}
                aria-invalid={Boolean(error)} aria-describedby={error ? id : undefined}
                onChange={(e) => {
                  setValues({ ...values, [field.key]: e.target.value })
                  setErrors(({ [field.key]: _, ...rest }) => rest)
                  onEdit()
                }} />
            </label>
            {error && <span className="field-error" id={id}>{error}</span>}
          </div>
        )
      })}
      <fieldset className="upgrades">
        <legend>Upgrades</legend>
        {area.upgrades.length === 0 ? (
          <p className="hint">This dataset has no upgrade options.</p>
        ) : (
          <>
            <label>
              <input type="radio" name="mode" checked={!manual} onChange={() => change(() => setManual(false))} />
              Choose automatically within budget
            </label>
            <label>
              <input type="radio" name="mode" checked={manual} onChange={() => change(() => setManual(true))} />
              Choose myself
            </label>
            {manual && area.upgrades.map((u) => (
              <label key={u.upgrade_id} className="option">
                <input type="checkbox" checked={chosen.includes(u.upgrade_id)}
                  onChange={(e) => change(() => setChosen(e.target.checked
                    ? [...chosen, u.upgrade_id]
                    : chosen.filter((id) => id !== u.upgrade_id)))} />
                {u.label} ({inr(u.cost_inr)}) <ProvenanceBadge value={u.cost_provenance} />
              </label>
            ))}
          </>
        )}
        {upgradeError && <span className="field-error" role="alert">{upgradeError}</span>}
      </fieldset>
      <button type="submit" disabled={busy}>
        {busy ? 'Running…' : 'Run simulation'}
      </button>
      <p className="hint">
        Your inputs <ProvenanceBadge value="USER_ASSUMPTION" /> not a forecast. Temperature and heat
        scenarios are not available: the engine has no heat model.
      </p>
    </form>
  )
}
