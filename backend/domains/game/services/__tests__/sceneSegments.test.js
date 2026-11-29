import { test } from 'node:test';
import assert from 'node:assert/strict';
import { segmentDay } from '../world/sceneSegments.js';

// ---------------------------------------------------------------------------
// ADR-0023 — the day cut into scenes at its forks. The cut is structural:
// every situation with two or more options that contests now, in narrative
// order. `fetchRows` is stubbed — the segmentation is a pure function of
// the day plus the interaction rows.
// ---------------------------------------------------------------------------

// A row-bag keyed by narration id: the stub fetcher reads whichever id the
// pool's parent carries.
const stubFetch = (bag) => async ({ placesNarrationId, entitiesNarrationId }) =>
  bag[placesNarrationId ?? entitiesNarrationId] ?? [];

const opt = (id, label, skillName = null) => ({
  id,
  act: 'defy',
  label,
  skill: skillName ? { name: skillName, difficulty: 6, min: 0 } : null,
  outcomes: { success: { effects: [] } },
  intensity: 3,
  // The contact pool keeps only the lived situation's rows.
  payload: { situation: 'sit-1' },
});

const contactEncounter = (over = {}) => ({
  entity: { name: 'Jackals', slug: 'jackals' },
  hour_float: 15.0,
  phase: 'afternoon',
  interaction: {
    form: 'attacks',
    dialogue_content: { id: 'enr-1', situation_id: 'sit-1' },
  },
  ...over,
});

const dayWithContact = (enc) => ({
  encounters: [enc],
});

test('a day without situations is one scene whole', async () => {
  const { scenes, forks } = await segmentDay({}, { fetchRows: stubFetch({}) });
  assert.equal(forks.length, 0);
  assert.equal(scenes.length, 1);
  assert.equal(scenes[0].isFirst, true);
  assert.equal(scenes[0].isLast, true);
  assert.equal(scenes[0].endsAtFork, null);
});

test('a threat with options cuts the day in two at its hour', async () => {
  const day = dayWithContact(contactEncounter());
  const rows = {
    'enr-1': [
      opt('sit-1:sole', 'the stance'),
      opt('sit-1:scare_it_off', 'Scare it off', 'intimidation'),
      opt('sit-1:strike_first', 'Strike first', 'combat'),
    ],
  };
  const { scenes, forks } = await segmentDay(day, { fetchRows: stubFetch(rows) });
  assert.equal(forks.length, 1);
  assert.equal(scenes.length, 2);
  assert.equal(scenes[0].endsAtFork, 0);
  assert.equal(scenes[0].endHour, 15.0);
  assert.equal(scenes[0].isLast, false);
  assert.equal(scenes[1].isLast, true);
  assert.equal(scenes[1].endsAtFork, null);
});

test('the fork carries every option with label and skill — never difficulty', async () => {
  const day = dayWithContact(contactEncounter());
  const rows = {
    'enr-1': [
      opt('sit-1:sole', 'the stance'),
      opt('sit-1:scare_it_off', 'Scare it off', 'intimidation'),
      opt('sit-1:strike_first', 'Strike first', 'combat'),
    ],
  };
  const { forks } = await segmentDay(day, { fetchRows: stubFetch(rows) });
  const fork = forks[0];
  // The sole interaction is the world's stance, never an option.
  assert.equal(fork.options.length, 2);
  assert.deepEqual(
    fork.options.map((o) => o.label).sort(),
    ['Scare it off', 'Strike first'],
  );
  assert.equal(fork.options[0].skill, 'intimidation');
  // The odds and the difficulty are the mind's math — the player reads
  // the situation, never the numbers (ADR-0023).
  assert.equal(JSON.stringify(fork.options).includes('difficulty'), false);
  assert.equal(fork.entityName, 'Jackals');
  assert.equal(fork.situationId, 'sit-1');
});

test('a calm contact never forks on the road, even with options', async () => {
  const day = dayWithContact(contactEncounter({
    interaction: {
      form: 'brief_exchange',
      dialogue_content: { id: 'enr-1', situation_id: 'sit-1' },
    },
  }));
  const rows = { 'enr-1': [opt('a'), opt('b')] };
  const { forks } = await segmentDay(day, { fetchRows: stubFetch(rows) });
  assert.equal(forks.length, 0);
});

test('one option is not a fork — there is nothing to choose', async () => {
  const day = dayWithContact(contactEncounter());
  const rows = { 'enr-1': [opt('sit-1:sole', 'x'), opt('sit-1:only', 'the one')] };
  const { forks } = await segmentDay(day, { fetchRows: stubFetch(rows) });
  assert.equal(forks.length, 0);
});

test('the night itself forks when its situation offers options', async () => {
  const day = {
    overnight_location: { name: 'Bree' },
    overnight_interaction: { id: 'pl-9' },
  };
  const rows = { 'pl-9': [opt('pay', 'Pay for a bed'), opt('beg', 'Beg charity')] };
  const { scenes, forks } = await segmentDay(day, { fetchRows: stubFetch(rows) });
  assert.equal(forks.length, 1);
  assert.equal(forks[0].kind, 'overnight');
  assert.equal(forks[0].hour, 24);
  // The night fork closes the road's last scene; what follows it is the
  // day's final scene — the night as it actually played.
  assert.equal(scenes.length, 2);
  assert.equal(scenes[1].isLast, true);
});

test('several forks order by hour and each closes its own scene', async () => {
  const day = {
    encounters: [
      contactEncounter({ hour_float: 10.0 }),
      contactEncounter({
        hour_float: 16.0,
        entity: { name: 'Wolves', slug: 'wolves' },
        interaction: {
          form: 'attacks',
          dialogue_content: { id: 'enr-2', situation_id: 'sit-2' },
        },
      }),
    ],
  };
  const sit2 = (o) => ({ ...o, payload: { situation: 'sit-2' } });
  const rows = {
    'enr-1': [opt('a1', 'x'), opt('a2', 'y')],
    'enr-2': [sit2(opt('b1', 'x')), sit2(opt('b2', 'y'))],
  };
  const { scenes, forks } = await segmentDay(day, { fetchRows: stubFetch(rows) });
  assert.equal(forks.length, 2);
  assert.equal(forks[0].hour, 10.0);
  assert.equal(forks[1].hour, 16.0);
  assert.equal(scenes.length, 3);
  assert.equal(scenes[0].endHour, 10.0);
  assert.equal(scenes[1].endHour, 16.0);
  assert.equal(scenes[2].isLast, true);
  // Each contact fork knows its encounter's index in the day.
  assert.equal(forks[0].encounterIndex, 0);
  assert.equal(forks[1].encounterIndex, 1);
});

test('the row filter keeps only the lived situation out of the record', async () => {
  const day = dayWithContact(contactEncounter());
  // The record carries rows for another situation the traveller never met:
  // they are not options of this fork.
  const rows = {
    'enr-1': [
      { ...opt('sit-other:x', 'stranger'), payload: { situation: 'sit-other' } },
      { ...opt('sit-1:a', 'Scare it off'), payload: { situation: 'sit-1' } },
      { ...opt('sit-1:b', 'Strike first'), payload: { situation: 'sit-1' } },
    ],
  };
  const { forks } = await segmentDay(day, { fetchRows: stubFetch(rows) });
  assert.equal(forks.length, 1);
  assert.equal(forks[0].options.length, 2);
});
