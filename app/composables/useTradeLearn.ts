import { languages, type LearnLanguage } from '~/data/tools/trade-learn'
import { site } from '~/data/site'

/** Trade Learn text and lessons in the chosen language. */
export function useTradeLearn() {
  const language = useState<LearnLanguage>('learn-language', () => 'en')
  const content = languages[language.value]
  return { language, text: content.ui, lessons: content.lessons }
}

/** Page title and description, also for shared links. */
export function useLearnSeo(title: string, description: string) {
  const full = `${title} · ${site.name}`
  useSeoMeta({ title: full, description, ogTitle: full, ogDescription: description, twitterCard: 'summary_large_image' })
}
