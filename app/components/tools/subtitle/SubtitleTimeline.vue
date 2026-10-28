<script setup lang="ts">
// The multi-track timeline: a ruler, one row per generated language, cue blocks positioned by
// time, and a playhead synced to the video. Clicking a cue or the ruler seeks the preview.
import type { Track } from '~/composables/useSubtitleGenerator'
import { subtitleLanguages, subtitleText as text } from '~/data/tools/subtitle'

const props = defineProps<{
  tracks: Track
  duration: number
  currentTime: number
}>()
const emit = defineEmits<{ seek: [seconds: number] }>()

const trackCodes = computed(() => Object.keys(props.tracks))
const label = (code: string) => subtitleLanguages.find((l) => l.code === code)?.label ?? code
const pct = (seconds: number) => `${props.duration ? (seconds / props.duration) * 100 : 0}%`

const ruler = ref<HTMLDivElement>()
function seekFromEvent(e: MouseEvent) {
  const el = ruler.value
  if (!el || !props.duration) return
  const rect = el.getBoundingClientRect()
  const fraction = Math.min(1, Math.max(0, (e.clientX - rect.left) / rect.width))
  emit('seek', fraction * props.duration)
}

// Ruler marks every ~10% of the duration, rounded to a friendly number of seconds
const marks = computed(() => {
  if (!props.duration) return []
  const step = Math.max(1, Math.round(props.duration / 8))
  const out: number[] = []
  for (let t = 0; t < props.duration; t += step) out.push(t)
  return out
})
</script>

<template>
  <div class="timeline">
    <div v-if="!trackCodes.length" class="empty">{{ text.noCues }}</div>

    <div v-else class="board">
      <span class="playhead" :style="{ left: pct(currentTime) }" aria-hidden="true" />

      <div ref="ruler" class="ruler" @click="seekFromEvent">
        <span v-for="t in marks" :key="t" class="ruler__mark" :style="{ left: pct(t) }">{{ formatDuration(t) }}</span>
      </div>

      <div class="tracks" @click="seekFromEvent">
        <div v-for="code in trackCodes" :key="code" class="track">
          <span class="track__label">{{ text.track(label(code)) }}</span>
          <div class="track__lane">
            <button
              v-for="(cue, i) in tracks[code]"
              :key="i"
              type="button"
              class="cue"
              :style="{ left: pct(cue.start), width: `calc(${pct(cue.end - cue.start)} - 2px)` }"
              :title="cue.text"
              @click.stop="emit('seek', cue.start)"
            >
              {{ cue.text }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.timeline {
  padding: clamp(12px, 2vw, 18px);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
}

.empty {
  padding: 32px 16px;
  color: var(--muted);
  text-align: center;
}

.board {
  position: relative;
}

.ruler {
  position: relative;
  height: 28px;
  margin-bottom: 6px;
  border-bottom: 1px solid var(--line);
  cursor: pointer;
}

.ruler__mark {
  position: absolute;
  bottom: 6px;
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.7rem;
  transform: translateX(-50%);
  white-space: nowrap;
}

.playhead {
  position: absolute;
  top: 0;
  bottom: 0;
  z-index: 2;
  width: 2px;
  background: var(--warm);
  box-shadow: 0 0 8px color-mix(in srgb, var(--warm) 70%, transparent);
  pointer-events: none;
}

.tracks {
  position: relative;
  display: grid;
  gap: 8px;
  cursor: pointer;
}

.track {
  display: grid;
  grid-template-columns: 90px minmax(0, 1fr);
  align-items: center;
  gap: 10px;
}

.track__label {
  overflow: hidden;
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.75rem;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.track__lane {
  position: relative;
  height: 36px;
  border-radius: 8px;
  background: var(--surface-2);
}

.cue {
  position: absolute;
  top: 3px;
  bottom: 3px;
  overflow: hidden;
  min-width: 10px;
  padding: 0 8px;
  border: 1px solid color-mix(in srgb, var(--accent) 45%, transparent);
  border-radius: 6px;
  background: color-mix(in srgb, var(--accent) 22%, var(--surface-2));
  color: var(--fg);
  font-size: 0.72rem;
  line-height: 30px;
  text-align: left;
  text-overflow: ellipsis;
  white-space: nowrap;
  cursor: pointer;
  transition: border-color 0.2s;
}

.cue:hover,
.cue:focus-visible {
  border-color: var(--accent);
  outline: none;
}

@media (max-width: 719px) {
  .track {
    grid-template-columns: 64px minmax(0, 1fr);
  }

  .track__label {
    font-size: 0.68rem;
  }
}
</style>
