export interface NavLink {
  label: string
  to: string
  /** Hide on very small screens (under 420px) */
  hideOnSmall?: boolean
}

export const site = {
  name: 'Rak Smey',
  url: 'https://raksmey.dev',
  description: 'Designer & creative developer. Portfolio and free tools.',
  skipLink: 'Skip to content',
  themeToLight: 'Switch to light mode',
  themeToDark: 'Switch to dark mode',
  // Opening intro (plays once per visit)
  intro: {
    name: 'Rak Smey',
    tagline: 'Web developer',
    loading: 'Loading',
  },
  nav: [
    { label: 'About', to: '/#about', hideOnSmall: true },
    { label: 'Work', to: '/#work', hideOnSmall: true },
    { label: 'Tools', to: '/tools' },
    { label: 'Contact', to: '/#contact' },
  ] satisfies NavLink[],
  footer: {
    builtWith: 'Built with Nuxt & Three.js',
  },
}

export const sections = {
  work: {
    eyebrow: 'Selected work',
    title: 'Projects I’m proud of',
    cardLink: 'Read case study',
  },
  tools: {
    eyebrow: 'Free tools',
    title: 'Little tools, free to use',
    cardLink: 'Open tool',
    allLink: 'See all tools',
  },
  contact: {
    eyebrow: 'Contact',
    title: 'Let’s make something people remember.',
    emailLabel: 'Email me at',
    copyEmail: 'Copy email',
    copied: 'Email copied',
    socialsLabel: 'Find me online',
  },
}

export const caseStudyText = {
  back: '← All work',
  challenge: 'Challenge',
  solution: 'Solution',
  result: 'Result',
  gallery: 'Gallery',
  next: 'Next project',
  visit: 'Visit live site',
  repo: 'View on GitHub',
  screens: 'Project screens',
  prev: 'Previous screen',
  nextScreen: 'Next screen',
  openLarge: 'Open screen in full size',
  close: 'Close',
  screenOf: (title: string, n: number, total: number) => `${title}: screen ${n} of ${total}`,
}

export const errorText = {
  notFoundTitle: 'Page not found',
  notFoundBody: 'This page doesn’t exist or has moved.',
  genericTitle: 'Something went wrong',
  home: 'Back to home',
}

export const contactFormText = {
  name: 'Your name',
  email: 'Your email',
  message: 'Message',
  send: 'Send message',
  sending: 'Sending…',
  success: 'Thanks! I’ll reply within 2 days.',
  genericError: 'Something went wrong. Please try again or email me directly.',
}
