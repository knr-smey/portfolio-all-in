// Menu and text for the dashboard (/admin).

export const adminSections = ['overview', 'experience', 'education'] as const
export type AdminSection = (typeof adminSections)[number]

/** Shown greyed out in the menu until they are built */
export const plannedSections = [
  { icon: 'profile', title: 'Profile' },
  { icon: 'skills', title: 'Skills' },
  { icon: 'posts', title: 'Share posts' },
  { icon: 'projects', title: 'Projects' },
] as const

export const adminText = {
  title: 'Dashboard',
  menu: 'Menu',
  planned: 'Coming next',
  lightMode: 'Light mode',
  darkMode: 'Dark mode',
  sections: {
    overview: { title: 'Overview', intro: 'Everything on your portfolio you can change here.' },
    experience: { title: 'Experience', intro: 'Your jobs, shown on the home page in this order.' },
    education: { title: 'Education', intro: 'Your studies, shown on the home page in this order.' },
  } satisfies Record<AdminSection, { title: string; intro: string }>,
  overview: {
    first: (title: string) => `First: ${title}`,
    edit: 'Edit',
  },
  viewSite: 'View site',
  logOut: 'Log out',
  loading: 'Loading…',
  genericError: 'Something went wrong. Please try again.',
  leave: 'You have changes that are not saved. Leave anyway?',
  login: {
    title: 'Log in',
    user: 'Username',
    password: 'Password',
    userPlaceholder: 'Your username or email',
    passwordPlaceholder: 'Your password',
    submit: 'Log in',
    working: 'Checking…',
    expired: 'You were logged out. Log in again: your changes are still here.',
  },
  setup: {
    title: 'Create your account',
    intro: 'Only you can do this, and only once. Save the password in your password manager.',
    passwordHint: '12 characters or more',
    again: 'Same password again',
    againPlaceholder: 'Type it one more time',
    submit: 'Create account',
    working: 'Creating…',
    different: 'The two passwords are different.',
  },
  editor: {
    add: 'Add entry',
    empty: 'Nothing here yet. Add the first entry.',
    newEntry: 'New entry',
    period: 'Years',
    entryTitle: 'Title',
    place: 'Place',
    description: 'Description (optional)',
    highlights: 'Highlights (optional, one per line)',
    placeholders: {
      experience: {
        title: 'e.g. Frontend developer',
        place: 'e.g. ETEC Center',
        period: 'e.g. 2025 — Now',
        description: 'What you do there, in one or two sentences',
        highlights: 'e.g. Built the school website\nTaught 3 web classes',
      },
      education: {
        title: 'e.g. Bachelor’s Degree · Computer Science',
        place: 'e.g. RUPP · Phnom Penh',
        period: 'e.g. 2023 — 2026',
        description: 'What you studied, in one or two sentences',
        highlights: 'e.g. Final project: a school app\nTop 5 in class',
      },
    },
    up: 'Move up',
    down: 'Move down',
    remove: 'Delete',
    confirmRemove: (title: string) => `Delete “${title}”? It leaves the site when you save.`,
    save: 'Save changes',
    saving: 'Saving…',
    saved: 'Saved. Your site is updated.',
    unsaved: 'Changes not saved yet',
    undo: 'Undo changes',
    confirmUndo: 'Undo everything you changed since the last save?',
    checkFields: 'Please check the marked fields.',
    loadError: 'Could not load the entries. Refresh the page to try again.',
  },
}
