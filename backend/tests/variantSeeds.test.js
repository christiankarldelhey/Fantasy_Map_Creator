import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

import { LANE_BY_FAMILY } from '../domains/game/services/world/variantSelection.js';

function readJson(path) {
  return JSON.parse(fs.readFileSync(new URL(path, import.meta.url), 'utf8'));
}

const narration = readJson('../../database/seeds/data/json/narration.json').records;
const registry = readJson('../../database/seeds/data/json/tags.json').families;

const PILOT_IDS = ['dep:reg:70', 'dep:biome:70:hills'];

function tagExists(tag) {
  const [family, value] = String(tag || '').split(':');
  const spec = registry[family];
  if (!spec || !value) return false;
  if (Array.isArray(spec.values)) return spec.values.includes(value);
  if (spec.pattern) return new RegExp(`^${spec.pattern}$`).test(value);
  return false;
}

function variantLane(variant) {
  const lanes = new Set();
  for (const tag of [...(variant.tags || []), ...(variant.not_tags || [])]) {
    const family = String(tag).split(':')[0];
    if (LANE_BY_FAMILY[family]) lanes.add(LANE_BY_FAMILY[family]);
  }
  return lanes;
}

test('Eregion pilot variants use explicit registered single-lane gates', () => {
  const problems = [];
  for (const id of PILOT_IDS) {
    const record = narration.find((r) => r.id === id);
    assert.ok(record, `${id} exists`);
    for (const [index, variant] of (record.variants || []).entries()) {
      const label = `${id} variant ${index} (${variant.id ?? 'no-id'})`;
      const isBase = [variant.id, variant.key].flat().includes('base');
      if (isBase && ((variant.tags || []).length || (variant.not_tags || []).length)) {
        problems.push(`${label}: base carries gates`);
      }
      if (!isBase && !(variant.tags || []).length) {
        problems.push(`${label}: conditional variant has no tags`);
      }
      for (const tag of [...(variant.tags || []), ...(variant.not_tags || [])]) {
        if (!tagExists(tag)) problems.push(`${label}: unknown tag ${tag}`);
      }
      const lanes = variantLane(variant);
      if (!isBase && lanes.size !== 1) {
        problems.push(`${label}: expected one lane, got ${lanes.size}`);
      }
    }
  }
  assert.deepEqual(problems, []);
});

test('Eregion regional cold outranks the season by deliberate authored order', async () => {
  const { selectVariants } = await import('../domains/game/services/world/variantSelection.js');
  const record = narration.find((r) => r.id === 'dep:reg:70');
  const selection = selectVariants(
    record.variants,
    new Set(['season:winter', 'weather:cold']),
  );
  assert.equal(selection.world.winner.id, 'cold');
});

test('Eregion pilot matrix composes passage and inner faces in separate lanes', async () => {
  const { selectVariants } = await import('../domains/game/services/world/variantSelection.js');
  const region = narration.find((r) => r.id === 'dep:reg:70');
  const hills = narration.find((r) => r.id === 'dep:biome:70:hills');

  const firstFear = selectVariants(
    region.variants,
    new Set(['entry:first', 'mood:uneasy', 'mood:fear']),
    { moodWord: 'uneasy' },
  );
  assert.equal(firstFear.passage.winner.id, 'first-crossing');
  assert.equal(firstFear.inner.winner.id, 'fearful-attention');

  const returnPeace = selectVariants(
    hills.variants,
    new Set(['entry_count:1', 'entry_count:2', 'mood:content', 'mood:peace']),
    { moodWord: 'content' },
  );
  assert.equal(returnPeace.passage.winner.id, 'returning-slopes');
  assert.equal(returnPeace.inner.winner.id, 'peaceful-slopes');
});
