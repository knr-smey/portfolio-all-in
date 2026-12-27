import { adminText as text } from '~/data/admin'

/** The message the server sent with an error, or a general one. */
export function adminError(err: unknown): string {
  return (err as { data?: { statusMessage?: string } })?.data?.statusMessage || text.genericError
}

/** Login state of the dashboard. The server checks every save itself; this only decides what to show. */
export function useAdmin() {
  const status = useState<'checking' | 'setup' | 'out' | 'in' | 'expired'>('admin-status', () => 'checking')

  async function check() {
    try {
      const { loggedIn, setup } = await $fetch('/api/admin/session')
      status.value = loggedIn ? 'in' : setup ? 'setup' : 'out'
    } catch {
      status.value = 'out'
    }
  }

  async function logIn(user: string, password: string) {
    await $fetch('/api/admin/login', { method: 'POST', body: { user, password } })
    status.value = 'in'
  }

  /** First visit only: creates the one account and logs in. */
  async function createAccount(user: string, password: string) {
    await $fetch('/api/admin/setup', { method: 'POST', body: { user, password } })
    status.value = 'in'
  }

  async function logOut() {
    await $fetch('/api/admin/logout', { method: 'POST' })
    status.value = 'out'
  }

  return { status, check, logIn, createAccount, logOut }
}
