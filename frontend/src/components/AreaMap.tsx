import { Map, Marker, NavigationControl, type GeoJSONSource } from 'maplibre-gl'
import { useEffect, useRef, useState } from 'react'
import { baseLayers, baseSources } from '../scene/basemap'

export type LonLat = [number, number]

/** One thing to draw. `kind` picks the layer; the rest is its style. */
export interface Shape {
  kind: 'pool' | 'line' | 'dot' | 'block'
  at: LonLat[]
  color: string
  size?: number // line width, dot radius or block height in metres
}
export interface Tag { at: LonLat; text: string; color: string }

const feature = ({ kind, at, color, size = 0 }: Shape) => ({
  type: 'Feature' as const,
  properties: { kind, color, size },
  geometry: kind === 'line' ? { type: 'LineString' as const, coordinates: at }
    : kind === 'dot' ? { type: 'Point' as const, coordinates: at[0] }
      : { type: 'Polygon' as const, coordinates: [[...at, at[0]]] },
})
const collection = (shapes: Shape[]) => ({ type: 'FeatureCollection' as const, features: shapes.map(feature) })
const only = (kind: Shape['kind']) => ['==', ['get', 'kind'], kind] as ['==', ['get', string], string]

interface Props {
  shapes: Shape[]
  tags: Tag[]
  bounds: [LonLat, LonLat]
  look: LonLat | null
  onDrain?: (drainId: string) => void
  onFail: () => void
}

export default function AreaMap({ shapes, tags, bounds, look, onDrain, onFail }: Props) {
  const box = useRef<HTMLDivElement>(null)
  const map = useRef<Map | null>(null)
  const pick = useRef(onDrain)
  pick.current = onDrain
  const [ready, setReady] = useState(false)
  const markers = useRef(new globalThis.Map<string, Marker>())

  useEffect(() => {
    let created: Map
    try {
      created = new Map({
        container: box.current!,
        bounds,
        fitBoundsOptions: { padding: 40 },
        maxPitch: 75,
        style: {
          version: 8,
          sources: { ...baseSources(), stage: { type: 'geojson', data: collection([]) } },
          layers: [
            ...baseLayers(),
            { id: 'drains', type: 'line', source: 'city', 'source-layer': 'drains', paint: { 'line-color': '#2f7fd8', 'line-width': 3 } },
            { id: 'pool', type: 'fill', source: 'stage', filter: only('pool'), paint: { 'fill-color': ['get', 'color'], 'fill-opacity': 0.35 } },
            { id: 'line', type: 'line', source: 'stage', filter: only('line'), paint: { 'line-color': ['get', 'color'], 'line-width': ['get', 'size'] } },
            { id: 'dot', type: 'circle', source: 'stage', filter: only('dot'), paint: { 'circle-color': ['get', 'color'], 'circle-radius': ['get', 'size'], 'circle-stroke-color': '#fff', 'circle-stroke-width': 1.5 } },
            { id: 'block', type: 'fill-extrusion', source: 'stage', filter: only('block'), paint: { 'fill-extrusion-color': ['get', 'color'], 'fill-extrusion-height': ['get', 'size'], 'fill-extrusion-opacity': 0.9 } },
            // unseen and wide, so a drain can be picked without hitting its thin line exactly
            { id: 'drain-target', type: 'line', source: 'city', 'source-layer': 'drains', paint: { 'line-width': 16, 'line-opacity': 0 } },
          ],
        },
      })
    } catch {
      onFail()
      return
    }
    created.setPitch(55)
    created.addControl(new NavigationControl({ visualizePitch: true }), 'bottom-right')
    // not 'load', which waits for every background tile: results must show even when those are slow
    created.once('style.load', () => setReady(true))
    created.on('mouseenter', 'drain-target', () => { created.getCanvas().style.cursor = 'pointer' })
    created.on('mouseleave', 'drain-target', () => { created.getCanvas().style.cursor = '' })
    created.on('click', 'drain-target', (event) => {
      const id = event.features?.[0]?.properties?.id
      if (id) pick.current?.(String(id))
    })
    map.current = created
    return () => { map.current = null; markers.current.clear(); created.remove() }
  }, [])

  useEffect(() => {
    if (ready) map.current?.getSource<GeoJSONSource>('stage')?.setData(collection(shapes))
  }, [ready, shapes])

  // only the labels that changed are touched, so the rest do not flicker while a step plays
  useEffect(() => {
    if (!ready || !map.current) return
    const wanted = new globalThis.Map(tags.map((tag) => [`${tag.at}|${tag.text}|${tag.color}`, tag]))
    markers.current.forEach((marker, key) => {
      if (!wanted.has(key)) { marker.remove(); markers.current.delete(key) }
    })
    wanted.forEach(({ at, text, color }, key) => {
      if (markers.current.has(key)) return
      const element = document.createElement('span')
      const label = element.appendChild(document.createElement('span'))
      label.className = 'map-tag' // the inner span animates; the outer one is moved by the map
      label.style.background = color
      label.textContent = text // names come from map data, so never as HTML
      markers.current.set(key, new Marker({ element, anchor: 'bottom' }).setLngLat(at).addTo(map.current!))
    })
  }, [ready, tags])

  useEffect(() => {
    if (ready && look) map.current?.easeTo({ center: look, zoom: 16.5 })
  }, [ready, look])

  return <div ref={box} className="city-view" role="region" aria-label="3D view of the area" />
}
