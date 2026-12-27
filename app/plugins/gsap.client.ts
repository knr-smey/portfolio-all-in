// GSAP is only needed once the visitor scrolls, so it downloads after the page is ready
// instead of being part of the first load. Use it with: const gsap = await useNuxtApp().$loadGsap()
async function loadGsap() {
  const [{ gsap }, { ScrollTrigger }] = await Promise.all([import('gsap'), import('gsap/ScrollTrigger')])
  gsap.registerPlugin(ScrollTrigger)
  return gsap
}

export default defineNuxtPlugin(() => ({ provide: { loadGsap } }))
