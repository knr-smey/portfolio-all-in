import { chartText } from '~/data/tools/chart'
import { chartKhmer, khmerWords } from '~/data/tools/chartKhmer'

export function useChartLanguage() {
  const language = useState<'en' | 'km'>('chart-language', () => 'en')
  const text = computed(() => language.value === 'km' ? chartKhmer : chartText)
  const tr = (english: string, khmer?: string) => language.value === 'km' && khmer ? khmer : english
  /** A fixed English word from the API, such as UP or Jan. Unknown words stay as they are. */
  const word = (english: string) => language.value === 'km' ? khmerWords[english] ?? english : english
  return { language, text, tr, word }
}
