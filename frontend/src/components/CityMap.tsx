import { addProtocol, Map, NavigationControl, setWorkerUrl, type GeoJSONSource } from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url'
import { Protocol } from 'pmtiles'
import { useEffect, useRef, useState } from 'react'
import type { CityCatchment, CityResult } from '../types'

setWorkerUrl(workerUrl)
addProtocol('pmtiles', new Protocol().tile)

const TILES = `pmtiles://${new URL(`${import.meta.env.BASE_URL}tiles/city.pmtiles`, window.location.href).href}`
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
      style: {
        version: 8,
        sources: {
          streets: { type: 'raster', tiles: ['https://tile.openstreetmap.org/{z}/{x}/{y}.png'], tileSize: 256, maxzoom: 19, attribution: '© OpenStreetMap contributors' },
          city: { type: 'vector', url: TILES },
          roads: { type: 'geojson', data: points([]) },
          lost: { type: 'geojson', data: points([]) },
        },
        layers: [
          { id: 'ground', type: 'background', paint: { 'background-color': '#eef2f6' } },
          { id: 'streets', type: 'raster', source: 'streets', paint: { 'raster-opacity': 0.55 } },
          { id: 'tertiary', type: 'line', source: 'city', 'source-layer': 'tertiary', minzoom: 13, paint: { 'line-color': '#7a8aa0', 'line-width': 1 } },
          { id: 'drains', type: 'line', source: 'city', 'source-layer': 'drains', paint: { 'line-color': '#8aa0c0', 'line-width': 2 } },
          { id: 'selected', type: 'line', source: 'city', 'source-layer': 'drains', filter: ['==', ['get', 'catchment'], ''], paint: { 'line-color': '#0072B2', 'line-width': 3 } },
          { id: 'overflow', type: 'line', source: 'city', 'source-layer': 'drains', filter: ['in', ['get', 'id'], NONE as never], paint: { 'line-color': '#D55E00', 'line-width': 5 } },
          { id: 'facilities', type: 'circle', source: 'city', 'source-layer': 'facilities', minzoom: 12, paint: { 'circle-radius': 3, 'circle-color': '#44546a' } },
          { id: 'blocked', type: 'circle', source: 'roads', paint: { 'circle-radius': 3, 'circle-color': '#E69F00' } },
          { id: 'lost', type: 'circle', source: 'lost', paint: { 'circle-radius': 6, 'circle-color': '#D55E00', 'circle-stroke-color': '#fff', 'circle-stroke-width': 2 } },
        ],
      },
    })
    created.addControl(new NavigationControl(), 'top-right')
    created.on('load', () => setReady(true))
    created.on('click', 'drains', (event) => {
      const found = event.features?.[0]?.properties
      if (found) pick.current(String(found.id), String(found.catchment))
    })
    map.current = created
    return () => { setReady(false); map.current = null; created.remove() }
  }, [])

  useEffect(() => {
    if (!ready || !map.current) return
    map.current.setFilter('selected', ['==', ['get', 'catchment'], catchment.catchment_id])
    map.current.fitBounds([[catchment.min_lon, catchment.min_lat], [catchment.max_lon, catchment.max_lat]], { padding: 30, maxZoom: 14 })
  }, [ready, catchment])

  useEffect(() => {
    if (!ready || !map.current) return
    const ids = result?.affected.drains.map((d) => d.asset_id) ?? []
    map.current.setFilter('overflow', ['in', ['get', 'id'], ['literal', ids]])
    map.current.getSource<GeoJSONSource>('roads')?.setData(points(result?.affected.roads ?? []))
    map.current.getSource<GeoJSONSource>('lost')?.setData(points(result?.affected.facilities ?? []))
  }, [ready, result])

  useEffect(() => {
    if (ready && focus) map.current?.flyTo({ center: [focus.lon, focus.lat], zoom: 15 })
  }, [ready, focus])

  return <div ref={box} className="city-map" role="region" aria-label="City drain map" />
}
