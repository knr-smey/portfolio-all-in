import { DatabaseSync } from 'node:sqlite'
import pg from 'pg'

const source = process.argv[2] || '.data/portfolio.db'
const connectionString = process.env.NUXT_DATABASE_URL || 'postgres://portfolio:portfolio_dev@localhost:5432/portfolio'
const sqlite = new DatabaseSync(source, { readOnly: true })
const pool = new pg.Pool({ connectionString })

try {
  await pool.query(`
    CREATE TABLE IF NOT EXISTS content (
      key TEXT PRIMARY KEY,
      value JSONB NOT NULL,
      updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    )
  `)
  const rows = sqlite.prepare('SELECT key, value, updated_at FROM content').all()
  for (const row of rows) {
    await pool.query(
      `INSERT INTO content (key, value, updated_at) VALUES ($1, $2::jsonb, $3)
       ON CONFLICT (key) DO NOTHING`,
      [row.key, row.value, row.updated_at],
    )
  }
  console.log(`Copied ${rows.length} SQLite row(s) from ${source}. Existing PostgreSQL rows were left unchanged.`)
} finally {
  sqlite.close()
  await pool.end()
}
