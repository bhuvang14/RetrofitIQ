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
  x: number
  y: number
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
  cost_inr: number
  cost_provenance: Provenance
  selected: boolean
  reason: string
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
    options: UpgradeOption[]
  }
  after: { upgrade_ids: string[]; frames: Frame[] }
  comparison: Metric[]
  assumptions: string[]
  warnings: string[]
}
