<script setup lang="ts">
// Up to maxLinks link rows (paste + remove each), an "Add another link" row, and the submit button
// that looks all of them up at once.
import { videoText as text } from '~/data/tools/video'

const links = defineModel<string[]>({ required: true })
defineProps<{ disabled: boolean; canAdd: boolean; maxLinks: number }>()
defineEmits<{ add: []; remove: [index: number]; paste: [index: number]; submit: [] }>()

const filledCount = computed(() => links.value.filter((l) => l.trim()).length)
</script>

<template>
  <form class="link-form" novalidate @submit.prevent="$emit('submit')">
    <p class="hint">
      <span class="eyebrow">{{ text.supported }}</span>
      <span v-for="name in text.platforms" :key="name" class="platform">{{ name }}</span>
      <span class="muted">{{ text.linksHint(maxLinks) }}</span>
    </p>

    <div v-for="(_, index) in links" :key="index" class="row">
      <label :for="`video-link-${index}`" class="visually-hidden">{{ text.linkLabel }}</label>
      <span class="row__icon" aria-hidden="true"><ToolIcon name="video" /></span>
      <input
        :id="`video-link-${index}`"
        v-model="links[index]"
        type="url"
        inputmode="url"
        autocomplete="off"
        class="row__input"
        :placeholder="text.placeholder"
        :disabled="disabled"
      />
      <button
        v-if="links[index]"
        type="button"
        class="clear-btn"
        :disabled="disabled"
        :aria-label="text.clearLink"
        @click="links[index] = ''"
      >
        ✕
      </button>
      <span class="row__actions">
        <button type="button" class="btn btn--small" :disabled="disabled" @click="$emit('paste', index)">
          {{ text.paste }}
        </button>
        <button
          v-if="links.length > 1"
          type="button"
          class="icon-btn"
          :disabled="disabled"
          :aria-label="text.removeLink"
          @click="$emit('remove', index)"
        >
          ✕
        </button>
      </span>
    </div>

    <div class="link-form__foot">
      <button
        v-if="canAdd"
        type="button"
        class="btn btn--small"
        :disabled="disabled"
        @click="$emit('add')"
      >
        + {{ text.addLink }}
      </button>
      <button type="submit" class="btn btn--small btn--primary" :disabled="disabled">
        {{ text.submit(filledCount) }}
      </button>
    </div>
  </form>
</template>

<style scoped>
.link-form {
  display: grid;
  gap: 12px;
}

.row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  padding: 10px 10px 10px 16px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
  transition: border-color 0.2s;
}

.row:focus-within {
  border-color: var(--accent);
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.row__icon {
  display: grid;
  flex: none;
  color: var(--accent);
}

.row__input {
  flex: 1 1 200px;
  min-width: 0;
  min-height: 44px;
  border: 0;
  background: transparent;
  color: var(--fg);
  font: inherit;
  outline: none;
}

.row__input::placeholder {
  color: var(--muted);
}

.clear-btn {
  display: grid;
  flex: none;
  place-items: center;
  width: 28px;
  height: 28px;
  border: 0;
  border-radius: 50%;
  background: transparent;
  color: var(--muted);
  font-size: 0.8rem;
  cursor: pointer;
  transition: color 0.2s, background 0.2s;
}

.clear-btn:hover {
  background: var(--surface-2);
  color: var(--fg);
}

.clear-btn:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.row__actions {
  display: flex;
  flex: none;
  gap: 8px;
  margin-left: auto;
}

.icon-btn {
  display: grid;
  flex: none;
  place-items: center;
  width: 36px;
  height: 36px;
  border: 1px solid transparent;
  border-radius: var(--radius-pill);
  background: transparent;
  color: var(--muted);
  cursor: pointer;
  transition: color 0.2s, border-color 0.2s;
}

.icon-btn:hover {
  border-color: color-mix(in srgb, var(--danger) 50%, transparent);
  color: var(--danger);
}

.icon-btn:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.link-form__foot {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.link-form__foot .btn--primary {
  margin-left: auto;
}

.hint {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
}

.platform {
  padding: 4px 12px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.75rem;
}

.muted {
  color: var(--muted);
  font-size: 0.8rem;
}

@media (max-width: 719px) {
  .row__actions {
    width: 100%;
  }

  .row__actions .btn {
    flex: 1;
  }

  .link-form__foot .btn {
    flex: 1;
  }

  .link-form__foot .btn--primary {
    margin-left: 0;
  }
}
</style>
