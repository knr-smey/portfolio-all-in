// Browsers block sound until the first user gesture; unlock audio on the first click / key / touch.
export default defineNuxtPlugin(() => {
  const unlock = () => unlockUiSound()
  for (const type of ['pointerdown', 'keydown', 'touchstart'] as const) {
    window.addEventListener(type, unlock, { once: true, passive: true, capture: true })
  }
})
