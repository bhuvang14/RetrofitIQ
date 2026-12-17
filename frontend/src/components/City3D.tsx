import { useEffect, useRef, useState } from 'react'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import scene3d from '../scene/koramangala.json'
import { costRange, money } from '../format'
import type { Asset, Frame, SimulateResponse } from '../types'
import CategoryTag from './CategoryTag'
import CostCheck from './CostCheck'

type Point = number[] // [metres east, metres south]

const [LAT0, LON0] = scene3d.origin
const place = (a: Asset): Point => [(a.lon! - LON0) * 108_500, (LAT0 - a.lat!) * 110_900]

const COLOUR = {
  ground: 0xe9eff7, building: 0xd3ddec, edge: 0x7f96b8, street: 0xb7c5d8, drain: 0x2f7fd8,
  ok: 0x22c55e, warn: 0xfbbf24, bad: 0xff3b5c, road: 0x64789a, water: 0x38bdf8, power: 0xa78bfa,
}
const stateColour = (state: string, normal: number) =>
  state === 'normal' ? normal : state === 'stressed' ? COLOUR.warn : COLOUR.bad

const material = (color: number, extra: THREE.MeshStandardMaterialParameters = {}) =>
  new THREE.MeshStandardMaterial({ color, roughness: 0.85, ...extra })

function extrude(outline: Point[], height: number) {
  const shape = new THREE.Shape(outline.map(([x, z]) => new THREE.Vector2(x, -z)))
  return new THREE.ExtrudeGeometry(shape, { depth: height, bevelEnabled: false }).rotateX(-Math.PI / 2)
}

/** A flat strip along a polyline. */
function ribbon(points: Point[], width: number, y: number, mat: THREE.Material) {
  const parts = points.slice(1).map(([x, z], i) => {
    const [px, pz] = points[i]
    const length = Math.hypot(x - px, z - pz)
    return new THREE.BoxGeometry(length + width / 2, 0.6, width)
      .rotateY(-Math.atan2(z - pz, x - px))
      .translate((x + px) / 2, y, (z + pz) / 2)
  })
  return parts.length ? new THREE.Mesh(mergeGeometries(parts), mat) : new THREE.Group()
}

function label(text: string, [x, z]: Point, y: number, background: string) {
  const canvas = document.createElement('canvas')
  const context = canvas.getContext('2d')!
  const font = '600 34px system-ui, sans-serif'
  context.font = font
  canvas.width = Math.ceil(context.measureText(text).width) + 32
  canvas.height = 56
  context.font = font
  context.fillStyle = background
  context.roundRect(0, 0, canvas.width, canvas.height, 12)
  context.fill()
  context.fillStyle = '#fff'
  context.textBaseline = 'middle'
  context.fillText(text, 16, 30)
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({
    map: new THREE.CanvasTexture(canvas), depthTest: false, sizeAttenuation: false,
  }))
  sprite.scale.set(canvas.width * 0.00055, canvas.height * 0.00055, 1)
  sprite.position.set(x, y, z)
  sprite.renderOrder = 10
  return sprite
}

const centre = (outline: Point[]) =>
  outline.reduce((sum, p) => [sum[0] + p[0] / outline.length, sum[1] + p[1] / outline.length], [0, 0])

/** The building that stands for each facility: the mapped one nearest to its point. */
function facilityBuildings(assets: Asset[]) {
  const centres = scene3d.buildings.map((b) => centre(b.p))
  return new Map(assets.filter((a) => a.kind === 'facility').map((asset) => {
    const [x, z] = place(asset)
    let best = 0
    centres.forEach((c, i) => {
      if (Math.hypot(c[0] - x, c[1] - z) < Math.hypot(centres[best][0] - x, centres[best][1] - z)) best = i
    })
    return [asset.asset_id, best]
  }))
}

export type Building = { p: Point[]; h: number; r?: string[]; d?: string[] }
export const BUILDINGS = scene3d.buildings as Building[]
const STAGE_SECONDS = 3.5
type Update = (progress: number) => void

/** Whether a building is near an overflowing drain or a blocked road in this frame. */
export function exposure(building: Building, frame: Frame, threshold: number): 'water' | 'road' | null {
  if (building.d?.some((id) => (frame.assets[id]?.overflow_m3 ?? 0) >= threshold)) return 'water'
  if (building.r?.some((id) => (frame.assets[id]?.state ?? 'normal') !== 'normal')) return 'road'
  return null
}
const EXPOSED = { water: 0x22d3ee, road: 0xfb923c }

const between = <T,>(values: T[], progress: number) => {
  const from = Math.min(Math.floor(progress), values.length - 1)
  const to = Math.min(from + 1, values.length - 1)
  return [values[from], values[to], progress - from] as const
}

/** Fade a material through the colour it has at each stage. */
function fade(mat: THREE.MeshStandardMaterial, colours: number[]): Update {
  const stages = colours.map((c) => new THREE.Color(c))
  return (progress) => {
    const [a, b, t] = between(stages, progress)
    mat.color.copy(a).lerp(b, t)
  }
}

/** Streets, plus every building, each tinted when the flooding reaches it. */
function town(skip: Set<number>, frames: Frame[], threshold: number) {
  const group = new THREE.Group()
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(1200, 2100), material(COLOUR.ground))
  ground.rotation.x = -Math.PI / 2
  ground.receiveShadow = true
  group.add(ground)
  const street = material(COLOUR.street)
  scene3d.streets.forEach((s) => group.add(ribbon(s.p, s.w, 0.3, street)))
  const water = material(COLOUR.drain)
  scene3d.drains.forEach((d) => group.add(ribbon(d, 5, 0.8, water)))

  const shown = BUILDINGS.filter((_, i) => !skip.has(i))
  const blocks = shown.map((b) => extrude(b.p, b.h))
  const merged = mergeGeometries(blocks)
  const plain = new THREE.Color(COLOUR.building)
  const colours = new Float32Array(merged.attributes.position.count * 3)
  for (let i = 0; i < colours.length; i += 3) plain.toArray(colours, i)
  merged.setAttribute('color', new THREE.BufferAttribute(colours, 3))
  let offset = 0
  const exposed = shown.flatMap((b, i) => {
    const start = offset
    offset += blocks[i].attributes.position.count
    const stages = frames.map((f) => {
      const kind = exposure(b, f, threshold)
      return kind ? new THREE.Color(EXPOSED[kind]) : plain
    })
    return stages.some((c) => c !== plain) ? [{ start, end: offset, stages }] : []
  })
  const mesh = new THREE.Mesh(merged, material(0xffffff, { vertexColors: true }))
  mesh.castShadow = mesh.receiveShadow = true
  group.add(mesh, new THREE.LineSegments(
    new THREE.EdgesGeometry(merged, 30), new THREE.LineBasicMaterial({ color: COLOUR.edge, transparent: true, opacity: 0.45 })))

  const colour = new THREE.Color()
  const update: Update = (progress) => {
    exposed.forEach(({ start, end, stages }) => {
      const [a, b, t] = between(stages, progress)
      colour.copy(a).lerp(b, t)
      for (let i = start; i < end; i++) colour.toArray(colours, i * 3)
    })
    merged.attributes.color.needsUpdate = true
  }
  return { group, update }
}

/** Everything else whose colour or size comes from the model's result. */
function results(result: SimulateResponse, frames: Frame[], facilities: Map<string, number>) {
  const group = new THREE.Group()
  const updates: Update[] = []
  const { assets, links } = result.network
  const byId = new Map(assets.map((a) => [a.asset_id, a]))
  const states = (id: string) => frames.map((f) => f.assets[id]?.state ?? 'normal')
  const paths = scene3d.roadPaths as Record<string, Point[]>

  const road = (path: Point[], id: string, width: number, y: number) => {
    const mat = material(COLOUR.road)
    group.add(ribbon(path, width, y, mat))
    updates.push(fade(mat, states(id).map((s) => stateColour(s, COLOUR.road))))
  }
  links.filter((l) => l.kind === 'road').forEach((l) => {
    const path = paths[`${l.from}|${l.to}`] ?? [place(byId.get(l.from)!), place(byId.get(l.to)!)]
    const middle = Math.ceil(path.length / 2)
    // each half takes the colour of the road point at that end
    road(path.slice(0, middle), l.from, 11, 1.4)
    road(path.slice(middle - 1), l.to, 11, 1.4)
  })
  links.filter((l) => l.kind === 'access').forEach((l) =>
    road([place(byId.get(l.from)!), place(byId.get(l.to)!)], l.to, 5, 1.6))

  const reasons = (id: string) => frames.map((f) => f.assets[id]?.reasons ?? [])

  // overhead supply from the substation to each facility, which turns red when it stops
  links.filter((l) => l.kind === 'power').forEach((l) => {
    const mat = material(COLOUR.power, { transparent: true, opacity: 0.6 })
    group.add(ribbon([place(byId.get(l.from)!), place(byId.get(l.to)!)], 2.5, 34, mat))
    updates.push(fade(mat, states(l.from).map((s) => stateColour(s, COLOUR.power))))
  })

  // a fallen tree wherever the model says the wind blocked a road
  assets.filter((a) => a.kind === 'road').forEach((asset) => {
    const why = reasons(asset.asset_id)
    if (!why.some((r) => r.some((text) => text.includes('tree')))) return
    const [x, z] = place(asset)
    const tree = new THREE.Group()
    const trunk = new THREE.Mesh(new THREE.CylinderGeometry(2.5, 3.5, 28, 8), material(0x7c4a21))
    trunk.rotation.z = Math.PI / 2
    const crown = new THREE.Mesh(new THREE.SphereGeometry(10, 12, 10), material(0x2f7d32))
    crown.position.x = 18
    tree.add(trunk, crown)
    tree.position.set(x, 7, z)
    group.add(tree)
    updates.push((progress) => {
      tree.visible = why[Math.round(progress)].some((text) => text.includes('tree'))
    })
  })

  assets.forEach((asset) => {
    const at = place(asset)
    const now = states(asset.asset_id)
    if (asset.kind === 'drain') {
      const node = material(COLOUR.water)
      const hub = new THREE.Mesh(new THREE.CylinderGeometry(9, 9, 6, 24), node)
      hub.position.set(at[0], 3, at[1])
      updates.push(fade(node, now.map((s) => stateColour(s, COLOUR.water))))
      const spill = frames.map((f) => f.assets[asset.asset_id]?.overflow_m3 ?? 0)
      const most = Math.max(...spill)
      group.add(hub)
      if (most <= 0) {
        group.add(label(asset.code, at, 20, '#64748b'))
        return
      }
      const column = new THREE.Mesh(new THREE.CylinderGeometry(12, 12, 1, 32),
        material(COLOUR.water, { transparent: true, opacity: 0.6 }))
      const pool = new THREE.Mesh(new THREE.CircleGeometry(scene3d.nearDrainM, 48).rotateX(-Math.PI / 2),
        material(COLOUR.water, { transparent: true, opacity: 0.4, depthWrite: false }))
      pool.position.set(at[0], 2.6, at[1])
      const tag = label(`${asset.code} overflows`, at, 0, '#1d4ed8')
      group.add(column, pool, tag)
      updates.push((progress) => {
        const [a, b, t] = between(spill, progress)
        const volume = a + (b - a) * t
        const height = 1 + volume * 0.6
        column.visible = pool.visible = tag.visible = volume > 0.5
        column.scale.y = height
        column.position.set(at[0], height / 2, at[1])
        pool.scale.setScalar(Math.min(1, 0.35 + volume / most))
        tag.position.y = height + 16
      })
    } else if (asset.kind === 'facility') {
      const building = BUILDINGS[facilities.get(asset.asset_id)!]
      const height = Math.max(building.h, 16)
      const mat = material(COLOUR.ok, { emissiveIntensity: 0.25 })
      const mesh = new THREE.Mesh(extrude(building.p, height), mat)
      mesh.castShadow = true
      const [x, z] = centre(building.p)
      const beacon = new THREE.Mesh(new THREE.CylinderGeometry(26, 26, 110, 32, 1, true),
        material(COLOUR.bad, { transparent: true, opacity: 0.35, side: THREE.DoubleSide }))
      beacon.position.set(x, 55, z)
      const name = asset.label.split(',')[0].replace(/^Koramangala /, '')
      const fine = label(name, [x, z], height + 30, '#15803d')
      const why = reasons(asset.asset_id)[3]
      const cause = [why.includes('unpowered') && 'no power', why.includes('unreachable') && 'cut off']
        .filter(Boolean).join(', ') || 'lost'
      const lost = label(`${name}: ${cause}`, [x, z], 95, '#be123c')
      group.add(mesh, beacon, fine, lost)
      updates.push(fade(mat, now.map((s) => stateColour(s, COLOUR.ok))), (progress) => {
        const down = now[Math.round(progress)] !== 'normal'
        beacon.visible = lost.visible = down
        fine.visible = !down
        mat.emissive.copy(mat.color)
      })
    } else if (asset.kind === 'power') {
      const mat = material(COLOUR.power)
      const mesh = new THREE.Mesh(new THREE.ConeGeometry(14, 30, 4), mat)
      mesh.position.set(at[0], 15, at[1])
      const fine = label('Substation', at, 58, '#6d28d9')
      const down = label('Substation: down', at, 58, '#be123c')
      group.add(mesh, fine, down)
      updates.push(fade(mat, now.map((s) => stateColour(s, COLOUR.power))), (progress) => {
        down.visible = now[Math.round(progress)] !== 'normal'
        fine.visible = !down.visible
      })
    }
  })
  return { group, update: (progress: number) => updates.forEach((u) => u(progress)) }
}

/** Falling rain. Denser for a heavier storm, slanted when it is windy. */
function rain(depthMm: number, windy: boolean) {
  const drops = depthMm > 0 ? Math.min(6000, 600 + depthMm * 90) : 0
  const slant = windy ? 14 : 2
  const points = new Float32Array(drops * 6)
  const reset = (i: number, y: number) => {
    const x = Math.random() * 1100 - 550
    const z = Math.random() * 1500 - 750
    points.set([x, y, z, x + slant, y + 28, z], i * 6)
  }
  for (let i = 0; i < drops; i++) reset(i, Math.random() * 500)
  const geometry = new THREE.BufferGeometry()
  geometry.setAttribute('position', new THREE.BufferAttribute(points, 3))
  const mat = new THREE.LineBasicMaterial({ color: 0x2f6fb5, transparent: true, opacity: 0 })
  const object = new THREE.LineSegments(geometry, mat)
  object.frustumCulled = false
  const fall = (seconds: number, strength: number) => {
    mat.opacity = 0.55 * strength
    for (let i = 0; i < drops; i++) {
      const step = seconds * 420
      points[i * 6 + 1] -= step
      points[i * 6 + 4] -= step
      points[i * 6] -= (step * slant) / 28
      points[i * 6 + 3] -= (step * slant) / 28
      if (points[i * 6 + 1] < 0) reset(i, 500)
    }
    geometry.attributes.position.needsUpdate = true
  }
  return { object, fall }
}

function dispose(object: THREE.Object3D) {
  object.traverse((child) => {
    const mesh = child as THREE.Mesh
    mesh.geometry?.dispose()
    const mat = mesh.material as (THREE.Material & { map?: THREE.Texture }) | undefined
    mat?.map?.dispose()
    mat?.dispose()
  })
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
  const trees = roads.filter((a) => why(a.asset_id).includes('tree'))
  const powerDown = assets.some((a) => a.kind === 'power' && state(a.asset_id) !== 'normal')
  const lost = assets.filter((a) => a.kind === 'facility' && state(a.asset_id) !== 'normal')
  const places = assets.filter((a) => a.kind === 'facility')

  const parts = [
    powerDown ? (weather.hot ? 'the substation overheats and fails' : 'the wind brings the power line down') : null,
    spilling.length ? `${many(spilling.length, 'drain')} overflow${spilling.length === 1 ? 's' : ''}` : null,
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
function nearby(frame: Frame, threshold: number) {
  return BUILDINGS.reduce((sum, b) => {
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
}

export default function City3D({ result, busy, onScenario, onUpgrades, plain }: Props) {
  const holder = useRef<HTMLDivElement>(null)
  const progress = useRef(0)
  const playing = useRef(!window.matchMedia('(prefers-reduced-motion: reduce)').matches)
  const [stage, setStage] = useState(0)
  const [upgraded, setUpgraded] = useState(false)
  const [failed, setFailed] = useState(false)
  const view = useRef<{ scene: THREE.Scene; sun: THREE.DirectionalLight;
    frame: (seconds: number, progress: number) => void; look: (at: Point) => void } | null>(null)

  const weather = weatherOf(result)
  const run = upgraded ? result.after : result.baseline
  const frame = run.frames[stage]
  // the same spill the model needs before it blocks a road
  const threshold = result.request.thresholds?.road_overflow_m3 ?? 30
  const chosen = result.request.upgrade_ids
  const current = result.preset && result.preset !== 'custom' ? result.preset : null
  const { options, budget_inr, spent_inr } = result.intervention

  const show = (value: number, play: boolean) => {
    progress.current = value
    playing.current = play
    setStage(Math.round(value))
  }

  // one renderer and camera for the life of the view, so switching weather does not jump
  useEffect(() => {
    const node = holder.current!
    let renderer: THREE.WebGLRenderer
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true })
    } catch {
      setFailed(true)
      return
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
    renderer.shadowMap.enabled = true
    node.appendChild(renderer.domElement)

    const scene = new THREE.Scene()
    scene.background = new THREE.Color(0xf4f8ff)
    const sun = new THREE.DirectionalLight(0xffffff, 1.6)
    sun.position.set(-500, 700, 300)
    sun.castShadow = true
    sun.shadow.mapSize.set(2048, 2048)
    Object.assign(sun.shadow.camera, { left: -800, right: 800, top: 800, bottom: -800, far: 2000 })
    scene.add(new THREE.HemisphereLight(0xffffff, 0x8a9ab5, 1.5), sun)
    view.current = { scene, sun, frame: () => {}, look: () => {} }

    const camera = new THREE.PerspectiveCamera(38, 1, 1, 6000)
    camera.position.set(-470, 640, 650)
    const controls = new OrbitControls(camera, renderer.domElement)
    controls.target.set(40, 0, -30)
    controls.enableDamping = true
    controls.maxPolarAngle = Math.PI / 2.15
    controls.minDistance = 150
    controls.maxDistance = 2200
    // choosing a problem in the list glides the camera to it
    let goal: THREE.Vector3 | null = null
    view.current.look = ([x, z]) => { goal = new THREE.Vector3(x, 0, z) }
    controls.addEventListener('start', () => { goal = null })

    const resize = new ResizeObserver(() => {
      const { clientWidth: w, clientHeight: h } = node
      renderer.setSize(w, h)
      camera.aspect = w / h
      camera.updateProjectionMatrix()
    })
    resize.observe(node)

    let last = performance.now()
    renderer.setAnimationLoop((now) => {
      const seconds = Math.max(0, Math.min(0.05, (now - last) / 1000))
      last = now
      if (playing.current) {
        const next = Math.min(3, progress.current + seconds / STAGE_SECONDS)
        if (Math.round(next) !== Math.round(progress.current)) setStage(Math.round(next))
        progress.current = next
        if (next === 3) playing.current = false
      }
      view.current?.frame(seconds, progress.current)
      if (goal) {
        const step = goal.clone().sub(controls.target).multiplyScalar(Math.min(1, seconds * 3))
        controls.target.add(step)
        camera.position.add(step)
        const away = camera.position.clone().sub(controls.target)
        if (away.length() > 450) camera.position.copy(controls.target).add(away.setLength(Math.max(450, away.length() * (1 - seconds))))
        if (controls.target.distanceTo(goal) < 2 && away.length() <= 455) goal = null
      }
      controls.update()
      renderer.render(scene, camera)
    })
    return () => {
      renderer.setAnimationLoop(null)
      resize.disconnect()
      controls.dispose()
      dispose(scene)
      renderer.dispose()
      renderer.domElement.remove()
      view.current = null
    }
  }, [])

  // a new result replays the story from the start
  useEffect(() => {
    show(0, !window.matchMedia('(prefers-reduced-motion: reduce)').matches)
  }, [result.run_id])

  useEffect(() => {
    const world = view.current
    if (!world) return
    const facilities = facilityBuildings(result.network.assets)
    const blocks = town(new Set(facilities.values()), run.frames, threshold)
    const layer = results(result, run.frames, facilities)
    const sky = weatherOf(result)
    const falling = rain(sky.depth, sky.windy)
    const clear = new THREE.Color(0xf4f8ff)
    const storm = new THREE.Color(sky.hot ? 0xffd9b0 : 0x93a4bd)
    world.sun.color.set(sky.hot ? 0xffb066 : 0xffffff)
    world.scene.add(blocks.group, layer.group, falling.object)
    world.frame = (seconds, p) => {
      // the weather builds over the first stage and stays
      const strength = Math.min(1, p)
      ;(world.scene.background as THREE.Color).copy(clear).lerp(storm, strength)
      world.sun.intensity = sky.hot ? 1.6 + strength * 0.8 : 1.6 - strength * 0.7
      falling.fall(seconds, strength)
      blocks.update(p)
      layer.update(p)
    }
    return () => {
      world.frame = () => {}
      for (const object of [blocks.group, layer.group, falling.object]) {
        world.scene.remove(object)
        dispose(object)
      }
    }
  }, [result, run, threshold])

  const near = nearby(frame, threshold)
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
                  onClick={() => view.current?.look(place(asset))}>
                  <strong>{asset.label.split(',')[0]}</strong><span>{detail}</span>
                </button>
              </li>
            ))}
          </ul>
        </section>}

        <div className="command-stage">
          <div className="city-view" ref={holder} role="img" aria-label="3D view of the corridor" />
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
                onClick={() => show(i, false)}>{i + 1}. {name}</button>
            ))}
          </div>
        </div>

        {!plain && <section className="panel" aria-label="Conditions, chain and upgrades">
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
            <dt>Places without service</dt><dd>{places.baseline} → {places.after}</dd>
            <dt>Service loss points</dt><dd>{loss.baseline} → {loss.after}</dd>
            {weather.depth > 0 && (
              <>
                <dt>Buildings nearby</dt>
                <dd>{Object.values(nearby(result.baseline.frames[3], threshold)).reduce((a, b) => a + b)} → {Object.values(nearby(result.after.frames[3], threshold)).reduce((a, b) => a + b)}</dd>
              </>
            )}
          </dl>
        </section>}
      </div>

      <p className="command-note">
        Drag to turn, scroll to zoom. “Nearby” means within {scene3d.nearDrainM} m of a drain overflowing by {threshold} m³
        or more, or {scene3d.nearRoadM} m of a blocked road: not a finding that a building floods. Blue circles mark
        overflow, not flood depth. Most building heights are assumed at {scene3d.assumed_floors} floors.{' '}
        {scene3d.attribution}
      </p>
    </figure>
  )
}
