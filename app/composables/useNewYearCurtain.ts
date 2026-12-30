import { newYear } from '~/data/newYear'

export const NEW_YEAR_SHOW_UNTIL = new Date(newYear.showUntil).getTime()

/** Whether the New Year curtain is down. Shared by the curtain and the nav button that brings it back. */
export function useNewYearCurtain() {
  const visible = useState('new-year-curtain', () => Date.now() < NEW_YEAR_SHOW_UNTIL)
  const show = () => (visible.value = true)
  return { visible, show }
}
