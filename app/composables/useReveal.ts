import type { Ref } from 'vue'

/**
 * Fades `[data-reveal]` elements inside `root` in (with a small lift) as they scroll into view.
 * Elements already on the first screen are left alone so they never flash.
 */
export function useReveal(root: Ref<HTMLElement | null>) {
  const { $loadGsap } = useNuxtApp()
  let ctx: gsap.Context | null = null

  onMounted(async () => {
    if (!root.value || prefersReducedMotion()) return

    const gsap = await $loadGsap()
    if (!root.value) return // left the page while GSAP was loading

    ctx = gsap.context(() => {
      const items = root.value!.querySelectorAll<HTMLElement>('[data-reveal]')
      items.forEach((el) => {
        if (el.getBoundingClientRect().top < window.innerHeight) return
        gsap.from(el, {
          y: 12,
          opacity: 0,
          duration: 0.6,
          ease: 'power2.out',
          scrollTrigger: { trigger: el, start: 'top 90%', once: true },
        })
      })
    }, root.value)
  })

  onBeforeUnmount(() => ctx?.revert())
}
