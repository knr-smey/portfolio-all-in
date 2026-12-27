/** First visit only: creates the one dashboard account. */
export default defineEventHandler(async (event) => {
  const { user, password } = await readCredentials(event)
  await createAccount(event, user, password)
  return { ok: true }
})
