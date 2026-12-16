import { useMemo, useState } from 'react'
import type { Asset, AssetState, SimulateResponse } from '../types'

interface Props { result: SimulateResponse; compact?: boolean }
type Layer = 'temperature' | 'air'

type Point = { x: number; y: number }
type Zone = { id: string; center: Point; assets: Asset[]; state: AssetState; intensity: number }

const WIDTH = 920
const HEIGHT = 520
const PAD = 54

function stateRank(state: AssetState) { return { normal: 0, stressed: 1, blocked: 2, lost: 3, failed: 4 }[state] ?? 0 }

function stateColor(state: AssetState) {
  return state === 'failed' || state === 'lost' ? '#ef476f' : state === 'blocked' ? '#f97316' : state === 'stressed' ? '#f5b82e' : '#3b82f6'
}

function pointsFor(assets: Asset[]) {
  const located = assets.filter((asset) => asset.lat != null && asset.lon != null)
  const source = located.length ? located : assets
  const xs = source.map((asset) => located.length ? asset.lon! : asset.x)
  const ys = source.map((asset) => located.length ? -asset.lat! : asset.y)
  const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys)
  const scale = (value: number, min: number, max: number, size: number) => PAD + ((value - min) / (max - min || 1)) * (size - PAD * 2)
  return new Map(assets.map((asset) => {
    const rawX = located.length && asset.lon != null ? asset.lon : asset.x
    const rawY = located.length && asset.lat != null ? -asset.lat : asset.y
    return [asset.asset_id, { x: scale(rawX, minX, maxX, WIDTH), y: scale(rawY, minY, maxY, HEIGHT) }]
  }))
}

function zoneFill(layer: Layer, intensity: number, hasValue: boolean) {
  if (!hasValue) return '#e5edf8'
  if (layer === 'temperature') return intensity > .72 ? '#ef476f' : intensity > .42 ? '#f59e0b' : '#38bdf8'
  return intensity > .72 ? '#7c3aed' : intensity > .42 ? '#f97316' : '#22c55e'
}

function modelledBuildings(center: Point, zoneIndex: number) {
  const variants = [
    [[-72, -42, 45, 28], [-18, -58, 32, 22], [26, -28, 54, 36], [-63, 17, 31, 26], [5, 24, 30, 20]],
    [[-66, -48, 38, 34], [-22, -25, 48, 24], [37, -48, 30, 26], [-54, 24, 55, 27], [23, 19, 39, 34]],
    [[-76, -24, 36, 25], [-38, -58, 52, 25], [20, -62, 45, 34], [-72, 17, 50, 25], [2, 25, 61, 26]],
  ]
  return variants[zoneIndex % variants.length].map(([dx, dy, width, height], index) => ({ x: center.x + dx, y: center.y + dy, width, height, key: `${zoneIndex}-${index}` }))
}

export default function AreaSimulation({ result, compact = false }: Props) {
  const [layer, setLayer] = useState<Layer>('temperature')
  const [selected, setSelected] = useState(0)
  const [flight, setFlight] = useState(0)
  const frame = result.baseline.frames[3]
  const points = useMemo(() => pointsFor(result.network.assets), [result.network.assets])
  const zones = useMemo<Zone[]>(() => {
    const ordered = [...result.network.assets].sort((a, b) => (points.get(a.asset_id)!.x - points.get(b.asset_id)!.x))
    const size = Math.max(3, Math.ceil(ordered.length / 6))
    return Array.from({ length: Math.ceil(ordered.length / size) }, (_, index) => {
      const assets = ordered.slice(index * size, (index + 1) * size)
      const center = assets.reduce((sum, asset) => ({ x: sum.x + points.get(asset.asset_id)!.x / assets.length, y: sum.y + points.get(asset.asset_id)!.y / assets.length }), { x: 0, y: 0 })
      const state = assets.reduce<AssetState>((current, asset) => stateRank(frame.assets[asset.asset_id]?.state ?? 'normal') > stateRank(current) ? frame.assets[asset.asset_id]?.state ?? 'normal' : current, 'normal')
      return { id: `Z${String(index + 1).padStart(2, '0')}`, center, assets, state, intensity: Math.min(1, .25 + stateRank(state) * .18 + index * .035) }
    })
  }, [frame.assets, points, result.network.assets])
  const selectedZone = zones[selected] ?? zones[0]
  const temperature = result.request.temperature_c
  const aqi = result.indicators.air_quality?.aqi ?? result.request.aqi
  const hasValue = layer === 'temperature' ? temperature != null : aqi != null
  const layerValue = layer === 'temperature' ? (temperature == null ? 'Not supplied' : `${temperature}°C`) : (aqi == null ? 'Not supplied' : `AQI ${aqi}`)
  const selectedState = selectedZone?.state ?? 'normal'
  const mappedCount = result.network.assets.filter((asset) => asset.lat != null && asset.lon != null).length

  if (!selectedZone) return null
  return (
    <section className={`area-simulation ${compact ? 'area-simulation-compact' : ''}`} data-testid="area-simulation">
      <div className="area-simulation-head">
        <div><span className="module-eyebrow">SPATIAL SIMULATION / {result.request.area_id}</span><h2>{compact ? 'Live zone context' : 'Enter the selected area'}</h2><p>{mappedCount} mapped anchors · {result.network.assets.length - mappedCount} modelled anchors · {result.dataset_version}</p></div>
        <div className="area-simulation-controls"><button className={layer === 'temperature' ? 'active' : ''} type="button" onClick={() => setLayer('temperature')}>Temperature</button><button className={layer === 'air' ? 'active' : ''} type="button" onClick={() => setLayer('air')}>Air quality</button><button type="button" onClick={() => setFlight((value) => value + 1)}>Fly into zone ↗</button></div>
      </div>
      <div className="area-simulation-grid">
        <div className={`zone-viewport ${flight ? 'zone-viewport-flying' : ''}`} key={flight}>
          <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} role="img" aria-label="Selected area spatial simulation">
            <defs><linearGradient id="zone-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#eaf5ff" /><stop offset="1" stopColor="#d9e9f8" /></linearGradient><filter id="building-shadow"><feDropShadow dx="0" dy="8" stdDeviation="7" floodColor="#315b8f" floodOpacity=".18" /></filter></defs>
            <rect width={WIDTH} height={HEIGHT} fill="url(#zone-sky)" />
            <path className="zone-grid" d="M0 92H920M0 184H920M0 276H920M0 368H920M0 460H920M92 0V520M184 0V520M276 0V520M368 0V520M460 0V520M552 0V520M644 0V520M736 0V520M828 0V520" />
            {zones.map((zone, index) => { const fill = zoneFill(layer, zone.intensity, hasValue); return <g key={zone.id} className={`zone-cell ${selected === index ? 'selected' : ''}`} onClick={() => { setSelected(index); setFlight((value) => value + 1) }}><ellipse cx={zone.center.x} cy={zone.center.y} rx="115" ry="82" fill={fill} opacity={selected === index ? .28 : .13} /><text x={zone.center.x - 20} y={zone.center.y - 88} className="zone-label">{zone.id}</text>{modelledBuildings(zone.center, index).map((building) => <g key={building.key} filter="url(#building-shadow)" className="modelled-building"><rect x={building.x} y={building.y} width={building.width} height={building.height} rx="3" /><path d={`M${building.x} ${building.y} l9 -7 h${building.width} l-9 7`} /></g>)}</g> })}
            {result.network.links.map((link) => { const from = points.get(link.from), to = points.get(link.to); return from && to ? <line key={`${link.kind}-${link.from}-${link.to}`} className={`zone-link zone-link-${link.kind}`} x1={from.x} y1={from.y} x2={to.x} y2={to.y} /> : null })}
            {result.network.assets.map((asset) => { const point = points.get(asset.asset_id)!; const state = frame.assets[asset.asset_id]?.state ?? 'normal'; return <g key={asset.asset_id} className={`zone-anchor ${state}`} transform={`translate(${point.x} ${point.y})`}><circle r={state === 'normal' ? 5 : 8} fill={stateColor(state)} /><circle r="13" className="anchor-pulse" /><title>{asset.label} · {state}</title></g> })}
          </svg>
          <div className="zone-map-caption"><span>Mapped street and service anchors</span><span>Building massing: MODELLED VISUAL LAYER</span></div>
        </div>
        <aside className="zone-inspector"><div className="zone-readout"><span className="module-eyebrow">{selectedZone.id} / SELECTED ZONE</span><strong>{layerValue}</strong><span>{layer === 'temperature' ? 'scenario temperature input' : 'scenario air-quality input'}</span></div><div className="zone-status"><i style={{ background: stateColor(selectedState) }} /> {selectedState.toUpperCase()} IMPACT SURFACE</div><div className="zone-list"><h3>Mapped anchors in zone</h3>{selectedZone.assets.map((asset) => <div className="zone-asset" key={asset.asset_id}><span className={`zone-asset-kind kind-${asset.kind}`} /> <span>{asset.label}</span><b>{frame.assets[asset.asset_id]?.state ?? 'normal'}</b></div>)}</div><div className="zone-legend"><span><i className="legend-temperature" /> Temperature</span><span><i className="legend-air" /> Air quality</span><span><i className="legend-building" /> Modelled building fabric</span></div><p className="zone-disclaimer">This view combines mapped source locations with modelled zone surfaces. No building footprints, live AQI sensors, or live temperature feeds are claimed by this dataset.</p></aside>
      </div>
    </section>
  )
}
