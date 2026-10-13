<script setup lang="ts">
import { paletteText as text } from '~/data/toolText'

type Harmony = keyof typeof text.harmonies

// Hue / saturation / lightness offsets from the base colour for each of the 5 swatches
const HARMONIES: Record<Harmony, [number, number, number][]> = {
  analogous: [[-40, 0, -10], [-20, 0, -5], [0, 0, 0], [20, 0, 5], [40, 0, 10]],
  complementary: [[0, 0, -25], [0, 0, 0], [0, -20, 25], [180, 0, 0], [180, 0, -20]],
  triadic: [[0, 0, 0], [0, -10, 25], [120, 0, 0], [240, 0, 0], [240, -10, -20]],
  monochrome: [[0, 0, -30], [0, 0, -15], [0, 0, 0], [0, -10, 15], [0, -20, 30]],
}
const harmonyIds = Object.keys(HARMONIES) as Harmony[]
const SIZE = 5

function generate(base: string, harmony: Harmony) {
  const { h, s, l } = hexToHsl(base)
  return HARMONIES[harmony].map(([dh, ds, dl]) =>
    hslToHex({ h: h + dh, s: clamp(s + ds, 0, 100), l: clamp(l + dl, 8, 95) }),
  )
}

// Initial state comes from the URL so shared links open the same palette
const query = useRoute().query
const base = ref(normalizeHex(queryString(query.base) ?? '') ?? '#8fe3ff')
const harmony = ref<Harmony>(harmonyIds.find((h) => h === queryString(query.harmony)) ?? 'analogous')
const fromQuery = (queryString(query.colors) ?? '').split(',').map((c) => normalizeHex(c))
const colors = ref<string[]>(
  fromQuery.length === SIZE && fromQuery.every(Boolean) ? (fromQuery as string[]) : generate(base.value, harmony.value),
)
const locked = ref<boolean[]>(Array(SIZE).fill(false))

function regenerate() {
  const next = generate(base.value, harmony.value)
  colors.value = colors.value.map((c, i) => (locked.value[i] ? c : next[i]!))
}

function onBaseInput(value: string) {
  const hex = normalizeHex(value)
  if (!hex) return
  base.value = hex
  regenerate()
}

function shuffle() {
  base.value = randomHex()
  regenerate()
}

function toggleLock(i: number) {
  locked.value[i] = !locked.value[i]
}

const { show } = useToast()
async function copy(hex: string) {
  if (await copyText(hex)) {
    show(text.copied(hex))
    playUiSound('coin')
  }
}

function onKey(e: KeyboardEvent) {
  if (e.code !== 'Space' || e.repeat) return
  const el = e.target as HTMLElement | null
  if (el?.closest('input, textarea, select, button, a, [contenteditable]')) return
  e.preventDefault()
  shuffle()
}

watch([base, harmony, colors], () => {
  replaceQuery({
    base: base.value.slice(1),
    harmony: harmony.value,
    colors: colors.value.map((c) => c.slice(1)).join(','),
  })
})

onMounted(() => window.addEventListener('keydown', onKey))
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))
</script>

<template>
  <div class="palette">
    <div class="controls">
      <div class="field">
        <label for="palette-base">{{ text.baseLabel }}</label>
        <div class="base">
          <input
            type="color"
            class="base__picker"
            :value="base"
            :aria-label="text.baseLabel"
            @input="onBaseInput(($event.target as HTMLInputElement).value)"
          />
          <input
            id="palette-base"
            class="input"
            :value="base"
            maxlength="7"
            spellcheck="false"
            autocomplete="off"
            @change="onBaseInput(($event.target as HTMLInputElement).value)"
          />
        </div>
      </div>

      <div class="field">
        <label for="palette-harmony">{{ text.harmonyLabel }}</label>
        <select id="palette-harmony" v-model="harmony" class="input" @change="regenerate">
          <option v-for="id in harmonyIds" :key="id" :value="id">{{ text.harmonies[id] }}</option>
        </select>
      </div>

      <div class="shuffle">
        <button type="button" class="btn btn--primary" @click="shuffle">{{ text.shuffle }}</button>
        <span class="eyebrow shuffle__hint">{{ text.shuffleHint }}</span>
      </div>
    </div>

    <div class="swatches">
      <ColorSwatch
        v-for="(color, i) in colors"
        :key="i"
        :color="color"
        :locked="locked[i]!"
        @copy="copy(color)"
        @toggle-lock="toggleLock(i)"
      />
    </div>
  </div>
</template>

<style scoped>
.controls {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 200px), 1fr));
  align-items: end;
  gap: 16px;
  margin-bottom: 24px;
}

.base {
  display: flex;
  gap: 8px;
}

.base__picker {
  flex: none;
  width: 48px;
  height: 48px;
  padding: 4px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: var(--surface-2);
  cursor: pointer;
}

.shuffle {
  display: flex;
  align-items: center;
  gap: 12px;
}

.swatches {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 10px;
}

@media (max-width: 819px) {
  .swatches {
    grid-template-columns: minmax(0, 1fr);
  }

  .shuffle__hint {
    display: none;
  }
}
</style>
