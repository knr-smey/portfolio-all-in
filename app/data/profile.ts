import { projects } from './projects'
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

export interface HeadlineWord {
  text: string
  /** solid = filled white, outline = white stroke only */
  style: 'solid' | 'outline'
}

export const profile = {
  name: 'Rak Smey',
  role: 'Designer & creative developer',
  availability: 'Open for work',
  // Hero headline: each inner array is one line
  headline: [
    [
      { text: 'I’M', style: 'solid' },
      { text: 'A', style: 'outline' },
      { text: 'CREATIVE', style: 'solid' },
    ],
    [{ text: 'DEVELOPER', style: 'outline' }],
  ] satisfies HeadlineWord[][],
  heroIntro: 'I design and build fast, playful websites with motion and 3D that people remember.',
  photo: { src: '/images/hero-photo.webp', alt: 'Portrait of Rak Smey', width: 760, height: 1131 },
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
  // Counted from the site's own data, so they update when you add a project, a logo or a tool
  stats: [
    { value: projects.length, label: 'Projects built' },
    { value: new Date().getFullYear() - CAREER_START_YEAR, suffix: '+', label: 'Years of experience' },
    { value: techStack.length, label: 'Technologies' },
    { value: tools.length, label: 'Free tools' },
  ] satisfies Stat[],
}
