import { useEffect, useState } from 'react'
import { getScene } from '../api/simulate'

export interface Scene {
  nearRoadM: number
  nearDrainM: number
  attribution: string
  origin: number[] // [lat, lon]
  /** width and height in metres; only areas opened from the city map carry it */
  size?: number[]
  assumed_floors: number
  buildings: { p: number[][]; h: number; r?: string[]; d?: string[] }[]
  streets: { p: number[][]; w: number }[]
  drains: number[][][]
  roadPaths: Record<string, number[][]>
}

const CORRIDOR = 'koramangala_80ft_real'
/** The corridor's scene ships with the app; an opened area's is fetched when first shown. */
export const hasScene = (areaId: string) => areaId === CORRIDOR || areaId.startsWith('area_')

const loaded = new Map<string, Promise<Scene>>()
function load(areaId: string) {
  let found = loaded.get(areaId)
  if (!found) {
    found = areaId === CORRIDOR
      ? import('./koramangala.json').then((file) => file.default as unknown as Scene)
      : getScene(areaId)
    loaded.set(areaId, found)
    found.catch(() => loaded.delete(areaId)) // so it can be tried again
  }
  return found
}

export function useScene(areaId: string): { scene: Scene | null; error: string | null } {
  const [state, setState] = useState<{ id: string; scene: Scene | null; error: string | null }>({ id: areaId, scene: null, error: null })
  useEffect(() => {
    let current = true
    load(areaId).then(
      (scene) => current && setState({ id: areaId, scene, error: null }),
      (e) => current && setState({ id: areaId, scene: null, error: e instanceof Error ? e.message : 'Could not load the scene.' }),
    )
    return () => { current = false }
  }, [areaId])
  return state.id === areaId ? state : { scene: null, error: null }
}
