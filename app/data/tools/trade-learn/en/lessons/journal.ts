import type { Lesson } from '../../types.ts'

export default {
  slug: 'journal',
  title: 'Keep a journal',
  summary: 'Write down every trade, so you can learn from facts.',
  minutes: 3,
  sections: [
    { title: 'Why write it down', body: 'We remember our wins and forget our losses. A journal shows what really happened.' },
    { title: 'What to write', body: 'A notebook or a spreadsheet is enough.', points: ['Date and market', 'Entry, stop, target and size', 'Why you entered', 'Result after costs', 'How you felt, and if you followed your plan'] },
    { title: 'Practise with fake money', body: 'Paper trading means trading with fake money. Do it for a few months. It is easier than real trading, because fake losses don’t hurt.' },
    { title: 'Count enough trades', body: 'Five wins can be luck. Look at a large number of trades before you believe a result. Never delete the bad ones. Our bot can’t: its database refuses.' },
  ],
  remember: ['Write down every trade, also the bad ones.', 'Look at results after costs.', 'A few trades prove nothing.'],
  quiz: [
    { question: 'Why keep a journal?', options: ['Because of the law', 'To see what really happened', 'To pay lower fees'], answer: 1, why: 'Memory is not honest. Notes are.' },
    { question: 'Which trades go in the journal?', options: ['All of them', 'Only the wins', 'Only the big ones'], answer: 0, why: 'Without the losses, you learn nothing true.' },
    { question: 'What is paper trading?', options: ['Buying newspapers', 'Trading company papers', 'Practising with fake money'], answer: 2, why: 'You learn the steps without losing real money.' },
    { question: 'You win 5 trades in a row. What does it prove?', options: ['Not much, it can be luck', 'You can’t lose', 'You need leverage'], answer: 0, why: 'You need many more trades to know.' },
    { question: 'Why is paper trading easier than real trading?', options: ['Prices are different', 'It has no charts', 'Fake losses don’t hurt'], answer: 2, why: 'With real money, feelings are much stronger.' },
  ],
} satisfies Lesson
