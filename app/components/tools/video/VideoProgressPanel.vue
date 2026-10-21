<script setup lang="ts">
// Progress while the server downloads: stage, big percent, bar, size / speed / time left, Cancel.
import type { VideoProgress, VideoStage } from '~/composables/useVideoDownload'
import { videoText as text } from '~/data/tools/video'

const props = defineProps<{
  progress: VideoProgress
  stage: VideoStage
  indeterminate: boolean // true while waiting / finishing: moving stripe instead of a filled bar
  choiceLabel: string
}>()
defineEmits<{ cancel: [] }>()

// Size / speed / time left, with a dash until the server knows the value
const stats = computed(() => {
  const p = props.progress
  const live = props.stage === 'downloading'
  return [
    { label: text.stats.size, value: live && p.total ? text.sizeOf(formatBytes(p.downloaded), formatBytes(p.total)) : '—' },
    { label: text.stats.speed, value: live && p.speed ? text.speed(formatBytes(p.speed)) : '—' },
    { label: text.stats.left, value: live && p.eta ? formatDuration(p.eta) : '—' },
  ]
})
</script>

<template>
  <div class="progress" role="status" aria-live="polite">
    <div class="progress__head">
      <span class="progress__stage">
        <span class="progress__dot" aria-hidden="true" />
        {{ text.stages[stage] }}
      </span>
      <span class="progress__percent">{{ indeterminate ? '' : `${progress.percent}%` }}</span>
    </div>

    <div
      class="bar"
      :class="{ 'is-indeterminate': indeterminate }"
      role="progressbar"
      :aria-label="text.progressLabel"
      aria-valuemin="0"
      aria-valuemax="100"
      :aria-valuenow="indeterminate ? undefined : progress.percent"
    >
      <span class="bar__fill" :style="indeterminate ? undefined : { width: `${progress.percent}%` }" />
    </div>

    <dl class="stats">
      <div v-for="s in stats" :key="s.label" class="stat">
        <dt>{{ s.label }}</dt>
        <dd>{{ s.value }}</dd>
      </div>
    </dl>

    <div class="progress__foot">
      <span class="progress__choice">{{ choiceLabel }}</span>
      <button type="button" class="cancel" @click="$emit('cancel')">✕ {{ text.cancel }}</button>
    </div>
  </div>
</template>

<style scoped>
.progress {
  display: grid;
  gap: 14px;
  padding: 18px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: linear-gradient(160deg, color-mix(in srgb, var(--accent) 7%, var(--surface-2)), var(--surface-2));
}

.progress__head,
.progress__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.progress__stage {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-weight: 600;
}

.progress__dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--accent);
  box-shadow: 0 0 0 0 color-mix(in srgb, var(--accent) 60%, transparent);
  animation: beat 1.4s ease-out infinite;
}

.progress__percent {
  min-width: 4ch;
  background: var(--gradient);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  font-family: var(--font-display);
  font-size: clamp(1.6rem, 4vw, 2.1rem);
  font-weight: 700;
  line-height: 1;
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.bar {
  position: relative;
  overflow: hidden;
  height: 12px;
  border-radius: var(--radius-pill);
  background: color-mix(in srgb, var(--line) 70%, transparent);
  box-shadow: inset 0 1px 2px var(--shadow);
}

.bar__fill {
  position: absolute;
  inset: 0 auto 0 0;
  overflow: hidden;
  min-width: 12px;
  border-radius: inherit;
  background: var(--gradient);
  box-shadow: 0 0 14px color-mix(in srgb, var(--accent) 55%, transparent);
  transition: width 0.5s ease;
}

/* A soft light sweeping along the filled part */
.bar__fill::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, transparent, rgb(255 255 255 / 0.45), transparent);
  transform: translateX(-100%);
  animation: shine 1.6s ease-in-out infinite;
}

.bar.is-indeterminate .bar__fill {
  width: 35%;
  animation: slide 1.2s ease-in-out infinite;
}

.stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin: 0;
}

.stat {
  display: grid;
  gap: 2px;
  min-width: 0;
  padding: 10px 12px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: var(--surface);
}

.stat dt {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.65rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.stat dd {
  overflow: hidden;
  margin: 0;
  font-family: var(--font-mono);
  font-size: 0.85rem;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}

.progress__choice {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.8rem;
}

.cancel {
  min-height: 36px;
  padding: 6px 14px;
  border: 1px solid transparent;
  border-radius: var(--radius-pill);
  background: transparent;
  color: var(--muted);
  font: inherit;
  font-size: 0.85rem;
  cursor: pointer;
  transition: color 0.2s, border-color 0.2s;
}

.cancel:hover {
  border-color: color-mix(in srgb, var(--danger) 50%, transparent);
  color: var(--danger);
}

.cancel:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

@keyframes slide {
  from {
    left: -35%;
  }
  to {
    left: 100%;
  }
}

@keyframes shine {
  to {
    transform: translateX(100%);
  }
}

@keyframes beat {
  70% {
    box-shadow: 0 0 0 8px transparent;
  }
  100% {
    box-shadow: 0 0 0 0 transparent;
  }
}

/* Small phones: size gets its own row so "120.4 MB / 268 MB" isn't cut off */
@media (max-width: 479px) {
  .stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .stat:first-child {
    grid-column: 1 / -1;
  }
}

@media (prefers-reduced-motion: reduce) {
  .bar.is-indeterminate .bar__fill,
  .bar__fill::after,
  .progress__dot {
    animation: none;
  }

  .bar.is-indeterminate .bar__fill {
    left: 0;
    width: 100%;
    opacity: 0.5;
  }
}
</style>
