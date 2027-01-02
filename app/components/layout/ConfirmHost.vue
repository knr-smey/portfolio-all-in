<script setup lang="ts">
// The modal of useConfirm(). A real <dialog>: the browser keeps the focus inside, closes it with Esc,
// and gives the focus back afterwards.
import { adminText } from '~/data/admin'

const { question, reply } = useConfirm()
const dialog = useTemplateRef<HTMLDialogElement>('dialog')
const uid = useId()

watch(question, (now) => {
  if (now && !dialog.value?.open) dialog.value?.showModal()
  if (!now) dialog.value?.close()
}, { flush: 'post' })

// The page behind it changed (Back button): the question no longer fits
const route = useRoute()
watch(() => route.fullPath, () => reply(false))
onBeforeUnmount(() => reply(false))
</script>

<template>
  <dialog
    ref="dialog"
    class="confirm"
    :aria-labelledby="`${uid}-title`"
    :aria-describedby="question?.body ? `${uid}-body` : undefined"
    @cancel.prevent="reply(false)"
    @click.self="reply(false)"
  >
    <div v-if="question" class="confirm__box">
      <h2 :id="`${uid}-title`" class="confirm__title">{{ question.title }}</h2>
      <p v-if="question.body" :id="`${uid}-body`" class="muted">{{ question.body }}</p>
      <div class="confirm__actions">
        <button type="button" class="btn" autofocus @click="reply(false)">{{ adminText.cancel }}</button>
        <button type="button" class="btn btn--primary" :class="{ 'is-danger': question.danger }" @click="reply(true)">{{ question.action }}</button>
      </div>
    </div>
  </dialog>
</template>

<style scoped>
.confirm {
  width: min(440px, calc(100vw - 32px));
  max-height: calc(100dvh - 32px);
  margin: auto;
  padding: 0;
  overflow-y: auto;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
  color: var(--fg);
  box-shadow: 0 20px 60px var(--shadow);
}

.confirm::backdrop {
  background: rgb(0 0 0 / 0.55);
}

.confirm__box {
  display: grid;
  gap: 12px;
  padding: 24px;
  overflow-wrap: anywhere;
}

.confirm__title {
  font-size: 1.1rem;
  line-height: 1.4;
}

.confirm__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 12px;
}

.is-danger,
.is-danger:hover {
  border-color: var(--danger);
  background: var(--danger);
}

.is-danger:hover {
  opacity: 0.9;
}

@media (max-width: 480px) {
  .confirm__actions .btn {
    flex: 1 1 auto;
  }
}

@media (prefers-reduced-motion: no-preference) {
  .confirm[open] {
    animation: confirm-in 0.16s ease-out;
  }
}

@keyframes confirm-in {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
}
</style>
