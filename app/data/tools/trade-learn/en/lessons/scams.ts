import type { Lesson } from '../../types.ts'

export default {
  slug: 'scams',
  title: 'Scams',
  summary: 'The tricks people use to take your money, and how to notice them.',
  minutes: 5,
  sections: [
    { title: 'The biggest warning sign', body: 'Nobody can promise profit. If someone says “guaranteed” or “no risk”, stop.' },
    { title: 'Common scams', body: 'Many of them start on social media or in a chat.', points: ['Fake exchanges that show a profit but never let you withdraw', '“Send 1 coin, get 2 back”', 'A new online friend who teaches you to invest', 'Groups that push a price up, then sell to the members', 'Fake support staff who ask for your password'] },
    { title: 'Paid signals', body: 'Pictures of wins are easy to fake. Ask for every trade, also the losses, after costs. If they hide the losses, leave.' },
    { title: 'Protect yourself', body: 'Take your time. Scammers want you to hurry.', points: ['Never share a password, code or recovery phrase', 'Type web addresses yourself', 'Check if the company has a licence in your country', 'Try to withdraw a small amount early', 'Ask someone you trust before you send money'] },
  ],
  remember: ['Promised profit means scam.', 'Nobody honest needs your recovery phrase.', 'If you must hurry, say no.'],
  quiz: [
    { question: 'Someone promises 5% profit every day. What is it?', options: ['A good offer', 'Most likely a scam', 'A normal bank product'], answer: 1, why: 'No one can promise trading profit.' },
    { question: 'Support asks for your recovery phrase. What do you do?', options: ['Never give it', 'Send it quickly', 'Send half of it'], answer: 0, why: 'With the phrase, they can take everything.' },
    { question: 'A platform shows a big profit but asks for a “tax” before you withdraw. What is it?', options: ['Normal', 'A discount', 'A common scam'], answer: 2, why: 'They keep asking for more money. The profit is not real.' },
    { question: 'A signal group only shows wins. What should you ask for?', options: ['All trades, with losses and costs', 'A discount', 'More pictures'], answer: 0, why: 'Only the full list shows the truth.' },
    { question: 'Why do scammers say “only today”?', options: ['To be kind', 'So you don’t have time to think', 'Because markets close'], answer: 1, why: 'Hurry stops you from checking and asking.' },
  ],
} satisfies Lesson
