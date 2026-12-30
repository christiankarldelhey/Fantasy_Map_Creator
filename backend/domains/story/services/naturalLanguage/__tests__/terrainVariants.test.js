import { test } from 'node:test';
import assert from 'node:assert/strict';

import { resolveTerrainVariantRows } from '../terrainPhrases.js';

test('resolveTerrainVariantRows chooses the exterior face by tags without flattening lanes', () => {
  const rows = [{
    region_name: 'Eregion',
    category: 'hills',
    variants: [
      { id: 'base', phrases: ['Bare ridges rise toward the mountain wall.'] },
      { id: 'cold', tags: ['weather:cold'], phrases: ['The cold is sharp and clear.'] },
      { id: 'return', tags: ['entry:first'], phrases: ['The land is met for the first time.'] },
      { id: 'uneasy', tags: ['mood:uneasy'], phrases: ['The hollows hold the eye.'] },
    ],
  }];

  const resolved = resolveTerrainVariantRows(rows, {
    tagSetForRegion: () => new Set(['weather:cold', 'entry:first', 'mood:uneasy']),
    moodWord: 'uneasy',
  });

  assert.deepEqual(resolved.phrases.Eregion.hills, ['The cold is sharp and clear.']);
  assert.equal(resolved.materials.Eregion.hills.world.id, 'cold');
  assert.equal(resolved.materials.Eregion.hills.passage.id, 'return');
  assert.equal(resolved.materials.Eregion.hills.inner.id, 'uneasy');
  assert.equal(resolved.phrases.Eregion.hills.length, 1);
});

test('resolveTerrainVariantRows keeps legacy keyed variants as a migration fallback', () => {
  const rows = [{
    region_name: 'Fornost',
    category: 'hills',
    variants: [
      { id: 'base', phrases: ['bare downs'] },
      { id: 'cold', phrases: ['legacy cold downs'] },
    ],
  }];

  const resolved = resolveTerrainVariantRows(rows, {
    tagSetForRegion: () => new Set(['weather:cold']),
    variantOrder: ['cold', 'base'],
  });

  assert.deepEqual(resolved.phrases.Fornost.hills, ['legacy cold downs']);
  assert.equal(resolved.materials.Fornost, undefined);
});
