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
  title: 'Web developer who builds, teaches and leads.',
  bio: [
    'Hi, I’m Kung Norasmey, a web developer based in Phnom Penh, Cambodia. I build with modern frontend frameworks like React, Vue and Next.js, and backend technologies like Node.js, Laravel and ASP.NET.',
    'I also work in UX/UI design and networking (Cisco, IP configuration). I care about building scalable, user-focused products for web and desktop, and about helping other people learn to build them too.',
  ],
  // Put your CV in public/ (e.g. public/kung-norasmey-cv.pdf) and set the path here. Leave empty to hide the button.
  cvUrl: '',
  cvLabel: 'Download CV',
  // Logos are listed in app/data/techStack.ts
  techTitle: 'Tech I work with',

  skillsTitle: 'Skills',
  skills: [
    { title: 'Frontend', skills: ['React.js', 'Vue.js', 'Next.js', 'Angular', 'TypeScript'] },
    { title: 'Backend', skills: ['Node.js', 'PHP', 'Laravel', 'ASP.NET', 'Java', 'C#'] },
    { title: 'Databases', skills: ['MySQL', 'PostgreSQL', 'MongoDB'] },
    { title: 'Design & more', skills: ['UX / UI design', 'Git & GitHub', 'Networking (Cisco)', 'IP configuration'] },
  ] satisfies SkillGroup[],

  experienceTitle: 'Experience',
  experience: [
    {
      period: '2025 — Now',
      title: 'Vice Director',
      place: 'ETEC Center · Phnom Penh',
      highlights: [
        'Manage and support instructors so teaching and daily class operations run smoothly.',
        'Oversee class preparation and curriculum delivery to keep educational standards high.',
        'Build and maintain internal systems that make the center more efficient.',
        'Solve scheduling, resource and academic performance problems.',
        'Contribute to strategic planning and the center’s growth.',
      ],
    },
    {
      period: '2023 — 2024',
      title: 'Instructor',
      place: 'ETEC Center · Phnom Penh',
      highlights: [
        'Taught programming fundamentals to beginner and intermediate students.',
        'Delivered web development courses (frontend & backend) with modern frameworks.',
        'Guided students in database design and management with real-world examples.',
        'Supported hands-on projects to build practical problem-solving and coding skills.',
      ],
    },
  ] satisfies TimelineEntry[],

  educationTitle: 'Education',
  education: [
    {
      period: '2023 — 2026',
      title: 'Bachelor’s Degree · Graduated',
      place: 'Royal University of Phnom Penh (RUPP)',
      description: 'Graduated in 2026. Relevant coursework: Programming, Web Development, Databases.',
    },
    {
      period: '2020 — 2022',
      title: 'Upper Secondary · General & Technical Education',
      place: 'Hun Sen Chumpuvorn High School (CPV)',
      description:
        'Electronics student. Studied the general high school curriculum together with hands-on technical training in electronics.',
    },
    {
      period: '2017 — 2019',
      title: 'Lower Secondary (Grades 7–9)',
      place: 'Hun Sen Chumpuvorn High School (CPV)',
    },
  ] satisfies TimelineEntry[],
}
