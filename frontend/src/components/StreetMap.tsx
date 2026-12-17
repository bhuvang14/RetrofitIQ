import 'leaflet/dist/leaflet.css'
import type * as Leaflet from 'leaflet'
import { useEffect, useRef, useState } from 'react'
import type { Asset, Frame, Link } from '../types'
import { STATE_STYLE } from './mapStyle'

interface Props {
  assets: Asset[]
  links: Link[]
  frame: Frame
  /** asset to zoom to and ring */
  focus?: string | null
  /** called when the background tiles cannot be loaded */
  onFail: () => void
}

const TILES = 'https://tile.openstreetmap.org/{z}/{x}/{y}.png'
const CREDIT = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
const LINE: Record<string, { color: string; weight: number; dashArray?: string }> = {
  road: { color: '#4b6584', weight: 5 },
  access: { color: '#4b6584', weight: 3 },
  drain_flow: { color: '#0072b2', weight: 4 },
  road_drain: { color: '#6b6b6b', weight: 1, dashArray: '4 4' },
  power: { color: '#6b6b6b', weight: 1, dashArray: '2 6' },
}

/** The assets at their coordinates over OpenStreetMap tiles. Needs a network connection. */
export default function StreetMap({ assets, links, frame, focus, onFail }: Props) {
  const box = useRef<HTMLDivElement>(null)
  const [view, setView] = useState<{ L: typeof Leaflet; map: Leaflet.Map; layer: Leaflet.LayerGroup } | null>(null)
  const fail = useRef(onFail)
  fail.current = onFail

  useEffect(() => {
    let map: Leaflet.Map | undefined
    let gone = false
    void import('leaflet').then((L) => {
      if (gone || !box.current) return
      const points = assets.filter((a) => a.lat != null && a.lon != null).map((a) => [a.lat!, a.lon!] as [number, number])
      map = L.map(box.current, { scrollWheelZoom: false }).fitBounds(points, { padding: [30, 30] })
      map.attributionControl.setPrefix('<a href="https://leafletjs.com">Leaflet</a>')
      let loaded = 0
      let errors = 0
      L.tileLayer(TILES, { maxZoom: 19, attribution: CREDIT })
        .on('tileload', () => { loaded += 1 })
        .on('tileerror', () => { errors += 1; if (!loaded && errors >= 3) fail.current() })
        .addTo(map)
      setView({ L, map, layer: L.layerGroup().addTo(map) })
    }).catch(() => fail.current())
    return () => {
      gone = true
      map?.remove()
      setView(null)
    }
    // the map is built once for a set of assets; the overlay below follows the frame
  }, [assets])

  useEffect(() => {
    if (!view) return
    const { L, layer } = view
    layer.clearLayers()
    const at = new Map(assets.filter((a) => a.lat != null && a.lon != null)
      .map((a) => [a.asset_id, [a.lat!, a.lon!] as [number, number]]))
    for (const link of links) {
      const from = at.get(link.from)
      const to = at.get(link.to)
      if (from && to) L.polyline([from, to], LINE[link.kind] ?? LINE.road_drain).addTo(layer)
    }
    for (const asset of assets) {
      const point = at.get(asset.asset_id)
      if (!point) continue
      const state = frame.assets[asset.asset_id]?.state ?? 'normal'
      const place = asset.kind === 'facility' || asset.kind === 'power'
      if (asset.asset_id === focus) {
        L.circleMarker(point, { radius: 20, color: '#000', weight: 3, fill: false }).addTo(layer)
      }
      const marker = L.circleMarker(point, {
        radius: place ? 11 : 7, weight: 3, fillOpacity: 0.95,
        color: STATE_STYLE[state].stroke, fillColor: STATE_STYLE[state].fill,
      }).addTo(layer)
      marker.bindTooltip(`${asset.label}: ${state}`, { permanent: place, direction: 'right', offset: [10, 0] })
    }
  }, [view, assets, links, frame, focus])

  useEffect(() => {
    const asset = assets.find((a) => a.asset_id === focus)
    if (view && asset?.lat != null && asset.lon != null) view.map.setView([asset.lat, asset.lon], 18)
  }, [view, assets, focus])

  return <div ref={box} className="street-map" role="region" aria-label="Street map of the corridor" />
}
