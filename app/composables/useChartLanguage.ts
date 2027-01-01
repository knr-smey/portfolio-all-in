import { chartText } from '~/data/tools/chart'
import { chartKhmer } from '~/data/tools/chartKhmer'

export function useChartLanguage() {
  const language = useState<'en' | 'km'>('chart-language', () => 'en')
  const text = computed(() => language.value === 'km' ? chartKhmer : chartText)
  const tr = (english: string, khmer?: string) => language.value === 'km' && khmer ? khmer : english
  return { language, text, tr }
}
