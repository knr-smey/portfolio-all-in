import { adminText as text } from '~/data/admin'

/** The message the server sent with an error, or a general one. */
export function adminError(err: unknown): string {
  return (err as { data?: { statusMessage?: string } })?.data?.statusMessage || text.genericError
}

/** Login state of the dashboard. The server checks every save itself; this only decides what to show. */
export function useAdmin() {
  const status = useState<'checking' | 'out' | 'in' | 'expired'>('admin-status', () => 'checking')

  async function check() {
    try {
      const { loggedIn } = await $fetch('/api/admin/session')
      status.value = loggedIn ? 'in' : 'out'
    } catch {
      status.value = 'out'
    }
  }

  async function logIn(user: string, password: string) {
    await $fetch('/api/admin/login', { method: 'POST', body: { user, password } })
    status.value = 'in'
  }

  async function logOut() {
    await $fetch('/api/admin/logout', { method: 'POST' })
    status.value = 'out'
  }

  return { status, check, logIn, logOut }
}
