<script setup lang="ts">
import { caseStudyText as text } from '~/data/site'

const props = defineProps<{ title: string; screens: string[]; alts?: string[]; coverPosition?: string }>()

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
    <div class="frame">
      <div class="frame__screen" @pointerdown="onPointerDown" @pointerup="onPointerUp">
        <button
          v-for="(src, i) in screens"
          :key="i"
          type="button"
          class="slide"
          :class="{ 'is-active': i === active }"
          :aria-hidden="i !== active"
          :tabindex="i === active ? 0 : -1"
          :aria-label="text.openLarge"
          @click="zoomed = true"
        >
          <img
            :src="src"
            :style="i === 0 ? { objectPosition: coverPosition } : undefined"
            :alt="alts?.[i] || text.screenOf(title, i + 1, count)"
            width="1400"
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
        <img :src="src" alt="" width="240" loading="lazy" />
      </button>
    </div>

    <Teleport to="body">
      <Transition name="zoom">
        <div v-if="zoomed" class="lightbox" role="dialog" aria-modal="true" :aria-label="title" @click.self="zoomed = false">
          <!-- Original file, full quality (screenshots are already web-sized) -->
          <img :src="screens[active]" :alt="alts?.[active] || text.screenOf(title, active + 1, count)" decoding="async" />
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
  gap: 16px;
}

.frame {
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
}

.frame__screen {
  position: relative;
  aspect-ratio: 2 / 1;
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
  transition: opacity 0.4s ease;
  pointer-events: none;
}

.slide.is-active {
  opacity: 1;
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
  width: 42px;
  height: 42px;
  border: 0;
  border-radius: 50%;
  background: var(--overlay);
  color: #fff;
  font-size: 1rem;
  transform: translateY(-50%);
  transition: background 0.2s;
}

.arrow:hover {
  background: rgb(20 20 19 / 0.92);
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
  padding: 3px 10px;
  border-radius: var(--radius-pill);
  background: var(--overlay);
  color: #fff;
  font-family: var(--font-mono);
  font-size: 0.72rem;
}

.thumbs {
  display: flex;
  gap: 10px;
  padding-block: 4px;
  overflow-x: auto;
  scrollbar-width: thin;
}

.thumb {
  flex: none;
  width: 120px;
  aspect-ratio: 2 / 1;
  padding: 0;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: var(--surface);
  opacity: 0.5;
  transition: opacity 0.2s, border-color 0.2s;
}

.thumb:hover,
.thumb[aria-current='true'] {
  opacity: 1;
}

.thumb[aria-current='true'] {
  border-color: var(--fg);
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
  background: rgb(15 15 14 / 0.94);
}

.lightbox img {
  max-width: 100%;
  max-height: calc(100dvh - 128px);
  width: auto;
  border-radius: 10px;
}

.lightbox__close {
  position: absolute;
  top: 18px;
  right: 18px;
  width: 44px;
  height: 44px;
  border: 1px solid rgb(255 255 255 / 0.2);
  border-radius: 50%;
  background: transparent;
  color: #fff;
}

.zoom-enter-active,
.zoom-leave-active {
  transition: opacity 0.2s ease;
}

.zoom-enter-from,
.zoom-leave-to {
  opacity: 0;
}

@media (max-width: 819px) {
  .arrow {
    width: 36px;
    height: 36px;
  }

  .thumb {
    width: 92px;
  }

  .lightbox {
    padding: 64px 12px;
  }
}
</style>
