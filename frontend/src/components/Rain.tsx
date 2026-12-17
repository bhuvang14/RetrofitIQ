import { useEffect, useRef } from 'react'

/** Far, middle and near sheets of rain: nearer drops are longer, faster and clearer. */
const LAYERS = [
  { share: 0.5, length: 9, speed: 520, width: 0.6, alpha: 0.28 },
  { share: 0.32, length: 17, speed: 780, width: 1, alpha: 0.42 },
  { share: 0.18, length: 30, speed: 1150, width: 1.6, alpha: 0.55 },
]
const SPLASH_SECONDS = 0.45

interface Props {
  depthMm: number
  windy: boolean
  /** 0 is dry, 1 is the full storm */
  strength: number
}

/** Rain drawn over the map. It shows that it is raining, not where water collects. */
export default function Rain({ depthMm, windy, strength }: Props) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const now = useRef(strength)
  now.current = strength

  useEffect(() => {
    const node = canvas.current
    const context = node?.getContext('2d')
    if (!node || !context || depthMm <= 0 || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const count = Math.min(1400, 250 + depthMm * 18)
    const slant = windy ? 0.42 : 0.12 // metres sideways for each one fallen
    const drops = LAYERS.flatMap((layer) =>
      Array.from({ length: Math.round(count * layer.share) }, () => ({ layer, x: Math.random(), y: Math.random() })))
    const splashes: { x: number; y: number; age: number }[] = []
    let last = performance.now()
    let frame = 0

    const draw = (time: number) => {
      const seconds = Math.min(0.05, (time - last) / 1000)
      last = time
      const { clientWidth: width, clientHeight: height } = node
      if (node.width !== width || node.height !== height) Object.assign(node, { width, height })
      context.clearRect(0, 0, width, height)
      const power = now.current
      context.lineCap = 'round'
      for (const layer of LAYERS) {
        context.beginPath()
        context.lineWidth = layer.width
        context.strokeStyle = `rgba(62, 104, 160, ${layer.alpha * power})`
        for (const drop of drops) {
          if (drop.layer !== layer) continue
          drop.y += (layer.speed * seconds) / Math.max(height, 1)
          drop.x += (layer.speed * slant * seconds) / Math.max(width, 1)
          if (drop.y > 1) { drop.y -= 1.05; drop.x = Math.random() }
          if (drop.x > 1) drop.x -= 1
          const x = drop.x * width
          const y = drop.y * height
          context.moveTo(x, y)
          context.lineTo(x + layer.length * slant, y + layer.length)
        }
        context.stroke()
      }
      // rings where drops land, more of them on the nearer ground at the bottom
      for (let i = 0; i < count / 220; i++) {
        if (Math.random() < power) splashes.push({ x: Math.random(), y: 0.3 + 0.7 * Math.sqrt(Math.random()), age: 0 })
      }
      context.lineWidth = 0.8
      for (let i = splashes.length - 1; i >= 0; i--) {
        const splash = splashes[i]
        splash.age += seconds
        const life = splash.age / SPLASH_SECONDS
        if (life >= 1) { splashes.splice(i, 1); continue }
        const radius = (1 + life * 7) * splash.y
        context.beginPath()
        context.strokeStyle = `rgba(62, 104, 160, ${(1 - life) * 0.5 * power})`
        context.ellipse(splash.x * width, splash.y * height, radius, radius * 0.4, 0, 0, Math.PI * 2)
        context.stroke()
      }
      frame = requestAnimationFrame(draw)
    }
    frame = requestAnimationFrame(draw)
    return () => cancelAnimationFrame(frame)
  }, [depthMm, windy])

  return (
    <>
      <div className="storm-sky" style={{ opacity: strength * Math.min(1, 0.35 + depthMm / 60) }} aria-hidden="true" />
      <canvas ref={canvas} className="rain-canvas" aria-hidden="true" />
    </>
  )
}
