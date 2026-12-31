import type { Lesson } from '../../types.ts'

export default {
  slug: 'bitcoin-basics',
  market: 'btc-usdt',
  title: 'What is Bitcoin?',
  summary: 'The basic ideas: coins, blockchain, and the pair BTC/USDT.',
  minutes: 4,
  sections: [
    { title: 'Digital money without a bank', body: 'Bitcoin (BTC) started in 2009. No company or government runs it. Computers around the world keep a shared list of all payments, called the blockchain.' },
    { title: 'A limited number', body: 'There can never be more than 21 million bitcoin. New coins are given to miners, and this reward is cut in half about every 4 years. A limited number does not mean the price must rise.' },
    { title: 'You can buy a small part', body: 'One bitcoin can be split into 100 million parts, called satoshi. You never need to buy a whole coin.' },
    { title: 'What BTC/USDT means', body: 'The pair shows the price of 1 BTC in USDT. USDT is a stablecoin that tries to stay near 1 US dollar. It is made by a company, so it has its own risks.' },
  ],
  remember: ['No one controls or guarantees the price of Bitcoin.', 'You can buy a small part of a coin.', 'USDT is not the same as real dollars.'],
  quiz: [
    { question: 'Who runs Bitcoin?', options: ['A bank', 'No single company or government', 'The United States'], answer: 1, why: 'Many computers around the world run it together.' },
    { question: 'How many bitcoin can there be?', options: ['At most 21 million', '1 billion', 'No limit'], answer: 0, why: 'The limit is part of the Bitcoin rules.' },
    { question: 'BTC/USDT is 50,000. What does it mean?', options: ['50,000 people own BTC', '1 USDT costs 50,000 BTC', '1 BTC costs 50,000 USDT'], answer: 2, why: 'The second name is the money you pay with.' },
    { question: 'Must you buy a whole bitcoin?', options: ['No, you can buy a small part', 'Yes', 'Only on weekends'], answer: 0, why: 'One coin has 100 million small parts.' },
    { question: 'Is USDT free of risk?', options: ['Yes, it is a government dollar', 'Yes, always', 'No, a company stands behind it'], answer: 2, why: 'It aims to stay near 1 dollar, but this is not certain.' },
  ],
} satisfies Lesson
