import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  materialiseVariantSelection,
  resolvePlaceVariantMaterials,
  selectVariants,
} from '../world/variantSelection.js';

test('selectVariants: World and Inner winners compose in separate lanes', () => {
  const variants = [
    { id: 'base', text: { en: 'the hollow' } },
    { id: 'snow-face', tags: ['weather:snow'], text: { en: 'the hollow in snow' } },
    { id: 'uneasy-face', tags: ['mood:uneasy'], text: { en: 'edges watched' } },
  ];

  const result = selectVariants(
    variants,
    new Set(['weather:snow', 'mood:uneasy', 'mood:fear']),
    { moodWord: 'uneasy' },
  );

  assert.equal(result.base.id, 'base');
  assert.equal(result.world.winner.id, 'snow-face');
  assert.equal(result.inner.winner.id, 'uneasy-face');
  assert.equal(result.passage.winner, null);
});

test('selectVariants: exact mood outranks its group regardless of authored order', () => {
  const variants = [
    { id: 'fear-face', tags: ['mood:fear'] },
    { id: 'uneasy-face', tags: ['mood:uneasy'] },
  ];

  const result = selectVariants(
    variants,
    new Set(['mood:uneasy', 'mood:fear']),
    { moodWord: 'uneasy' },
  );

  assert.equal(result.inner.winner.id, 'uneasy-face');
});

test('selectVariants: the highest cumulative Passage tag wins', () => {
  const variants = [
    { id: 'first-day-face', tags: ['region_day:1'] },
    { id: 'third-day-face', tags: ['region_day:3'] },
  ];

  const result = selectVariants(
    variants,
    new Set(['region_day:1', 'region_day:2', 'region_day:3']),
  );

  assert.equal(result.passage.winner.id, 'third-day-face');
});

test('selectVariants: a richer same-lane conjunction beats a thinner face', () => {
  const variants = [
    { id: 'snow-face', tags: ['weather:snow'] },
    { id: 'snow-night-face', tags: ['weather:snow', 'phase:night'] },
  ];

  const result = selectVariants(
    variants,
    new Set(['weather:snow', 'phase:night']),
  );

  assert.equal(result.world.winner.id, 'snow-night-face');
});

test('selectVariants: richer inner gating beats a bare exact mood', () => {
  const variants = [
    { id: 'uneasy-face', tags: ['mood:uneasy'] },
    { id: 'afraid-spent-face', tags: ['mood:fear', 'energy:spent'] },
  ];

  const result = selectVariants(
    variants,
    new Set(['mood:uneasy', 'mood:fear', 'energy:spent']),
    { moodWord: 'uneasy' },
  );

  assert.equal(result.inner.winner.id, 'afraid-spent-face');
});

test('selectVariants: not_tags count when detecting a cross-lane variant', () => {
  const variants = [
    { id: 'snow-unless-afraid', tags: ['weather:snow'], not_tags: ['mood:fear'] },
  ];

  const result = selectVariants(
    variants,
    new Set(['weather:snow', 'mood:uneasy', 'mood:fear']),
  );

  assert.equal(result.world.winner, null);
  assert.equal(result.invalid[0].reason, 'cross_lane');
});

test('selectVariants: a non-base variant without tags is invalid, not silently default', () => {
  const result = selectVariants(
    [{ id: 'cold', phrases: ['cold air'] }],
    new Set(['weather:snow']),
  );

  assert.equal(result.base, null);
  assert.equal(result.invalid[0].reason, 'missing_tags');
});

test('selectVariants: the trace explains the winner and the outranked faces', () => {
  const variants = [
    { id: 'snow-face', tags: ['weather:snow'] },
    { id: 'snow-night-face', tags: ['weather:snow', 'phase:night'] },
    { id: 'rain-face', tags: ['weather:rain'] },
  ];

  const result = selectVariants(
    variants,
    new Set(['weather:snow', 'phase:night']),
  );

  assert.deepEqual(result.world.winnerTrace.matchedTags, ['weather:snow', 'phase:night']);
  const outranked = result.world.discarded.find((d) => d.variant.id === 'snow-face');
  assert.equal(outranked.reason, 'outranked');
  const missed = result.world.discarded.find((d) => d.variant.id === 'rain-face');
  assert.equal(missed.reason, 'gate_missed');
  assert.deepEqual(missed.missingTags, ['weather:rain']);
});

test('selectVariants: base cannot carry gates', () => {
  const result = selectVariants(
    [{ id: 'base', tags: ['weather:snow'], phrases: ['not really base'] }],
    new Set(['weather:snow']),
  );

  assert.equal(result.base, null);
  assert.equal(result.invalid[0].reason, 'base_with_tags');
});

test('materialiseVariantSelection localizes faces without flattening the lanes', () => {
  const selection = selectVariants([
    { id: 'base', text: { en: 'the hollow', es: 'la hondonada' } },
    { id: 'snow-face', tags: ['weather:snow'], text: { en: 'snow face', es: 'cara de nieve' } },
    { id: 'uneasy-face', tags: ['mood:uneasy'], text: { en: 'uneasy face', es: 'cara inquieta' } },
  ], ['weather:snow', 'mood:uneasy'], { moodWord: 'uneasy' });

  const materials = materialiseVariantSelection(selection, { lang: 'es' });

  assert.equal(materials.base.text, 'la hondonada');
  assert.equal(materials.world.text, 'cara de nieve');
  assert.deepEqual(materials.world.matchedTags, ['weather:snow']);
  assert.equal(materials.passage, null);
  assert.equal(materials.inner.text, 'cara inquieta');
  assert.deepEqual(materials.inner.matchedTags, ['mood:uneasy']);
});

test('resolvePlaceVariantMaterials resolves a place against the exact scene moment', () => {
  const day = {
    date: '3019-03-15',
    climate: [
      { time: '1950-03-15 07:00:00', climate: { temperature_2m: 5, precipitation: 0, cloud_cover: 20, wind_speed_10m: 5 } },
      { time: '1950-03-15 16:00:00', climate: { temperature_2m: 0, precipitation: 0.6, cloud_cover: 90, wind_speed_10m: 15 } },
    ],
    biomes: [{ type: 'grassland' }],
    altitude: [],
  };
  const loc = {
    id: 'E-04',
    hour_float: 16,
    passage_tags: ['entry:first'],
    presence_variants: [
      { id: 'base', text: { en: 'A round hollow below the plain.' } },
      { id: 'rain-face', tags: ['weather:rain'], text: { en: 'Rain threads the hollow.' } },
      { id: 'snow-face', tags: ['weather:snow'], text: { en: 'Snow lies along the rim.' } },
      { id: 'first-face', tags: ['entry:first'], text: { en: 'The first sight of it is sharp.' } },
      { id: 'uneasy-face', tags: ['mood:uneasy'], text: { en: 'The hollows hold the eye.' } },
    ],
  };

  const resolved = resolvePlaceVariantMaterials(loc, {
    day,
    moodWord: 'uneasy',
    state: { energy: 80, shadow: 0 },
  });

  assert.equal(resolved.materials.world.id, 'snow-face');
  assert.equal(resolved.materials.passage.id, 'first-face');
  assert.equal(resolved.materials.inner.id, 'uneasy-face');
  assert.equal(resolved.momentTags.includes('phase:afternoon'), true);
  assert.equal(resolved.momentTags.includes('phase:morning'), false);
  assert.equal(resolved.momentTags.includes('weather:snow'), true);
});
