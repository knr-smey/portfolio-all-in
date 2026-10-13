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
  /** Which part of the cover stays visible on the card when it's cropped (CSS object-position). Default: left top */
  coverPosition?: string
  /** Live website, shown as a "Visit live site" button */
  url?: string
  /** Source code, shown as a "View on GitHub" button */
  repo?: string
  /** Accent colour used for highlights on the case study page */
  accent: string
  caseStudy: CaseStudy
}

// Images live in public/images/work/<slug>/ (cover.webp for the card, 1.webp, 2.webp… for the gallery).
export const projects: Project[] = [
  {
    slug: 'etec-system-v3',
    title: 'ETEC System v3',
    year: 2026,
    summary: 'The third version of ETEC’s school platform: classes, attendance, scores and certificates for admins, instructors and students.',
    tags: ['School platform', 'Attendance & scores', 'Dark mode', 'Multi-language'],
    cover: '/images/work/etec-system-v3/cover.webp',
    accent: '#5b8cff',
    caseStudy: {
      challenge:
        'Instructors needed more than a paper-free attendance sheet. They had to score students, spot who was falling behind, handle certificate requests and keep their own teaching schedule up to date, and all of it had to follow the center’s attendance rules without manual checking.',
      solution:
        'Version 3 is a complete school system for admins, instructors and students. Each instructor gets a control center with their classes, student totals and a gender breakdown. Inside a class, they mark attendance as Present, Late, Permission or Absent, and the system turns it into an attendance score out of 40, alongside activity and exam scores out of 30 each. Students with an attendance score under 80% are flagged for attention, and students with too many absences are blocked automatically. Instructors can also manage groups, holidays and certificate requests, and keep their profile and weekly availability up to date. The interface has dark mode and a language switch.',
      result:
        'Attendance, scores, certificates and schedules now live in one place. The attendance rules are applied automatically, so instructors see at a glance who needs help instead of counting marks by hand.',
      gallery: [
        '/images/work/etec-system-v3/1.webp',
        '/images/work/etec-system-v3/2.webp',
        '/images/work/etec-system-v3/3.webp',
      ],
    },
  },
  {
    slug: 'top5teamscholarship2026',
    title: 'Top 5 Team Scholarship 2026',
    year: 2026,
    summary: 'An animated, game-style website for revealing the top 5 student teams live on stage at ETEC’s project showcase.',
    tags: ['Animation', 'Interactive', 'Live event'],
    cover: '/images/work/top5teamscholarship2026/cover.webp',
    coverPosition: 'center',
    url: 'https://top5teamscholarship2026.vercel.app/',
    accent: '#f5c443',
    caseStudy: {
      challenge:
        'ETEC’s yearly project showcase needed an exciting way to announce the top 5 student teams in front of a live audience: something that builds suspense like a game show, runs smoothly on a big screen, and is simple for the host to control.',
      solution:
        'I built an animated presentation website. It opens with a glowing “Top 5 Teams” title and a Start Show button, then moves into a galaxy where five coloured planets float in space, one for each rank. The host presses → or Space to reveal the teams one by one, from #5 up to #1. Each reveal shows the team name, their project and every member’s cut-out photo with their name and role, in a neon outline style. Rank buttons in the corner and on-screen arrows let the host jump between teams at any time.',
      result:
        'The reveal turned the announcement into a highlight of the event: the audience could follow each rank as it appeared, and the host ran the whole show with just the keyboard.',
      gallery: ['/images/work/top5teamscholarship2026/1.webp', '/images/work/top5teamscholarship2026/2.webp'],
    },
  },
  {
    slug: 'otp-spring-boot',
    title: 'OTP Two-Factor Auth for Spring Boot',
    year: 2026,
    summary: 'An open-source Spring Boot API that shows developers how to add authenticator-app two-factor login (TOTP) the secure way.',
    tags: ['Java 21', 'Spring Boot', 'Spring Security', 'JWT', 'MySQL', 'Open source'],
    cover: '/images/work/otp-spring-boot/cover.webp',
    coverPosition: 'center',
    repo: 'https://github.com/knr-smey/otp_sprint_boot',
    accent: '#6db33f',
    caseStudy: {
      challenge:
        'Many Spring Boot developers want to add one-time passwords to their login, but most examples send codes by SMS or email, store secrets in plain text, or skip protections like brute-force limits and backup codes. I wanted a clear, secure reference that anyone can copy into their own project.',
      solution:
        'I built a Spring Boot 4 REST API (Java 21, Spring Security, JPA and MySQL) with TOTP two-factor login, using codes from apps like Google Authenticator or Authy instead of SMS. Users scan a QR code to set it up, confirm with a 6-digit code, and receive 10 one-time backup codes. When 2FA is on, login returns a short-lived temporary token that only the verify endpoint accepts, and a correct code exchanges it for a 15-minute access token and a 7-day refresh token. TOTP secrets are encrypted with AES-256-GCM, passwords and backup codes are hashed with BCrypt, each temporary token works only once, and 5 wrong codes in 15 minutes lock verification for 15 minutes. The repo includes Swagger UI, Docker Compose for MySQL, tests and sequence diagrams of every auth flow.',
      result:
        'Developers get a working, documented example they can run in a few commands and adapt to their own Spring projects, with the security details already handled.',
      gallery: ['/images/work/otp-spring-boot/1.webp'],
    },
  },
  {
    slug: 'vue3-starter',
    title: 'Vue 3 Starter',
    year: 2026,
    summary: 'A minimal, scalable Vue 3 project structure for clean architecture and fast development, ready to clone.',
    tags: ['Vue 3', 'Composition API', 'Vue Router', 'Pinia', 'Tailwind CSS', 'Vite'],
    cover: '/images/work/vue3-starter/cover.webp',
    coverPosition: 'center',
    url: 'https://structure-project-front-vue3.vercel.app/preview',
    repo: 'https://github.com/knr-smey/structure_project_front_vue3',
    accent: '#42b883',
    caseStudy: {
      challenge:
        'Every new Vue project started with the same question: where should things go? Without a clear structure, components, API calls and state ended up mixed together, and projects became hard to grow and hard for a team to share.',
      solution:
        'I built a starter template with Vue 3 (Composition API), Vue Router, Pinia, Tailwind CSS and Vite, organised so every file has an obvious home: components split into base (buttons, inputs), ui (cards, modals) and layout (navbar, sidebar); composables for reusable logic; layouts and pages for route views; modules for feature-based scaling; services as the API layer; stores for Pinia; and utils for helpers. It ships with demo login, register, dashboard and home pages, and a preview page that explains the structure.',
      result:
        'Starting a new frontend now takes one clone instead of an afternoon of setup, and every project follows the same clean structure. It’s deployed on Vercel so anyone can preview it before using it.',
      gallery: [],
    },
  },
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
        'Instructors no longer need paper sheets: they manage and track attendance online, create and organise their classes, and handle certificate requests, all in one system, alongside a professional website for the center. It’s the project I’m proudest of, because it’s a real product that the center’s staff and students use every day.',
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
