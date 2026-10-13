<script setup lang="ts">
import { gradientPresets, gradientText as text } from '~/data/toolText'

type GradientType = keyof typeof text.types
interface Stop {
  color: string
  pos: number
}

const types = Object.keys(text.types) as GradientType[]
const MIN_STOPS = 2
const MAX_STOPS = 3

function parseStops(raw: string | undefined): Stop[] | null {
  if (!raw) return null
  const stops = raw.split(',').map((part) => {
    const [hex, pos] = part.split('-')
    const color = normalizeHex(hex ?? '')
    const n = Number(pos)
    return color && Number.isFinite(n) ? { color, pos: clamp(n, 0, 100) } : null
  })
  return stops.length >= MIN_STOPS && stops.length <= MAX_STOPS && stops.every(Boolean) ? (stops as Stop[]) : null
}

// Initial state from the URL so shared links show the same gradient
const query = useRoute().query
const type = ref<GradientType>(types.find((t) => t === queryString(query.type)) ?? 'linear')
const angle = ref(clamp(Number(queryString(query.angle) ?? 135) || 0, 0, 360))
const stops = ref<Stop[]>(
  parseStops(queryString(query.stops)) ?? [
    { color: '#8fe3ff', pos: 0 },
    { color: '#b9a6ff', pos: 50 },
    { color: '#ffb38a', pos: 100 },
  ],
)

const gradient = computed(() => {
  const list = [...stops.value]
    .sort((a, b) => a.pos - b.pos)
    .map((s) => `${s.color} ${s.pos}%`)
    .join(', ')
  if (type.value === 'radial') return `radial-gradient(circle, ${list})`
  if (type.value === 'conic') return `conic-gradient(from ${angle.value}deg, ${list})`
  return `linear-gradient(${angle.value}deg, ${list})`
})
const css = computed(() => `background: ${gradient.value};`)

function addStop() {
  if (stops.value.length >= MAX_STOPS) return
  stops.value.push({ color: '#ffffff', pos: 100 })
}

function removeStop(i: number) {
  if (stops.value.length > MIN_STOPS) stops.value.splice(i, 1)
}

function applyPreset(preset: (typeof gradientPresets)[number]) {
  type.value = preset.type
  angle.value = preset.angle
  stops.value = preset.stops.map(([color, pos]) => ({ color, pos }))
}

const { show } = useToast()
async function copyCss() {
  if (await copyText(css.value)) {
    show(text.cssCopied)
    playUiSound('coin')
  }
}

watch(
  [type, angle, stops],
  () => {
    replaceQuery({
      type: type.value,
      angle: String(angle.value),
      stops: stops.value.map((s) => `${s.color.slice(1)}-${s.pos}`).join(','),
    })
  },
  { deep: true },
)
</script>

<template>
  <div class="gradient">
    <div class="preview" :style="{ background: gradient }" role="img" :aria-label="text.previewLabel" />

    <div class="panel">
      <div class="row">
        <div class="field">
          <label for="gradient-type">{{ text.typeLabel }}</label>
          <select id="gradient-type" v-model="type" class="input">
            <option v-for="t in types" :key="t" :value="t">{{ text.types[t] }}</option>
          </select>
        </div>

        <div class="field">
          <label for="gradient-angle">{{ text.angleLabel }}: {{ angle }}°</label>
          <input
            id="gradient-angle"
            v-model.number="angle"
            type="range"
            min="0"
            max="360"
            :disabled="type === 'radial'"
          />
        </div>
      </div>

      <fieldset class="field stops">
        <legend>{{ text.stopsLabel }}</legend>
        <div v-for="(stop, i) in stops" :key="i" class="stop">
          <input v-model="stop.color" type="color" class="stop__color" :aria-label="text.stopLabel(i + 1)" />
          <input
            v-model.number="stop.pos"
            type="range"
            min="0"
            max="100"
            class="stop__pos"
            :aria-label="text.positionLabel(i + 1)"
          />
          <span class="stop__value">{{ stop.pos }}%</span>
          <button
            v-if="stops.length > MIN_STOPS"
            type="button"
            class="btn btn--small"
            @click="removeStop(i)"
          >
            {{ text.removeStop }}
          </button>
        </div>
        <button v-if="stops.length < MAX_STOPS" type="button" class="btn btn--small add" @click="addStop">
          + {{ text.addStop }}
        </button>
      </fieldset>

      <div class="field">
        <span class="eyebrow">{{ text.presetsLabel }}</span>
        <div class="presets">
          <button
            v-for="preset in gradientPresets"
            :key="preset.name"
            type="button"
            class="preset"
            @click="applyPreset(preset)"
          >
            <span
              class="preset__dot"
              :style="{ background: `linear-gradient(135deg, ${preset.stops.map((s) => s[0]).join(', ')})` }"
              aria-hidden="true"
            />
            {{ preset.name }}
          </button>
        </div>
      </div>

      <div class="code">
        <code>{{ css }}</code>
        <button type="button" class="btn btn--primary btn--small" @click="copyCss">{{ text.copyCss }}</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.gradient {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr);
  gap: 24px;
}

.preview {
  min-height: 360px;
  border-radius: var(--radius);
  border: 1px solid var(--line);
}

.panel {
  display: grid;
  align-content: start;
  gap: 20px;
}

.row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 160px), 1fr));
  gap: 16px;
  align-items: end;
}

input[type='range'] {
  width: 100%;
  min-height: 32px;
  accent-color: var(--accent);
}

.stops {
  gap: 10px;
  padding: 0;
  border: 0;
}

.stop {
  display: flex;
  align-items: center;
  gap: 10px;
}

.stop__color {
  flex: none;
  width: 44px;
  height: 44px;
  padding: 3px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: var(--surface-2);
  cursor: pointer;
}

.stop__pos {
  flex: 1;
  min-width: 0;
}

.stop__value {
  width: 3.5em;
  font-family: var(--font-mono);
  font-size: 0.85rem;
  color: var(--muted);
}

.add {
  justify-self: start;
}

.presets {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.preset {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 40px;
  padding: 6px 14px 6px 6px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: var(--surface);
  font-size: 0.9rem;
}

.preset:hover {
  border-color: var(--accent);
}

.preset__dot {
  width: 28px;
  height: 28px;
  border-radius: 50%;
}

.code {
  display: grid;
  gap: 12px;
  padding: 16px;
  border: 1px solid var(--line);
  border-radius: 14px;
  background: var(--surface);
}

.code code {
  font-family: var(--font-mono);
  font-size: 0.85rem;
  overflow-wrap: anywhere;
  color: var(--accent);
}

.code .btn {
  justify-self: start;
}

@media (max-width: 819px) {
  .gradient {
    grid-template-columns: minmax(0, 1fr);
  }

  .preview {
    min-height: 220px;
  }
}
</style>
