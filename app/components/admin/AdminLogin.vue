<script setup lang="ts">
// Log in, or on the very first visit create the one account.
import { adminText } from '~/data/admin'

const text = adminText.login
const setupText = adminText.setup
const { status, logIn, createAccount } = useAdmin()

const isSetup = computed(() => status.value === 'setup')
const user = ref('')
const password = ref('')
const again = ref('')
const error = ref('')
const working = ref(false)

async function submit() {
  error.value = ''
  if (isSetup.value && password.value !== again.value) {
    error.value = setupText.different
    return
  }
  working.value = true
  try {
    await (isSetup.value ? createAccount : logIn)(user.value, password.value)
  } catch (err) {
    error.value = adminError(err)
  } finally {
    password.value = ''
    again.value = ''
    working.value = false
  }
}
</script>

<template>
  <form class="card login" @submit.prevent="submit">
    <h1 class="login__title">{{ isSetup ? setupText.title : text.title }}</h1>
    <p v-if="isSetup" class="muted">{{ setupText.intro }}</p>
    <p v-else-if="status === 'expired'" class="muted" role="status">{{ text.expired }}</p>

    <div class="field">
      <label for="admin-user">{{ text.user }}</label>
      <input id="admin-user" v-model="user" class="input" name="username" autocomplete="username" :placeholder="text.userPlaceholder" autocapitalize="none" required />
    </div>
    <div class="field">
      <label for="admin-password">{{ text.password }}<template v-if="isSetup"> ({{ setupText.passwordHint }})</template></label>
      <input
        id="admin-password"
        v-model="password"
        class="input"
        type="password"
        name="password"
        :autocomplete="isSetup ? 'new-password' : 'current-password'"
        :placeholder="isSetup ? setupText.passwordHint : text.passwordPlaceholder"
        :minlength="isSetup ? 12 : undefined"
        required
      />
    </div>
    <div v-if="isSetup" class="field">
      <label for="admin-again">{{ setupText.again }}</label>
      <input id="admin-again" v-model="again" class="input" type="password" autocomplete="new-password" :placeholder="setupText.againPlaceholder" required />
    </div>

    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <button type="submit" class="btn btn--primary" :disabled="working">
      <template v-if="isSetup">{{ working ? setupText.working : setupText.submit }}</template>
      <template v-else>{{ working ? text.working : text.submit }}</template>
    </button>
  </form>
</template>

<style scoped>
.login {
  display: grid;
  gap: 20px;
  width: min(100%, 400px);
  margin: clamp(48px, 14vh, 140px) auto 0;
  padding: 28px;
}

.login__title {
  font-size: 1.4rem;
}
</style>
