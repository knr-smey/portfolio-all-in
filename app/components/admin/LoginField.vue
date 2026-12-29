<script setup lang="ts">
// One login input with an icon. Passwords get a button to show what you typed.
import { adminText } from '~/data/admin'

defineOptions({ inheritAttrs: false })
const props = defineProps<{ id: string; label: string; icon: 'profile' | 'lock'; password?: boolean }>()
const value = defineModel<string>({ required: true })
const shown = ref(false)
const type = computed(() => props.password && !shown.value ? 'password' : 'text')
</script>

<template>
  <div class="wrap">
    <label :for="id" class="visually-hidden">{{ label }}</label>
    <AdminIcon :name="icon" class="icon" />
    <input :id="id" v-model="value" v-bind="$attrs" class="input" :class="{ 'has-button': password }" :type="type" :placeholder="label" autocapitalize="none" spellcheck="false" required />
    <button v-if="password" type="button" class="eye" :aria-label="shown ? adminText.login.hide : adminText.login.show" @click="shown = !shown">
      <AdminIcon :name="shown ? 'eye' : 'eyeOff'" />
    </button>
  </div>
</template>

<style scoped>
.wrap { position: relative; }
.input { min-height: 52px; padding-left: 46px; background: color-mix(in srgb, var(--fg) 8%, var(--surface)); border-color: transparent; }
.has-button { padding-right: 52px; }
.icon { position: absolute; top: 17px; left: 16px; color: var(--muted); pointer-events: none; }
.eye {
  position: absolute;
  top: 4px;
  right: 4px;
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border: 0;
  background: none;
  color: var(--muted);
}
.eye:hover { color: var(--fg); }
</style>
