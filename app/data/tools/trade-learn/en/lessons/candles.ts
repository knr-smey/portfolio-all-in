import type { Lesson } from '../../types.ts'

export default {
  slug: 'candles',
  title: 'Candles',
  summary: 'How to read the bars on a price chart.',
  minutes: 4,
  figure: {
    candles: [[30, 45, 24, 40], [40, 62, 36, 58], [58, 66, 40, 46], [46, 80, 42, 74], [74, 88, 60, 66]],
    caption: 'Green candles closed higher than they opened. Red candles closed lower.',
  },
  sections: [
    { title: 'One candle, four prices', body: 'A candle shows what the price did during one period of time.', points: ['Open: the first price', 'High: the highest price', 'Low: the lowest price', 'Close: the last price'] },
    { title: 'Body and wicks', body: 'The thick part is the body, from open to close. The thin lines are the wicks. They show how far the price went before it came back.' },
    { title: 'Timeframe', body: 'On a 4H chart, one candle is 4 hours. On a 1D chart, one candle is a day. Short timeframes have more random movement, called noise.' },
    { title: 'Wait for the close', body: 'A candle can change until its time is over. It can look strong after 1 hour and weak after 4. That is why our test strategy only uses closed candles.' },
  ],
  remember: ['A candle has an open, high, low and close.', 'A candle that is still open can change.', 'One candle alone does not tell you the future.'],
  quiz: [
    { question: 'What does the close of a candle show?', options: ['The highest price', 'The last price of the period', 'The average price'], answer: 1, why: 'The close is the last price before the period ended.' },
    { question: 'On a 4H chart, how much time is one candle?', options: ['4 minutes', '4 days', '4 hours'], answer: 2, why: 'H means hours, so 4H is 4 hours.' },
    { question: 'What do the thin lines (wicks) show?', options: ['The highest and lowest prices', 'The number of buyers', 'The fee'], answer: 0, why: 'The wicks reach to the high and the low.' },
    { question: 'A candle opens at 100 and closes at 95. What happened?', options: ['The price rose', 'The price fell', 'The price did not move'], answer: 1, why: 'The close is lower than the open, so the price fell.' },
    { question: 'Why wait until a candle is closed?', options: ['Its shape can still change', 'Fees are lower', 'The price is then certain to rise'], answer: 0, why: 'An open candle can still change. Waiting never makes a rise certain.' },
  ],
} satisfies Lesson
