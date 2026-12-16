import type { Asset, SimulateResponse } from '../types'

export const nameOf = (assets: Asset[]) => {
  const names = new Map(assets.map((a) => [a.asset_id, a.label]))
  return (id: string) => names.get(id) ?? (id === 'heat' ? 'Heat' : id === 'wind' ? 'Wind' : id)
}

export const HAZARDS = { rainfall: 'Rainfall', heat: 'Heat', wind: 'Wind', air_quality: 'Air quality' }

export const metric = (result: SimulateResponse, key: string) => result.comparison.find((m) => m.key === key)!

export const activeHazards = (result: SimulateResponse) =>
  result.active_hazards.map((h) => HAZARDS[h]).join(', ') || 'none'
