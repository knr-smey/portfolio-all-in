export type Theme = 'light' | 'dark'

const STORAGE_KEY = 'theme'

/**
 * Light / dark theme. The first visit follows the system setting; after the visitor toggles,
 * their choice is remembered. An inline script in app.vue applies it before first paint (no flash).
 */
export function useTheme() {
  const theme = useState<Theme>('theme', () => 'dark')

  onMounted(() => {
    theme.value = document.documentElement.dataset.theme === 'light' ? 'light' : 'dark'
  })

  function set(next: Theme) {
    const root = document.documentElement
    root.classList.add('theme-switching')
    root.dataset.theme = next
    theme.value = next
    try {
      localStorage.setItem(STORAGE_KEY, next)
    } catch {
      // Storage blocked: the choice just won't be remembered
    }
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content', next === 'light' ? '#f6f5fb' : '#0c0e18')
    setTimeout(() => root.classList.remove('theme-switching'), 400)
  }

  function toggle() {
    set(theme.value === 'light' ? 'dark' : 'light')
  }

  return { theme, toggle }
}

/** Runs in <head> before the page paints. Keep it tiny and dependency-free. */
export const themeInitScript = `try{var t=localStorage.getItem('${STORAGE_KEY}');if(t!=='light'&&t!=='dark'){t=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark'}document.documentElement.dataset.theme=t}catch(e){document.documentElement.dataset.theme='dark'}`
