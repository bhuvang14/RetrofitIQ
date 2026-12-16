import { useEffect, useState } from 'react'
import type { Frame } from '../types'

interface Props {
  frames: Frame[]
  step: number
  onStep: (step: number) => void
}

export default function Replay({ frames, step, onStep }: Props) {
  const [playing, setPlaying] = useState(false)
  const last = frames.length - 1

  useEffect(() => {
    if (!playing) return
    if (step >= last) {
      setPlaying(false)
      return
    }
    const timer = setTimeout(() => onStep(step + 1), 1500)
    return () => clearTimeout(timer)
  }, [playing, step, last, onStep])

  function play() {
    if (!playing && step >= last) onStep(0)
    setPlaying(!playing)
  }

  return (
    <div className="card replay" role="group" aria-label="Replay">
      <button type="button" onClick={play}>{playing ? 'Pause' : 'Play'}</button>
      {frames.map((frame, index) => (
        <button type="button" key={frame.step} className="step" aria-pressed={index === step}
          onClick={() => {
            setPlaying(false)
            onStep(index)
          }}>
          {frame.label}
        </button>
      ))}
    </div>
  )
}
