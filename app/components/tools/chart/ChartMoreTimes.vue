<script setup lang="ts">
// "More" button with the less common timeframes in a small menu.
import { timeframes } from '~/data/tools/chart'

const { text, word } = useChartLanguage()

const timeframe = defineModel<string>({ required: true })

const others = timeframes.filter((t) => !t.main)
const chosen = computed(() => others.find((t) => t.value === timeframe.value))

const open = ref(false)
const root = ref<HTMLElement>()
const button = ref<HTMLButtonElement>()

function choose(value: string) {
  timeframe.value = value
  close()
}

function toggle() {
  open.value = !open.value
  button.value?.focus({ preventScroll: true }) // Safari doesn't focus a clicked button: Esc and arrows need it
}

function close() {
  open.value = false
  button.value?.focus({ preventScroll: true })
}

/** Up and down arrows move through the list, like in a normal dropdown. */
function move(step: number) {
  const items = [...(root.value?.querySelectorAll<HTMLButtonElement>('.item') ?? [])]
  const at = items.indexOf(document.activeElement as HTMLButtonElement)
  const next = at < 0 ? (step > 0 ? 0 : items.length - 1) : (at + step + items.length) % items.length
  items[next]?.focus()
}

async function arrow(step: number) {
  open.value = true
  await nextTick()
  move(step)
}

// A click or Tab outside closes it
const onOutside = (e: Event) => {
  if (open.value && !root.value?.contains(e.target as Node)) open.value = false
}
onMounted(() => {
  document.addEventListener('pointerdown', onOutside)
  document.addEventListener('focusin', onOutside)
})
onBeforeUnmount(() => {
  document.removeEventListener('pointerdown', onOutside)
  document.removeEventListener('focusin', onOutside)
})
</script>

<template>
  <div ref="root" class="more" @keydown.down.prevent="arrow(1)" @keydown.up.prevent="arrow(-1)" @keydown.esc="open && close()">
    <button
      ref="button"
      type="button"
      class="toggle"
      :class="{ 'is-on': chosen }"
      :aria-label="chosen ? `${text.more}: ${word(chosen.label)}` : undefined"
      :aria-expanded="open"
      aria-controls="chart-more-times"
      @click="toggle"
    >
      <span :class="{ value: chosen }">{{ chosen?.value ?? text.more }}</span>
      <svg viewBox="0 0 12 12" width="10" height="10" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="m2.5 4.5 3.5 3.5 3.5-3.5" />
      </svg>
    </button>

    <ul v-show="open" id="chart-more-times" class="menu">
      <li v-for="t in others" :key="t.value">
        <button type="button" class="item" :aria-pressed="t.value === timeframe" @click="choose(t.value)">
          {{ word(t.label) }}
        </button>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.more {
  position: relative;
}

.toggle {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 36px;
  padding: 6px 13px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: transparent;
  color: var(--muted);
  font: inherit;
  font-size: 0.875rem;
  font-weight: 600;
}

.toggle:hover,
.toggle[aria-expanded='true'] {
  border-color: var(--muted);
}

.toggle.is-on {
  border-color: var(--accent);
  color: var(--accent);
}

.toggle:focus-visible {
  outline-offset: 2px;
  border-radius: var(--radius-pill);
}

.value {
  font-family: var(--font-mono);
  font-size: 0.8rem;
}

.toggle svg {
  transition: transform 0.15s;
}

.toggle[aria-expanded='true'] svg {
  transform: rotate(180deg);
}

.menu {
  position: absolute;
  top: calc(100% + 6px);
  right: 0;
  z-index: 20;
  width: 152px;
  max-height: 60dvh;
  margin: 0;
  padding: 6px;
  overflow-y: auto;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  background: var(--surface);
  box-shadow: 0 8px 24px var(--shadow);
  list-style: none;
}

.item {
  width: 100%;
  min-height: 38px;
  padding: 6px 10px;
  border: 0;
  border-radius: 8px;
  background: none;
  color: var(--fg);
  font: inherit;
  font-size: 0.875rem;
  text-align: left;
}

.item:hover {
  background: var(--surface-2);
}

.item[aria-pressed='true'] {
  background: var(--surface-2);
  color: var(--accent);
  font-weight: 600;
}

.item:focus-visible {
  outline-offset: -2px;
  border-radius: 8px;
}

@media (prefers-reduced-motion: reduce) {
  .toggle svg {
    transition: none;
  }
}

@media (max-width: 480px) {
  .toggle {
    gap: 4px;
    padding-inline: 10px;
    font-size: 0.8rem;
  }

  .value {
    font-size: 0.75rem;
  }
}
</style>
