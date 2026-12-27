// Content edited in the dashboard, kept in PostgreSQL (NUXT_DATABASE_URL).
// Each part of the site is one row: a key such as "experience" and its content as JSON.
import { Pool } from 'pg'

let db: Pool | undefined
let initialized: Promise<void> | undefined

function database() {
  if (db) return db
  const connectionString = String(useRuntimeConfig().databaseUrl || '')
  if (!connectionString) throw new Error('NUXT_DATABASE_URL is required')
  db = new Pool({ connectionString, max: 10, connectionTimeoutMillis: 5000 })
  return db
}

async function ready() {
  initialized ??= database().query(`
    CREATE TABLE IF NOT EXISTS content (
      key TEXT PRIMARY KEY,
      value JSONB NOT NULL,
      updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    )
  `).then(() => undefined)
  return initialized
}

/** The saved content, or undefined when this part was never saved in the dashboard. */
export async function readContent<T>(key: string): Promise<T | undefined> {
  await ready()
  const result = await database().query<{ value: T }>('SELECT value FROM content WHERE key = $1', [key])
  return result.rows[0]?.value
}

export async function writeContent(key: string, value: unknown) {
  await ready()
  await database().query(
    `INSERT INTO content (key, value, updated_at) VALUES ($1, $2::jsonb, NOW())
     ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = EXCLUDED.updated_at`,
    [key, JSON.stringify(value)],
  )
}
