// Login for the dashboard. There is one account, set with `./server.sh login`, and no sign-up.
import { createHash, scrypt, timingSafeEqual } from 'node:crypto'
import { promisify } from 'node:util'
import type { EventHandlerRequest, H3Event } from 'h3'

const COOKIE = 'admin'
const WEEK = 60 * 60 * 24 * 7

const MAX_TRIES = 5
const TRY_WINDOW_MS = 15 * 60 * 1000
const tries = new Map<string, { count: number; until: number }>()

function settings() {
  const { adminUser, adminPasswordHash, sessionSecret } = useRuntimeConfig()
  return { user: String(adminUser), hash: String(adminPasswordHash), secret: String(sessionSecret) }
}

function isSetUp() {
  const { user, hash, secret } = settings()
  return !!user && hash.startsWith('scrypt:') && secret.length >= 32
}

const sha256 = (text: string) => createHash('sha256').update(text).digest()

/** Changes with the username or password, so changing either one logs out every device. */
const accountId = () => sha256(`${settings().user}\n${settings().hash}`).toString('hex')

function session(event: H3Event) {
  return useSession<{ account?: string }>(event, {
    name: COOKIE,
    password: settings().secret,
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
  if (!isSetUp() || !getCookie(event, COOKIE)) return false
  return (await session(event)).data.account === accountId()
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

async function passwordMatches(password: string) {
  const [, salt = '', key = ''] = settings().hash.split(':')
  const expected = Buffer.from(key, 'hex')
  const actual = (await promisify(scrypt)(password, Buffer.from(salt, 'hex'), 64)) as Buffer
  return actual.length === expected.length && timingSafeEqual(actual, expected)
}

export async function logIn(event: H3Event, user: string, password: string) {
  checkOrigin(event)
  if (!isSetUp()) {
    throw createError({ statusCode: 503, statusMessage: 'No login yet. Run ./server.sh login on the server.' })
  }
  const resetTries = countTry(event)

  // Always check both, so the answer never shows which one was wrong
  const rightPassword = await passwordMatches(password)
  const rightUser = timingSafeEqual(sha256(user), sha256(settings().user))
  if (!rightPassword || !rightUser) throw createError({ statusCode: 401, statusMessage: 'Wrong username or password.' })

  resetTries()
  const current = await session(event)
  await current.update({ account: accountId() })
}

export async function logOut(event: H3Event) {
  checkOrigin(event)
  deleteCookie(event, COOKIE, { path: '/' })
}
