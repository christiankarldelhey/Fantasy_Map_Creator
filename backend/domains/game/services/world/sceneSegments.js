// ============================================================================
// Scene segmentation (ADR-0023) — the day cut at its forks
// ----------------------------------------------------------------------------
// The day is generated whole — geography, weather, encounters located by
// hour are facts of the world no choice can change. What the player changes
// is how the forks play. This module reads the generated day and answers
// two structural questions, before anything resolves:
//
//   · where are the forks — every situation with two or more options that
//     contests now (threats on the road, shelter-window offers, the night
//     itself), in narrative order
//   · where do the scenes cut — each fork closes the scene that reaches
//     it; the next scene opens with the resolution the player chose
//
// The cut is structural: feasibility (skill floors, coins in the purse) is
// a runtime concern — an option the traveller cannot take may thin the
// fork when it arrives, never move where the scenes break.
// ============================================================================

import {
  ambientPools,
  contactPools,
  placeOfferPools,
  overnightPool,
  fetchInteractions,
  forksNow,
} from './interactionEngine.js';

// What the player is shown at the fork (ADR-0023): every option, its label
// and the skill it leans on — never the difficulty, never the odds. The
// intensity rides along for the resolution, not for the choosing.
function optionShape(row) {
  return {
    interactionId: row.id,
    act: row.act ?? null,
    // The seeds often carry the readable text in the id suffix itself —
    // 'sit:dormir en la Posada' — when the label column is null.
    label: row.label ?? row.id?.split(':').pop() ?? null,
    skill: row.skill?.name ?? row.skill ?? null,
    intensity: row.intensity ?? null,
  };
}

// One pool's fork, if it is one. A contact forks when its form contests
// now (or the shelter window opened) and the traveller truly has options;
// every other pool forks on options alone. Sole interactions and the
// shared gift are the world's part — nothing to choose.
function forkForPool(pool_, rows, encounterIndex) {
  if (pool_.kind === 'contact') {
    const optionRows = rows.filter((r) => !r.id.endsWith(':sole'));
    if (!forksNow(pool_) || optionRows.length <= 1) return null;
    return {
      kind: 'contact',
      situationId: pool_.situation_id,
      subject: pool_.subject ?? null,
      hour: pool_.hour,
      phase: pool_.phase,
      encounterIndex,
      entityName:
        pool_.encounter?.entity?.name
        ?? pool_.encounter?.interaction?.entity_name
        ?? null,
      form: pool_.encounter?.interaction?.form ?? null,
      options: optionRows.map(optionShape),
    };
  }
  if (rows.length <= 1) return null;
  return {
    kind: pool_.kind,
    situationId: pool_.situation_id,
    subject: pool_.subject ?? null,
    hour: pool_.hour,
    phase: pool_.phase,
    encounterIndex: null,
    entityName: pool_.ambient?.name ?? null,
    form: null,
    options: rows.map(optionShape),
  };
}

/**
 * Cut the generated day into scenes at its forks. Returns
 * { scenes, forks } — forks in narrative order, each carrying the options
 * the player will weigh; scenes as hour-bounded stretches, each ending at
 * the fork it builds toward (or the day's end). The last scene is always
 * `isLast`; a forkless day is one scene whole.
 *
 * `fetchRows` is injectable so the cut stays a pure, testable function of
 * the day — the interaction rows are the only data the day object does
 * not itself carry.
 */
export async function segmentDay(day, { fetchRows = fetchInteractions } = {}) {
  const contactIndexByRef = new Map();
  const pools = [
    ...ambientPools(day),
    ...contactPools(day),
    ...placeOfferPools(day),
    overnightPool(day),
  ]
    .filter(Boolean)
    .sort((a, b) => a.hour - b.hour);

  // Contact pools know their encounter object; the fork names its index in
  // day.encounters so the day-player can find the matching event again.
  const encounterIndexes = new Map(
    (day.encounters || []).map((e, i) => [e, i])
  );

  const forks = [];
  for (const pool_ of pools) {
    let rows = await fetchRows(pool_.parent);
    if (pool_.rowFilter) rows = rows.filter(pool_.rowFilter);
    const encounterIndex = pool_.encounter
      ? encounterIndexes.get(pool_.encounter) ?? null
      : null;
    const fork = forkForPool(pool_, rows, encounterIndex);
    if (fork) forks.push({ ...fork, forkIndex: forks.length });
  }

  const scenes = [];
  let openHour = null; // the day's first scene starts at dawn — no bound
  forks.forEach((fork, i) => {
    scenes.push({
      index: scenes.length,
      isFirst: scenes.length === 0,
      isLast: false,
      openHour,
      endHour: fork.hour,
      endsAtFork: i,
    });
    openHour = fork.hour;
  });
  scenes.push({
    index: scenes.length,
    isFirst: scenes.length === 0,
    isLast: true,
    openHour,
    endHour: null,
    endsAtFork: null,
  });

  return { scenes, forks };
}
