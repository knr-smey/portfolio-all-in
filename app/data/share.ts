// The Share page (/share): roadmaps, tips and news.
// To add a post: copy one below, change its text and give it a new slug (its address: /share/<slug>).
// The newest date shows first.

export const postTypes = { roadmap: 'Roadmap', tip: 'Tip', news: 'News' } as const
export type PostType = keyof typeof postTypes

export interface PostLink {
  label: string
  href: string
}

export interface PostSection {
  image?: { url: string; alt: string }
  title: string
  body: string
  points?: string[]
  links?: PostLink[]
}

export interface Post {
  cover?: { url: string; alt: string }
  socialCard?: string
  slug: string
  type: PostType
  title: string
  summary: string
  /** YYYY-MM-DD */
  date: string
  /** In a roadmap, these are the numbered steps */
  sections: PostSection[]
}

export const sharePageText = {
  title: 'Share',
  intro: 'Roadmaps, tips and news for people learning to build for the web. Free to read and pass on.',
  all: 'All',
  filterLabel: 'Show',
  back: '← All posts',
  copyLink: 'Copy link',
  copied: 'Link copied',
  copyFailed: 'Could not copy. Copy the address from your browser.',
}

export const posts: Post[] = [
  {
    slug: 'frontend-roadmap',
    type: 'roadmap',
    title: 'Frontend developer roadmap',
    summary: 'What to learn, and in which order, to go from zero to building real websites.',
    date: '2026-12-27',
    sections: [
      {
        title: 'HTML and CSS',
        body: 'Start with the page itself: structure first, then style.',
        points: ['Semantic HTML, forms and links', 'Flexbox and Grid', 'Responsive pages, phone first'],
        links: [{ label: 'MDN: Learn web development', href: 'https://developer.mozilla.org/en-US/docs/Learn_web_development' }],
      },
      {
        title: 'JavaScript',
        body: 'Take your time here. Every framework is easier when you know the language.',
        points: ['Variables, functions, arrays and objects', 'Changing the page and handling clicks', 'Loading data with fetch and async / await'],
        links: [{ label: 'javascript.info', href: 'https://javascript.info' }],
      },
      {
        title: 'Git and GitHub',
        body: 'Save your work in small steps and keep it online, where others can see it.',
        points: ['Commit, branch and merge', 'Push a project to GitHub', 'Write a short README'],
        links: [{ label: 'Git handbook: Pro Git (free book)', href: 'https://git-scm.com/book/en/v2' }],
      },
      {
        title: 'One framework',
        body: 'Pick Vue or React and stay with it until you have finished a project.',
        points: ['Components, props and state', 'Pages and routing', 'TypeScript basics'],
        links: [
          { label: 'Vue guide', href: 'https://vuejs.org/guide/introduction.html' },
          { label: 'React: Learn', href: 'https://react.dev/learn' },
        ],
      },
      {
        title: 'Build and publish',
        body: 'Finished projects teach more than courses. Make three small ones and put them online.',
        points: ['A personal page', 'An app that loads data from an API', 'Something a friend or a school can really use'],
      },
    ],
  },
  {
    slug: 'backend-roadmap',
    type: 'roadmap',
    title: 'Backend developer roadmap',
    summary: 'The path from your first script to an API with a database, running online.',
    date: '2026-12-26',
    sections: [
      {
        title: 'One programming language',
        body: 'JavaScript (Node.js), PHP, Python, Java and C# are all good choices. Choose one and learn it well.',
        points: ['Functions, classes and errors', 'Reading and writing files', 'Installing and using packages'],
      },
      {
        title: 'How the web works',
        body: 'Know what happens between the browser and your server.',
        points: ['Requests, responses and status codes', 'GET, POST, PUT and DELETE', 'JSON'],
        links: [{ label: 'MDN: HTTP', href: 'https://developer.mozilla.org/en-US/docs/Web/HTTP' }],
      },
      {
        title: 'Databases',
        body: 'Start with SQL. It is used almost everywhere.',
        points: ['Tables and relationships', 'SELECT, INSERT, UPDATE, DELETE and JOIN', 'Indexes and backups'],
        links: [{ label: 'PostgreSQL tutorial', href: 'https://www.postgresql.org/docs/current/tutorial.html' }],
      },
      {
        title: 'Build an API',
        body: 'Use a framework for your language, such as Express, Laravel, FastAPI, Spring Boot or ASP.NET.',
        points: ['Create, read, update and delete', 'Check all input on the server', 'Sign-in, with hashed passwords'],
      },
      {
        title: 'Put it online',
        body: 'An API is finished when other people can use it.',
        points: ['Keep secrets out of your code', 'Docker basics', 'HTTPS and logs'],
        links: [{ label: 'Docker: Get started', href: 'https://docs.docker.com/get-started/' }],
      },
    ],
  },
  {
    slug: 'git-for-teams',
    type: 'tip',
    title: 'Git habits for your first team project',
    summary: 'Four small habits that prevent most problems when several people share one project.',
    date: '2026-12-25',
    sections: [
      { title: 'Pull before you start', body: 'Run git pull before you write code, so you build on the newest version.' },
      { title: 'One branch for each task', body: 'Work on a branch such as feature/login. The main branch stays clean and always works.' },
      { title: 'Small commits, clear messages', body: '“Fix login error on phones” helps your team. “Update” does not.' },
      { title: 'Never commit secrets', body: 'Keep passwords and keys in a .env file, and list that file in .gitignore.' },
    ],
  },
  {
    slug: 'new-look',
    type: 'news',
    title: 'This website has a new look',
    summary: 'Warmer colours, faster pages and a new place to share what is worth learning.',
    date: '2026-12-27',
    sections: [
      { title: 'Simpler and faster', body: 'The design is cleaner, with one orange accent, and pages load less code than before.' },
      { title: 'A place to share', body: 'Roadmaps, tips and news now live here. Every post has its own link, so you can send it to a friend.' },
    ],
  },
]

export const sortedPosts = [...posts].sort((a, b) => b.date.localeCompare(a.date))

export function findPost(slug: string) {
  return posts.find((p) => p.slug === slug)
}
