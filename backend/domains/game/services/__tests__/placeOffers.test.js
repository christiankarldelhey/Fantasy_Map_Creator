import { test } from 'node:test';
import assert from 'node:assert/strict';
import { happeningSituations, offerSituations, happeningCandidates } from '../world/placeHappenings.js';
import { placeOfferPools, placePools } from '../world/interactionEngine.js';
import { segmentDay } from '../world/sceneSegments.js';

// ---------------------------------------------------------------------------
// Place offers (ADR-0024 stage three) — the player's fork inside a place.
// A happening happens TO the traveller and resolves :sole; an offer is a
// decision the day cuts at. Both are explicit: happenings carry
// `happening: true`, offers carry `offer: true`. The 388 legacy offer-shaped
// situations stay inert until their region's curation pass marks them.
// ---------------------------------------------------------------------------

const happening = { id: 'velada', happening: true, tags: [] };
const offer = { id: 'look_offer', offer: true, when: { en: 'inside' }, situation: { en: 'The place waits.' } };
const legacyUnmarked = { id: 'legacy_offer', when: { en: 'inside' }, situation: { en: 'Legacy.' } };

test('the split: happenings and offers are disjoint, legacy unmarked is neither', () => {
  const all = [happening, offer, legacyUnmarked];
  assert.deepEqual(happeningSituations(all).map((s) => s.id), ['velada']);
  assert.deepEqual(offerSituations(all).map((s) => s.id), ['look_offer']);
});

const placeDay = (situations, over = {}) => ({
  biomes: [], altitude: [], variant_order: [],
  locations: [{
    id: 99, name: { en: 'The hollow' }, entered: true, hostile: false,
    narration_id: 'E-04', hour_float: 7,
    happening_situations: situations,
    ...over,
  }],
});

test('the happening pool ignores offers — the poisoning is gone', () => {
  const day = placeDay([happening, offer]);
  const pools = placePools(day);
  assert.equal(pools.length, 1);
  // The location carries the raw list (the firing mark must persist on
  // it); the resolution seam reads only genuine happenings.
  assert.deepEqual(
    happeningCandidates(pools[0].location, new Set()).map((s) => s.id),
    ['velada'],
  );
});

test('a place with only offers builds no happening pool', () => {
  assert.equal(placePools(placeDay([offer])).length, 0);
});

test('offer pools: one per place with a marked offer, row-filtered to its situation', () => {
  const pools = placeOfferPools(placeDay([happening, offer, legacyUnmarked]));
  assert.equal(pools.length, 1);
  assert.equal(pools[0].kind, 'place_offer');
  assert.equal(pools[0].situation_id, 'look_offer');
  assert.equal(pools[0].hour, 7);
  const rows = [
    { id: 'look_offer:mirar', payload: { situation: 'look_offer' } },
    { id: 'velada:sole', payload: { situation: 'velada' } },
  ];
  assert.deepEqual(rows.filter(pools[0].rowFilter).map((r) => r.id), ['look_offer:mirar']);
});

test('legacy unmarked offers build no pool — curation opts in explicitly', () => {
  assert.equal(placeOfferPools(placeDay([legacyUnmarked])).length, 0);
});

test('a fired offer does not pool again', () => {
  assert.equal(placeOfferPools(placeDay([offer], { fired_offer: 'look_offer' })).length, 0);
});

test('a merely sighted place offers nothing', () => {
  const day = placeDay([offer], { entered: false, visited: false });
  assert.equal(placeOfferPools(day).length, 0);
});

// --- the fork reaches the segmentation -------------------------------------

const stubFetch = (bag) => async ({ placesNarrationId }) => bag[placesNarrationId] ?? [];
const optRow = (id) => ({
  id, act: 'avoid', label: null, skill: null,
  outcomes: { success: { effects: [] } },
  payload: { situation: 'look_offer' },
});

test('a two-option offer cuts the day at the place hour', async () => {
  const day = placeDay([offer]);
  const rows = {
    'E-04': [optRow('look_offer:mirar el reborde'), optRow('look_offer:seguir viaje')],
  };
  const { forks } = await segmentDay(day, { fetchRows: stubFetch(rows) });
  assert.equal(forks.length, 1);
  assert.equal(forks[0].kind, 'place_offer');
  assert.equal(forks[0].situationId, 'look_offer');
  assert.equal(forks[0].hour, 7);
  assert.deepEqual(
    forks[0].options.map((o) => o.label),
    ['mirar el reborde', 'seguir viaje'],
  );
});

test('a single-option offer does not fork — the mind resolves it walking', async () => {
  const day = placeDay([offer]);
  const rows = { 'E-04': [optRow('look_offer:mirar')] };
  const { forks } = await segmentDay(day, { fetchRows: stubFetch(rows) });
  assert.equal(forks.length, 0);
});
