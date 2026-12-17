import { useEffect, useMemo, useRef, useState, type CSSProperties } from 'react'
import { getSpread } from '../api/simulate'
import { useScene, type Scene } from '../scene/useScene'
import { costRange, money, number } from '../format'
import type { Asset, Frame, SimulateResponse, SpreadResult } from '../types'
import AreaMap, { type LonLat, type Shape, type Tag } from './AreaMap'
import CategoryTag from './CategoryTag'
import CostCheck from './CostCheck'
import Rain from './Rain'

type Point = number[] // [metres east, metres south]

const lonLat = (scene: Scene, [x, z]: Point): LonLat =>
  [scene.origin[1] + x / 108_500, scene.origin[0] - z / 110_900]
const at = (a: { lat?: number | null; lon?: number | null }): LonLat => [a.lon!, a.lat!]

/** A polygon standing in for a circle of so many metres. */
const circle = ([lon, lat]: LonLat, metres: number): LonLat[] => Array.from({ length: 24 }, (_, i) => {
  const angle = (i / 24) * 2 * Math.PI
  return [lon + (Math.cos(angle) * metres) / 108_500, lat + (Math.sin(angle) * metres) / 110_900]
})

const COLOUR = {
  ok: '#22c55e', warn: '#fbbf24', bad: '#ff3b5c', road: '#64789a', water: '#38bdf8', power: '#a78bfa', spread: '#7c3aed',
}
const stateColour = (state: string, normal: string) =>
  state === 'normal' ? normal : state === 'stressed' ? COLOUR.warn : COLOUR.bad

const centre = (outline: Point[]) =>
  outline.reduce((sum, p) => [sum[0] + p[0] / outline.length, sum[1] + p[1] / outline.length], [0, 0])

/** The building that stands for each facility: the mapped one nearest to its point. */
function facilityBuildings(scene: Scene, assets: Asset[]) {
  const centres = scene.buildings.map((b) => lonLat(scene, centre(b.p)))
  return new Map(assets.filter((a) => a.kind === 'facility').map((asset) => {
    const away = (c: LonLat) => Math.hypot(c[0] - asset.lon!, c[1] - asset.lat!)
    let best = 0
    centres.forEach((c, i) => { if (away(c) < away(centres[best])) best = i })
    return [asset.asset_id, best]
  }))
}

export type Building = Scene['buildings'][number]
const STEP_SECONDS = 3.5 // one step flowing into the next
const HOLD_SECONDS = 1.2 // a pause to read it

/** Whether a building is near an overflowing drain or a blocked road in this frame. */
export function exposure(building: Building, frame: Frame, threshold: number): 'water' | 'road' | null {
  if (building.d?.some((id) => (frame.assets[id]?.overflow_m3 ?? 0) >= threshold)) return 'water'
  if (building.r?.some((id) => (frame.assets[id]?.state ?? 'normal') !== 'normal')) return 'road'
  return null
}
const EXPOSED = { water: '#22d3ee', road: '#fb923c' }

const clamp = (value: number) => Math.max(0, Math.min(1, value))
const ease = (t: number) => t * t * (3 - 2 * t)
const mix = (from: string, to: string, t: number) => from === to || t <= 0 ? from : t >= 1 ? to
  : '#' + [1, 3, 5].map((i) => Math.round(parseInt(from.slice(i, i + 2), 16) * (1 - t) + parseInt(to.slice(i, i + 2), 16) * t)
    .toString(16).padStart(2, '0')).join('')
const PLAIN = '#b8c2d1'
/** causes come before their effects */
const ORDER: Partial<Record<Asset['kind'], number>> = { drain: 0, power: 1, road: 2, facility: 3 }

/** Which assets change between two stages, in the order they are shown, and what to say for each. */
function changes(assets: Asset[], from: Frame, to: Frame) {
  const look = (frame: Frame, id: string) =>
    `${frame.assets[id]?.state ?? 'normal'} ${(frame.assets[id]?.overflow_m3 ?? 0) > 0.5}`
  return assets
    .filter((a) => look(from, a.asset_id) !== look(to, a.asset_id))
    .sort((a, b) => (ORDER[a.kind] ?? 4) - (ORDER[b.kind] ?? 4) || (a.lat ?? 0) - (b.lat ?? 0))
    .map((a) => {
      const name = a.label.split(',')[0]
      const spills = (to.assets[a.asset_id]?.overflow_m3 ?? 0) > 0.5
      const text = a.kind === 'drain' ? (spills ? `${name} starts to overflow` : `${name} is under strain`)
        : a.kind === 'road' ? `${name} is blocked`
          : a.kind === 'facility' ? `${name} loses service` : `${name} is affected`
      return { id: a.asset_id, text }
    })
}

/**
 * The model's state part of the way between two stages, as things to draw on the city map.
 * The model only has the four stages; the changes between them are played one by one so they
 * can be followed, not because they happen in that order or at that speed.
 */
function picture(scene: Scene, result: SimulateResponse, frames: Frame[], progress: number,
  threshold: number, facilities: globalThis.Map<string, number>) {
  const shapes: Shape[] = []
  const tags: Tag[] = []
  const { assets, links } = result.network
  const byId = new globalThis.Map(assets.map((a) => [a.asset_id, a]))
  const step = Math.min(2, Math.floor(progress))
  const [from, to] = [frames[step], frames[step + 1]]
  const t = clamp(progress - step)

  const changed = changes(assets, from, to)
  const starts = new globalThis.Map(changed.map((c, i) => [c.id, (i / changed.length) * 0.7]))
  /** how far this asset is into its own change: 0 as before, 1 as after */
  const local = (id: string) => ease(clamp((t - (starts.get(id) ?? 0)) / 0.3))
  const state = (frame: Frame, id: string) => frame.assets[id]?.state ?? 'normal'
  const colour = (id: string, normal: string) =>
    mix(stateColour(state(from, id), normal), stateColour(state(to, id), normal), local(id))
  const down = (id: string) => state(local(id) > 0.5 ? to : from, id) !== 'normal'

  const standIns = new Set(facilities.values())
  scene.buildings.forEach((b, i) => {
    if (standIns.has(i)) return
    const before = exposure(b, from, threshold)
    const after = exposure(b, to, threshold)
    if (!before && !after) return
    const cause = [...(b.d ?? []), ...(b.r ?? [])].find((id) => starts.has(id))
    const t2 = cause ? local(cause) : ease(t)
    if (!before && t2 <= 0) return
    shapes.push({
      kind: 'block', at: b.p.map((p) => lonLat(scene, p)), size: b.h + 1,
      color: mix(before ? EXPOSED[before] : PLAIN, after ? EXPOSED[after] : PLAIN, t2),
    })
  })

  links.forEach((l) => {
    const a = byId.get(l.from)!
    const b = byId.get(l.to)!
    if (l.kind === 'road') {
      const path = scene.roadPaths[`${l.from}|${l.to}`]?.map((p) => lonLat(scene, p)) ?? [at(a), at(b)]
      const middle = Math.ceil(path.length / 2)
      // each half takes the colour of the road point at that end
      for (const [part, id] of [[path.slice(0, middle), l.from], [path.slice(middle - 1), l.to]] as const) {
        if (part.length > 1) shapes.push({ kind: 'line', at: part, color: colour(id, COLOUR.road), size: 6 })
      }
    } else if (l.kind === 'access') {
      shapes.push({ kind: 'line', at: [at(a), at(b)], color: colour(l.to, COLOUR.road), size: 3 })
    } else if (l.kind === 'power') {
      shapes.push({ kind: 'line', at: [at(a), at(b)], color: colour(l.from, COLOUR.power), size: 1.5 })
    }
  })

  assets.forEach((asset) => {
    const id = asset.asset_id
    const here = at(asset)
    const why = (local(id) > 0.5 ? to : from).assets[id]?.reasons ?? []
    if (asset.kind === 'drain') {
      const before = from.assets[id]?.overflow_m3 ?? 0
      const spill = before + ((to.assets[id]?.overflow_m3 ?? 0) - before) * local(id)
      shapes.push({ kind: 'dot', at: [here], color: colour(id, COLOUR.water), size: 6 })
      if (spill > 0.5) {
        // the pool spreads and the column rises as the overflow builds
        shapes.push({ kind: 'pool', at: circle(here, scene.nearDrainM * Math.min(1, 0.1 + 0.9 * (spill / (spill + 40)))), color: COLOUR.water })
        shapes.push({ kind: 'block', at: circle(here, 9), color: COLOUR.water, size: Math.min(200, 1 + spill * 0.6) })
        tags.push({ at: here, text: `${asset.code} overflows`, color: '#1d4ed8' })
      }
    } else if (asset.kind === 'facility') {
      const building = scene.buildings[facilities.get(id)!]
      shapes.push({ kind: 'block', at: building.p.map((p) => lonLat(scene, p)), color: colour(id, COLOUR.ok), size: Math.max(building.h, 16) })
      const name = asset.label.split(',')[0].replace(/^Koramangala /, '')
      const cause = [why.includes('unpowered') && 'no power', why.includes('unreachable') && 'cut off']
        .filter(Boolean).join(', ') || 'lost'
      tags.push({ at: here, text: down(id) ? `${name}: ${cause}` : name, color: down(id) ? '#be123c' : '#15803d' })
    } else if (asset.kind === 'power') {
      shapes.push({ kind: 'dot', at: [here], color: colour(id, COLOUR.power), size: 10 })
      tags.push({ at: here, text: down(id) ? 'Substation: down' : 'Substation', color: down(id) ? '#be123c' : '#6d28d9' })
    } else if (asset.kind === 'road' && why.some((text) => text.includes('tree'))) {
      tags.push({ at: here, text: 'Fallen tree', color: '#7c4a21' })
    }
  })

  // the newest change, to be named on screen
  const latest = [...changed].reverse().find((c) => t > starts.get(c.id)!)
  return { shapes, tags, event: latest?.text ?? null }
}

/** What the neighbouring areas suffer, in its own colour, rippling outwards from this area. */
function knockOn(spread: SpreadResult, from: LonLat, share: number) {
  const near = <T extends { lat: number; lon: number }>(items: T[]) => {
    const away = (i: T) => Math.hypot(i.lon - from[0], i.lat - from[1])
    return [...items].sort((a, b) => away(a) - away(b))
  }
  const shapes: Shape[] = []
  const reveal = <T extends { lat: number; lon: number }>(items: T[], size: number) => {
    const sorted = near(items)
    const count = Math.ceil(sorted.length * clamp(share))
    sorted.slice(0, count).forEach((item, i) => {
      // a new dot lands large and settles
      const fresh = share < 1 ? Math.max(0, 1 - (count - 1 - i) / 4) : 0
      shapes.push({ kind: 'dot', at: [at(item)], color: COLOUR.spread, size: size * (1 + fresh) })
    })
    return sorted.slice(0, count)
  }
  reveal(spread.drains, 7)
  reveal(spread.roads, 4)
  const places = reveal(spread.facilities, 9)
  const tags: Tag[] = places.slice(0, 6).map((f) => ({ at: at(f), text: `Also hit: ${f.name}`, color: COLOUR.spread }))
  return { shapes, tags, event: places.length ? `The knock-on reaches ${places[places.length - 1].name}` : null }
}

/** Where to point the camera: the area's own assets and drains. */
function extent(scene: Scene, assets: Asset[]): [LonLat, LonLat] {
  const points = [
    ...assets.filter((a) => a.kind !== 'power' && a.kind !== 'entry' && a.lat != null).map(at),
    ...scene.drains.flat().map((p) => lonLat(scene, p)),
  ]
  const lons = points.map((p) => p[0])
  const lats = points.map((p) => p[1])
  return [[Math.min(...lons), Math.min(...lats)], [Math.max(...lons), Math.max(...lats)]]
}

const many = (n: number, one: string) => `${n} ${one}${n === 1 ? '' : 's'}`

/** What kind of weather this run is, in words. */
function weatherOf(result: SimulateResponse) {
  const depth = result.request.rainfall.rain_depth_mm
  const wind = result.request.wind_speed_kmh ?? 0
  const heat = result.request.temperature_c ?? null
  const windy = wind > 40
  const rain = depth > 0 ? `${depth} mm of rain` : null
  return {
    depth, windy, heat,
    hot: depth === 0 && heat !== null,
    title: [rain, windy ? `${wind} km/h wind` : null, heat !== null ? `${heat}°C` : null]
      .filter(Boolean).join(', ') || 'Dry and calm',
  }
}

/** One plain sentence for the stage on screen. */
function story(result: SimulateResponse, frame: Frame, stage: number) {
  const weather = weatherOf(result)
  const { assets } = result.network
  const entry = (id: string) => frame.assets[id]
  const state = (id: string) => entry(id)?.state ?? 'normal'
  const why = (id: string) => entry(id)?.reasons.join(' ') ?? ''
  if (stage === 0) return `A normal day. ${weather.title} is about to arrive.`

  const spilling = assets.filter((a) => a.kind === 'drain' && (entry(a.asset_id)?.overflow_m3 ?? 0) > 0)
  const roads = assets.filter((a) => a.kind === 'road' && state(a.asset_id) !== 'normal')
  const full = assets.filter((a) => a.kind === 'drain' && state(a.asset_id) !== 'normal' && !spilling.includes(a))
  const trees = roads.filter((a) => why(a.asset_id).includes('tree'))
  const powerDown = assets.some((a) => a.kind === 'power' && state(a.asset_id) !== 'normal')
  const lost = assets.filter((a) => a.kind === 'facility' && state(a.asset_id) !== 'normal')
  const places = assets.filter((a) => a.kind === 'facility')

  const parts = [
    powerDown ? (weather.hot ? 'the substation overheats and fails' : 'the wind brings the power line down') : null,
    spilling.length ? `${many(spilling.length, 'drain')} overflow${spilling.length === 1 ? 's' : ''}` : null,
    full.length ? `${many(full.length, 'drain')} ${full.length === 1 ? 'is' : 'are'} full but not spilling` : null,
    trees.length ? `fallen trees block ${many(trees.length, 'road point')}` : null,
    roads.length > trees.length ? `water blocks ${many(roads.length - trees.length, 'road point')}` : null,
    lost.length === places.length ? `all ${places.length} places lose service`
      : lost.length ? `${lost.map((a) => a.label.split(',')[0]).join(', ')} lose${lost.length === 1 ? 's' : ''} service` : null,
  ].filter(Boolean)
  const said = parts.length ? parts.join(', ') : 'everything keeps working'
  return `${['', 'The weather hits', 'The damage spreads', 'The result'][stage]}: ${said}.`
}

const SCENARIOS: [string | null, string][] = [
  [null, 'Ordinary rain'], ['heavy_rain', 'Heavy rain'], ['storm', 'Storm'], ['hot_still_day', 'Hot day'],
]
const STAGES = ['Normal day', 'Weather hits', 'Damage spreads', 'Result']

/** Buildings near an overflowing drain or a blocked road in this frame. */
function nearby(scene: Scene, frame: Frame, threshold: number) {
  return scene.buildings.reduce((sum, b) => {
    const kind = exposure(b, frame, threshold)
    if (kind) sum[kind] += 1
    return sum
  }, { water: 0, road: 0 })
}

/** How far the failure has travelled: drains, then roads and power, then places. */
function chain(result: SimulateResponse, frame: Frame) {
  const of = (kind: Asset['kind'], failed: (id: string) => boolean) => {
    const all = result.network.assets.filter((a) => a.kind === kind)
    return [all.filter((a) => failed(a.asset_id)).length, all.length]
  }
  const down = (id: string) => (frame.assets[id]?.state ?? 'normal') !== 'normal'
  return [
    ['Drains overflowing', ...of('drain', (id) => (frame.assets[id]?.overflow_m3 ?? 0) > 0)],
    ['Road points blocked', ...of('road', down)],
    ['Substation down', ...of('power', down)],
    ['Places without service', ...of('facility', down)],
  ] as [string, number, number][]
}

/** What is wrong right now, worst first, in the model's own reasons. */
function problems(result: SimulateResponse, frame: Frame) {
  const rank: Partial<Record<Asset['kind'], number>> = { facility: 0, power: 1, road: 2, drain: 3 }
  return result.network.assets.flatMap((asset) => {
    const entry = frame.assets[asset.asset_id]
    const spill = entry?.overflow_m3 ?? 0
    const down = (entry?.state ?? 'normal') !== 'normal'
    if (asset.kind === 'drain' ? spill <= 0 : !down) return []
    const why = entry!.reasons.join(', ')
    const detail = asset.kind === 'drain' ? `${Math.round(spill)} m³ spilling over`
      : asset.kind === 'facility'
        ? [why.includes('unpowered') && 'no power', why.includes('unreachable') && 'cut off by road']
          .filter(Boolean).join(', ') || 'out of service'
        : why.replace('Stormwater drain ', 'drain ') || 'out of service'
    return [{ asset, detail, order: rank[asset.kind] ?? 4 }]
  }).sort((a, b) => a.order - b.order)
}


interface Props {
  result: SimulateResponse
  busy: boolean
  onScenario: (preset: string | null) => void
  onUpgrades: (ids: string[] | null) => void
  /** just the 3D picture and its timeline, without the side panels */
  plain?: boolean
  /** open the neighbourhood around a drain clicked on the map */
  onArea?: (areaId: string) => Promise<void>
}

export default function City3D(props: Props) {
  const area = props.result.request.area_id
  const { scene, error } = useScene(area)
  if (error) return <p className="notice" role="status">The 3D view could not be loaded: {error}</p>
  if (!scene) return <p className="notice" role="status">Loading the 3D view…</p>
  return <View key={area} scene={scene} {...props} /> // a new area gets a new map
}

function View({ scene: model, result, busy, onScenario, onUpgrades, plain, onArea }: Props & { scene: Scene }) {
  const [playing, setPlaying] = useState(() => !window.matchMedia('(prefers-reduced-motion: reduce)').matches)
  const [progress, setProgress] = useState(0) // 0 to 3, moving smoothly through the stages
  const clock = useRef({ at: 0, until: 3, hold: 0 })
  const [upgraded, setUpgraded] = useState(false)
  const [failed, setFailed] = useState(false)
  const [look, setLook] = useState<LonLat | null>(null)
  const [spread, setSpread] = useState<SpreadResult | null>(null)
  const [spreadError, setSpreadError] = useState<string | null>(null)
  const [areaError, setAreaError] = useState<string | null>(null)
  const [bounds] = useState(() => extent(model, result.network.assets))

  // the stage being shown, or flowed into
  const stage = Math.ceil(progress - 0.001)
  const weather = weatherOf(result)
  const run = upgraded ? result.after : result.baseline
  const frame = run.frames[stage]
  // the same spill the model needs before it blocks a road
  const threshold = result.request.thresholds?.road_overflow_m3 ?? 30
  const chosen = result.request.upgrade_ids
  const current = result.preset && result.preset !== 'custom' ? result.preset : null
  const { options, budget_inr, spent_inr } = result.intervention

  const fromCity = result.request.area_id.startsWith('area_')

  /** Flow into a stage from the one before; with ``play``, carry on to the end. */
  const show = (value: number, play: boolean) => {
    const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const start = still ? value : play ? 0 : Math.max(0, value - 1)
    clock.current = { at: start, until: play && !still ? 3 : value, hold: play ? HOLD_SECONDS : 0 }
    setProgress(start)
    setPlaying(!still && start < clock.current.until)
  }

  // a new result replays the story from the start
  useEffect(() => {
    show(0, true)
  }, [result.run_id])

  useEffect(() => {
    if (!playing) return
    let frame = 0
    let last = performance.now()
    let drawn = 0
    const tick = (now: number) => {
      const seconds = Math.min(0.1, (now - last) / 1000)
      last = now
      const c = clock.current
      if (c.hold > 0) c.hold -= seconds
      else {
        const next = Math.min(c.until, c.at + seconds / STEP_SECONDS)
        const arrived = Math.floor(next) > Math.floor(c.at) || next === c.until
        c.at = next
        if (arrived) c.hold = HOLD_SECONDS
        // redrawing the map about 25 times a second is enough to look continuous
        if (arrived || now - drawn > 40) {
          drawn = now
          setProgress(next)
        }
        if (next === c.until) return setPlaying(false)
      }
      frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [playing, result.run_id])

  // what this area's water and power cuts do to the areas around it
  useEffect(() => {
    setSpread(null)
    setSpreadError(null)
    if (!fromCity) return
    let current = true
    const rainfall = result.request.rainfall
    const modelled = result.inputs.find((i) => i.name === 'rain_depth_modelled_mm')?.value
    getSpread(result.request.area_id, {
      rain_depth_mm: typeof modelled === 'number' ? modelled : rainfall.rain_depth_mm,
      duration_hours: rainfall.duration_hours,
      road_overflow_m3: threshold,
      failed_power: result.network.assets
        .filter((a) => a.kind === 'power' && (result.baseline.frames[3].assets[a.asset_id]?.state ?? 'normal') !== 'normal')
        .map((a) => a.asset_id),
    }).then(
      (answer) => { if (current) setSpread(answer) },
      (e) => { if (current) setSpreadError(e instanceof Error ? e.message : 'Something went wrong.') },
    )
    return () => { current = false }
  }, [result.run_id])

  const facilities = useMemo(() => facilityBuildings(model, result.network.assets), [model, result])
  const drawn = useMemo(() => {
    const own = picture(model, result, run.frames, progress, threshold, facilities)
    // the knock-on starts as the damage spreads; upgrades are not applied to it
    const share = (progress - 1.4) / 1.5
    if (!spread || share <= 0 || upgraded) return own
    const others = knockOn(spread, [model.origin[1], model.origin[0]], share)
    return {
      shapes: [...own.shapes, ...others.shapes], tags: [...own.tags, ...others.tags],
      event: progress > 2.5 ? others.event ?? own.event : own.event,
    }
  }, [model, result, run, progress, threshold, facilities, spread, upgraded])

  const open = (drain: string) => {
    if (busy || !onArea || `area_${drain}` === result.request.area_id) return
    setAreaError(null)
    onArea(`area_${drain}`).catch((e) => setAreaError(e instanceof Error ? e.message : 'That area could not be opened.'))
  }

  const near = nearby(model, frame, threshold)
  const links = chain(result, frame)
  const trouble = problems(result, frame)
  const best = result.strategies.find((plan) => plan.key === 'exact_best')
  const bestNames = options.filter((o) => best?.upgrade_ids.includes(o.upgrade_id)).map((o) => o.label)
  const loss = result.comparison.find((m) => m.key === 'service_loss')!
  const places = result.comparison.find((m) => m.key === 'lost_facility_count')!
  const ticked = new Set(options.filter((o) => o.selected).map((o) => o.upgrade_id))
  const flip = (id: string) => {
    const next = new Set(ticked)
    if (!next.delete(id)) next.add(id)
    setUpgraded(true)
    onUpgrades([...next])
  }

  if (failed) return <p className="notice" role="status">The 3D view needs a browser with WebGL. The map and tables show the same results.</p>

  return (
    <figure className={plain ? 'command plain' : 'command'} aria-busy={busy}>
      <header className="command-top">
        <strong>{weather.title}</strong>
        <span role="status">{busy ? 'Updating…' : story(result, frame, stage)}</span>
      </header>

      <div className="command-body">
        {!plain && <section className="panel" aria-label="Weather and problems">
          <h3>Weather</h3>
          <div className="stack" role="group" aria-label="Weather">
            {SCENARIOS.map(([key, name]) => (
              <button type="button" key={name} disabled={busy} aria-pressed={current === key}
                onClick={() => onScenario(key)}>{name}</button>
            ))}
          </div>
          <h3>Active problems <span className="count">{trouble.length}</span></h3>
          {trouble.length === 0 && <p className="quiet">Nothing has gone wrong at this stage.</p>}
          <ul className="problems">
            {trouble.map(({ asset, detail }) => (
              <li key={asset.asset_id}>
                <button type="button" className={`problem ${asset.kind}`}
                  onClick={() => setLook(at(asset))}>
                  <strong>{asset.label.split(',')[0]}</strong><span>{detail}</span>
                </button>
              </li>
            ))}
          </ul>
        </section>}

        <div className="command-stage">
          <AreaMap shapes={drawn.shapes} tags={drawn.tags} bounds={bounds} look={look} onDrain={open} onFail={() => setFailed(true)} />
          {weather.depth > 0 && <Rain depthMm={weather.depth} windy={weather.windy} strength={clamp(progress)} />}
          {weather.hot && <div className="weather hot" style={{ opacity: clamp(progress) }} aria-hidden="true" />}
          <div className="step-caption" aria-hidden="true">
            <strong>Step {stage + 1} of 4 · {STAGES[stage]}</strong>
            <span key={drawn.event}>{stage === 0 ? 'Before the weather arrives' : drawn.event ?? 'No new failures'}</span>
          </div>
          {areaError && <p className="area-error" role="alert">{areaError}</p>}
          <div className="side-toggle">
            <button type="button" aria-pressed={!upgraded} onClick={() => { setUpgraded(false); show(0, true) }}>Today</button>
            <button type="button" aria-pressed={upgraded} onClick={() => { setUpgraded(true); show(0, true) }}>With upgrades</button>
          </div>
          {weather.depth > 0 && (
            <div className="map-tally">
              <strong>{near.water + near.road}</strong> buildings near the flooding
              <span className="tally water">{near.water} by a drain</span>
              <span className="tally road">{near.road} on a blocked road</span>
            </div>
          )}
          <div className="timeline">
            <button type="button" onClick={() => show(0, true)}>▶ Play</button>
            {STAGES.map((name, i) => (
              <button type="button" key={name} className={i <= stage ? 'done' : ''} aria-pressed={stage === i}
                style={{ '--fill': `${clamp(progress - i + 1) * 100}%` } as CSSProperties}
                onClick={() => show(i, false)}>{i + 1}. {name}</button>
            ))}
          </div>
        </div>

        {!plain && <section className="panel" aria-label="Conditions, chain and upgrades">
          <h3>Neighbouring areas</h3>
          {!fromCity ? <p className="quiet">Click any blue drain on the map to open that neighbourhood and see what it does to the areas around it.</p>
            : spreadError ? <p className="quiet" role="alert">{spreadError}</p>
              : !spread ? <p className="quiet" role="status">Working out the knock-on…</p>
                : <div className="knock-on">
                  <p><strong>{spread.summary.drains}</strong> drain reaches get more overflow (+{Math.round(spread.summary.extra_overflow_m3)} m³)</p>
                  <p><strong>{spread.summary.roads}</strong> more road points blocked</p>
                  <p><strong>{spread.summary.facilities}</strong> more places lose service ({spread.summary.people_affected} people, assumed)</p>
                  <p className="quiet">Outside this area, because of its water{' '}and power cuts. Purple on the map from stage 3, without upgrades.</p>
                </div>}
          <h3>Conditions (assumed)</h3>
          <div className="tiles3">
            <div><span>Rain</span><strong>{weather.depth} mm</strong></div>
            <div><span>Wind</span><strong>{result.request.wind_speed_kmh ?? '—'}{result.request.wind_speed_kmh != null && ' km/h'}</strong></div>
            <div><span>Heat</span><strong>{weather.heat ?? '—'}{weather.heat !== null && '°C'}</strong></div>
          </div>

          <h3>The chain of failure</h3>
          <ol className="chain">
            {links.map(([name, count, total]) => (
              <li key={name} className={count ? 'hit' : ''}>
                <strong>{count}<small>/{total}</small></strong>{name}
              </li>
            ))}
          </ol>

          <div className="advice">
            <h3>Recommended plan</h3>
            <p>{bestNames.length ? bestNames.join(' + ') : 'No affordable upgrade reduces the loss.'}</p>
            {bestNames.length > 0 && <p className="quiet">{money(best!.cost_inr)}. {result.intervention.optimiser_method === 'ADAPTATION_SIM_GREEDY'
              ? 'Found by a greedy search; it may not be the best plan.' : 'Found by testing every affordable combination.'}</p>}
          </div>

          <h3>Upgrades</h3>
          {options.map((o) => (
            <label key={o.upgrade_id} className="switch">
              <input type="checkbox" checked={o.selected} onChange={() => flip(o.upgrade_id)}
                disabled={busy || (!o.selected && spent_inr + o.cost_inr > budget_inr)} />
              <span>{o.label} <CategoryTag category={o.category} /></span>
              <small title={o.cost_basis}>{money(o.cost_inr)} {costRange(o) && `(${costRange(o)})`}</small>
            </label>
          ))}
          <meter min={0} max={budget_inr || 1} value={spent_inr} aria-label="Budget used" />
          <p>{money(spent_inr)} of {money(budget_inr)} (estimated costs)</p>
          <CostCheck result={result} />
          {chosen && <button type="button" disabled={busy} onClick={() => onUpgrades(null)}>Use the best plan</button>}

          <h3>Today → with upgrades</h3>
          <dl>
            <dt>Places without service</dt><dd>{number(places.baseline)} → {number(places.after)}</dd>
            <dt>Service loss points</dt><dd>{number(loss.baseline)} → {number(loss.after)}</dd>
            {weather.depth > 0 && (
              <>
                <dt>Buildings nearby</dt>
                <dd>{Object.values(nearby(model, result.baseline.frames[3], threshold)).reduce((a, b) => a + b)} → {Object.values(nearby(model, result.after.frames[3], threshold)).reduce((a, b) => a + b)}</dd>
              </>
            )}
          </dl>
        </section>}
      </div>

      <p className="command-note">
        Drag to move, right-drag to turn and tilt, scroll to zoom. Click a blue drain to open its neighbourhood. “Nearby” means within {model.nearDrainM} m of a drain overflowing by {threshold} m³
        or more, or {model.nearRoadM} m of a blocked road: not a finding that a building floods. Blue circles mark
        overflow, not flood depth. Most building heights are assumed at {model.assumed_floors} floors.{' '}
        {model.attribution}
      </p>
    </figure>
  )
}
