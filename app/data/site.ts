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
  nav: [
    { label: 'Work', to: '/#work', hideOnSmall: true },
    { label: 'Tools', to: '/tools' },
    { label: 'Contact', to: '/#contact' },
  ] satisfies NavLink[],
  footer: {
    builtWith: 'Built with Nuxt & Three.js',
  },
}
