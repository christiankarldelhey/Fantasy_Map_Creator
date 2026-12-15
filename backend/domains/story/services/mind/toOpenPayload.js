// ============================================================================
// toOpenPayload — the flat episode-open wire body
// ----------------------------------------------------------------------------
// Builds exactly the OpenEpisodeRequest shape (mind-engine/app/mind/models.py,
// extra='forbid'). Whitelists are the contract: any field the mind-engine
// does not read stays out; a new unwhitelisted field would 422 loudly.
//
// Node owns day/trip/character; toEvents owns events[].data (the single
// free-form field). The narrator-facing halves (day, blocks, continuity)
// are whitelisted to what the prompt pipeline actually reads — verified
// against app/prompt + app/natural_language.
// ============================================================================

import { toEvents } from './toEvents.js';

const pick = (obj, keys) =>
  Object.fromEntries(keys.filter((k) => obj?.[k] !== undefined).map((k) => [k, obj[k]]));

function slimCharacter(c) {
  return {
    // Mind identity + gates
    id: String(c.id ?? ''),
    name: c.name ?? null,
    preset: c.preset || c.slug || null,
    skills: {
      tracking: c.skill_tracking ?? 0,
      persuasion: c.skill_persuasion ?? 0,
      ranged: c.skill_ranged ?? 0,
      melee: c.skill_melee ?? 0,
      lore: c.skill_lore ?? 0,
      stealth: c.skill_stealth ?? 0,
      endurance: c.skill_endurance ?? 0,
      insight: c.skill_insight ?? 0,
      deception: c.skill_deception ?? 0,
      intimidation: c.skill_intimidation ?? 0,
    },
    // Narrator prose material
    description: c.description ?? null,
    entity_name: c.entity_name ?? null,
    portrait_url: c.portrait_url ?? null,
    system_prompt: c.system_prompt ?? null,
    introduction_instructions: c.introduction_instructions ?? null,
  };
}

function slimClimate(sample) {
  if (!sample) return null;
  const inner = sample.climate?.climate ?? sample.climate ?? null;
  return {
    time: sample.time ?? null,
    phase: sample.phase ?? null,
    climate: inner
      ? pick(inner, ['cloud_cover', 'precipitation', 'temperature_2m', 'wind_speed_10m'])
      : null,
  };
}

function slimEncounter(e) {
  return {
    hour: e.hour ?? null,
    phase: e.phase ?? null,
    region: e.region ?? null,
    entity: e.entity
      ? pick(e.entity, ['name', 'type', 'family', 'active', 'description', 'description_summary'])
      : null,
    interaction: e.interaction
      ? pick(e.interaction, ['form', 'outcome', 'prose_hint', 'dialogue_content', 'hintKey', 'night_timing'])
      : null,
  };
}


// Detectors declare snake_case fields (detectors.py: 'days_without_food',
// 'distance_km', ...); the host reports some of them camelCase. The
// Condition names what the detectors declare — mileage is body state
// too (what the road cost), never an event.
function conditionOf({ characterState, equipmentState, day }) {
  const condition = { ...(characterState || {}), ...(equipmentState || {}) };
  const aliases = {
    days_without_food: equipmentState?.daysWithoutFood,
    days_without_water: equipmentState?.daysWithoutWater,
    distance_km: day?.distance_km,
    walking_hours: day?.walking_hours,
  };
  for (const [key, value] of Object.entries(aliases)) {
    if (value != null && condition[key] === undefined) {
      condition[key] = value;
    }
  }
  return condition;
}

/**
 * The flat POST /episodes body — OpenEpisodeRequest, snake_case throughout.
 * `condition` is the live Condition report (ADR-0016): vitals and the
 * day's cost, merged over the card mind-side so detectors and checks
 * read the freshest body. It is not an event.
 */
export function toOpenPayload({
  gameId,
  day,
  trip,
  character,
  language = 'english',
  characterState = null,
  equipmentState = null,
  fate = null,
  previousDay = null,
  recentDayClimates = [],
}) {
  // The world reaches the episode only as events (ADR-0016): what used
  // to ride `narration_notes` is now lived material — climate streaks
  // and the day's ground are events (toEvents), the body's lacks ride
  // `condition`, and a non-living fate speaks through `fate` itself.
  return {
    game_id: gameId,
    episode_ref: `trip:${trip.id}:day:${day.day_number}`,
    language,
    character: slimCharacter(character),
    events: toEvents({ day, trip, character, previousDay, recentDayClimates }),
    episode: {
      index: day.day_number ?? null,
      at: day.date ?? null,
      // The arc's completion is the frame's own fact, known from dawn
      // (#223): the final scene reads it for the arrival instructions.
      // It rides only when true — an ordinary day's frame stays clean.
      ...(day.is_last_day ? { closes_arc: true } : {}),
    },
    arc: trip.name ?? null,
    condition: conditionOf({ characterState, equipmentState, day }),
    fate,
  };
}

