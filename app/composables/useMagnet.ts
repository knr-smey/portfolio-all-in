import { gsap } from 'gsap'
import type { ComponentPublicInstance, Ref } from 'vue'

type MagnetTarget = Ref<HTMLElement | ComponentPublicInstance | null>

/**
 * Pulls an element slightly toward the cursor while hovered and springs it back on leave.
 * Does nothing for touch devices or reduced motion.
 */
export function useMagnet(target: MagnetTarget, strength = { x: 0.25, y: 0.35 }) {
  let el: HTMLElement | null = null

  function onMove(e: PointerEvent) {
    if (!el) return
    const rect = el.getBoundingClientRect()
    const x = (e.clientX - (rect.left + rect.width / 2)) * strength.x
    const y = (e.clientY - (rect.top + rect.height / 2)) * strength.y
    gsap.to(el, { x, y, duration: 0.4, ease: 'power3.out' })
  }

  function onLeave() {
    if (el) gsap.to(el, { x: 0, y: 0, duration: 0.7, ease: 'elastic.out(1, 0.4)' })
  }

  onMounted(() => {
    if (prefersReducedMotion() || !hasFinePointer()) return
    const value = target.value
    el = value instanceof HTMLElement ? value : ((value?.$el as HTMLElement | undefined) ?? null)
    el?.addEventListener('pointermove', onMove)
    el?.addEventListener('pointerleave', onLeave)
  })

  onBeforeUnmount(() => {
    el?.removeEventListener('pointermove', onMove)
    el?.removeEventListener('pointerleave', onLeave)
    if (el) gsap.killTweensOf(el)
  })
}
