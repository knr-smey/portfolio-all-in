export interface CaseStudy {
  challenge: string
  solution: string
  result: string
  gallery: string[]
}

export interface Project {
  slug: string
  title: string
  year: number
  summary: string
  tags: string[]
  cover: string
  /** Accent colour used for highlights on the case study page */
  accent: string
  caseStudy: CaseStudy
}

// Images live in public/images/work/<slug>/ (cover.webp for the card, 1.webp, 2.webp… for the gallery).
export const projects: Project[] = [
  {
    slug: 'etec-center',
    title: 'ETEC Center Website',
    year: 2025,
    summary: 'Website, sign-in and class attendance system for ETEC Center, the IT training center where I work.',
    tags: ['Web app', 'UI design', 'Authentication'],
    cover: '/images/work/etec-center/cover.webp',
    accent: '#9aa0ff',
    caseStudy: {
      challenge:
        'The hardest part was attendance tracking: turning the center’s attendance rules into logic the system could check automatically, and updating attendance in real time so staff always see the latest status. Real-time updates need a server that stays connected, which the free hosting I was using doesn’t allow, so I couldn’t turn that part on in the live version.',
      solution:
        'I built it so instructors can track attendance easily, with no more paper sheets, and manage their own students’ attendance in one place. The dashboard shows each instructor their totals for classes and students (with a male/female breakdown), and every class card lists the building, room, schedule, status and student count, with search and quick actions to add or open a class. Around it I built the center’s About page, with an animated headline and a profile card for each team member, and a simple login and registration flow.',
      result:
        'The center now has a professional online presence, one place for its users to sign in, and an attendance system that follows its rules. Real-time updates are built and ready to switch on once the project moves to hosting that supports them. It’s the project I’m proudest of, because it’s a real product that the center’s staff and students use every day.',
      gallery: ['/images/work/etec-center/1.webp', '/images/work/etec-center/2.webp'],
    },
  },
  {
    slug: 'kru-it-solution',
    title: 'KRU-IT Solution',
    year: 2026,
    summary: 'A project and task management platform where teams plan projects, assign tasks and track progress.',
    tags: ['Project management', 'Dashboard', 'Team collaboration'],
    cover: '/images/work/kru-it-solution/cover.webp',
    accent: '#5b8cff',
    caseStudy: {
      challenge:
        'Development teams were tracking projects, tasks and schedules in chats and spreadsheets, so it was hard to see who was doing what, what was late and how the team was performing.',
      solution:
        'I built KRU-IT Solution: a secure sign-in, a dashboard with total projects, active members, completed tasks and a performance score, and a projects table with members, status and dates. Each project has a task board with status, priority, assignee, due date and logged hours, and a quick actions menu to assign members, change status (todo, in progress, in review, done), close tasks, log time and view the activity history. A Teams page manages each team’s members and weekly schedule.',
      result:
        'Teams now plan and follow their work in one place, with a clear view of progress for every project, task and team member.',
      gallery: [
        '/images/work/kru-it-solution/1.webp',
        '/images/work/kru-it-solution/2.webp',
        '/images/work/kru-it-solution/3.webp',
      ],
    },
  },
]

export function findProject(slug: string) {
  return projects.find((p) => p.slug === slug)
}
