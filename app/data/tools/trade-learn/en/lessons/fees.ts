import type { Lesson } from '../../types.ts'

export default {
  slug: 'fees',
  title: 'Fees and other costs',
  summary: 'Small costs that can turn a winning idea into a losing one.',
  minutes: 4,
  sections: [
    { title: 'You pay twice', body: 'Most exchanges take a fee when you buy and again when you sell. With 0.1% per side, one full trade costs about 0.2%.' },
    { title: 'All the costs', body: 'The fee is only one part.', points: ['Trading fee, for each side', 'Spread between the buy and sell price', 'Slippage when the price moves', 'Overnight cost, when a broker lends you money', 'Fees to deposit or withdraw'] },
    { title: 'Many trades, many costs', body: 'With a cost of 0.3% per trade, 100 trades cost about 30% of the amount you trade each time. The market does not have to move against you.' },
    { title: 'Check every result', body: 'When someone shows a result, ask if all costs are included. On our Results page, they are.' },
  ],
  remember: ['Count the costs of buying and selling.', 'Trading more often costs more.', 'A result without costs is not a real result.'],
  quiz: [
    { question: 'The fee is 0.1% per side. What does a full trade cost, about?', options: ['0.05%', '0.1%', '0.2%'], answer: 2, why: 'You pay once to buy and once to sell.' },
    { question: 'Which one is also a cost?', options: ['Slippage', 'The candle colour', 'The timeframe'], answer: 0, why: 'A worse price costs you money, even if nobody calls it a fee.' },
    { question: 'Who usually pays more in costs?', options: ['Someone who trades once a month', 'Someone who trades 20 times a day', 'Both pay the same'], answer: 1, why: 'Every trade has costs, so they add up.' },
    { question: 'A result is shown “before costs”. What should you do?', options: ['Trust it', 'Copy it with all your money', 'Ask for the result after costs'], answer: 2, why: 'Costs can turn a profit into a loss.' },
    { question: 'When do you often pay an overnight cost?', options: ['When a broker lends you money', 'When you read a chart', 'Never'], answer: 0, why: 'Borrowed money is not free.' },
  ],
} satisfies Lesson
