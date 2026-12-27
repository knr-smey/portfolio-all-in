import type { H3Event } from 'h3'

/** Username and password from a login or "create account" request. */
export async function readCredentials(event: H3Event) {
  const body = await readBody<{ user?: unknown; password?: unknown } | null>(event)
  return {
    user: typeof body?.user === 'string' ? body.user.trim() : '',
    password: typeof body?.password === 'string' ? body.password.slice(0, PASSWORD_MAX + 1) : '',
  }
}
