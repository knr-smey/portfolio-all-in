// Login for the dashboard. There is one account and no sign-up. It is created the first time /admin is
// opened on your own computer (saved in the database), or with `./server.sh login` (saved in .env, which wins).
import { createHash, randomBytes, scrypt, timingSafeEqual } from 'node:crypto'
import { promisify } from 'node:util'
import type { EventHandlerRequest, H3Event } from 'h3'

const COOKIE = 'admin'
const WEEK = 60 * 60 * 24 * 7

const MAX_TRIES = 5
const TRY_WINDOW_MS = 15 * 60 * 1000
const tries = new Map<string, { count: number; until: number }>()

const ACCOUNT_KEY = 'admin-account'
const PASSWORD_MIN = 12
export const PASSWORD_MAX = 500

interface Account {
  user: string
  hash: string
  /** Signs the login cookie */
  secret: string
}

async function settings(): Promise<Account> {
  const { adminUser, adminPasswordHash, sessionSecret } = useRuntimeConfig()
  if (adminUser && adminPasswordHash) {
    return { user: String(adminUser), hash: String(adminPasswordHash), secret: String(sessionSecret) }
  }
  return (await readContent<Account>(ACCOUNT_KEY)) ?? { user: '', hash: '', secret: '' }
}

async function isSetUp() {
  const { user, hash, secret } = await settings()
  return !!user && hash.startsWith('scrypt:') && secret.length >= 32
}

/** Creating the account in the browser: only while there is none, and only on your own computer. */
export async function canCreateAccount(event: H3Event) {
  const allowed = import.meta.dev || !!useRuntimeConfig().allowSetup
  const host = getRequestHost(event).replace(/:\d+$/, '')
  return allowed && ['localhost', '127.0.0.1'].includes(host) && !(await isSetUp())
}

const sha256 = (text: string) => createHash('sha256').update(text).digest()

/** Changes with the username or password, so changing either one logs out every device. */
const accountId = (account: Account) => sha256(`${account.user}\n${account.hash}`).toString('hex')

function session(event: H3Event, account: Account) {
  return useSession<{ account?: string }>(event, {
    name: COOKIE,
    password: account.secret,
    maxAge: WEEK,
    cookie: {
      httpOnly: true, // page scripts can't read it
      sameSite: 'strict', // other websites can't use it
      secure: getRequestProtocol(event) === 'https',
      path: '/',
    },
  })
}

export async function isAdmin(event: H3Event): Promise<boolean> {
  const account = await settings()
  if (!account.user || !account.hash.startsWith('scrypt:') || account.secret.length < 32 || !getCookie(event, COOKIE)) return false
  return (await session(event, account)).data.account === accountId(account)
}

function checkOrigin(event: H3Event) {
  const origin = getHeader(event, 'origin')
  if (origin && URL.parse(origin)?.host !== getRequestHost(event)) {
    throw createError({ statusCode: 403, statusMessage: 'Wrong origin' })
  }
}

/** Use this instead of defineEventHandler for everything only the owner may do. */
export function defineAdminHandler<T>(handler: (event: H3Event<EventHandlerRequest>) => T | Promise<T>) {
  return defineEventHandler(async (event) => {
    checkOrigin(event)
    if (!(await isAdmin(event))) throw createError({ statusCode: 401, statusMessage: 'Please log in.' })
    return handler(event)
  })
}

/** Counts this try and refuses when there were too many from the same address. */
function countTry(event: H3Event) {
  const now = Date.now()
  for (const [key, entry] of tries) if (entry.until < now) tries.delete(key)

  // The forwarded address can be faked, so it only counts when Caddy sets it
  const ip = getRequestIP(event, { xForwardedFor: !!useRuntimeConfig().trustProxy }) ?? 'unknown'
  const entry = tries.get(ip) ?? { count: 0, until: now + TRY_WINDOW_MS }
  if (entry.count >= MAX_TRIES) {
    const minutes = Math.ceil((entry.until - now) / 60_000)
    throw createError({ statusCode: 429, statusMessage: `Too many tries. Please wait ${minutes} min.` })
  }
  entry.count++
  tries.set(ip, entry)
  return () => tries.delete(ip)
}

const hashPassword = (password: string, salt: Buffer) => promisify(scrypt)(password, salt, 64) as Promise<Buffer>

async function passwordMatches(password: string, account: Account) {
  const [, salt = '', key = ''] = account.hash.split(':')
  const expected = Buffer.from(key, 'hex')
  const actual = await hashPassword(password, Buffer.from(salt, 'hex'))
  return actual.length === expected.length && timingSafeEqual(actual, expected)
}

export async function logIn(event: H3Event, user: string, password: string) {
  checkOrigin(event)
  const account = await settings()
  if (!(await isSetUp())) {
    throw createError({ statusCode: 503, statusMessage: 'No account yet. Run ./server.sh login on the server.' })
  }
  const resetTries = countTry(event)

  // Always check both, so the answer never shows which one was wrong
  const rightPassword = await passwordMatches(password, account)
  const rightUser = timingSafeEqual(sha256(user), sha256(account.user))
  if (!rightPassword || !rightUser) throw createError({ statusCode: 401, statusMessage: 'Wrong username or password.' })

  resetTries()
  await startSession(event, account)
}

async function startSession(event: H3Event, account: Account) {
  const current = await session(event, account)
  await current.update({ account: accountId(account) })
}

export async function createAccount(event: H3Event, user: string, password: string) {
  checkOrigin(event)
  const refuse = () => createError({ statusCode: 403, statusMessage: 'An account cannot be created here.' })
  if (!(await canCreateAccount(event))) throw refuse()
  if (!user || user.length > 100) throw createError({ statusCode: 400, statusMessage: 'Please choose a username.' })
  if (password.length < PASSWORD_MIN || password.length > PASSWORD_MAX) {
    throw createError({ statusCode: 400, statusMessage: `Please use ${PASSWORD_MIN} characters or more.` })
  }

  const salt = randomBytes(16)
  const hash = `scrypt:${salt.toString('hex')}:${(await hashPassword(password, salt)).toString('hex')}`
  // Hashing takes a moment: check again, so two requests at once can't both create the account
  if (!(await canCreateAccount(event))) throw refuse()
  const account = { user, hash, secret: randomBytes(32).toString('hex') } satisfies Account
  await writeContent(ACCOUNT_KEY, account)
  await startSession(event, account)
}

export async function logOut(event: H3Event) {
  checkOrigin(event)
  deleteCookie(event, COOKIE, { path: '/' })
}
