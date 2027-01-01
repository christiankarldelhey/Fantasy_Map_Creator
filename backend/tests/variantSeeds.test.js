import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

import { LANE_BY_FAMILY } from '../domains/game/services/world/variantSelection.js';

function readJson(path) {
  return JSON.parse(fs.readFileSync(new URL(path, import.meta.url), 'utf8'));
}

const narration = readJson('../../database/seeds/data/json/narration.json').records;
const placesData = readJson('../../database/seeds/data/json/places.json');
const places = Array.isArray(placesData) ? placesData : placesData.records || placesData.places || [];
const registry = readJson('../../database/seeds/data/json/tags.json').families;

const PILOT_IDS = [
  'dep:reg:70',
  'dep:biome:70:hills',
  'dep:biome:70:forest',
  'dep:biome:70:road',
  'dep:biome:70:trail',
];
const PILOT_PLACE_IDS = ['E-00', 'E-01', 'E-07'];

function pilotRecords() {
  return [
    ...PILOT_IDS.map((id) => [id, narration.find((r) => r.id === id)]),
    ...PILOT_PLACE_IDS.map((id) => [id, places.find((r) => r.id === id)]),
  ];
}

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
  for (const [id, record] of pilotRecords()) {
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

test('E-00 summer face exists in its own right — OR by duplication, never by AND', async () => {
  const { selectVariants } = await import('../domains/game/services/world/variantSelection.js');
  const e00 = places.find((r) => r.id === 'E-00');
  // Before the duplication the summer reading was unreachable: the shared
  // variant gated on season:spring only, and spring+summer can never both
  // hold. Each season now owns a copy of the face.
  for (const [season, expected] of [['spring', 'spring'], ['summer', 'summer'], ['autumn', 'autumn'], ['winter', 'winter']]) {
    const ground = ['spring', 'summer'].includes(season) ? 'ground:soft' : 'ground:hard';
    const selection = selectVariants(
      e00.variants,
      new Set([`season:${season}`, ground]),
    );
    assert.equal(selection.world.winner?.id, expected, `${season} selects its own face`);
  }
  // The wrong ground vetoes the face entirely — the gate is a conjunction.
  const noFace = selectVariants(e00.variants, new Set(['season:summer', 'ground:hard']));
  assert.equal(noFace.world.winner, null);
});

test('E-07 the city composes passage and inner, and the return vetoes the first sight', async () => {
  const { selectVariants } = await import('../domains/game/services/world/variantSelection.js');
  const e07 = places.find((r) => r.id === 'E-07');

  // First regional stay, never told: the first sight speaks, fear modulates.
  const firstFear = selectVariants(
    e07.variants,
    new Set(['entry:first', 'mood:worried', 'mood:fear']),
    { moodWord: 'worried' },
  );
  assert.equal(firstFear.passage.winner?.id, 'first-sight');
  assert.equal(firstFear.inner.winner?.id, 'fearful-city');

  // Passed the city on an earlier day of the SAME first stay: entry:first
  // still holds (region scope) but the place is a return — the return wins
  // and the first sight is vetoed, or the traveller would be told a lie.
  const returnDuringFirstStay = selectVariants(
    e07.variants,
    new Set(['entry:first', 'entry:return', 'mood:content', 'mood:peace']),
    { moodWord: 'content' },
  );
  assert.equal(returnDuringFirstStay.passage.winner?.id, 'the-return');
  assert.equal(returnDuringFirstStay.inner.winner?.id, 'peaceful-city');

  // The cold face fires on the emitted tag — weather:cold, not the dead
  // weather:frost the seed once carried.
  const cold = selectVariants(e07.variants, new Set(['weather:cold']));
  assert.equal(cold.world.winner?.id, 'cold');
});

test('E-01 seasonal faces stand alone per season and the road is known on return', async () => {
  const { selectVariants } = await import('../domains/game/services/world/variantSelection.js');
  const e01 = places.find((r) => r.id === 'E-01');

  const winter = selectVariants(e01.variants, new Set(['season:winter', 'ground:hard']));
  assert.equal(winter.world.winner?.id, 'winter');
  const summer = selectVariants(e01.variants, new Set(['season:summer', 'ground:soft']));
  assert.equal(summer.world.winner?.id, 'summer');

  const ret = selectVariants(e01.variants, new Set(['entry:return']));
  assert.equal(ret.passage.winner?.id, 'returning-road');
});

test('Shire migrated variants use explicit registered single-lane gates', () => {
  const problems = [];
  const ids = ['dep:reg:85', 'dep:biome:85:trail'];
  const records = [
    ...ids.map((id) => [id, narration.find((r) => r.id === id)]),
    ['SH-17', places.find((r) => r.id === 'SH-17')],
  ];
  for (const [id, record] of records) {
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

test('SH-17 the gate closes at night and only at night', async () => {
  const { selectVariants } = await import('../domains/game/services/world/variantSelection.js');
  const sh17 = places.find((r) => r.id === 'SH-17');
  const night = selectVariants(sh17.variants, new Set(['season:autumn', 'phase:night']));
  assert.ok(night.world.winner, 'the night face speaks at night');
  const morning = selectVariants(sh17.variants, new Set(['season:autumn', 'phase:morning']));
  assert.equal(morning.world.winner, null, 'no face by day — the base presence carries it');
});
