import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, dirname, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

// ---------------------------------------------------------------------------
// The route-SQL ratchet (#222), from backend/domains/README.md:
//
//   routes validate and respond; SQL lives in services/ or *Reads.js files
//
// 103 direct queries live in routes today. No big-bang refactor — but the
// number must never go up. This test fails if it does. When a PR moves
// queries out of a route, it lowers CAP in the same commit.
// ---------------------------------------------------------------------------

const CAP = 103;

const backendRoot = join(dirname(fileURLToPath(import.meta.url)), '..');
const domainsDir = join(backendRoot, 'domains');
const QUERY_RE = /\b(?:pool|client)\.query\s*\(/g;

function* walk(dir) {
  for (const entry of readdirSync(dir)) {
    const path = join(dir, entry);
    if (statSync(path).isDirectory()) {
      yield* walk(path);
    } else if (entry.endsWith('.js')) {
      yield path;
    }
  }
}

test('direct SQL queries in routes never exceed the ratchet cap', () => {
  let total = 0;
  const perFile = [];

  for (const path of walk(domainsDir)) {
    const rel = relative(domainsDir, path);
    const parts = rel.split(sep);
    if (!parts.includes('routes') || rel.includes('__tests__')) continue;

    const count = (readFileSync(path, 'utf8').match(QUERY_RE) || []).length;
    if (count > 0) {
      total += count;
      perFile.push(`${count} ${relative(backendRoot, path)}`);
    }
  }

  assert.ok(
    total <= CAP,
    `${total} direct pool/client queries in routes — the cap is ${CAP} and only goes down.\n` +
      `Move the new query into a services/ module (often a *Reads.js) and call it\n` +
      `from the route instead. If this PR reduced the count, lower CAP in this file.\n` +
      `Current distribution:\n  ${perFile.sort((a, b) => parseInt(b) - parseInt(a)).join('\n  ')}`
  );
});
