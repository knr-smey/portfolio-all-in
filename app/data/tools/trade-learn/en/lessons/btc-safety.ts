import type { Lesson } from '../../types.ts'

export default {
  slug: 'bitcoin-safety',
  market: 'btc-usdt',
  title: 'Keeping Bitcoin safe',
  summary: 'Wallets, recovery phrases and the rules in your country.',
  minutes: 4,
  sections: [
    { title: 'On an exchange', body: 'An exchange keeps the coins for you. It is easy, but you must trust it. Exchanges have been hacked, and some have closed with their customers’ money.' },
    { title: 'In your own wallet', body: 'With your own wallet, only you control the coins. You get a recovery phrase of 12 or 24 words. If you lose it, nobody can help. If someone sees it, they can take everything.' },
    { title: 'Payments are final', body: 'A Bitcoin payment can’t be cancelled. Check the whole address and send a small test amount first.' },
    { title: 'Know the local rules', body: 'Rules are different in every country and can change. Some countries block exchanges that have no licence. Check the official website of your regulator before you use any service.' },
  ],
  remember: ['Write your recovery phrase on paper, never in a photo or chat.', 'A payment can’t be taken back.', 'Check the rules in your country first.'],
  quiz: [
    { question: 'Where should you keep a recovery phrase?', options: ['In a photo on your phone', 'On paper, in a safe place', 'In a Telegram chat'], answer: 1, why: 'Anything online can be stolen.' },
    { question: 'You sent bitcoin to the wrong address. What now?', options: ['It usually can’t be undone', 'The bank returns it', 'Wait one day and it returns'], answer: 0, why: 'There is no company that can cancel a payment.' },
    { question: 'What is a risk of leaving coins on an exchange?', options: ['Coins get old', 'The chart stops', 'The exchange can be hacked or close'], answer: 2, why: 'You depend on the exchange to give them back.' },
    { question: 'You want to send a large amount. What is wise?', options: ['Send a small test first', 'Send it all quickly', 'Post the address online'], answer: 0, why: 'A small test shows if the address is right.' },
    { question: 'Who can tell you if a service is allowed in your country?', options: ['A stranger in a chat', 'The service’s advert', 'The official regulator'], answer: 2, why: 'Only the regulator has the official answer.' },
  ],
} satisfies Lesson
