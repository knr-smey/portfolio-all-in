<script setup lang="ts">
import { caseStudyText as text } from '~/data/site'

const props = defineProps<{ title: string; screens: string[]; url?: string }>()

const active = ref(0)
const zoomed = ref(false)
const count = computed(() => props.screens.length)

function go(step: number) {
  active.value = (active.value + step + count.value) % count.value
}

// Arrow keys move the carousel; Escape closes the large view
function onKey(e: KeyboardEvent) {
  const target = e.target as HTMLElement | null
  if (target?.closest('input, textarea, select')) return
  if (e.key === 'ArrowRight') go(1)
  else if (e.key === 'ArrowLeft') go(-1)
  else if (e.key === 'Escape') zoomed.value = false
}

// Swipe on touch screens
let startX = 0
function onPointerDown(e: PointerEvent) {
  startX = e.clientX
}
function onPointerUp(e: PointerEvent) {
  const dx = e.clientX - startX
  if (e.pointerType !== 'mouse' && Math.abs(dx) > 40) go(dx < 0 ? 1 : -1)
}

watch(zoomed, (open) => {
  document.documentElement.style.overflow = open ? 'hidden' : ''
})

onMounted(() => window.addEventListener('keydown', onKey))
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKey)
  document.documentElement.style.overflow = ''
})
</script>

<template>
  <section class="showcase" aria-roledescription="carousel" :aria-label="text.screens">
    <div class="stack">
      <!-- Browser-style window with two "pages" stacked behind it for depth -->
      <div class="window">
        <div class="window__bar" aria-hidden="true">
          <span class="window__dots"><i /><i /><i /></span>
          <span class="window__url">{{ url ?? title }}</span>
        </div>

        <div class="window__screen" @pointerdown="onPointerDown" @pointerup="onPointerUp">
          <button
            v-for="(src, i) in screens"
            :key="src"
            type="button"
            class="slide"
            :class="{ 'is-active': i === active }"
            :aria-hidden="i !== active"
            :tabindex="i === active ? 0 : -1"
            :aria-label="text.openLarge"
            @click="zoomed = true"
          >
            <NuxtImg
              :src="src"
              :alt="text.screenOf(title, i + 1, count)"
              width="1400"
              sizes="xs:100vw lg:1120px"
              :loading="i === 0 ? 'eager' : 'lazy'"
              :fetchpriority="i === 0 ? 'high' : undefined"
            />
          </button>

          <template v-if="count > 1">
            <button type="button" class="arrow arrow--prev" :aria-label="text.prev" @click="go(-1)">←</button>
            <button type="button" class="arrow arrow--next" :aria-label="text.nextScreen" @click="go(1)">→</button>
          </template>
          <span class="counter" aria-live="polite">{{ active + 1 }} / {{ count }}</span>
        </div>
      </div>
    </div>

    <div v-if="count > 1" class="thumbs">
      <button
        v-for="(src, i) in screens"
        :key="src"
        type="button"
        class="thumb"
        :aria-current="i === active"
        :aria-label="text.screenOf(title, i + 1, count)"
        @click="active = i"
      >
        <NuxtImg :src="src" alt="" width="240" loading="lazy" />
      </button>
    </div>

    <Teleport to="body">
      <Transition name="zoom">
        <div v-if="zoomed" class="lightbox" role="dialog" aria-modal="true" :aria-label="title" @click.self="zoomed = false">
          <!-- Original file, full quality (screenshots are already web-sized) -->
          <img :src="screens[active]" :alt="text.screenOf(title, active + 1, count)" decoding="async" />
          <button type="button" class="lightbox__close" :aria-label="text.close" @click="zoomed = false">✕</button>
          <template v-if="count > 1">
            <button type="button" class="arrow arrow--prev" :aria-label="text.prev" @click="go(-1)">←</button>
            <button type="button" class="arrow arrow--next" :aria-label="text.nextScreen" @click="go(1)">→</button>
          </template>
        </div>
      </Transition>
    </Teleport>
  </section>
</template>

<style scoped>
.showcase {
  display: grid;
  gap: 20px;
}

.stack {
  position: relative;
  padding: 40px 0 0 40px;
}

/* Two blank "pages" behind the window */
.stack::before,
.stack::after {
  content: '';
  position: absolute;
  border-radius: 14px;
  border: 1px solid var(--line);
  background: var(--surface);
}

.stack::before {
  inset: 0 40px 40px 0;
  opacity: 0.45;
}

.stack::after {
  inset: 20px 20px 20px 20px;
  opacity: 0.75;
  background: var(--surface-2);
}

.window {
  position: relative;
  z-index: 1;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: 14px;
  background: var(--surface);
  box-shadow: 0 30px 80px var(--shadow);
}

.window__bar {
  display: flex;
  align-items: center;
  gap: 16px;
  height: 38px;
  padding-inline: 14px;
  border-bottom: 1px solid var(--line);
  background: var(--surface-2);
}

.window__dots {
  display: flex;
  gap: 6px;
}

.window__dots i {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #ff5f57;
}

.window__dots i:nth-child(2) {
  background: #febc2e;
}

.window__dots i:nth-child(3) {
  background: #28c840;
}

.window__url {
  flex: 1;
  max-width: 420px;
  margin-inline: auto;
  padding: 4px 12px;
  border-radius: 6px;
  background: color-mix(in srgb, var(--fg) 8%, transparent);
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.75rem;
  text-align: center;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.window__screen {
  position: relative;
  aspect-ratio: 2 / 1;
  background: #fff;
  touch-action: pan-y;
}

.slide {
  position: absolute;
  inset: 0;
  padding: 0;
  border: 0;
  background: none;
  cursor: zoom-in;
  opacity: 0;
  transform: scale(1.02);
  transition: opacity 0.5s ease, transform 0.6s ease;
  pointer-events: none;
}

.slide.is-active {
  opacity: 1;
  transform: none;
  pointer-events: auto;
}

.slide img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: top center;
}

.arrow {
  position: absolute;
  top: 50%;
  z-index: 2;
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border: 1px solid rgb(255 255 255 / 0.2);
  border-radius: 50%;
  background: rgb(12 14 24 / 0.7);
  backdrop-filter: blur(8px);
  color: #fff;
  font-size: 1.1rem;
  transform: translateY(-50%);
  transition: background 0.2s, transform 0.2s;
}

.arrow:hover {
  background: rgb(12 14 24 / 0.9);
  transform: translateY(-50%) scale(1.06);
}

.arrow--prev {
  left: 14px;
}

.arrow--next {
  right: 14px;
}

.counter {
  position: absolute;
  right: 14px;
  bottom: 14px;
  z-index: 2;
  padding: 4px 10px;
  border-radius: var(--radius-pill);
  background: rgb(12 14 24 / 0.75);
  color: #fff;
  font-family: var(--font-mono);
  font-size: 0.75rem;
}

.thumbs {
  display: flex;
  gap: 12px;
  padding: 4px 0 4px 40px;
  overflow-x: auto;
  scrollbar-width: thin;
}

.thumb {
  flex: none;
  width: 132px;
  aspect-ratio: 2 / 1;
  padding: 0;
  overflow: hidden;
  border: 2px solid transparent;
  border-radius: 10px;
  background: var(--surface);
  opacity: 0.55;
  transition: opacity 0.2s, border-color 0.2s;
}

.thumb:hover,
.thumb[aria-current='true'] {
  opacity: 1;
}

.thumb[aria-current='true'] {
  border-color: var(--case-accent, var(--accent));
}

.thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: top left;
}

.lightbox {
  position: fixed;
  inset: 0;
  z-index: 300;
  display: grid;
  place-items: center;
  padding: 64px 72px;
  background: rgb(5 6 11 / 0.92);
  backdrop-filter: blur(6px);
}

.lightbox img {
  max-width: 100%;
  max-height: calc(100dvh - 128px);
  width: auto;
  border-radius: 10px;
  box-shadow: 0 30px 80px rgb(0 0 0 / 0.6);
}

.lightbox__close {
  position: absolute;
  top: 18px;
  right: 18px;
  width: 44px;
  height: 44px;
  border: 1px solid rgb(255 255 255 / 0.2);
  border-radius: 50%;
  background: rgb(255 255 255 / 0.08);
  color: #fff;
}

.zoom-enter-active,
.zoom-leave-active {
  transition: opacity 0.25s ease;
}

.zoom-enter-from,
.zoom-leave-to {
  opacity: 0;
}

@media (max-width: 819px) {
  .stack {
    padding: 16px 0 0 16px;
  }

  .stack::before {
    inset: 0 16px 16px 0;
  }

  .stack::after {
    inset: 8px 8px 8px 8px;
  }

  .window__bar {
    height: 30px;
  }

  .window__url {
    display: none;
  }

  .arrow {
    width: 36px;
    height: 36px;
  }

  .thumbs {
    padding-left: 16px;
  }

  .thumb {
    width: 96px;
  }

  .lightbox {
    padding: 64px 12px;
  }
}
</style>
