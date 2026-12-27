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

  function apply(next: Theme) {
    document.documentElement.dataset.theme = next
    theme.value = next
    try {
      localStorage.setItem(STORAGE_KEY, next)
    } catch {
      // Storage blocked: the choice just won't be remembered
    }
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content', next === 'light' ? '#faf9f5' : '#1f1e1d')
  }

  // The browser fades one picture of the old page into the new one. That stays smooth however many
  // elements there are; animating each element's colours does not. Older browsers switch instantly.
  async function set(next: Theme) {
    if (!('startViewTransition' in document) || prefersReducedMotion()) return apply(next)

    const root = document.documentElement
    root.classList.add('theme-switching')
    const fade = document.startViewTransition(() => {
      apply(next)
      return nextTick() // so the sun / moon icon changes in the same fade
    })
    fade.ready.catch(() => {}) // a quick second click skips the first fade: nothing to fix
    await fade.finished.catch(() => {})
    root.classList.remove('theme-switching')
  }

  function toggle() {
    set(theme.value === 'light' ? 'dark' : 'light')
  }

  return { theme, toggle }
}

/** Runs in <head> before the page paints. Keep it tiny and dependency-free. */
export const themeInitScript = `try{var t=localStorage.getItem('${STORAGE_KEY}');if(t!=='light'&&t!=='dark'){t=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark'}document.documentElement.dataset.theme=t}catch(e){document.documentElement.dataset.theme='dark'}`
