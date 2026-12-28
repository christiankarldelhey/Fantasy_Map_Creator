import { test } from 'node:test';
import assert from 'node:assert/strict';
import { eligible, selectHappening, happeningTagSet } from '../world/placeHappenings.js';

const afraid = { id: 'sing_afraid', tags: ['mood:afraid'] };
const fear = { id: 'sing_fear', tags: ['mood:fear'] };
const fearSpring = { id: 'sing_fear_spring', tags: ['mood:fear', 'season:spring'] };
const plain = { id: 'sing_default', tags: [] };

test('eligibility: every gate present, no veto', () => {
  const tagSet = new Set(['mood:afraid', 'mood:fear', 'season:spring']);
  assert.equal(eligible(afraid, tagSet), true);
  assert.equal(eligible(fear, tagSet), true);
  assert.equal(eligible(plain, tagSet), true);
  assert.equal(eligible({ id: 'x', tags: ['mood:calm'] }, tagSet), false);
  assert.equal(eligible({ id: 'y', tags: [], not_tags: ['mood:fear'] }, tagSet), false);
});

test('exact mood outranks the group gate at equal tag count', () => {
  const picked = selectHappening([fear, afraid, plain], { moodWord: 'afraid', rng: () => 0 });
  assert.equal(picked.id, 'sing_afraid');
});

test('exactness is the first precedence, ahead of richer gating', () => {
  // A group-gate dressed in season still yields to the bare exact word —
  // the exact statement is the more precise reading of the moment.
  const picked = selectHappening([fearSpring, afraid], { moodWord: 'afraid', rng: () => 0 });
  assert.equal(picked.id, 'sing_afraid');
});

test('among group gates the more specific wins', () => {
  const picked = selectHappening([fear, fearSpring, plain], { moodWord: 'uneasy', rng: () => 0 });
  assert.equal(picked.id, 'sing_fear_spring');
});

test('the default is the floor when nothing is gated on the moment', () => {
  const picked = selectHappening([plain], { moodWord: 'steady', rng: () => 0 });
  assert.equal(picked.id, 'sing_default');
});

test('an empty eligible set fires nothing — the silence is also the place', () => {
  assert.equal(selectHappening([], { moodWord: 'afraid' }), null);
});

test('ties rotate by rng rather than always speaking first', () => {
  const twinA = { id: 'a', tags: ['mood:fear'] };
  const twinB = { id: 'b', tags: ['mood:fear'] };
  assert.equal(selectHappening([twinA, twinB], { moodWord: 'afraid', rng: () => 0 }).id, 'a');
  assert.equal(selectHappening([twinA, twinB], { moodWord: 'afraid', rng: () => 0.99 }).id, 'b');
});

test('tag set of the moment: body from the projected state, mood exact + group', () => {
  const day = {
    date: '3019-03-15',
    variant_order: ['rain'],
    biomes: [{ type: 'grassland' }],
    altitude: [],
  };
  const tags = happeningTagSet({
    day,
    projected: { energy: 25, shadow: 10 },
    moodWord: 'uneasy',
    regionStayTags: ['region_day:2'],
  });
  assert.equal(tags.has('mood:uneasy'), true);
  assert.equal(tags.has('mood:fear'), true);
  assert.equal(tags.has('weather:rain'), true);
  assert.equal(tags.has('mind:fatigue'), true, 'exhausted on the road counts at resolution');
  assert.equal(tags.has('region_day:2'), true);
});

test('a fresh body and a steady mind emit no fatigue, no mood tags', () => {
  const tags = happeningTagSet({
    day: { date: '3019-03-15', variant_order: [], biomes: [], altitude: [] },
    projected: { energy: 90, shadow: 0 },
    moodWord: 'steady',
    regionStayTags: [],
  });
  assert.equal(tags.has('mind:fatigue'), false);
  assert.equal([...tags].some((t) => t.startsWith('mood:')), false);
});
