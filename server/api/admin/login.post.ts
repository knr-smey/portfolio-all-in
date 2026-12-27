export default defineEventHandler(async (event) => {
  const body = await readBody<{ user?: unknown; password?: unknown } | null>(event)
  const user = typeof body?.user === 'string' ? body.user : ''
  const password = typeof body?.password === 'string' ? body.password.slice(0, 500) : ''
  await logIn(event, user, password)
  return { ok: true }
})
