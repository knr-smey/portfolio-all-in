<script setup lang="ts">
import { adminText } from '~/data/admin'

const text = adminText.login
const { status, logIn } = useAdmin()

const user = ref('')
const password = ref('')
const error = ref('')
const working = ref(false)

async function submit() {
  error.value = ''
  working.value = true
  try {
    await logIn(user.value, password.value)
  } catch (err) {
    error.value = adminError(err)
  } finally {
    password.value = ''
    working.value = false
  }
}
</script>

<template>
  <form class="card login" @submit.prevent="submit">
    <h1 class="login__title">{{ text.title }}</h1>
    <p v-if="status === 'expired'" class="muted" role="status">{{ text.expired }}</p>
    <div class="field">
      <label for="admin-user">{{ text.user }}</label>
      <input id="admin-user" v-model="user" class="input" name="username" autocomplete="username" autocapitalize="none" required />
    </div>
    <div class="field">
      <label for="admin-password">{{ text.password }}</label>
      <input id="admin-password" v-model="password" class="input" type="password" name="password" autocomplete="current-password" required />
    </div>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <button type="submit" class="btn btn--primary" :disabled="working">{{ working ? text.working : text.submit }}</button>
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
