import type { Lesson } from '../../types.ts'

export default {
  slug: 'order-types',
  title: 'Order types',
  summary: 'Market, limit and stop orders, and what can go wrong.',
  minutes: 4,
  sections: [
    { title: 'Market order', body: 'Buy or sell now, at the best price available. It is fast, but you don’t choose the exact price.' },
    { title: 'Limit order', body: 'Buy or sell only at your price or better. You control the price, but the order may never be filled.' },
    { title: 'Stop order', body: 'An order that waits until the price reaches a level. Then it becomes a market order. Many people use it as a stop-loss.' },
    { title: 'Spread and slippage', body: 'Two small costs hide in the price.', points: ['Spread: the gap between the buying price and the selling price', 'Slippage: you get a worse price than you expected, often when the market moves fast'] },
  ],
  remember: ['Market order: sure to be quick, not sure of the price.', 'Limit order: sure of the price, not sure to be filled.', 'Always check the order before you confirm it.'],
  quiz: [
    { question: 'You want to buy right now. Which order is the quickest?', options: ['Limit order', 'Market order', 'No order'], answer: 1, why: 'A market order takes the best price available now.' },
    { question: 'What is the risk of a limit order?', options: ['It may never be filled', 'It has no price', 'It always costs double'], answer: 0, why: 'If the price never reaches your limit, nothing happens.' },
    { question: 'What is slippage?', options: ['A type of candle', 'A monthly fee', 'Getting a worse price than expected'], answer: 2, why: 'It happens when the price moves before your order is filled.' },
    { question: 'What is the spread?', options: ['The gap between the buy and sell price', 'The profit of a trade', 'The size of your account'], answer: 0, why: 'You buy a little higher and sell a little lower.' },
    { question: 'What does a normal stop order do at its level?', options: ['It cancels your account', 'It becomes a market order', 'It locks in the exact price'], answer: 1, why: 'It then takes the next available price, which can be worse.' },
  ],
} satisfies Lesson
