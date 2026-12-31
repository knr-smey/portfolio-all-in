<script setup lang="ts">
defineProps<{ id: string; label: string; help?: string; error?: string }>()
const model = defineModel<number | string>({ required: true })
</script>

<template>
  <div class="field">
    <label :for="id">{{ label }}</label>
    <input :id="id" v-model="model" class="input" type="number" inputmode="decimal" step="any" min="0"
      :aria-invalid="error ? 'true' : undefined" :aria-describedby="error || help ? `${id}-note` : undefined" />
    <p v-if="error || help" :id="`${id}-note`" class="note" :class="error ? 'error' : 'muted'">{{ error || help }}</p>
  </div>
</template>

<style scoped>
.field {
  align-content: start;
}

.note {
  font-size: 0.85rem;
}
</style>
