// ============================================================================
// Smoke: a synthetic day through the day player for real (ADR-0023)
// ----------------------------------------------------------------------------
// The demo_interaction_day fixture — a real shelter-offer contact with two
// authored options, one ambient voice, the Pony overnight — walked by the
// machine instead of resolveDayChoices: startDay should pause at the fork,
// chooseAtFork should resolve it and finish the day. Prints the machine's
// positions so a human can judge the choreography.
//
//   node scripts/smoke_day_player.js [characterId]
// ============================================================================
import pool from '../db.js';
import {
  startDay, chooseAtFork, cedeDay, bucketEpilogue, closeDay,
} from '../domains/game/services/world/dayPlayer.js';

// A fresh character per run by default: the mind opens at most one
// episode per character and day, and reusing a closed one sends the
// interim perceive down the legacy path — the episode never accumulates.
const characterId = process.argv[2] ?? `demo-scenes-${Date.now()}`;
const DAY = 97;

const CNT = 'cnt:0a1d0001-0000-4000-8000-0a1d00000001';
const { rows: [cnt] } = await pool.query(
  'SELECT id, entity_id, form, situations FROM entities_narration WHERE id = $1', [CNT]);
const sit = cnt.situations[0];
// The seed contact's entity link is null in the local DB — a fixture body
// stands in so the encounter event renders.
const entity = { slug: 'innkeeper', name: 'The innkeeper', danger: 0 };
const { rows: amb } = await pool.query(`
  SELECT pn.id AS record_id, pn.name, s AS sit
  FROM places_narration pn, jsonb_array_elements(pn.situations) s
  WHERE EXISTS (SELECT 1 FROM interactions i
                WHERE i.places_narration_id = pn.id
                  AND i.payload->>'situation' = s->>'id')
    AND pn.id NOT LIKE 'ovn:%'
  LIMIT 3`);
const ambient = amb[0];

const day = {
  day_number: DAY,
  date: '1950-10-08',
  regions: [{ name: 'Bree' }],
  climate: [],
  locations: [],
  biomes: [],
  altitude: [],
  road_types: {},
  start: [0, 0],
  end: [0, 0],
  distance_km: 20,
  walking_hours: 7,
  encounters: [{
    entity, form: cnt.form ?? 'attacks',
    night_timing: 'before_sleep',
    hour_float: 18, phase: 'evening',
    location: { name: 'a way-house' },
    interaction: {
      form: cnt.form ?? 'confronts',
      dialogue_content: {
        id: cnt.id,
        situation_id: sit.id,
        tension: sit.situation?.en ?? null,
        traveller_stance: null,
        narration: cnt,
      },
    },
  }],
  ambient_situations: ambient ? [{
    record_id: ambient.record_id,
    situation_id: ambient.sit.id,
    name: ambient.name,
    when: ambient.sit.when ?? null,
    phase: 'afternoon',
    tagSet: new Set(),
  }] : [],
  overnight_interaction: { id: 'ovn:1' },
  overnight_location: { name: 'The Prancing Pony', indoor: true },
  ambient: [],
  commands: [],
};

const character = { id: characterId, name: 'Demo', preset: 'aranath', slug: 'demo' };
const startState = { energy: 80, shadow: 5, coins: 10, skill_persuasion: 5 };

console.log('=== startDay ===');
const state = await startDay({
  day,
  trip: { id: 'smoke-scenes', name: 'smoke' },
  character,
  language: 'english',
  startState,
  rng: Math.random,
  characterId,
  onBeforeFinalScene: async (s) => { bucketEpilogue(s); },
});
console.log('status:', state.status);
console.log('scenes narrated:', state.scenes.length);
for (const s of state.scenes) {
  console.log(`  scene ${s.index}: register=${s.timeRegister} endsAtFork=${s.endsAtFork} prose=${(s.prose || '').length}ch events=${s.eventIds.length}`);
}
console.log('pendingFork:', JSON.stringify(state.pendingFork, null, 1)?.slice(0, 600));

if (state.status === 'awaiting_choice') {
  const pick = state.pendingFork.options[0];
  console.log(`\n=== choose: ${pick.label ?? pick.interactionId} ===`);
  await chooseAtFork(state, pick.interactionId, {
    language: 'english',
    rng: Math.random,
    onBeforeFinalScene: async (s) => { bucketEpilogue(s); },
  });
  console.log('status after choose:', state.status);
  console.log('scenes now:', state.scenes.length);
  for (const s of state.scenes) {
    console.log(`  scene ${s.index}: register=${s.timeRegister} prose=${(s.prose || '').length}ch events=${s.eventIds.length}`);
  }
  console.log('decisions:', JSON.stringify(state.decisions.map((d) => ({ sit: d.situationId, pick: d.interactionId, by: d.by, out: d.outcome })), null, 1));
  console.log('eventLog:');
  for (const e of state.eventLog) {
    console.log(`  scene${e.sceneIndex} ${e.id} type=${e.event.type} perceived=${e.perceived}`);
  }
  console.log('segmentation scenes:', JSON.stringify(state.segmentation.scenes));
  console.log('forks:', JSON.stringify(state.segmentation.forks.map((f) => ({ sit: f.situationId, hour: f.hour, enc: f.encounterIndex }))));
}

console.log('\n=== closeDay ===');
const closed = await closeDay(state, { smoke: true });
console.log('closed:', closed ? `encoded=${closed.response?.encoded} consolidated=${closed.response?.consolidated}` : 'null');

console.log('\n=== assembled chapter (first 900 chars) ===');
console.log(state.scenes.map((s) => s.prose).filter(Boolean).join('\n\n').slice(0, 900));

await pool.end();
