/** Tells the dashboard what to show: the editor, the login form or "create your account". */
export default defineEventHandler(async (event) => ({
  loggedIn: await isAdmin(event),
  setup: await canCreateAccount(event),
}))
