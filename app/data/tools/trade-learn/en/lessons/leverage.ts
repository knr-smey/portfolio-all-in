import type { Lesson } from '../../types.ts'

export default {
  slug: 'leverage',
  title: 'The danger of leverage',
  summary: 'Why borrowed money can empty an account in minutes.',
  minutes: 4,
  sections: [
    { title: 'What leverage is', body: 'Leverage means trading with borrowed money. With 10x leverage and 100 of your own money, you control 1,000.' },
    { title: 'Losses grow too', body: 'With 10x, a price move of 1% changes your money by about 10%. A move of about 10% against you can take everything.' },
    { title: 'Liquidation', body: 'When your loss gets close to the money you put in, the platform closes the trade by force. This is liquidation. It often happens before the full move, because of fees and safety limits.' },
    { title: 'Why beginners should avoid it', body: 'Even a good idea fails if a normal move closes your trade first. In some products you can even owe more than you put in. Trade Learn uses no leverage.' },
  ],
  remember: ['Leverage makes losses bigger, not only wins.', 'A small move can end the trade.', 'As a beginner, don’t use leverage.'],
  quiz: [
    { question: 'What is leverage?', options: ['A type of chart', 'Trading with borrowed money', 'A lower fee'], answer: 1, why: 'You control more money than you own.' },
    { question: 'With 10x leverage, the price falls 1%. What happens to your money, about?', options: ['It falls 10%', 'It falls 1%', 'Nothing'], answer: 0, why: '1% times 10 is 10%, plus costs.' },
    { question: 'What is liquidation?', options: ['A bonus', 'Taking your profit', 'The platform closes your trade by force'], answer: 2, why: 'It happens when your own money is nearly used up.' },
    { question: 'With 20x leverage, about which move can take all your money?', options: ['5%', '50%', '100%'], answer: 0, why: '100 divided by 20 is 5.' },
    { question: 'How much leverage does Trade Learn use in its tests?', options: ['10x', '100x', 'None'], answer: 2, why: 'Tests use only the starting money, and it is not real money.' },
  ],
} satisfies Lesson
