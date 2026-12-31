// Shapes of the Trade Learn data. Every language has to follow them, so a missing text is a build error.

export interface Question {
  question: string
  options: [string, string, string]
  /** Place of the right option: 0, 1 or 2 */
  answer: 0 | 1 | 2
  why: string
}

/** A small drawing of made-up candles on a scale from 0 to 100. Always shown as a sample. */
export interface Figure {
  /** [open, high, low, close] */
  candles: [number, number, number, number][]
  lines?: { at: number; label: string }[]
  caption: string
}

export interface Lesson {
  slug: string
  /** Empty = for all markets. Otherwise the id in markets.json */
  market?: string
  title: string
  summary: string
  minutes: number
  figure?: Figure
  sections: { title: string; body: string; points?: string[] }[]
  remember: string[]
  quiz: [Question, Question, Question, Question, Question]
}
