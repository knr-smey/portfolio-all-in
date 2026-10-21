// Colour helper used by the face particles.

/** "#rrggbb" → [r, g, b] (0–255). */
export function hexToRgb(hex: string): [number, number, number] {
  const n = parseInt(hex.slice(1), 16)
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255]
}
