import { gsap } from 'gsap'
import type { Ref } from 'vue'

/**
 * Slides `[data-reveal]` elements inside `root` up and fades them in as they scroll into view.
 * Elements already on the first screen are left alone so they never flash.
 */
export function useReveal(root: Ref<HTMLElement | null>) {
  let ctx: gsap.Context | null = null

  onMounted(() => {
    if (!root.value || prefersReducedMotion()) return

    ctx = gsap.context(() => {
      const items = root.value!.querySelectorAll<HTMLElement>('[data-reveal]')
      items.forEach((el) => {
        if (el.getBoundingClientRect().top < window.innerHeight) return
        gsap.from(el, {
          y: 40,
          opacity: 0,
          duration: 0.9,
          ease: 'power3.out',
          scrollTrigger: { trigger: el, start: 'top 88%', once: true },
        })
      })
    }, root.value)
  })

  onBeforeUnmount(() => ctx?.revert())
}
