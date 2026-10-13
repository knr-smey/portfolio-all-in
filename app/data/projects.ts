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
// The last four projects are placeholders: replace or remove them.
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
        'ETEC Center needed one place online to introduce the center and its team, a simple, secure way for students and staff to sign in, and an easier way to manage classes and attendance.',
      solution:
        'I designed and built it end to end: an About page with an animated typing headline and a profile card for each team member, a clean login and registration flow, and an attendance system. Its dashboard shows totals for classes and students (with a male/female breakdown), and each class card lists the building, room, schedule, status and student count, with search and quick actions to add or view classes.',
      result:
        'The center now has a professional online presence and a single place for its users to sign in. It’s the project I’m proudest of, because it’s a real product that the center’s staff and students use every day.',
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
        '/images/work/kru-it-solution/4.webp',
      ],
    },
  },
  {
    slug: 'aurora-studio',
    title: 'Aurora Studio',
    year: 2026,
    summary: 'A portfolio site for a photography studio with a WebGL gallery that bends as you scroll.',
    tags: ['Nuxt', 'Three.js', 'GSAP'],
    cover: '/images/work/aurora-studio/cover.webp',
    accent: '#8fe3ff',
    caseStudy: {
      challenge:
        'The studio’s old site was a slow slideshow. Visitors left before the photos loaded, and it looked like every other template.',
      solution:
        'I built a lightweight WebGL gallery that streams images as you scroll, with a subtle bend effect that makes the photos feel physical.',
      result: 'Pages load in under a second and enquiries went up 40% in the first three months.',
      gallery: ['/images/work/aurora-studio/1.webp', '/images/work/aurora-studio/2.webp'],
    },
  },
  {
    slug: 'pulse-fitness',
    title: 'Pulse Fitness',
    year: 2025,
    summary: 'A booking app for a gym chain, designed mobile first with motion that guides every step.',
    tags: ['Vue', 'UX design', 'Motion'],
    cover: '/images/work/pulse-fitness/cover.webp',
    accent: '#ffb38a',
    caseStudy: {
      challenge: 'Members found booking classes confusing, and most bookings happened over the phone.',
      solution:
        'I redesigned the flow into three clear steps with animated feedback, and built it as a fast web app that works offline.',
      result: 'Online bookings rose from 20% to 75%, and phone calls to the front desk dropped by half.',
      gallery: ['/images/work/pulse-fitness/1.webp', '/images/work/pulse-fitness/2.webp'],
    },
  },
  {
    slug: 'mekong-coffee',
    title: 'Mekong Coffee',
    year: 2025,
    summary: 'Brand identity and online shop for a Cambodian coffee roaster, with a playful 3D bean configurator.',
    tags: ['Branding', 'Shopify', 'Three.js'],
    cover: '/images/work/mekong-coffee/cover.webp',
    accent: '#b9a6ff',
    caseStudy: {
      challenge: 'A small roaster wanted to sell online abroad without losing the warmth of their local café.',
      solution:
        'I created a warm visual identity and an online shop where customers build their own blend with a 3D bean mixer.',
      result: 'The shop sold out its first international batch in two weeks.',
      gallery: ['/images/work/mekong-coffee/1.webp', '/images/work/mekong-coffee/2.webp'],
    },
  },
  {
    slug: 'orbit-dashboard',
    title: 'Orbit Dashboard',
    year: 2024,
    summary: 'An analytics dashboard that turns complex data into clear, animated charts.',
    tags: ['Design system', 'TypeScript', 'D3'],
    cover: '/images/work/orbit-dashboard/cover.webp',
    accent: '#8fe3ff',
    caseStudy: {
      challenge: 'The team had five dashboards built by different people, each with its own colours and charts.',
      solution:
        'I designed a small design system and rebuilt the dashboards with shared, accessible chart components.',
      result: 'New reports now take a day instead of a week, and support tickets about the UI fell by 60%.',
      gallery: ['/images/work/orbit-dashboard/1.webp', '/images/work/orbit-dashboard/2.webp'],
    },
  },
]

export function findProject(slug: string) {
  return projects.find((p) => p.slug === slug)
}
