import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  isFeasible,
  successProbability,
  effectsToShelter,
  effectsToCommands,
  applyOvernightOutcome,
  outcomeEvent, situationEvent,
  applyWound,
  forksNow,
  tagVariantFilter,
} from '../world/interactionEngine.js';

// ---------------------------------------------------------------------------
// ADR-0022 — threats fork on the road; a wound is a typed effect
// ---------------------------------------------------------------------------

const pool = (form, offerWindow = false) => ({
  offerWindow,
  encounter: { interaction: { form } },
});

test('forksNow: a threat contests where it struck, on the road', () => {
  assert.equal(forksNow(pool('attacks')), true);
  assert.equal(forksNow(pool('sudden_peril')), true);
});

test('forksNow: any other fork still waits for the shelter window', () => {
  assert.equal(forksNow(pool('confronts')), false);
  assert.equal(forksNow(pool('brief_exchange')), false);
  assert.equal(forksNow(pool('brief_exchange', true)), true);
});

test('applyWound: the wound lands on the encounter outcome, worst wins', () => {
  const enc = { interaction: { form: 'attacks' } };
  applyWound(enc, [{ type: 'wound', level: 'wounded' }]);
  assert.equal(enc.interaction.outcome, 'wounded');
  applyWound(enc, [{ type: 'wound', level: 'badly wounded' }]);
  applyWound(enc, [{ type: 'wound', level: 'wounded' }]);
  assert.equal(enc.interaction.outcome, 'badly wounded');
});

test('applyWound: an attack never kills — slain is not a wound', () => {
  const enc = { interaction: { form: 'attacks' } };
  applyWound(enc, [{ type: 'wound', level: 'slain' }, { type: 'meal' }]);
  assert.equal(enc.interaction.outcome, undefined);
});

// ---------------------------------------------------------------------------
// Feasibility — the host's gate (ADR-0019): skill floors and what can be paid
// ---------------------------------------------------------------------------

test('isFeasible: skill.min gates on the character skill column', () => {
  const i = { skill: { name: 'persuasion', min: 4 }, outcomes: { success: { effects: [] } } };
  assert.equal(isFeasible(i, { skills: { skill_persuasion: 5 }, coins: 0 }), true);
  assert.equal(isFeasible(i, { skills: { skill_persuasion: 3 }, coins: 0 }), false);
  assert.equal(isFeasible(i, { skills: {}, coins: 0 }), false);
});

test('isFeasible: coin cost on success must be payable', () => {
  const i = {
    outcomes: { success: { effects: [{ type: 'coins', amount: -3 }] } },
  };
  assert.equal(isFeasible(i, { skills: {}, coins: 5 }), true);
  assert.equal(isFeasible(i, { skills: {}, coins: 3 }), true);
  assert.equal(isFeasible(i, { skills: {}, coins: 2 }), false);
});

test('isFeasible: gifts and free options are always feasible', () => {
  const gift = { outcomes: { success: { effects: [{ type: 'coins', amount: 2 }] } } };
  assert.equal(isFeasible(gift, { skills: {}, coins: 0 }), true);
  assert.equal(isFeasible({ outcomes: { success: { effects: [] } } }, { skills: {}, coins: 0 }), true);
});

// ---------------------------------------------------------------------------
// p_success — the honest read the Mind weighs
// ---------------------------------------------------------------------------

test('successProbability: no difficulty authored → 1', () => {
  assert.equal(successProbability({ skill: { name: 'x' } }, {}), 1.0);
  assert.equal(successProbability({}, {}), 1.0);
});

test('successProbability: rises with skill, clamps to [0.05, 1]', () => {
  const at0 = successProbability({ skill: { name: 's', difficulty: 5 } }, { skills: { skill_s: 0 } });
  const at8 = successProbability({ skill: { name: 's', difficulty: 5 } }, { skills: { skill_s: 8 } });
  assert.ok(at8 > at0);
  assert.equal(at8, 1);
  assert.ok(at0 >= 0.05);
});

// ---------------------------------------------------------------------------
// Typed effects → the day's rails
// ---------------------------------------------------------------------------

test('effectsToShelter: decomposed overnight_shelter atoms', () => {
  const shelter = effectsToShelter([
    { type: 'lodging', name: 'The Prancing Pony', indoor: true },
    { type: 'rest', quality: 1.4 },
    { type: 'shadow', amount: -0.05 },
    { type: 'coins', amount: -3 },
    { type: 'meal', slug: 'stew', food: 30 },
    { type: 'water', refill: true },
  ]);
  assert.equal(shelter.name, 'The Prancing Pony');
  assert.equal(shelter.indoor, true);
  assert.equal(shelter.rest_quality, 1.4);
  assert.equal(shelter.shadow_effect, -0.05);
  assert.equal(shelter.lodging_cost, 3);
  assert.equal(shelter.meal, true);
  assert.equal(shelter.meal_slug, 'stew');
  assert.equal(shelter.water, true);
});

test('effectsToCommands: outside a shelter every atom becomes a command', () => {
  const cmds = effectsToCommands([
    { type: 'meal', slug: 'bread', food: 20 },
    { type: 'water', refill: true },
    { type: 'coins', amount: 4 },
    { type: 'item', slug: 'torch', qty: 1 },
    { type: 'heal' },
  ]);
  assert.deepEqual(cmds.map((c) => c.type),
    ['meal', 'water_refill', 'coins', 'item', 'heal']);
});

test('effectsToCommands: in shelter, meal/water ride the shelter not commands', () => {
  const cmds = effectsToCommands([
    { type: 'meal', slug: 'stew' },
    { type: 'water', refill: true },
    { type: 'coins', amount: 4 },
  ], { inShelter: true });
  assert.deepEqual(cmds, [{ type: 'coins', amount: 4 }]);
});

test('effectsToCommands: coin cost is a shelter concern, never a command', () => {
  const cmds = effectsToCommands([{ type: 'coins', amount: -3 }]);
  assert.deepEqual(cmds, []);
});

// ---------------------------------------------------------------------------
// applyOvernightOutcome — the night's own Situation
// ---------------------------------------------------------------------------

test('applyOvernightOutcome: rewrites the night fields in place', () => {
  const day = {
    overnight_location: { name: 'Old Bridge', type: 'landmark', indoor: false },
    overnight_interaction: { id: 'ovn:x', rest_quality: 0.8, shadow_effect: 0 },
    commands: [],
  };
  applyOvernightOutcome(day, {
    effects: [
      { type: 'lodging', name: 'The Prancing Pony', indoor: true },
      { type: 'rest', quality: 1.4 },
      { type: 'shadow', amount: -0.05 },
      { type: 'coins', amount: -3 },
      { type: 'meal', slug: 'stew' },
    ],
    text: { en: 'A warm bed upstairs.' },
  });
  assert.equal(day.overnight_location.name, 'The Prancing Pony');
  assert.equal(day.overnight_location.indoor, true);
  assert.equal(day.overnight_interaction.rest_quality, 1.4);
  assert.equal(day.overnight_interaction.shadow_effect, -0.05);
  // The night IS the place: the narration record id survives the rewrite.
  assert.equal(day.overnight_interaction.id, 'ovn:x');
  // Cost + meal ride shelter_choice so resolveDayState's lodging path pays.
  assert.equal(day.shelter_choice.lodging_cost, 3);
  assert.equal(day.shelter_choice.meal, true);
});

test('applyOvernightOutcome: a night with no lodging keeps the spot', () => {
  const day = {
    overnight_location: { name: 'Wildwood verge', indoor: false },
    overnight_interaction: { id: 'ovn:y', rest_quality: 0.8, shadow_effect: 0.1 },
  };
  applyOvernightOutcome(day, { effects: [{ type: 'rest', quality: 1.0 }] });
  assert.equal(day.overnight_location.name, 'Wildwood verge');
  assert.equal(day.overnight_interaction.rest_quality, 1.0);
  assert.equal(day.overnight_interaction.shadow_effect, 0.1);
});

// ---------------------------------------------------------------------------
// outcomeEvent — the choice as a wire event
// ---------------------------------------------------------------------------

const _day = { day_number: 1, regions: [{ name: 'Sandariand' }] };
const _interaction = {
  id: 'cnt:x:sit:sole', act: 'avoid',
  outcomes: { success: { text: { en: 'Takes the ford upstream.' } } },
};

test('outcomeEvent: the reading is the resolution alone', () => {
  // ADR-0023: situation and outcome are separate events now — the
  // situation's lead-in is told before the break, the outcome after,
  // and the choosing itself is never narrated.
  const pool = {
    situation_id: 'cnt:x:sit', subject: 'entity:bandits',
    encounter: {
      entity: { name: 'Brigands & Outlaws', danger: 3 },
      interaction: {
        dialogue_content: {
          npc_attitude: 'He saw them before they saw him.',
        },
      },
    },
  };
  const e = outcomeEvent(_day, pool, _interaction, 'success',
    _interaction.outcomes.success);
  assert.equal(e.type, 'outcome');
  assert.equal(e.reading, 'Takes the ford upstream.');
});

test('situationEvent: the fork arising carries tension and intensity', () => {
  const pool = {
    kind: 'contact', situation_id: 'cnt:x:sit', subject: 'entity:bandits',
    hour: 18, phase: 'evening',
    encounter: {
      entity: { name: 'Brigands & Outlaws', danger: 3 },
      interaction: {
        form: 'attacks', intensity: 4,
        dialogue_content: { tension: 'They fan out across the ford.' },
      },
    },
  };
  const e = situationEvent(_day, pool);
  assert.equal(e.type, 'situation');
  assert.equal(e.id, 'd1:sit:cnt:x:sit');
  assert.equal(e.reading, 'They fan out across the ford.');
  assert.equal(e.intensity, 4);
  assert.equal(e.when.hour, 18);
  assert.equal(e.data.entity, 'bandits');
});

test('situationEvent: thin seeds carry no reading rather than a seed key', () => {
  const pool = {
    kind: 'ambient', situation_id: 'ad1_stay_offer', subject: null,
    hour: 15, phase: 'afternoon', placeSlug: 'the_prancing_pony',
  };
  const e = situationEvent(_day, pool);
  assert.equal(e.reading, undefined);
  assert.equal(e.intensity, undefined);
});

test('situationEvent: the encounter voice is not borrowed as framing', () => {
  const pool = {
    kind: 'contact', situation_id: 'cnt:y:sit', subject: 'entity:oak',
    hour: 10, phase: 'morning', placeSlug: 'some_place',
    encounter: {
      entity: { name: 'Oak' },
      interaction: {
        form: 'scenery',
        prose_hint: 'It has been watching this junction for a very long time.',
        dialogue_content: {},
      },
    },
  };
  const e = situationEvent(_day, pool);
  // The prose_hint and the entity name render inside the encounter's own
  // beat; the situation parroting them told the same line twice.
  assert.equal(e.reading, undefined);
});

test('tagVariantFilter: a matched variant takes its own base row place', () => {
  const base = { id: 'sit:listen', need_tags: [] };
  const variant = {
    id: 'sit:listen:fear', need_tags: ['mood:fear'],
    payload: { variant_of: 'sit:listen' },
  };
  const tagSet = new Set(['mood:afraid', 'mood:fear']);
  const rows = tagVariantFilter([base, variant], tagSet);
  assert.deepEqual(rows.map((r) => r.id), ['sit:listen:fear']);
});

test('tagVariantFilter: the fork shape never collapses — other options survive', () => {
  const listen = { id: 'sit:listen', need_tags: [] };
  const listenFear = {
    id: 'sit:listen:fear', need_tags: ['mood:fear'],
    payload: { variant_of: 'sit:listen' },
  };
  const walkOn = { id: 'sit:walk_on', need_tags: [] };
  const tagSet = new Set(['mood:afraid', 'mood:fear']);
  const rows = tagVariantFilter([listen, listenFear, walkOn], tagSet);
  assert.deepEqual(rows.map((r) => r.id).sort(), ['sit:listen:fear', 'sit:walk_on']);
});

test('tagVariantFilter: the base stands when the gate fails, the variant never exists', () => {
  const base = { id: 'sit:listen', need_tags: [] };
  const variant = {
    id: 'sit:listen:fear', need_tags: ['mood:fear'],
    payload: { variant_of: 'sit:listen' },
  };
  const tagSet = new Set(['mood:calm', 'mood:peace']);
  const rows = tagVariantFilter([base, variant], tagSet);
  assert.deepEqual(rows.map((r) => r.id), ['sit:listen']);
});

test('tagVariantFilter: without a tagset variants never leak', () => {
  const base = { id: 'sit:listen', need_tags: [] };
  const variant = {
    id: 'sit:listen:fear', need_tags: ['mood:fear'],
    payload: { variant_of: 'sit:listen' },
  };
  assert.deepEqual(tagVariantFilter([base, variant], null).map((r) => r.id), ['sit:listen']);
});

test('tagVariantFilter: partially matched gates do not fire', () => {
  const variant = {
    id: 'v', need_tags: ['mood:fear', 'weather:rain'],
    payload: { variant_of: 'base' },
  };
  const tagSet = new Set(['mood:fear']);
  assert.equal(tagVariantFilter([variant], tagSet).length, 0);
});

test('tagVariantFilter: a gated row that is nobodys variant is a plain gate', () => {
  const gatedRow = { id: 'g', need_tags: ['weather:rain'] };
  const plain = { id: 'p', need_tags: [] };
  const rain = new Set(['weather:rain']);
  const clear = new Set(['weather:clear']);
  assert.deepEqual(tagVariantFilter([gatedRow, plain], rain).map((r) => r.id), ['g', 'p']);
  assert.deepEqual(tagVariantFilter([gatedRow, plain], clear).map((r) => r.id), ['p']);
});

test('tagVariantFilter: legacy soft tags never gate — the wolf fork always stands', () => {
  // The wolf attack rows carry risk:bold / risk:cautious as disposition
  // labels for the Mind's weighing. They predate the gate semantics:
  // every traveller must face the fork whatever their tags.
  const defy = { id: 'sit:face_them_down', need_tags: ['risk:bold'] };
  const avoid = { id: 'sit:slip_out_of_sight', need_tags: ['risk:cautious'] };
  const noTags = new Set(['mood:calm']);
  const rows = tagVariantFilter([defy, avoid], noTags);
  assert.deepEqual(rows.map((r) => r.id).sort(), ['sit:face_them_down', 'sit:slip_out_of_sight']);
  // And without any tagset at all they stand too.
  assert.equal(tagVariantFilter([defy, avoid], null).length, 2);
});
