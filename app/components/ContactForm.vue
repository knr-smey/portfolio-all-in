<script setup lang="ts">
import { contactFormText as text } from '~/data/site'

const form = reactive({ name: '', email: '', message: '', company: '' })
const errors = ref<ContactErrors>({})
const status = ref<'idle' | 'sending' | 'sent' | 'error'>('idle')
const serverError = ref('')

// Message handed over from a tool, e.g. "Send me this estimate"
const prefill = useContactPrefill()
watch(
  prefill,
  (value) => {
    if (!value) return
    form.message = value
    prefill.value = ''
  },
  { immediate: true },
)

async function submit() {
  serverError.value = ''
  errors.value = validateContact(form)
  if (Object.keys(errors.value).length) {
    const first = Object.keys(errors.value)[0]
    document.getElementById(`contact-${first}`)?.focus()
    playUiSound('error')
    return
  }

  status.value = 'sending'
  try {
    await $fetch('/api/contact', { method: 'POST', body: form })
    status.value = 'sent'
    playUiSound('success')
    Object.assign(form, { name: '', email: '', message: '', company: '' })
  } catch (err: unknown) {
    const e = err as { data?: { data?: { errors?: ContactErrors }; statusMessage?: string } }
    errors.value = e.data?.data?.errors ?? {}
    serverError.value = e.data?.statusMessage ?? text.genericError
    status.value = 'error'
    playUiSound('error')
  }
}
</script>

<template>
  <form class="form card" novalidate @submit.prevent="submit">
    <div class="row">
      <div class="field">
        <label for="contact-name">{{ text.name }}</label>
        <input
          id="contact-name"
          v-model="form.name"
          class="input"
          name="name"
          autocomplete="name"
          :aria-invalid="!!errors.name"
          :aria-describedby="errors.name ? 'contact-name-error' : undefined"
        />
        <p v-if="errors.name" id="contact-name-error" class="error">{{ errors.name }}</p>
      </div>

      <div class="field">
        <label for="contact-email">{{ text.email }}</label>
        <input
          id="contact-email"
          v-model="form.email"
          class="input"
          type="email"
          name="email"
          autocomplete="email"
          :aria-invalid="!!errors.email"
          :aria-describedby="errors.email ? 'contact-email-error' : undefined"
        />
        <p v-if="errors.email" id="contact-email-error" class="error">{{ errors.email }}</p>
      </div>
    </div>

    <div class="field">
      <label for="contact-message">{{ text.message }}</label>
      <textarea
        id="contact-message"
        v-model="form.message"
        class="input"
        name="message"
        rows="6"
        :maxlength="CONTACT_LIMITS.messageMax"
        :aria-invalid="!!errors.message"
        :aria-describedby="errors.message ? 'contact-message-error' : undefined"
      />
      <p v-if="errors.message" id="contact-message-error" class="error">{{ errors.message }}</p>
    </div>

    <!-- Honeypot: hidden from people and screen readers, bots fill it in -->
    <div class="honeypot" aria-hidden="true">
      <label for="contact-company">Company</label>
      <input id="contact-company" v-model="form.company" name="company" tabindex="-1" autocomplete="off" />
    </div>

    <div class="actions">
      <button type="submit" class="btn btn--primary" :disabled="status === 'sending'">
        {{ status === 'sending' ? text.sending : text.send }}
      </button>
      <p class="status" role="status" aria-live="polite">
        <span v-if="status === 'sent'" class="success">{{ text.success }}</span>
        <span v-else-if="serverError" class="error">{{ serverError }}</span>
      </p>
    </div>
  </form>
</template>

<style scoped>
.form {
  display: grid;
  gap: 20px;
  max-width: 760px;
  margin-top: 40px;
  padding: clamp(20px, 4vw, 32px);
}

.row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr));
  gap: 20px;
}

textarea.input {
  resize: vertical;
  min-height: 140px;
}

.input[aria-invalid='true'] {
  border-color: #ff8a8a;
}

.error {
  color: #ff9e9e;
  font-size: 0.9rem;
}

.success {
  color: #5ee6a0;
  font-weight: 600;
}

.honeypot {
  position: absolute;
  left: -10000px;
  width: 1px;
  height: 1px;
  overflow: hidden;
}

.actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px 20px;
}
</style>
