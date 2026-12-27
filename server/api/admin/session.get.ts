/** Tells the dashboard whether to show the login form. */
export default defineEventHandler(async (event) => ({ loggedIn: await isAdmin(event) }))
