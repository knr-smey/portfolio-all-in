import type { Lesson } from '../../types.ts'

export default {
  slug: 'psychology',
  title: 'Psychology',
  summary: 'How feelings lead to bad trades, and simple ways to stay calm.',
  minutes: 4,
  sections: [
    { title: 'Fear of missing out', body: 'The price jumps and everybody talks about it. You want to buy fast. This feeling is called FOMO. It often makes people buy late and without a plan.' },
    { title: 'Revenge trading', body: 'After a loss, you want your money back now. You trade bigger and faster. This is how a small loss becomes a big one.' },
    { title: 'Seeing only what you like', body: 'After you buy, you notice good news and ignore bad news. Try to write down one reason why you could be wrong.' },
    { title: 'Simple rules that help', body: 'Make rules while you are calm.', points: ['Write your plan before you trade', 'Set a daily loss limit, then stop', 'Take a break after a loss', 'Not trading is also a decision'] },
  ],
  remember: ['A strong feeling is a reason to wait.', 'Never trade to get revenge.', 'A good decision can still lose money.'],
  quiz: [
    { question: 'What is FOMO?', options: ['A trading fee', 'The fear of missing out', 'A chart pattern'], answer: 1, why: 'It pushes you to buy because others are buying.' },
    { question: 'You lost a trade and feel angry. What is best?', options: ['Take a break', 'Double your next trade', 'Remove your stop'], answer: 0, why: 'Anger leads to bigger mistakes.' },
    { question: 'When should you make your rules?', options: ['During a big move', 'After a big loss', 'Before you trade, while calm'], answer: 2, why: 'It is hard to think clearly when money is moving.' },
    { question: 'A trade followed your plan and lost. Was it a bad decision?', options: ['Not always: good plans also have losses', 'Yes, always', 'Only if a friend says so'], answer: 0, why: 'Judge a plan over many trades, not one.' },
    { question: 'What helps you see the other side?', options: ['Reading only good news', 'Writing why you could be wrong', 'Checking the price every minute'], answer: 1, why: 'It makes you look for facts you don’t like.' },
  ],
} satisfies Lesson
