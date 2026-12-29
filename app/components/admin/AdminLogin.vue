<script setup lang="ts">
// Log in, or on the very first visit create the one account.
import { adminText } from '~/data/admin'
import { site } from '~/data/site'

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
  <LoginScene>
    <form class="login" @submit.prevent="submit">
      <span class="badge" aria-hidden="true">{{ site.name.charAt(0) }}</span>
      <header class="head">
        <h1 class="title">{{ isSetup ? setupText.title : text.title }}</h1>
        <p class="muted" :role="status === 'expired' ? 'status' : undefined">
          {{ isSetup ? setupText.intro : status === 'expired' ? text.expired : text.intro }}
        </p>
      </header>

      <div class="fields">
        <LoginField id="admin-user" v-model="user" :label="text.user" icon="profile" name="username" autocomplete="username" />
        <LoginField
          id="admin-password"
          v-model="password"
          :label="isSetup ? setupText.password : text.password"
          icon="lock"
          password
          name="password"
          :autocomplete="isSetup ? 'new-password' : 'current-password'"
          :minlength="isSetup ? 12 : undefined"
        />
        <LoginField v-if="isSetup" id="admin-again" v-model="again" :label="setupText.again" icon="lock" password autocomplete="new-password" />
      </div>

      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <button type="submit" class="btn btn--primary submit" :disabled="working">
        <template v-if="isSetup">{{ working ? setupText.working : setupText.submit }}</template>
        <template v-else>{{ working ? text.working : text.submit }}</template>
      </button>
    </form>
  </LoginScene>
</template>

<style scoped>
.login {
  display: grid;
  gap: 22px;
  width: min(100%, 420px);
  padding: clamp(28px, 7vw, 40px) clamp(20px, 6vw, 36px);
  border: 1px solid color-mix(in srgb, var(--accent) 22%, var(--line));
  border-radius: 28px;
  background: linear-gradient(color-mix(in srgb, var(--accent) 16%, var(--surface)), var(--surface) 42%);
  box-shadow: 0 24px 60px -20px var(--shadow);
}

.badge {
  display: grid;
  place-items: center;
  justify-self: center;
  width: 64px;
  height: 64px;
  border-radius: 20px;
  background: var(--accent);
  color: var(--bg);
  font-family: var(--font-display);
  font-size: 1.7rem;
  font-weight: 700;
  box-shadow: 0 8px 20px -6px var(--shadow);
}

.head {
  display: grid;
  gap: 8px;
  text-align: center;
  text-wrap: balance;
}

.title {
  font-size: 1.4rem;
}

.fields {
  display: grid;
  gap: 12px;
}

.error {
  text-align: center;
}

.submit {
  min-height: 52px;
  border-radius: var(--radius-sm);
}
</style>
