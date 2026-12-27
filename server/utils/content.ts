// Content edited in the dashboard, kept in one SQLite file (NUXT_DATABASE_FILE).
// Each part of the site is one row: a key such as "experience" and its content as JSON.
import { chmodSync, mkdirSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { DatabaseSync } from 'node:sqlite'

let db: DatabaseSync | undefined

function database() {
  if (db) return db
  const file = resolve(String(useRuntimeConfig().databaseFile))
  mkdirSync(dirname(file), { recursive: true })
  const opened = new DatabaseSync(file)
  opened.exec('PRAGMA busy_timeout = 3000')
  opened.exec('CREATE TABLE IF NOT EXISTS content (key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at TEXT NOT NULL)')
  chmodSync(file, 0o600) // it also holds the dashboard account
  db = opened
  return db
}

/** The saved content, or undefined when this part was never saved in the dashboard. */
export function readContent<T>(key: string): T | undefined {
  const row = database().prepare('SELECT value FROM content WHERE key = ?').get(key)
  return row ? (JSON.parse(String(row.value)) as T) : undefined
}

export function writeContent(key: string, value: unknown) {
  database()
    .prepare(
      `INSERT INTO content (key, value, updated_at) VALUES (?, ?, ?)
       ON CONFLICT (key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at`,
    )
    .run(key, JSON.stringify(value), new Date().toISOString())
}
