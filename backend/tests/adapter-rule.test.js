import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, dirname, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

// ---------------------------------------------------------------------------
// The adapter rule (#221), from backend/domains/README.md:
//
//   a file inside one domain's services/ must never import another domain's
//   services/ directly — calls between domains go through adapters/*Client.js
//
// This test scans every services/ file and fails on any cross-domain
// services/ import, so the rule stops depending on reviewers remembering it.
// ---------------------------------------------------------------------------

const backendRoot = join(dirname(fileURLToPath(import.meta.url)), '..');
const domainsDir = join(backendRoot, 'domains');
const IMPORT_RE = /from\s+['"]([^'\"]+)['"]/g;

function* walk(dir) {
  for (const entry of readdirSync(dir)) {
    const path = join(dir, entry);
    if (statSync(path).isDirectory()) {
      if (entry !== 'node_modules') yield* walk(path);
    } else if (entry.endsWith('.js')) {
      yield path;
    }
  }
}

test('no services/ file imports another domain\'s services/ directly', () => {
  const violations = [];

  for (const path of walk(domainsDir)) {
    const rel = relative(domainsDir, path);
    const parts = rel.split(sep);
    const domain = parts[0];
    if (!parts.includes('services') || rel.includes('__tests__')) continue;

    const src = readFileSync(path, 'utf8');
    for (const match of src.matchAll(IMPORT_RE)) {
      const imp = match[1];
      if (!imp.startsWith('.')) continue;
      const target = join(dirname(path), imp);
      const targetParts = relative(domainsDir, target).split(sep);
      if (
        targetParts.length > 2 &&
        targetParts[0] !== domain &&
        targetParts[1] === 'services'
      ) {
        violations.push(
          `${relative(backendRoot, path)} imports ${relative(backendRoot, target)}`
        );
      }
    }
  }

  assert.deepEqual(
    violations,
    [],
    `${violations.length} cross-domain services/ import(s) — route them through the\n` +
      `domain's adapters/*Client.js (see backend/domains/README.md):\n  ` +
      violations.join('\n  ')
  );
});
