// ============================================================================
// The day session (ADR-0023) — persistence and completion over the player
// ----------------------------------------------------------------------------
// dayPlayer walks the day; this module owns what that means for the
// database and the journey. A trip day is born when its first scene
// narrates — the row exists from dawn with status 'playing' and the
// live_state the machine needs — and completes at night, when the heavy
// resolution has run once, the episode has closed and the chapter stands
// assembled. The three moves the routes expose — start, choose, cede —
// are thin over what lives here.
//
// The heavy resolution (meals, energy, inventory, provisioning) is the
// same math the batch flow ran; what changed is WHEN: once, at nightfall,
// before the final scene narrates — never per scene.
// ============================================================================

import pool from '../../../../db.js';
import {
  startDay,
  chooseAtFork,
  cedeDay,
  bucketEpilogue,
  closeDay,
} from './dayPlayer.js';
import {
  resolveDayState,
  applyDayState,
  passedSettlement,
} from '../character/index.js';
import {
  loadInventory,
  aggregateEffects,
  applyInventoryChanges,
  provisionForTrip,
} from '../character/inventory.js';
import { collectTravellerState } from '../../adapters/storyClient.js';
import {
  loadPreviousDay,
  loadRecentDayClimates,
} from '../../../story/services/narrator/tripHistory.js';

// ---------------------------------------------------------------------------
// The heavy resolution — once, at nightfall, before the final scene
// ----------------------------------------------------------------------------
// Fills the session bag with everything completion needs (the body's
// accounting, the meals, the fate), mutates the day with what the night
// actually was, and buckets the epilogue so the final scene narrates it.
async function heavyResolution(state, { trip, startState, bag }) {
  const day = state.day;
  if (!trip.character_id) {
    bucketEpilogue(state);
    return;
  }
  const inventoryRows = await loadInventory(trip.character_id);
  const effects = aggregateEffects(inventoryRows);
  const resolution = resolveDayState({ day, startState, effects, inventoryRows });

  bag.resolution = resolution;
  bag.newEnergy = resolution.newEnergy;
  bag.newShadow = resolution.newShadow;
  bag.fate = resolution.fate;
  bag.dayEvents = resolution.dayEvents;
  bag.meals = resolution.meals || [];
  day.meals = bag.meals;
  day.lodging = resolution.lodging;
  day.halt = resolution.halted;

  // The day is mechanically settled — persist what the body spent before
  // the night narrates, so a failed narration never strands the world.
  await applyDayState({
    characterId: trip.character_id,
    tripId: trip.id,
    dayNumber: day.day_number,
    energy: resolution.newEnergy,
    shadow: resolution.newShadow,
    note: resolution.note,
    fate: resolution.fate.fate === 'living' ? null : resolution.fate.fate,
    restedWell: resolution.restedWell,
    fatigue: resolution.conditions?.fatigue,
    wounded: resolution.conditions?.wounded,
  });
  await applyInventoryChanges({
    characterId: trip.character_id,
    consumedRation: resolution.food.consumed,
    foodItemIds: resolution.food.itemIds,
    waterAfter: resolution.water.waterAfter,
    containerRowId: effects.containerRowId,
    coinsAfter: resolution.lodging.coinsAfter,
    daysWithoutFood: resolution.food.newDaysWithoutFood,
    daysWithoutWater: resolution.water.newDaysWithoutWater,
    grants: resolution.grants,
  });
  if (!resolution.fate.halted && passedSettlement(day)) {
    await provisionForTrip(trip.character_id);
  }

  const { characterState, equipmentState, fate: endFate } = await collectTravellerState({
    characterId: trip.character_id,
    tripId: trip.id,
    energy: resolution.newEnergy,
    shadow: resolution.newShadow,
    wounded: resolution.conditions?.wounded,
    sick: startState?.sick ?? false,
    fate: resolution.fate.fate,
    meanTemperature: resolution.meanTemperature,
    coldShift: effects.coldShift,
    rations: effects.rations,
    daysWithoutFood: resolution.food.newDaysWithoutFood,
    daysWithoutWater: resolution.water.newDaysWithoutWater,
    waterHeld: resolution.water.waterAfter,
    waterCapacity: effects.waterCapacity,
    flaskFrozen: resolution.flaskFrozen,
    coins: resolution.lodging.coinsAfter,
    turnedAway: resolution.lodging.turnedAway,
    notableItems: resolution.notableItems,
  });
  bag.characterState = characterState;
  bag.equipmentState = equipmentState;
  bag.endFate = endFate;

  // Meals, the night itself — the epilogue joins the final scene now
  // that the day object carries what the night actually was.
  bucketEpilogue(state);
}

// ---------------------------------------------------------------------------
// Persistence
// ----------------------------------------------------------------------------

async function insertDayRow(trip, day, state, startState) {
  const { rows } = await pool.query(
    `INSERT INTO trip_days
       (trip_id, day_number, date, start_lng, start_lat, end_lng, end_lat,
        distance_km, walking_hours, geometry, regions, terrain_phrases, biomes, altitude,
        road_types, locations, climate, encounters, is_last_day,
        overnight_location, elevation_profile, places_narration_id,
        energy_start, shadow_start, status, live_state, mind_open)
     VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15,$16,$17,$18,$19,$20,$21,$22,$23,$24,$25,$26,$27)
     RETURNING *`,
    [
      trip.id,
      day.day_number,
      day.date,
      day.start[0], day.start[1],
      day.end[0], day.end[1],
      day.distance_km,
      day.walking_hours,
      JSON.stringify(day.geometry),
      JSON.stringify(day.regions),
      day.terrain_phrases ? JSON.stringify(day.terrain_phrases) : null,
      JSON.stringify(day.biomes),
      JSON.stringify(day.altitude),
      JSON.stringify(day.road_types),
      JSON.stringify(day.locations),
      day.climate ? JSON.stringify(day.climate) : null,
      JSON.stringify(day.encounters),
      day.is_last_day || false,
      day.overnight_location ? JSON.stringify(day.overnight_location) : null,
      day.elevation_profile ? JSON.stringify(day.elevation_profile) : null,
      day.overnight_interaction?.id ?? null,
      startState?.energy ?? 100,
      startState?.shadow ?? 0,
      state.status,
      JSON.stringify(state),
      state.mindOpenWire ? JSON.stringify(state.mindOpenWire) : null,
    ]
  );
  return rows[0];
}

// The prompts the day was narrated with — one per scene in the new
// model, assembled as a single document so the chapter inspector can
// show exactly what the narrator was told, scene by scene.
function buildPromptDoc(state) {
  // The standing system is verbatim-identical across a day's scenes —
  // it has to ride every call, but printing it in full each time buries
  // the document in repetition. First scene shows it whole; later
  // scenes elide it when identical (and show it when it ever differs).
  const firstSystem = state.scenes.find((s) => s.prompt?.system)?.prompt.system;
  return state.scenes
    .map((s, i) => {
      if (!s.prompt) return null;
      const head = `=== SCENE ${i + 1} — register: ${s.timeRegister || '—'}${s.endsAtFork ? ' — ends suspended at the fork' : ''} ===`;
      const system = !s.prompt.system ? ''
        : s.prompt.system === firstSystem && i > 0
          ? '[system — identical to scene 1, sent again verbatim with this call]\n\n'
          : `[system]\n${s.prompt.system}\n\n`;
      const user = s.prompt.user ? `[user]\n${s.prompt.user}` : '';
      return `${head}\n${system}${user}`;
    })
    .filter(Boolean)
    .join('\n\n\n') || null;
}

async function saveLiveState(rowId, state) {
  await pool.query(
    'UPDATE trip_days SET status = $1, live_state = $2, prompt = $4 WHERE id = $3',
    [state.status, JSON.stringify(state), rowId, buildPromptDoc(state)]
  );
}

// The chapter as the reader lived it — the scenes in order, reader
// language, seams invisible.
function assembledChapter(state) {
  return state.scenes.map((s) => s.prose).filter(Boolean).join('\n\n');
}

// Completion: the day narrated whole. Close the episode, write the final
// row, advance the journey. Returns the close summary for the response.
async function completeDaySession(row, state, { trip, bag, openingEnergy, openingShadow, userId }) {
  const day = state.day;
  const fate = bag.fate ?? { fate: 'living', status: 'active', halted: false };
  const narrative = assembledChapter(state);

  const mindClose = await closeDay(state, {
    trip_id: trip.id,
    day_number: day.day_number,
    energy_delta: (bag.newEnergy ?? openingEnergy) - openingEnergy,
    shadow_delta: (bag.newShadow ?? openingShadow) - openingShadow,
    fate: fate.fate,
    meals: bag.meals ?? [],
    day_events: bag.dayEvents ?? [],
  });

  const promptDoc = buildPromptDoc(state);
  await pool.query(
    `UPDATE trip_days SET
       narrative = $1, status = 'completed',
       energy_end = $2, shadow_end = $3, meals = $4,
       rest_quality = $5, shadow_effect = $6,
       encounters = $7, locations = $8, overnight_location = $9,
       mind_close = $10, live_state = $11, prompt = $13
     WHERE id = $12`,
    [
      narrative,
      bag.newEnergy ?? null,
      bag.newShadow ?? null,
      JSON.stringify(bag.meals ?? []),
      day.overnight_interaction?.rest_quality ?? null,
      day.overnight_interaction?.shadow_effect ?? null,
      JSON.stringify(day.encounters),
      JSON.stringify(day.locations),
      day.overnight_location ? JSON.stringify(day.overnight_location) : null,
      mindClose ? JSON.stringify(mindClose) : null,
      JSON.stringify(state),
      row.id,
      promptDoc,
    ]
  );

  if (day.day_number > trip.current_day) {
    await pool.query('UPDATE trips SET current_day = $1 WHERE id = $2', [day.day_number, trip.id]);
  }
  // C30: the player's world clock moves to the day just lived.
  await pool.query(
    `UPDATE users SET world_date = GREATEST(world_date, $1::date)
     WHERE id = $2`,
    [day.date, userId]
  );
  if (fate.halted) {
    const END_CAUSE = { slain: 'slain', dead_exhaustion: 'exhaustion', dead_shadow: 'shadow' };
    await pool.query(
      "UPDATE trips SET status = 'dead', end_cause = $1, ended_at = NOW() WHERE id = $2",
      [END_CAUSE[fate.fate] || null, trip.id]
    );
  }
  return mindClose;
}

// The trip-local facts a completed day leaves behind — encountered
// entities rotate out of tomorrow's spawn exactly as the batch flow did.
async function updateTripRotation(trip, day, encounteredEntities, usedRegionDescriptions, usedTerrainPhrases) {
  const newEntityIds = (day.encounters || []).map((e) => e.entity?.id).filter(Boolean);
  const updated = [...new Set([...encounteredEntities, ...newEntityIds])];
  await pool.query(
    'UPDATE trips SET encountered_entities = $1, used_region_descriptions = $2, used_terrain_phrases = $3 WHERE id = $4',
    [updated, usedRegionDescriptions, usedTerrainPhrases, trip.id]
  );
}

// ---------------------------------------------------------------------------
// The public moves
// ----------------------------------------------------------------------------

// What the frontend reads at any moment: the chapter so far, the fork if
// the day is waiting, the state machine's position.
export function publicState(state, row = null) {
  return {
    status: state.status,
    episodeId: state.episodeId,
    scenes: state.scenes,
    chapter: assembledChapter(state),
    pendingFork: state.pendingFork,
    ceded: state.ceded,
    decisions: state.decisions,
    dayNumber: state.day?.day_number ?? row?.day_number ?? null,
    isLastDay: state.day?.is_last_day ?? false,
  };
}

/**
 * Start the day: play forward from dawn, persist the living row, and
 * complete inline when the road never asked the player anything.
 */
export async function createDaySession({
  trip, day, character, language, startState, rng, userId,
  encounteredEntities = [], usedRegionDescriptions = {}, usedTerrainPhrases = {},
}) {
  const bag = {};
  const openingEnergy = startState?.energy ?? 100;
  const openingShadow = startState?.shadow ?? 0;
  const [previousDay, recentDayClimates] = await Promise.all([
    loadPreviousDay(trip.id, day.day_number),
    loadRecentDayClimates(trip.id, day.day_number),
  ]);

  const onBeforeFinalScene = async (state) => {
    await heavyResolution(state, { trip, startState, bag });
  };

  const state = await startDay({
    day, trip, character, language, startState, rng,
    characterId: trip.character_id ?? null,
    previousDay, recentDayClimates,
    onBeforeFinalScene,
  });

  const row = await insertDayRow(trip, day, state, startState);
  // The rotation facts are generation output — they persist at birth,
  // because a day that pauses at a fork completes in another request.
  await updateTripRotation(trip, day, encounteredEntities, usedRegionDescriptions, usedTerrainPhrases);

  let mindClose = null;
  if (state.status === 'narrated') {
    mindClose = await completeDaySession(row, state, {
      trip, bag, openingEnergy, openingShadow, userId,
    });
    state.status = 'completed';
    await saveLiveState(row.id, state);
  } else {
    await saveLiveState(row.id, state);
  }

  return {
    row,
    state,
    publicState: {
      ...publicState(state, row),
      fate: bag.fate ?? null,
      meals: bag.meals ?? [],
      dayEvents: bag.dayEvents ?? [],
      mindClose,
    },
    bag,
  };
}

/**
 * The player chose at the fork. Loads nothing — the caller rehydrates
 * the live state from the row — and plays forward to whatever comes next.
 */
export async function chooseInSession(row, interactionId, { language, rng, trip, userId, startState }) {
  const state = row.live_state;
  const bag = {};
  const onBeforeFinalScene = async (s) => {
    await heavyResolution(s, { trip, startState: startState ?? {}, bag });
  };
  await chooseAtFork(state, interactionId, { language, rng, onBeforeFinalScene });

  let mindClose = null;
  if (state.status === 'narrated') {
    mindClose = await completeDaySession(row, state, {
      trip, bag,
      openingEnergy: row.energy_start ?? 100,
      openingShadow: row.shadow_start ?? 0,
      userId,
    });
    state.status = 'completed';
  }
  await saveLiveState(row.id, state);
  return {
    state,
    publicState: {
      ...publicState(state, row),
      fate: bag.fate ?? null,
      meals: bag.meals ?? [],
      mindClose,
    },
  };
}

/**
 * Let the day run: the mind retakes the wheel through every fork still
 * standing, and the day completes itself.
 */
export async function cedeInSession(row, { language, rng, trip, userId, startState }) {
  const state = row.live_state;
  const bag = {};
  const onBeforeFinalScene = async (s) => {
    await heavyResolution(s, { trip, startState: startState ?? {}, bag });
  };
  await cedeDay(state, { language, rng, onBeforeFinalScene });

  let mindClose = null;
  if (state.status === 'narrated') {
    mindClose = await completeDaySession(row, state, {
      trip, bag,
      openingEnergy: row.energy_start ?? 100,
      openingShadow: row.shadow_start ?? 0,
      userId,
    });
    state.status = 'completed';
  }
  await saveLiveState(row.id, state);
  return {
    state,
    publicState: {
      ...publicState(state, row),
      fate: bag.fate ?? null,
      meals: bag.meals ?? [],
      mindClose,
    },
  };
}
