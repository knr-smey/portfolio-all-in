import type { Lesson } from '../../types.ts'

export default {
  slug: 'risk',
  title: 'Risk',
  summary: 'How much to risk on one trade, so a bad week does not end everything.',
  minutes: 5,
  sections: [
    { title: 'Only money you can lose', body: 'Never trade with money for food, rent, school or debt. You can lose all of it.' },
    { title: 'A small part per trade', body: 'Many teachers suggest risking 1% of the account or less on one trade. With 1,000, that is 10. This is the money you lose if the stop is hit, not the size of the order.' },
    { title: 'Position size', body: 'Your size comes from your risk and your stop: money at risk ÷ loss per unit. A stop further away means a smaller position. The calculator does this for you and adds the costs.' },
    { title: 'Losses are hard to win back', body: 'The deeper the loss, the harder the way back.', points: ['Lose 10%: you need 11% to get back', 'Lose 50%: you need 100%', 'Lose 90%: you need 900%'] },
    { title: 'Drawdown', body: 'Drawdown is the fall from a high point of your account. Maximum drawdown is the worst one. Ask yourself if you could really sit through it.' },
  ],
  remember: ['Think about what you can lose first.', 'Risk is the loss at your stop, not the order size.', 'Several losses in a row are normal.'],
  quiz: [
    { question: 'You have 1,000 and risk 1%. How much can you lose at your stop?', options: ['1', '10', '100'], answer: 1, why: '1% of 1,000 is 10.' },
    { question: 'You lose 50%. How much must you gain to get back?', options: ['50%', '75%', '100%'], answer: 2, why: '1,000 becomes 500. To get back to 1,000 you must double it.' },
    { question: 'Your stop is further away. What happens to the size, with the same risk?', options: ['It gets smaller', 'It gets bigger', 'Nothing'], answer: 0, why: 'Each unit can lose more, so you must hold fewer units.' },
    { question: 'What is maximum drawdown?', options: ['The biggest win', 'The biggest fall from a high point', 'The yearly fee'], answer: 1, why: 'It shows how bad it got on the way.' },
    { question: 'Which money can you use for trading?', options: ['Money you can afford to lose', 'Rent money', 'Borrowed money'], answer: 0, why: 'You can lose everything, so it must not hurt your life.' },
  ],
} satisfies Lesson
