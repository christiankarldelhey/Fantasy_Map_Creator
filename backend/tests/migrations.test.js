import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

// ---------------------------------------------------------------------------
// The ensureSchema registry test (#220).
//
// ensureSchema() in database/seeds/scripts/load-seeds.js is the only channel
// backend DDL reaches any environment through. A migration file that ships
// unwired does not exist — it never reaches prod. Every file in
// database/migrations/ must therefore either be wired there, or carry a
// `-- status:` header on its first line declaring why it is not (data-only
// or obsolete). See database/migrations/README.md.
// ---------------------------------------------------------------------------

const repoRoot = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const migrationsDir = join(repoRoot, 'database', 'migrations');
const seedsScript = join(repoRoot, 'database', 'seeds', 'scripts', 'load-seeds.js');

const STATUS_RE = /^-- status: (data-only|obsolete)\b/;

test('every migration file is wired in ensureSchema or tagged with a status', () => {
  const seeds = readFileSync(seedsScript, 'utf8');
  const wired = new Set(
    [...seeds.matchAll(/runMigrationFile\('([^']+)'\)/g)].map((m) => m[1])
  );

  const files = readdirSync(migrationsDir).filter((f) => f.endsWith('.sql'));
  assert.ok(files.length > 0, 'no migration files found — wrong directory?');

  const offenders = [];
  for (const file of files) {
    if (wired.has(file)) continue;
    const firstLine = readFileSync(join(migrationsDir, file), 'utf8').split('\n', 1)[0];
    if (!STATUS_RE.test(firstLine)) {
      offenders.push(file);
    }
  }

  assert.deepEqual(
    offenders,
    [],
    `${offenders.length} migration file(s) are neither wired in ensureSchema() nor tagged.\n` +
      `Wire them in database/seeds/scripts/load-seeds.js (new DDL must be wired —\n` +
      `see database/migrations/README.md), or tag data-only/obsolete history with a\n` +
      `\`-- status: data-only\` / \`-- status: obsolete\` header on the first line:\n  ` +
      offenders.join('\n  ')
  );
});

test('every file wired in ensureSchema exists on disk', () => {
  const seeds = readFileSync(seedsScript, 'utf8');
  const wired = [...seeds.matchAll(/runMigrationFile\('([^']+)'\)/g)].map((m) => m[1]);
  const onDisk = new Set(readdirSync(migrationsDir));

  const missing = wired.filter((f) => !onDisk.has(f));
  assert.deepEqual(
    missing,
    [],
    `ensureSchema() wires files that do not exist in database/migrations/:\n  ${missing.join('\n  ')}`
  );
});
