export default defineEventHandler(async (event) => {
  const { user, password } = await readCredentials(event)
  await logIn(event, user, password)
  return { ok: true }
})
