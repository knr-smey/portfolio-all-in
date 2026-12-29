/**
 * For links to the home page. The router ignores a link to the place you're already at,
 * so tapping it again scrolls there instead.
 */
export function useHomeLink() {
  const route = useRoute()
  const router = useRouter()

  return (e: MouseEvent, to = '/') => {
    const hash = to.startsWith('/#') ? to.slice(1) : ''
    if (route.path !== '/' || (to !== '/' && (!hash || route.hash !== hash))) return
    e.preventDefault()
    const behavior = prefersReducedMotion() ? 'auto' : 'smooth'
    if (hash) return document.getElementById(hash.slice(1))?.scrollIntoView({ behavior })
    window.scrollTo({ top: 0, behavior })
    // Also clears a #section from the address bar
    if (route.hash) router.replace({ path: '/', hash: '' })
  }
}
