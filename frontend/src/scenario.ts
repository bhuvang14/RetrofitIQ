// The one scenario form shared by every module, and its conversion to a request.
import type { Area, Catalogue, Preset, SimulateRequest, Thresholds } from './types'

export interface Form {
  preset: Preset['preset'] | 'custom'
  rain_depth_mm: string
  duration_hours: string
  runoff_coefficient: string
  temperature_c: string
  wind_speed_kmh: string
  aqi: string
  climate_stress_test: boolean
  capacity_factor: string
  storage_factor: string
  thresholds: Record<keyof Thresholds, string>
  repair_hours: { drain: string; road: string; power: string }
  /** Blank keeps the dataset's priority weight. */
  facility_weights: Record<string, string>
  equity: boolean
  budget_inr: string
  manual: boolean
  chosen: string[]
}

export const FACILITY_TYPES = ['hospital', 'clinic', 'school', 'shelter', 'water_station']

const text = (value: number | null | undefined) => (value == null ? '' : String(value))

export function initialForm(area: Area, catalogue: Catalogue): Form {
  const { thresholds, repair_hours } = catalogue.defaults
  return {
    preset: 'custom',
    rain_depth_mm: String(area.default_rain_depth_mm),
    duration_hours: '1',
    runoff_coefficient: '',
    temperature_c: '',
    wind_speed_kmh: '',
    aqi: '',
    climate_stress_test: false,
    capacity_factor: '1',
    storage_factor: '1',
    thresholds: Object.fromEntries(
      Object.entries(thresholds).map(([key, value]) => [key, String(value)]),
    ) as Form['thresholds'],
    repair_hours: {
      drain: String(repair_hours.drain),
      road: String(repair_hours.road),
      power: String(repair_hours.power),
    },
    facility_weights: {},
    equity: false,
    budget_inr: String(area.default_budget_inr),
    manual: false,
    chosen: [],
  }
}

export function applyPreset(form: Form, preset: Preset): Form {
  return {
    ...form,
    preset: preset.preset,
    rain_depth_mm: String(preset.rain_depth_mm),
    duration_hours: String(preset.duration_hours),
    temperature_c: text(preset.temperature_c),
    wind_speed_kmh: text(preset.wind_speed_kmh),
    aqi: text(preset.aqi),
  }
}

/** Bounds mirror contracts/simulate-request.schema.json. */
export const BOUNDS: Record<string, { min: number; max: number; required?: boolean; aboveMin?: boolean }> = {
  rain_depth_mm: { min: 0, max: 500, required: true },
  duration_hours: { min: 0, max: 24, required: true, aboveMin: true },
  runoff_coefficient: { min: 0, max: 1 },
  temperature_c: { min: -10, max: 60 },
  wind_speed_kmh: { min: 0, max: 250 },
  aqi: { min: 0, max: 500 },
  capacity_factor: { min: 0.1, max: 3, required: true },
  storage_factor: { min: 0, max: 3, required: true },
  road_overflow_m3: { min: 0, max: 10000, required: true },
  heat_stress_c: { min: -10, max: 80, required: true },
  heat_failure_c: { min: -10, max: 80, required: true },
  wind_gust_limit_kmh: { min: 0, max: 250, required: true },
  debris_capacity_reduction: { min: 0, max: 1, required: true },
  drain: { min: 0, max: 720, required: true },
  road: { min: 0, max: 720, required: true },
  power: { min: 0, max: 720, required: true },
  weight: { min: 0, max: 100 },
  budget_inr: { min: 0, max: Infinity, required: true },
}

export function check(bound: (typeof BOUNDS)[string], value: string): string | null {
  if (value.trim() === '') return bound.required ? 'Enter a number.' : null
  const number = Number(value)
  if (!Number.isFinite(number)) return 'Enter a number.'
  if (bound.aboveMin ? number <= bound.min : number < bound.min) {
    return bound.aboveMin ? `Must be more than ${bound.min}.` : `Must be at least ${bound.min}.`
  }
  if (number > bound.max) return `Must be at most ${bound.max}.`
  return null
}

export function buildRequest(
  form: Form,
  area: Area,
  catalogue: Catalogue,
): { request: SimulateRequest | null; errors: Record<string, string> } {
  const errors: Record<string, string> = {}
  const validate = (key: string, value: string, bound = BOUNDS[key]) => {
    const message = check(bound, value)
    if (message) errors[key] = message
  }

  for (const key of ['rain_depth_mm', 'duration_hours', 'runoff_coefficient', 'temperature_c',
    'wind_speed_kmh', 'aqi', 'capacity_factor', 'storage_factor', 'budget_inr'] as const) {
    validate(key, form[key])
  }
  for (const [key, value] of Object.entries(form.thresholds)) validate(key, value)
  for (const [key, value] of Object.entries(form.repair_hours)) validate(key, value)
  for (const [key, value] of Object.entries(form.facility_weights)) validate(`weight_${key}`, value, BOUNDS.weight)
  if (!errors.heat_stress_c && !errors.heat_failure_c
    && Number(form.thresholds.heat_stress_c) >= Number(form.thresholds.heat_failure_c)) {
    errors.heat_failure_c = 'Must be above the stress temperature.'
  }
  if (form.manual && !errors.budget_inr) {
    const total = area.upgrades
      .filter((u) => form.chosen.includes(u.upgrade_id))
      .reduce((sum, u) => sum + u.cost_inr, 0)
    if (total > Number(form.budget_inr)) errors.upgrade_ids = 'Selected upgrades cost more than the budget.'
  }
  if (Object.keys(errors).length) return { request: null, errors }

  // send only what differs from the defaults, so the request reads as what was changed
  const changed = <T extends Record<string, string>>(values: T, defaults: Record<string, number>) =>
    Object.fromEntries(
      Object.entries(values).filter(([key, value]) => Number(value) !== defaults[key])
        .map(([key, value]) => [key, Number(value)]),
    )
  const thresholds = changed(form.thresholds, { ...catalogue.defaults.thresholds })
  const repair = changed(form.repair_hours, { ...catalogue.defaults.repair_hours })
  const drainage = changed(
    { capacity_factor: form.capacity_factor, storage_factor: form.storage_factor },
    { capacity_factor: 1, storage_factor: 1 },
  )
  const weights = Object.fromEntries(
    Object.entries(form.facility_weights).filter(([, v]) => v.trim() !== '').map(([k, v]) => [k, Number(v)]),
  )
  const optional = (key: 'temperature_c' | 'wind_speed_kmh' | 'aqi') =>
    form[key].trim() === '' ? {} : { [key]: Number(form[key]) }
  const some = (name: string, value: object) => (Object.keys(value).length ? { [name]: value } : {})

  return {
    errors,
    request: {
      area_id: area.area_id,
      rainfall: {
        rain_depth_mm: Number(form.rain_depth_mm),
        duration_hours: Number(form.duration_hours),
        ...(form.runoff_coefficient.trim() && { runoff_coefficient: Number(form.runoff_coefficient) }),
        source_class: 'USER_ASSUMPTION',
      },
      budget_inr: Number(form.budget_inr),
      ...(form.manual && { upgrade_ids: form.chosen }),
      ...optional('temperature_c'),
      ...optional('wind_speed_kmh'),
      ...optional('aqi'),
      ...(form.preset !== 'custom' && { preset: form.preset }),
      ...(form.climate_stress_test && { climate_stress_test: true }),
      ...(form.equity && { equity_weighting: true }),
      ...some('thresholds', thresholds),
      ...some('drainage', drainage),
      ...some('repair_hours', repair),
      ...some('facility_weights', weights),
    },
  }
}
