import { adminText as text } from '~/data/admin'

/** The message the server sent with an error, or a general one. */
export function adminError(err: unknown): string {
  return apiError(err).message || text.genericError
}

/** Login state of the dashboard. The server checks every save itself; this only decides what to show. */
export function useAdmin() {
  const status = useState<'checking' | 'setup' | 'out' | 'in' | 'expired'>('admin-status', () => 'checking')

  async function check() {
    try {
      const { loggedIn, setup } = await adminFetch<{ loggedIn: boolean; setup: boolean }>('session')
      status.value = loggedIn ? 'in' : setup ? 'setup' : 'out'
    } catch {
      status.value = 'out'
    }
  }

  async function logIn(username: string, password: string) {
    await adminFetch('login', { method: 'POST', body: { username, password } })
    status.value = 'in'
  }

  /** First visit only: creates the one account and logs in. */
  async function createAccount(username: string, password: string) {
    await adminFetch('setup', { method: 'POST', body: { username, password } })
    status.value = 'in'
  }

  async function logOut() {
    await adminFetch('logout', { method: 'POST' })
    status.value = 'out'
  }

  return { status, check, logIn, createAccount, logOut }
}
