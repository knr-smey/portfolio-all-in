<script setup lang="ts">
// The link box (paste + "Get video") and the list of supported sites.
import { videoText as text } from '~/data/tools/video'

const link = defineModel<string>({ required: true })
defineProps<{ disabled: boolean }>()
defineEmits<{ submit: []; paste: [] }>()
</script>

<template>
  <div class="link-form">
    <form class="search" novalidate @submit.prevent="$emit('submit')">
      <label for="video-link" class="visually-hidden">{{ text.linkLabel }}</label>
      <span class="search__icon" aria-hidden="true"><ToolIcon name="video" /></span>
      <input
        id="video-link"
        v-model="link"
        type="url"
        inputmode="url"
        autocomplete="off"
        class="search__input"
        :placeholder="text.placeholder"
        :disabled="disabled"
      />
      <span class="search__actions">
        <button type="button" class="btn btn--small" :disabled="disabled" @click="$emit('paste')">
          {{ text.paste }}
        </button>
        <button type="submit" class="btn btn--small btn--primary" :disabled="disabled">
          {{ text.submit }}
        </button>
      </span>
    </form>

    <p class="platforms">
      <span class="eyebrow">{{ text.supported }}</span>
      <span v-for="name in text.platforms" :key="name" class="platform">{{ name }}</span>
    </p>
  </div>
</template>

<style scoped>
.link-form {
  display: grid;
  gap: 20px;
}

.search {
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

.search:focus-within {
  border-color: var(--accent);
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.search__icon {
  display: grid;
  flex: none;
  color: var(--accent);
}

.search__input {
  flex: 1 1 200px;
  min-width: 0;
  min-height: 44px;
  border: 0;
  background: transparent;
  color: var(--fg);
  font: inherit;
  outline: none;
}

.search__input::placeholder {
  color: var(--muted);
}

.search__actions {
  display: flex;
  gap: 8px;
  margin-left: auto;
}

.platforms {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.platform {
  padding: 4px 12px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.75rem;
}

@media (max-width: 719px) {
  .search__actions {
    width: 100%;
  }

  .search__actions .btn {
    flex: 1;
  }
}
</style>
