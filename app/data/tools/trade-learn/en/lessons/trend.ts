import type { Lesson } from '../../types.ts'

export default {
  slug: 'trend',
  title: 'Trend',
  summary: 'How to see if a price is moving up, down or sideways.',
  minutes: 4,
  figure: {
    candles: [[15, 30, 12, 27], [27, 33, 20, 22], [22, 46, 20, 43], [43, 48, 34, 37], [37, 64, 35, 60], [60, 65, 50, 53], [53, 84, 51, 80]],
    caption: 'An uptrend: each high and each low is above the one before.',
  },
  sections: [
    { title: 'Three directions', body: 'A trend is the general direction of the price.', points: ['Uptrend: higher highs and higher lows', 'Downtrend: lower highs and lower lows', 'Sideways: the price moves between the same levels'] },
    { title: 'Moving averages', body: 'A moving average is a line of the average price. It makes the direction easier to see. An EMA (exponential moving average) gives more weight to new prices.' },
    { title: 'When averages cross', body: 'EMA 20 follows the price faster than EMA 50. When EMA 20 crosses above EMA 50, the price has been rising lately. This is the signal in our test strategy.' },
    { title: 'The weak point', body: 'Averages use old prices, so they are always late. In a sideways market they cross again and again and give many false signals.' },
  ],
  remember: ['Trends are clear afterwards, but hard to see while they happen.', 'Moving averages are late.', 'A trend can end at any time.'],
  quiz: [
    { question: 'What makes an uptrend?', options: ['One big green candle', 'Higher highs and higher lows', 'A price above 100'], answer: 1, why: 'An uptrend is a pattern over many candles, not one.' },
    { question: 'Which line reacts faster to new prices?', options: ['EMA 20', 'EMA 50', 'Both are the same'], answer: 0, why: 'EMA 20 uses a shorter period, so new prices count more.' },
    { question: 'Why are moving averages late?', options: ['The internet is slow', 'Exchanges hide prices', 'They are made from past prices'], answer: 2, why: 'They can only move after the price has moved.' },
    { question: 'When do crossing averages give many false signals?', options: ['In a sideways market', 'In a long, clear trend', 'Only at night'], answer: 0, why: 'Without a direction, the lines keep crossing up and down.' },
    { question: 'EMA 20 crosses above EMA 50. What do you know?', options: ['The price will rise', 'It is safe to use all your money', 'The price has risen lately, and could still fall'], answer: 2, why: 'A signal describes the past. It does not promise anything.' },
  ],
} satisfies Lesson
