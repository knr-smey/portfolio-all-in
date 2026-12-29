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
  siPhp,
  siPostgresql,
  siPython,
  siReact,
  siSpringboot,
  siTypescript,
  siVuedotjs,
  type SimpleIcon,
} from 'simple-icons'

/** Hand-drawn icon for brands Simple Icons can't include (24×24, drawn with lines) */
export interface CustomIcon {
  path: string
  hex: string
  stroke: true
}

// Coffee cup with steam for Java (Oracle's official logo isn't available in icon libraries)
const javaCup: CustomIcon = {
  path: 'M5 10h11v4a5 5 0 0 1-5 5h-1a5 5 0 0 1-5-5v-4ZM16 11h1.5a2.5 2.5 0 0 1 0 5H16M3.5 21.5h16M8.5 2.5c-1 1.2 1 2.3 0 3.5S9.5 8 8.5 8M12.5 2.5c-1 1.2 1 2.3 0 3.5s1 2 0 2',
  hex: 'f89820',
  stroke: true,
}

export interface Tech {
  logo?: string
  name: string
  icon: SimpleIcon | CustomIcon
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
  { name: 'Java', icon: javaCup },
  { name: 'Spring Boot', icon: siSpringboot },
  { name: 'MySQL', icon: siMysql },
  { name: 'PostgreSQL', icon: siPostgresql, color: '#6b8fff' },
  { name: 'MongoDB', icon: siMongodb },
  { name: 'Git', icon: siGit },
  { name: 'GitHub', icon: siGithub, color: '#ffffff' },
  { name: 'Figma', icon: siFigma },
]
