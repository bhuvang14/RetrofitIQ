import { Map, NavigationControl, type GeoJSONSource } from 'maplibre-gl'
import { useEffect, useRef, useState } from 'react'
import { baseLayers, baseSources } from '../scene/basemap'
import type { CityCatchment, CityResult } from '../types'

const NONE = ['literal', [] as string[]]

interface Props {
  catchment: CityCatchment
  result: CityResult | null
  focus: { lat: number; lon: number } | null
  onDrain: (drainId: string, catchmentId: string) => void
}

const points = (items: { lat: number; lon: number }[]) => ({
  type: 'FeatureCollection' as const,
  features: items.map((p) => ({ type: 'Feature' as const, properties: {}, geometry: { type: 'Point' as const, coordinates: [p.lon, p.lat] } })),
})

/** Drains come from tiles, so only the part of the city in view is ever loaded. */
export default function CityMap({ catchment, result, focus, onDrain }: Props) {
  const box = useRef<HTMLDivElement>(null)
  const map = useRef<Map | null>(null)
  const pick = useRef(onDrain)
  pick.current = onDrain
  const [ready, setReady] = useState(false)

  useEffect(() => {
    const created = new Map({
      container: box.current!,
      center: [77.6, 12.97],
      zoom: 11,
      pitch: 60,
      maxPitch: 75,
      style: {
        version: 8,
        sources: {
          ...baseSources(),
          roads: { type: 'geojson', data: points([]) },
          lost: { type: 'geojson', data: points([]) },
        },
        layers: [
          ...baseLayers(),
          { id: 'tertiary', type: 'line', source: 'city', 'source-layer': 'tertiary', minzoom: 13, paint: { 'line-color': '#7a8aa0', 'line-width': 1 } },
          { id: 'drains', type: 'line', source: 'city', 'source-layer': 'drains', paint: { 'line-color': '#8aa0c0', 'line-width': 2 } },
          { id: 'selected', type: 'line', source: 'city', 'source-layer': 'drains', filter: ['==', ['get', 'catchment'], ''], paint: { 'line-color': '#0072B2', 'line-width': 3 } },
          { id: 'overflow', type: 'line', source: 'city', 'source-layer': 'drains', filter: ['in', ['get', 'id'], NONE as never], paint: { 'line-color': '#D55E00', 'line-width': 5 } },
          // unseen and wide, so a drain can be picked without hitting its thin line exactly
          { id: 'drain-target', type: 'line', source: 'city', 'source-layer': 'drains', paint: { 'line-width': 18, 'line-opacity': 0 } },
          { id: 'facilities', type: 'circle', source: 'city', 'source-layer': 'facilities', minzoom: 12, paint: { 'circle-radius': 3, 'circle-color': '#44546a' } },
          { id: 'blocked', type: 'circle', source: 'roads', paint: { 'circle-radius': 3, 'circle-color': '#E69F00' } },
          { id: 'lost', type: 'circle', source: 'lost', paint: { 'circle-radius': 6, 'circle-color': '#D55E00', 'circle-stroke-color': '#fff', 'circle-stroke-width': 2 } },
        ],
      },
    })
    created.addControl(new NavigationControl({ visualizePitch: true }), 'top-right')
    created.on('load', () => setReady(true))
    created.on('mouseenter', 'drain-target', () => { created.getCanvas().style.cursor = 'pointer' })
    created.on('mouseleave', 'drain-target', () => { created.getCanvas().style.cursor = '' })
    created.on('click', 'drain-target', (event) => {
      const found = event.features?.[0]?.properties
      if (found) pick.current(String(found.id), String(found.catchment))
    })
    map.current = created
    return () => { setReady(false); map.current = null; created.remove() }
  }, [])

  useEffect(() => {
    if (!ready || !map.current) return
    map.current.setFilter('selected', ['==', ['get', 'catchment'], catchment.catchment_id])
    map.current.fitBounds([[catchment.min_lon, catchment.min_lat], [catchment.max_lon, catchment.max_lat]], { padding: 30, maxZoom: 14, pitch: map.current.getPitch() })
  }, [ready, catchment])

  useEffect(() => {
    if (!ready || !map.current) return
    const ids = result?.affected.drains.map((d) => d.asset_id) ?? []
    map.current.setFilter('overflow', ['in', ['get', 'id'], ['literal', ids]])
    map.current.getSource<GeoJSONSource>('roads')?.setData(points(result?.affected.roads ?? []))
    map.current.getSource<GeoJSONSource>('lost')?.setData(points(result?.affected.facilities ?? []))
  }, [ready, result])

  useEffect(() => {
    if (ready && focus) map.current?.flyTo({ center: [focus.lon, focus.lat], zoom: 16 })
  }, [ready, focus])

  return <div ref={box} className="city-map" role="region" aria-label="City drain map" />
}
