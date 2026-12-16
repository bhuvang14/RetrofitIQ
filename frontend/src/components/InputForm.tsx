import { useState, type FormEvent } from 'react'
import type { SimulateRequest } from '../types'
import ProvenanceBadge from './ProvenanceBadge'

interface Props {
  defaults: SimulateRequest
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

export default function InputForm({ defaults, busy, serverErrors, onRun, onEdit }: Props) {
  const [values, setValues] = useState<Record<string, string>>({
    'rainfall.rain_depth_mm': String(defaults.rainfall.rain_depth_mm),
    'rainfall.duration_hours': String(defaults.rainfall.duration_hours),
    'rainfall.runoff_coefficient': String(defaults.rainfall.runoff_coefficient ?? ''),
    budget_inr: String(defaults.budget_inr),
  })
  const [errors, setErrors] = useState<Record<string, string>>({})

  function submit(event: FormEvent) {
    event.preventDefault()
    const found: Record<string, string> = {}
    for (const field of FIELDS) {
      const message = check(field, values[field.key])
      if (message) found[field.key] = message
    }
    setErrors(found)
    if (Object.keys(found).length) return

    const coefficient = values['rainfall.runoff_coefficient'].trim()
    onRun({
      area_id: defaults.area_id,
      rainfall: {
        rain_depth_mm: Number(values['rainfall.rain_depth_mm']),
        duration_hours: Number(values['rainfall.duration_hours']),
        ...(coefficient && { runoff_coefficient: Number(coefficient) }),
        source_class: 'USER_ASSUMPTION',
      },
      budget_inr: Number(values.budget_inr),
    })
  }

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
      <button type="submit" disabled={busy}>
        {busy ? 'Running…' : 'Run simulation'}
      </button>
      <p className="hint">
        Your inputs <ProvenanceBadge value="USER_ASSUMPTION" /> not a forecast.
      </p>
    </form>
  )
}
