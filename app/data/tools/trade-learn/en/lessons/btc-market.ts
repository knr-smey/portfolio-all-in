import type { Lesson } from '../../types.ts'

export default {
  slug: 'bitcoin-market',
  market: 'btc-usdt',
  title: 'How the Bitcoin market moves',
  summary: 'Open day and night, with big moves in both directions.',
  minutes: 4,
  sections: [
    { title: 'It never closes', body: 'Bitcoin trades all day, every day, also on holidays. Big moves can come while you sleep. A plan and a stop matter more than watching the screen.' },
    { title: 'Very big falls', body: 'Bitcoin has fallen by more than 70% several times. In our test data since 2017, the worst fall was about 84%. Some falls took years to recover, and the next one may not recover.' },
    { title: 'What moves the price', body: 'Many things at once.', points: ['News and new laws', 'Interest rates and the wider economy', 'Large buyers and sellers', 'Leveraged traders who are liquidated', 'Hope and fear'] },
    { title: 'Other coins are different', body: 'Smaller coins often move even more and can go to zero. A strategy tested on Bitcoin tells you nothing certain about another coin, or about gold.' },
  ],
  remember: ['The market is open 24 hours, 7 days a week.', 'A fall of 70% or more has happened several times.', 'Test each market on its own.'],
  quiz: [
    { question: 'When does the Bitcoin market close?', options: ['On weekends', 'At night', 'Never'], answer: 2, why: 'It trades all day, every day.' },
    { question: 'About how far did Bitcoin fall at worst in our test data?', options: ['84%', '15%', '30%'], answer: 0, why: 'Holding meant sitting through a fall of about 84%.' },
    { question: 'A strategy did well on Bitcoin. Will it work on gold?', options: ['Yes, always', 'You must test it on gold', 'Only on Mondays'], answer: 1, why: 'Every market moves in its own way.' },
    { question: 'Can you know which news will move the price?', options: ['Yes, with a good app', 'Yes, if you pay for signals', 'No, not for sure'], answer: 2, why: 'Many things act together, and surprises happen.' },
    { question: 'What helps when a move comes while you sleep?', options: ['A plan and a stop', 'More leverage', 'Hope'], answer: 0, why: 'They were decided before, so you don’t have to be awake.' },
  ],
} satisfies Lesson
