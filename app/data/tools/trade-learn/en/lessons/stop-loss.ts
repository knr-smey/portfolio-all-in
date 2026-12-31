import type { Lesson } from '../../types.ts'

export default {
  slug: 'stop-loss',
  title: 'Stop-loss',
  summary: 'Decide where you are wrong before you start a trade.',
  minutes: 4,
  figure: {
    candles: [[48, 60, 45, 57], [57, 66, 50, 53], [53, 70, 51, 67], [67, 72, 55, 58], [58, 84, 56, 81]],
    lines: [{ at: 87, label: 'Target' }, { at: 57, label: 'Entry' }, { at: 42, label: 'Stop' }],
    caption: 'The target is twice as far from the entry as the stop.',
  },
  sections: [
    { title: 'What it does', body: 'A stop-loss closes a trade when the price reaches a level you chose. It helps to keep one bad trade small.' },
    { title: 'Where to put it', body: 'Too close, and normal movement closes your trade. Too far, and a loss gets big. One way is ATR, the average size of recent candles. Our test strategy puts the stop 2 × ATR below the entry.' },
    { title: 'Reward and risk', body: 'If you risk 10 to win 20, the ratio is 2 to 1. You can then be wrong more often than right, but costs still count.' },
    { title: 'It is not a guarantee', body: 'If the price jumps over your stop, you get the next price, which is worse. This is called a gap. Gold can open with a gap after the weekend.' },
  ],
  remember: ['Choose your stop before you enter.', 'Don’t move a stop further away to avoid a loss.', 'A gap can make the loss bigger than planned.'],
  quiz: [
    { question: 'When should you choose your stop?', options: ['Before you enter', 'After a big loss', 'Never'], answer: 0, why: 'Before the trade, you can think calmly.' },
    { question: 'What happens when a stop is very close to the entry?', options: ['You can’t lose', 'Fees disappear', 'Normal movement can close the trade'], answer: 2, why: 'Prices always move a little. A tight stop is hit easily.' },
    { question: 'You risk 10 to win 20. What is the reward to risk?', options: ['1 to 2', '2 to 1', '20 to 1'], answer: 1, why: '20 divided by 10 is 2.' },
    { question: 'The price jumps past your stop. What do you get?', options: ['The next available price, which is worse', 'Always the exact stop price', 'Your money back'], answer: 0, why: 'A stop can only sell at a price that exists.' },
    { question: 'The price comes near your stop. What is a bad habit?', options: ['Following your plan', 'Writing it down', 'Moving the stop further away'], answer: 2, why: 'Moving it turns a small planned loss into a big one.' },
  ],
} satisfies Lesson
