import type { Lesson } from '../../types.ts'

export default {
  slug: 'support-resistance',
  title: 'Support and resistance',
  summary: 'Price areas where the market has often turned around.',
  minutes: 4,
  figure: {
    candles: [[50, 56, 28, 32], [32, 60, 25, 55], [55, 76, 50, 70], [70, 74, 44, 48], [48, 54, 26, 30], [30, 58, 27, 54], [54, 75, 50, 66]],
    lines: [{ at: 75, label: 'Resistance' }, { at: 26, label: 'Support' }],
    caption: 'The price turned near the same two levels more than once.',
  },
  sections: [
    { title: 'Support', body: 'Support is an area where a falling price has stopped before. Buyers were interested there.' },
    { title: 'Resistance', body: 'Resistance is an area where a rising price has stopped before. Sellers were active there.' },
    { title: 'Areas, not exact lines', body: 'The price rarely turns at the exact same number. Think of a zone. Levels touched several times are watched by more people.' },
    { title: 'Levels break', body: 'Support and resistance can fail. Sometimes the price breaks a level and comes straight back. This is a false breakout. After a real break, old resistance can become support.' },
  ],
  remember: ['Levels are zones, not exact prices.', 'Any level can break.', 'Two people can draw different levels on the same chart.'],
  quiz: [
    { question: 'What is support?', options: ['Help from your exchange', 'An area where a falling price has stopped before', 'The highest price of the year'], answer: 1, why: 'At support, buyers stopped the fall in the past.' },
    { question: 'How should you think about a level?', options: ['As a zone', 'As an exact number', 'As a promise'], answer: 0, why: 'The price often turns a little before or after the line.' },
    { question: 'What is a false breakout?', options: ['A mistake in the chart', 'A fee', 'The price breaks a level, then comes straight back'], answer: 2, why: 'False breakouts are common and trick many traders.' },
    { question: 'The price is at support. What is true?', options: ['It must go up', 'It may turn or it may break lower', 'It can’t fall further'], answer: 1, why: 'Support worked before. It can fail this time.' },
    { question: 'What can old resistance become after a real break?', options: ['Support', 'A fee', 'A candle'], answer: 0, why: 'The same zone can later stop the price from the other side.' },
  ],
} satisfies Lesson
