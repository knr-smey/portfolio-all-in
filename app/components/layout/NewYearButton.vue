<script setup lang="ts">
import { newYear as t } from '~/data/newYear'

const { visible, show } = useNewYearCurtain()

// Decided in the browser only, so the button goes away after the New Year week
const inWindow = ref(false)
onMounted(() => (inWindow.value = Date.now() < NEW_YEAR_SHOW_UNTIL))
</script>

<template>
  <button
    v-if="inWindow"
    type="button"
    class="new-year"
    :aria-label="t.reopen"
    :title="t.reopen"
    :aria-expanded="visible"
    @click="show"
  >
    <!-- Stopwatch -->
    <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2"
      stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <circle cx="12" cy="13" r="8" />
      <path d="M12 9v4l2.5 2.5M10 2h4M12 2v3" />
    </svg>
  </button>
</template>

<style scoped>
.new-year {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  margin-left: 4px;
  border: 1px solid var(--line);
  border-radius: 50%;
  background: transparent;
  color: var(--accent);
  transition: border-color 0.2s;
}

.new-year:hover {
  border-color: var(--accent);
}

@media (max-width: 559px) {
  .new-year {
    width: 44px;
    height: 44px;
  }
}
</style>
