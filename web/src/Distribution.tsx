import { useEffect, useRef } from 'react'

// A stationary field of points sampled along a family of bell curves.
export function Distribution() {
  const ref = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const canvas = ref.current
    if (!canvas || !window.CanvasRenderingContext2D) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return
    ctx.setTransform(2, 0, 0, 2, 0, 0)
    ctx.clearRect(0, 0, 770, 260)
    let seed = 74
    const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647
    for (let i = 0; i < 800; i++) {
      ctx.fillStyle = 'rgba(255,215,180,' + random() * 0.5 + ')'
      ctx.beginPath()
      ctx.arc(random() * 770, random() * 260, random() ** 3 * 0.9 + 0.14, 0, Math.PI * 2)
      ctx.fill()
    }
    for (let row = 0; row < 85; row++) {
      const t = row / 84
      const tint = Math.sin(t * Math.PI)
      const peak = 366 + 115 * t
      const width = 56 + 100 * (t - 0.3) ** 2 + 20 * t
      const height = 55 + 88 * Math.sin(1.22 * Math.PI * t + 0.12)
      const y = (x: number) =>
        146 +
        63 * t -
        height * Math.exp(-0.5 * ((x - peak) / width) ** 2) -
        21 * Math.sin(x / 84 + t * 4) -
        36 * Math.exp(-((x - 675) ** 2) / 7200) * t
      const glow = Math.exp(-((t - 0.33) ** 2) / 0.018)
      for (let x = 0; x < 770; x += 3.8) {
        const v = y(x)
        const intensity = (0.15 + 0.55 * glow + 0.21 * tint) * Math.min(1, x / 275)
        ctx.fillStyle =
          'rgba(255,' + (139 + 76 * glow) + ',' + (81 + 80 * glow) + ',' + intensity + ')'
        ctx.beginPath()
        ctx.arc(x + (row % 2) * 1.9, v, 0.51 + 0.41 * glow, 0, Math.PI * 2)
        ctx.fill()
      }
      if (row % 8 === 0) {
        ctx.lineWidth = 0.55
        ctx.strokeStyle = 'rgba(251,161,112,' + (0.17 + 0.32 * glow) + ')'
        ctx.beginPath()
        for (let x = 0; x < 770; x += 2) ctx.lineTo(x, y(x))
        ctx.stroke()
      }
    }
  }, [])
  return <canvas aria-hidden="true" className="plot" width="1540" height="520" ref={ref} />
}
