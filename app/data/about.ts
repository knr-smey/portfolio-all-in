// About me section. Replace the placeholder text (anything in [brackets]) with your real details.

export interface SkillGroup {
  title: string
  skills: string[]
}

export interface TimelineEntry {
  /** e.g. "2024 — Now" */
  period: string
  title: string
  place: string
  description?: string
  highlights?: string[]
}

export const about = {
  eyebrow: 'About me',
  title: 'Designer who codes, developer who cares about details.',
  bio: [
    'Hi, I’m Rak Smey. I design and build websites that feel alive: fast, playful and easy to use. I love the moment where good design and clean code meet.',
    '[Write 1–2 sentences about what drives you, where you are based, and what kind of projects or teams you want to work with next.]',
  ],
  // Put your CV in public/ (e.g. public/rak-smey-cv.pdf) and set the path here. Leave empty to hide the button.
  cvUrl: '',
  cvLabel: 'Download CV',

  skillsTitle: 'Skills',
  skills: [
    { title: 'Design', skills: ['UI design', 'UX research', 'Figma', 'Prototyping', 'Design systems'] },
    { title: 'Frontend', skills: ['HTML & CSS', 'JavaScript', 'TypeScript', 'Vue', 'Nuxt', 'Responsive design'] },
    { title: '3D & motion', skills: ['Three.js', 'TresJS', 'GSAP', 'WebGL shaders'] },
    { title: 'Tools', skills: ['Git & GitHub', 'Vercel', 'VS Code', 'Accessibility', 'SEO'] },
  ] satisfies SkillGroup[],

  experienceTitle: 'Experience',
  experience: [
    {
      period: '[2024] — Now',
      title: '[Freelance designer & developer]',
      place: '[Self-employed · Phnom Penh]',
      highlights: [
        '[Designed and built websites for small businesses and creators]',
        '[Added 3D and motion that increased time on site]',
      ],
    },
    {
      period: '[2023] — [2024]',
      title: '[Frontend developer]',
      place: '[Company name]',
      highlights: ['[What you built or improved]', '[A result you are proud of, with a number if possible]'],
    },
  ] satisfies TimelineEntry[],

  educationTitle: 'Education',
  education: [
    {
      period: '[2020] — [2024]',
      title: '[Bachelor of Computer Science]',
      place: '[Your university]',
      description: '[Focus, final project or achievements]',
    },
    {
      period: '[2023]',
      title: '[Course or certificate, e.g. UI/UX Design]',
      place: '[Where you took it]',
    },
  ] satisfies TimelineEntry[],
}
