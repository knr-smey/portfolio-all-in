// Logos shown in the About section. Icons come from Simple Icons (free brand SVGs).
// To add one: find its name on https://simpleicons.org, import `si<Name>` below and add a row.
import {
  siAngular,
  siDotnet,
  siFigma,
  siGit,
  siGithub,
  siJavascript,
  siLaravel,
  siMongodb,
  siMysql,
  siNextdotjs,
  siNodedotjs,
  siNuxt,
  siOpenjdk,
  siPhp,
  siPostgresql,
  siPython,
  siReact,
  siSpringboot,
  siTypescript,
  siVuedotjs,
  type SimpleIcon,
} from 'simple-icons'

export interface Tech {
  name: string
  icon: SimpleIcon
  /** Hover colour; defaults to the brand colour. Black brands use white so they show on the dark site. */
  color?: string
}

export const techStack: Tech[] = [
  { name: 'React', icon: siReact },
  { name: 'Vue.js', icon: siVuedotjs },
  { name: 'Nuxt', icon: siNuxt },
  { name: 'Next.js', icon: siNextdotjs, color: '#ffffff' },
  { name: 'Angular', icon: siAngular, color: '#e23237' },
  { name: 'TypeScript', icon: siTypescript },
  { name: 'JavaScript', icon: siJavascript },
  { name: 'Node.js', icon: siNodedotjs },
  { name: 'Python', icon: siPython, color: '#ffd43b' },
  { name: 'PHP', icon: siPhp },
  { name: 'Laravel', icon: siLaravel },
  { name: '.NET / C#', icon: siDotnet, color: '#9b7bff' },
  { name: 'Java', icon: siOpenjdk, color: '#f89820' },
  { name: 'Spring Boot', icon: siSpringboot },
  { name: 'MySQL', icon: siMysql },
  { name: 'PostgreSQL', icon: siPostgresql, color: '#6b8fff' },
  { name: 'MongoDB', icon: siMongodb },
  { name: 'Git', icon: siGit },
  { name: 'GitHub', icon: siGithub, color: '#ffffff' },
  { name: 'Figma', icon: siFigma },
]
