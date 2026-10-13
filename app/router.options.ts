import type { RouterConfig } from '@nuxt/schema'

/** Offset for #section links, read from the element's CSS scroll-margin-top. */
function hashTop(hash: string) {
  try {
    const el = document.querySelector(hash)
    return el ? parseFloat(getComputedStyle(el).scrollMarginTop) || 0 : 0
  } catch {
    return 0
  }
}

// Same-page #links glide smoothly. Moving to another page jumps instantly (to the top, or back to
// the saved position on Back) after the new page has rendered, while <PageCurtain> covers the screen.
export default {
  scrollBehavior(to, from, savedPosition) {
    if (to.path === from.path) {
      if (to.hash && to.hash !== from.hash) return { el: to.hash, top: hashTop(to.hash), behavior: 'smooth' }
      return false
    }

    const nuxtApp = useNuxtApp()
    return new Promise((resolve) => {
      nuxtApp.hooks.hookOnce('page:finish', () => {
        requestAnimationFrame(() => {
          if (savedPosition) resolve({ ...savedPosition, behavior: 'instant' })
          else if (to.hash) resolve({ el: to.hash, top: hashTop(to.hash), behavior: 'instant' })
          else resolve({ top: 0, behavior: 'instant' })
        })
      })
    })
  },
} satisfies RouterConfig
