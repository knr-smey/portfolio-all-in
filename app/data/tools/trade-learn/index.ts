// Trade Learn (/tools/trade-learn): settings and languages.
import { lessons } from './en/lessons/index.ts'
import { ui } from './en/ui.ts'

/** The link to join the Telegram channel. Empty = the channel is private and the button is off. */
export const telegramUrl = ''

const en = { ui, lessons }
export type LearnContent = typeof en

/** To add a language: copy the `en` folder, translate it and add it here. */
export const languages = { en } satisfies Record<string, LearnContent>
export type LearnLanguage = keyof typeof languages
