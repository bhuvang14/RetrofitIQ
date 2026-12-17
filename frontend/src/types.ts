// Mirrors contracts/simulate-request.schema.json and simulate-response.schema.json.

export type Provenance =
  | 'REAL_SOURCE_GEOMETRY'
  | 'ESTIMATED_ATTRIBUTE'
  | 'SYNTHETIC_ASSET'
  | 'USER_ASSUMPTION'
  | 'MODELLED_OUTPUT'

export interface SimulateRequest {
  area_id: string
  rainfall: {
    rain_depth_mm: number
    duration_hours: number
    runoff_coefficient?: number
    source_class: 'USER_ASSUMPTION'
  }
  budget_inr: number
  /** Omit to have upgrades chosen within budget; otherwise exactly these are run. */
  upgrade_ids?: string[]
  // each hazard is inactive when omitted or null
  temperature_c?: number | null
  wind_speed_kmh?: number | null
  aqi?: number | null
  preset?: PresetKey | 'custom'
  climate_stress_test?: boolean
  /** Weight each facility by the people assumed to rely on it. */
  equity_weighting?: boolean
  thresholds?: Partial<Thresholds>
  drainage?: { capacity_factor?: number; storage_factor?: number }
  repair_hours?: { drain?: number; road?: number; power?: number }
  facility_weights?: Record<string, number>
}

export type PresetKey = 'heavy_rain' | 'storm' | 'hot_still_day'

export interface Thresholds {
  road_overflow_m3: number
  heat_stress_c: number
  heat_failure_c: number
  wind_gust_limit_kmh: number
  debris_capacity_reduction: number
}

export interface Preset {
  preset: PresetKey
  label: string
  description: string
  rain_depth_mm: number
  duration_hours: number
  temperature_c: number | null
  wind_speed_kmh: number | null
  aqi: number | null
}

export interface Catalogue {
  areas: Area[]
  presets: Preset[]
  defaults: Defaults
}

export interface Defaults {
  thresholds: Thresholds
  repair_hours: { drain: number; road: number; power: number }
}

export interface Area {
  area_id: string
  label: string
  description: string
  dataset_version: string
  provenance: Provenance
  default_rain_depth_mm: number
  default_budget_inr: number
  upgrades: Omit<UpgradeOption, 'selected' | 'reason'>[]
}

export type AssetKind = 'entry' | 'road' | 'drain' | 'power' | 'facility'

export interface Asset {
  asset_id: string
  kind: AssetKind
  label: string
  /** Short label drawn inside the node. */
  code: string
  x: number
  y: number
  lat: number | null
  lon: number | null
  provenance: Provenance
  attributes: { name: string; value: number | string; unit: string | null; provenance: Provenance }[]
}

export interface Link {
  from: string
  to: string
  kind: 'road' | 'access' | 'drain_flow' | 'road_drain' | 'power'
  provenance: Provenance
}

export type AssetState = 'normal' | 'stressed' | 'failed' | 'blocked' | 'lost'

export interface FrameAsset {
  state: AssetState
  reasons: string[]
  overflow_m3?: number | null
  utilisation?: number | null
}

export interface Frame {
  step: 't0_baseline' | 't1_direct_stress' | 't2_cascade' | 't3_service_impact'
  label: string
  provenance: Provenance
  assets: Record<string, FrameAsset>
}

export interface UpgradeOption {
  upgrade_id: string
  target_asset_id: string
  label: string
  /** base estimate; the optimiser runs on this */
  cost_inr: number
  cost_low_inr: number
  cost_high_inr: number
  cost_provenance: Provenance
  cost_basis: string
  category: 'grey' | 'nature_based'
  measure_type: string
  effect_note: string
  selected: boolean
  reason: string
}

export interface RankedUpgrade {
  upgrade_id: string
  rank: number
  rank_other_weighting: number
  benefit: number
  benefit_per_lakh_inr: number
  overflow_reduced_m3: number
}

export interface Equity {
  available: boolean
  enabled: boolean
  facilities: {
    asset_id: string
    label: string
    people_served: number
    people_low: number
    people_high: number
    weight: number
    equity_weight: number
    provenance: Provenance
  }[]
  plan_other_weighting: string[]
  plan_changed: boolean
}

export interface Portfolio {
  key: 'grey_only' | 'nature_only' | 'mixed'
  label: string
  available: boolean
  upgrade_ids: string[]
  cost_inr: number
  service_loss_after: number
  benefit: number
  benefit_per_lakh_inr: number
  overflow_volume_m3: number
}

export interface CostScenario {
  key: 'low' | 'high'
  label: string
  upgrade_ids: string[]
  spent_inr: number
  service_loss_after: number
  plan_changed: boolean
}

export interface Metric {
  key: string
  label: string
  unit: string | null
  baseline: number
  after: number
  delta: number
  provenance: Provenance
}

export interface DrainOutput {
  asset_id: string
  inflow_m3: number
  passed_m3: number
  stored_m3: number
  overflow_m3: number
  capacity_m3s: number | null
  utilisation: number | null
}

export interface Drainage {
  runoff_volume_m3: number
  peak_flow_m3s: number
  discharged_m3: number
  stored_m3: number
  overflow_m3: number
  mass_balance_residual_m3: number
  drains: DrainOutput[]
}

export interface Dependency {
  source: string
  destination: string
  type: 'drain_flow' | 'road_drain' | 'power' | 'access' | 'road' | 'heat' | 'wind'
  trigger: string
  effect: string
  provenance: Provenance
  assumption: string
}

export type CascadeEvent = Dependency & { step: Frame['step'] }

export interface Accessibility {
  facilities: {
    asset_id: string
    label: string
    priority_weight: number
    road_access: boolean
    powered: boolean
    within_capacity: boolean
    lost: boolean
  }[]
  blocked_roads: string[]
  ambulance_route: {
    from: string
    to: string
    usual_path: string[]
    path: string[] | null
    blocked_on_usual_route: string[]
    provenance: Provenance
  } | null
}

export interface Recovery {
  items: { asset_id: string; kind: 'drain' | 'road' | 'power'; hours: number; provenance: Provenance }[]
  time_factor: number
  crew_hours: number
  longest_hours: number
}

export interface Strategy {
  key: 'exact_best' | 'highest_risk_first' | 'cheapest_first'
  label: string
  upgrade_ids: string[]
  cost_inr: number
  service_loss_baseline: number
  service_loss_after: number
  benefit: number
  benefit_per_lakh_inr: number
}

export interface ChokePoint {
  asset_id: string
  label: string
  score: number
  provenance: Provenance
}

export interface Sides<T> {
  baseline: T
  after: T
}

export interface SensitivityResponse {
  upgrade_ids: string[]
  service_loss_after: number
  strategy_ranking: string[]
  variations: {
    parameter: string
    change_percent: number
    value: number | null
    upgrade_ids: string[]
    service_loss_after: number
    selection_changed: boolean
    ranking_changed: boolean
  }[]
  variation_percent: number
  stable: boolean
  provenance: Provenance
  note: string
}

export interface SimulateResponse {
  schema_version: string
  run_id: string
  scenario_id: string
  status: 'COMPLETED'
  model_version: string
  dataset_version: string
  request: SimulateRequest
  network: { layout: 'SCHEMATIC'; assets: Asset[]; links: Link[] }
  baseline: { upgrade_ids: string[]; frames: Frame[] }
  intervention: {
    budget_inr: number
    spent_inr: number
    remaining_inr: number
    selection_method: string
    optimiser_method: 'ADAPTATION_SIM_EXHAUSTIVE' | 'ADAPTATION_SIM_GREEDY'
    options: UpgradeOption[]
    cost_scenarios: CostScenario[]
    effect_scenarios: CostScenario[]
    portfolios: Portfolio[]
    ranking: RankedUpgrade[]
  }
  after: { upgrade_ids: string[]; frames: Frame[] }
  comparison: Metric[]
  preset: PresetKey | 'custom'
  active_hazards: ('rainfall' | 'heat' | 'wind' | 'air_quality')[]
  inputs: { name: string; value: number | boolean | null; unit: string | null; provenance: Provenance }[]
  strategies: Strategy[]
  drainage: Sides<Drainage>
  affected_assets: Sides<{ asset_id: string; state: string; reasons: string[] }[]>
  dependencies: Dependency[]
  cascade_events: Sides<CascadeEvent[]>
  accessibility: Sides<Accessibility>
  recovery: Sides<Recovery>
  choke_points: ChokePoint[]
  equity: Equity
  provenance_summary: ProvenanceSummary | null
  indicators: {
    air_quality: {
      aqi: number
      band: string
      band_source: string
      clinic_demand_factor: number
      repair_time_factor: number
      clinics: string[]
    } | null
  }
  limitations: string[]
  validation_status: 'NOT_VALIDATED'
  assumptions: string[]
  warnings: string[]
}

/** contracts/copilot-response.schema.json */
export interface CopilotReply {
  status: 'ok' | 'unavailable' | 'refused' | 'ungrounded' | 'error'
  answer: string | null
  message: string | null
  tool_calls: { tool: string; arguments: unknown; result: unknown; is_error: boolean }[]
  unverified_numbers: string[]
  run_id: string
  scenario_id: string
  limitations: string[]
}

export interface ProvenanceSummary {
  counts: Record<string, number>
  total_values: number
  user_assumption_share: number | null
}

export interface CityCatchment {
  catchment_id: string
  name: string
  drains: number
  roads: number
  facilities: number
  power_nodes: number
  tertiary_lines: number
  tertiary_km: number
  min_lat: number
  min_lon: number
  max_lat: number
  max_lon: number
}

export interface CityCatalogue { dataset_version: string; catchments: CityCatchment[] }

export interface CityRequest { catchment_id: string; rain_depth_mm: number; upstream_of?: string }

interface Located { asset_id: string; lat: number; lon: number }

export interface CityResult {
  run_id: string
  dataset_version: string
  request: CityRequest & { duration_hours: number }
  catchment: Pick<CityCatchment, 'catchment_id' | 'name' | 'tertiary_lines' | 'tertiary_km' | 'min_lat' | 'min_lon' | 'max_lat' | 'max_lon'>
  scope: { drains: number; roads: number; facilities: number; power_nodes: number }
  summary: {
    overflowing_drains: number
    overflow_volume_m3: number
    runoff_volume_m3: number
    blocked_roads: number
    facilities_lost: number
    people_affected: number
  }
  affected: {
    drains: (Located & { overflow_m3: number })[]
    roads: (Located & { name: string })[]
    facilities: (Located & { name: string; service_type: string; reasons: string[]; people_served: number })[]
  }
  choke_points: (Located & { label: string; layer: string; score: number })[]
  provenance_summary: ProvenanceSummary
  assumptions: string[]
  limitations: string[]
}

export interface SpreadRequest {
  rain_depth_mm: number
  duration_hours: number
  road_overflow_m3: number
  failed_power: string[]
}

export interface SpreadResult {
  summary: { drains: number; extra_overflow_m3: number; roads: number; facilities: number; people_affected: number }
  drains: { asset_id: string; lat: number; lon: number }[]
  roads: { asset_id: string; lat: number; lon: number; name: string }[]
  facilities: { asset_id: string; lat: number; lon: number; name: string }[]
}
