import { techStack } from './techStack'
import { tools } from './tools'

// First year of professional experience (Instructor at ETEC Center)
const CAREER_START_YEAR = 2023

export interface SocialLink {
  label: string
  href: string
}

export interface Stat {
  value: number
  suffix?: string
  label: string
}

export const profile = {
  name: 'Rak Smey',
  role: 'Designer & creative developer',
  availability: 'Open for work',
  // Hero headline: the second part is shown in the muted colour
  headline: { main: 'I’m a creative developer', soft: 'who builds for the web.' },
  heroIntro: 'I design and build fast, playful websites with motion and 3D that people remember.',
  // The white outline is part of the file: made by scripts/hero-outline.mjs
  photo: { src: '/images/hero-photo-outline.webp', alt: 'Portrait of Rak Smey', width: 808, height: 1155 },
  intro:
    'I design and build fast, playful websites with motion and 3D that people remember. ' +
    'I also make free tools that help designers and developers ship faster.',
  ctaWork: 'See my work',
  ctaTools: 'Try the free tools',
  email: 'krisjenxz@gmail.com',
  socials: [
    { label: 'GitHub', href: 'https://github.com/' },
    { label: 'LinkedIn', href: 'https://www.linkedin.com/' },
    { label: 'Dribbble', href: 'https://dribbble.com/' },
    { label: 'Behance', href: 'https://www.behance.net/' },
  ] satisfies SocialLink[],
  // Counted from the site's own data, so they update when you add a logo or a tool
  stats: [
    { value: new Date().getFullYear() - CAREER_START_YEAR, suffix: '+', label: 'Years of experience' },
    { value: techStack.length, label: 'Technologies' },
    { value: tools.length, label: 'Free tools' },
  ] satisfies Stat[],
}
