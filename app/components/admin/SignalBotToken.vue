<script setup lang="ts">
// The bot token. A saved one shows as dots with an Edit button: the server never sends it back.
import { adminText } from '~/data/admin'

const props = defineProps<{ id: string; saved: string | null; invalid: boolean; describedby: string }>()
const token = defineModel<string>({ required: true })
const editing = defineModel<boolean>('editing', { required: true })

const text = adminText.bots
const input = ref<HTMLInputElement>()
const button = ref<HTMLButtonElement>()
const locked = computed(() => !!props.saved && !editing.value)

async function toggle() {
  token.value = ''
  editing.value = !editing.value
  await nextTick()
  if (editing.value) input.value?.focus()
  else button.value?.focus()
}
</script>

<template>
  <div class="token">
    <input v-if="locked" :id="id" class="input token__saved" readonly :value="text.tokenMask(saved!)" :aria-describedby="describedby" />
    <input
      v-else :id="id" ref="input" v-model="token" type="password" class="input" autocomplete="new-password" spellcheck="false"
      :placeholder="saved ? text.tokenNew : text.tokenPlaceholder" :aria-invalid="invalid" :aria-describedby="describedby"
    />
    <button v-if="saved" ref="button" type="button" class="token__edit" :aria-label="locked ? text.tokenEditLabel : text.tokenCancelLabel" @click="toggle">
      {{ locked ? text.tokenEdit : text.tokenCancel }}
    </button>
  </div>
</template>

<style scoped>
.token {
  position: relative;
}

.token:has(.token__edit) .input {
  padding-right: 92px;
}

.token__saved {
  text-overflow: ellipsis;
}

.token__edit {
  position: absolute;
  top: 50%;
  right: 6px;
  min-height: 36px;
  padding: 0 14px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: var(--surface);
  font-size: 0.875rem;
  font-weight: 600;
  transform: translateY(-50%);
}

.token__edit:hover {
  border-color: var(--accent);
  color: var(--accent);
}
</style>
