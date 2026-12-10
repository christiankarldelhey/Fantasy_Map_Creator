# Backend migrations

`ensureSchema()` in `database/seeds/scripts/load-seeds.js` is the **only**
channel backend DDL reaches any environment through. Railway's
`preDeployCommand` runs it on every deploy (idempotently), and the seed
scripts run it locally. There is no migration ledger table — every migration
must be re-runnable, and the chain is the registry.

## The rule

Every new migration that changes the permanent shape of the schema (DDL)
must:

1. Be **idempotent** (`ADD COLUMN IF NOT EXISTS`, `CREATE TABLE IF NOT
   EXISTS`, `CREATE INDEX IF NOT EXISTS`, guarded `DROP`s). It will run on
   every deploy, forever.
2. Be **wired** in `ensureSchema()`, after the migrations it depends on.
3. Land in the same PR as the code that needs it. A migration that ships
   unwired does not exist — the `live_state` incident (#216) and the three
   orphan columns found in #220 (`route_completed`, generation params,
   `terrain_phrases`) are what that looks like.

A test in `backend/` fails if a `.sql` file in this directory is neither
wired nor tagged, so a forgotten wiring fails locally before it fails prod.

## Files that are not wired

Historical files carry a `-- status:` header on their first line:

- `-- status: data-only` — the file manipulates rows, not permanent shape
  (data imports, probability retunes, prompt updates). Its content lives in
  the seeds now; it is never re-run.
- `-- status: obsolete` — the file has DDL, but its shape is already
  incorporated into the `ensureSchema` chain or into the mind-engine's
  Alembic migrations (mind schema), or it was a one-off operation already
  executed everywhere it mattered.

New files must not copy this pattern: if it is not worth wiring, it is not
worth adding.

## What this is not

- The **mind schema** (`mind.*` tables) is owned by `mind-engine/`'s Alembic
  migrations — never add mind DDL here.
- The chain converges existing databases forward; it does not yet fully
  bootstrap a fresh one (`altitude_layers` and friends are a known gap,
  tracked as follow-up to #220).
- Destructive shape changes (dropping columns or tables the code stopped
  using) do not fit the idempotent-additive model. When one is needed, it
  gets its own human-reviewed migration — that is a deliberate limitation,
  not an oversight.
