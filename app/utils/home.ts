import { profile } from '~/data/profile'

export const homeDefaults = {
  availability: profile.availability,
  headline: profile.headline.main,
  soft: profile.headline.soft,
  intro: profile.heroIntro,
  photo: profile.photo.src,
  alt: profile.photo.alt,
  primary: profile.ctaWork,
  primaryLink: '/#work',
  secondary: profile.ctaTools,
  secondaryLink: '/tools',
  stats: profile.stats.map(({ label }) => ({ label, value: null as string | null })),
}
