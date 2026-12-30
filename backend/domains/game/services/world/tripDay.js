import pool from '../../../../db.js';
import {
  simulatePhaseEncounters,
  simulateNightEncounters,
  PHASE_MORNING,
  PHASE_AFTERNOON,
  PHASE_NIGHT,
} from './encounters.js';
import { resolveEncounter, resolveMoverContact } from './interactionResolver.js';
import {
  loadActiveLegs,
  marchPositions,
  detectMoverCrossings,
  presencePoolEntries,
} from './moverCrossings.js';
import { resolveOvernight, resolveRegionAtPoint } from './placesInteractions.js';
import { resolveAmbientSituations, dayWideTags } from './ambientVoice.js';
import { loadRegionHistory, stayTagsForRegion } from './placeHappenings.js';
import { resolvePlaceVariantMaterials, resolveRegionVariantMaterials } from './variantSelection.js';
import { pickVariants } from './resolveNarrative.js';
import {
  flattenRoute,
  totalSeconds,
  positionAtSeconds,
  sliceLeg,
  getMoonPhase,
  getDistance,
} from '../../adapters/mapClient.js';
import {
  loadTerrainPhrasesDetailed,
  variantOrderForDay,
  pickSeasonalSummary,
  loadSeasonalSummaries,
  daylightFor,
  solarKey,
} from '../../adapters/storyClient.js';
import { FRIENDLY_FAMILIES, MAX_EVIL_ENCOUNTERS_PER_DAY, SETTLEMENT_TYPES, isHostileLocation } from '../character/characterState.js';

/** Count encounters drawn from evil (shadow_weight > 0) entities. */
function countEvilEncounters(encounters) {
  return (encounters || []).filter(
    (e) => Number.isFinite(e?.entity?.shadow_weight) && e.entity.shadow_weight > 0
  ).length;
}

/**
 * Settlements cancel the wilderness spawn: once the traveller walks
 * through the gate nothing else comes for them that day — no late
 * afternoon ambush after arrival, no night things inside the walls.
 * Pure helper so the rule is testable without a DB-backed generateDay.
 */
export function encountersBeforeSettlement(encounters, arrivalHourFloat, inSettlement) {
  if (!inSettlement) return encounters;
  return (encounters || []).filter(
    // Mover crossings are authored meetings, not wilderness spawns —
    // a resident is met *because* the traveller reached the place.
    (e) => e._mover || (e.hour_float < arrivalHourFloat && e.phase !== PHASE_NIGHT)
  );
}

/**
 * Apply a chosen shelter outcome (the dusk offer the interaction engine
 * traveller accepted becomes the night's roof. Mutates the day's
 * overnight fields so resolveDayState, the persisted trip_days row and
 * any downstream consumer all see the night that actually happened.
 * The command's remaining fields (lodging_cost, meal, water) ride on
 * day.shelter_choice for resolveDayState's lodging/food paths.
 */
/** Real distance in km between where the leg ends and the settlement the night is narrated in (null when unknown). */
export function overnightDistanceKm(legEnd, settlementCoords) {
  if (!legEnd || !settlementCoords) return null;
  return Math.round(getDistance(legEnd, settlementCoords) / 100) / 10;
}

export function applyShelterChoice(day, shelter) {
  day.shelter_choice = shelter;
  day.overnight_location = {
    ...(day.overnight_location || {}),
    name: shelter.name ?? day.overnight_location?.name ?? null,
    type: 'shelter',
    indoor: !!shelter.indoor,
    // Who keeps the roof, when the command says so — the person earns a
    // name by hosting ('npc:edrahil'), like a location's resident host.
    host: shelter.host ?? day.overnight_location?.host ?? null,
  };
  day.overnight_interaction = {
    ...(day.overnight_interaction || {}),
    title: shelter.name ?? null,
    description: shelter.description ?? day.overnight_interaction?.description ?? null,
    rest_quality: shelter.rest_quality ?? day.overnight_interaction?.rest_quality ?? null,
    shadow_effect: shelter.shadow_effect ?? day.overnight_interaction?.shadow_effect ?? 0,
    scope: 'encounter_shelter',
  };
}

// ============================================================================
// Trip Day generator
// ----------------------------------------------------------------------------
// Assembles a rich object for a single day of a trip: the leg walked, regions
// crossed, biomes, elevation, road types, locations passed, climate, and the
// day + night encounters.
// ============================================================================

const WALK_START_HOUR = 7;
export const WALK_END_HOUR = 19;
export const WALKING_HOURS = WALK_END_HOUR - WALK_START_HOUR; // 12
export const SECONDS_PER_HOUR = 3600;

// Phase boundaries for the new encounter system
const MORNING_END_HOUR = 13; // 07:00 - 13:00 (6 hours)
const AFTERNOON_END_HOUR = 19; // 13:00 - 19:00 (6 hours)
const MORNING_HOURS = MORNING_END_HOUR - WALK_START_HOUR; // 6
const AFTERNOON_HOURS = AFTERNOON_END_HOUR - MORNING_END_HOUR; // 6

// Closest-approach distance beyond which a place is only ever sighted
// from afar — closer than this and the "passed close by" note stands alone.
const SIGHTING_MIN_DISTANCE_KM = 1;

const COMPASS = ['north', 'northeast', 'east', 'southeast',
                 'south', 'southwest', 'west', 'northwest'];

/** Azimuth degrees (0 = north, clockwise) → 8-wind compass word. */
function compassDirection(deg) {
  if (deg == null) return null;
  return COMPASS[Math.round((((deg % 360) + 360) % 360) / 45) % 8];
}

/**
 * Terrain phrase categories the day actually crossed: sampled biomes and
 * altitude layers plus the road types underfoot. With no biome or altitude
 * coverage the prompt renders open country, so 'plain' is loaded to give it
 * regional prose. Road categories only load for road types actually walked —
 * the narrator never hears about a trail nobody trod.
 */
export function terrainCategoriesFor(context, roadTypes) {
  const categories = new Set();
  for (const biome of context?.biomes || []) {
    if (biome?.type) categories.add(biome.type);
  }
  for (const layer of context?.altitude || []) {
    if (layer) categories.add(layer);
  }
  if (categories.size === 0) categories.add('plain');
  if ((roadTypes?.road || 0) > 0) categories.add('road');
  if ((roadTypes?.trail || 0) > 0) categories.add('trail');
  return Array.from(categories);
}

/**
 * Rotate terrain phrases across a trip: resolve each region×category cell to
 * a single phrase the trip hasn't rendered yet, recording the pick in
 * usedTerrainPhrases ("region|category" -> [phrase texts]). Once every seeded
 * phrase in a cell has been used the cell resets and all of them become
 * eligible again. Mutates the map to single-element arrays, which also means
 * the mind-engine renders the recorded choice verbatim.
 */
export function rotateTerrainPhrases(terrainPhrases, usedTerrainPhrases, rng = Math.random) {
  const used = usedTerrainPhrases || {};
  for (const [regionName, byCategory] of Object.entries(terrainPhrases || {})) {
    for (const [category, phrases] of Object.entries(byCategory || {})) {
      if (!Array.isArray(phrases) || phrases.length === 0) continue;
      const key = `${regionName}|${category}`;
      const consumed = Array.isArray(used[key]) ? used[key] : [];
      let candidates = phrases.filter((p) => !consumed.includes(p));
      if (candidates.length === 0) {
        candidates = phrases;
        consumed.length = 0;
      }
      const pick = candidates[Math.floor(rng() * candidates.length)];
      consumed.push(pick);
      used[key] = consumed;
      byCategory[category] = [pick];
    }
  }
  return terrainPhrases;
}

// ---------------------------------------------------------------------------
// DB helpers
// ---------------------------------------------------------------------------

/** Region containing a point, or null. */
async function regionAtPoint(lng, lat) {
  const { rows } = await pool.query(
    `SELECT r.name,
            (SELECT array_agg(x) FROM jsonb_array_elements_text(rd.rotation) x)
              AS description_summary,
            r.cultural_family,
            rd.intensity,
            rd.brief,
            rd.variants,
            r.chance_of_encounter,
            COALESCE(r.population_ratio, 0.5) AS population_ratio
     FROM regions r
     LEFT JOIN places_narration rd ON rd.id = r.depiction_id
     WHERE ST_Contains(r.geom, ST_SetSRID(ST_MakePoint($1, $2), 4326))
     LIMIT 1`,
    [lng, lat]
  );
  return rows[0] || null;
}

/** Resolve the region for many points in a single query (preserves order). */
async function regionsForPoints(points) {
  if (points.length === 0) return [];
  const json = JSON.stringify(points);
  const { rows } = await pool.query(
    `SELECT t.idx,
            r.id,
            r.name,
            r.description_summary,
            r.cultural_family,
            r.intensity,
            r.brief,
            r.chance_of_encounter,
            COALESCE(r.population_ratio, 0.5) AS population_ratio
     FROM jsonb_array_elements($1::jsonb) WITH ORDINALITY AS t(elem, idx)
     LEFT JOIN LATERAL (
       SELECT rg.id, rg.name,
              (SELECT array_agg(x) FROM jsonb_array_elements_text(rd.rotation) x)
                AS description_summary,
              rg.cultural_family, rg.population_ratio, rg.chance_of_encounter, rd.intensity, rd.brief, rd.variants
       FROM regions rg
       LEFT JOIN places_narration rd ON rd.id = rg.depiction_id
       WHERE ST_Contains(rg.geom, ST_SetSRID(ST_MakePoint((elem->>0)::float, (elem->>1)::float), 4326))
       LIMIT 1
     ) r ON true
     ORDER BY t.idx`,
    [json]
  );
  return rows.map((row) => (row.name ? {
    id: row.id,
    name: row.name,
    description_summary: row.description_summary,
    cultural_family: row.cultural_family,
    // The land's declared force rides the crossing event (#184).
    intensity: row.intensity ?? null,
    brief: row.brief ?? null,
    variants: row.variants ?? null,
    chance_of_encounter: row.chance_of_encounter != null ? Number(row.chance_of_encounter) : null,
    population_ratio: Number(row.population_ratio),
  } : null));
}

/** Entities whose probability_by_region includes the given region name. */
async function entitiesForRegion(regionName) {
  // family ships ahead of its migration: if the column isn't there yet
  // (pre-deploy DB), fall back to the pre-family shape rather than
  // breaking every encounter roll.
  try {
    const { rows } = await pool.query(
      `SELECT e.id, e.name, e.slug, e.type, e.active, e.danger, e.url_path,
              e.biomes, e.probability_by_region, e.shadow_weight,
              COALESCE(e.family, p.slug) AS family,
              en.lore->>'en'   AS description,
              en.aspect->>'en' AS description_summary
       FROM entities e
       LEFT JOIN entities p ON p.id = e.parent_id
       LEFT JOIN entities_narration en
              ON en.entity_id = e.id AND en.kind = 'entity'
       WHERE EXISTS (
         SELECT 1 FROM jsonb_array_elements(e.probability_by_region) pbr
         WHERE pbr->>'region' = $1
       )`,
      [regionName]
    );
    return rows;
  } catch (err) {
    if (err.code !== '42703') throw err; // undefined_column only
    const { rows } = await pool.query(
      `SELECT e.id, e.name, e.slug, e.type, e.active, e.danger, e.url_path,
              e.biomes, e.probability_by_region, e.shadow_weight,
              en.lore->>'en'   AS description,
              en.aspect->>'en' AS description_summary
       FROM entities e
       LEFT JOIN entities_narration en
              ON en.entity_id = e.id AND en.kind = 'entity'
       WHERE EXISTS (
         SELECT 1 FROM jsonb_array_elements(e.probability_by_region) e
         WHERE e->>'region' = $1
       )`,
      [regionName]
    );
    return rows;
  }
}

// Daily checkpoints are computed in routing.js; tripDay.js uses them directly.

/** Types of location that allow sleeping indoors. */
const INDOOR_REST_TYPES = SETTLEMENT_TYPES;

/**
 * Sample real DEM elevation at 3 points in the day (dawn, midday, dusk).
 * Returns null if DEM is not available.
 */
async function sampleElevationProfile(segments, dayStartSeconds, dayEndSeconds) {
  const midSeconds = dayStartSeconds + (dayEndSeconds - dayStartSeconds) / 2;

  const ptDawn = positionAtSeconds(segments, dayStartSeconds);
  const ptMid = positionAtSeconds(segments, midSeconds);
  const ptDusk = positionAtSeconds(segments, dayEndSeconds);

  try {
    const [r0, r1, r2] = await Promise.all([
      pool.query('SELECT get_elevation_at_point($1, $2) AS elev', [ptDawn[0], ptDawn[1]]),
      pool.query('SELECT get_elevation_at_point($1, $2) AS elev', [ptMid[0], ptMid[1]]),
      pool.query('SELECT get_elevation_at_point($1, $2) AS elev', [ptDusk[0], ptDusk[1]]),
    ]);

    const e0 = parseFloat(r0.rows[0]?.elev) || 0;
    const e1 = parseFloat(r1.rows[0]?.elev) || 0;
    const e2 = parseFloat(r2.rows[0]?.elev) || 0;

    const totalGain = Math.max(0, e1 - e0) + Math.max(0, e2 - e1);
    const totalLoss = Math.max(0, e0 - e1) + Math.max(0, e1 - e2);
    const significant = totalGain > 150 || totalLoss > 150;

    return { dawn_m: Math.round(e0), midday_m: Math.round(e1), dusk_m: Math.round(e2), total_gain_m: Math.round(totalGain), total_loss_m: Math.round(totalLoss), significant };
  } catch {
    return null;
  }
}

/** Sample geographic context (biomes, altitude, locations) along a leg LineString.
 *  Locations are gathered within 10 km of the leg, each tagged with the fraction
 *  (0..1) of the leg at which it is nearest, so the caller can derive a passing time. */
async function sampleLegContext(legGeoJSON) {
  const geojson = JSON.stringify(legGeoJSON);
  const { rows } = await pool.query(
    `WITH leg AS (
       SELECT ST_SetSRID(ST_GeomFromGeoJSON($1), 4326) AS geom
     )
     SELECT
       (SELECT COALESCE(json_agg(json_build_object(
          'type', b.type,
          'area_km2', round((ST_Area(ST_Intersection(b.geom, leg.geom)::geography) / 1000000)::numeric, 2),
          'total_area_km2', round((ST_Area(b.geom::geography) / 1000000)::numeric, 2),
          'fraction', ST_LineLocatePoint(leg.geom, ST_Centroid(ST_Intersection(b.geom, leg.geom)))
        )), '[]'::json)
        FROM biomes b, leg WHERE ST_Intersects(b.geom, leg.geom)) AS biomes,
       (SELECT COALESCE(json_agg(DISTINCT a.altitude_type), '[]'::json)
        FROM altitude_layers a, leg WHERE ST_Intersects(a.geom, leg.geom)) AS altitude,
       (SELECT COALESCE(json_agg(json_build_object(
          'id', l.id,
          'name', l.name,
          'type', l.location_type,
          'region', l.region,
          'region_id', l.region_id,
          'aspect', pd.aspect->>'en',
          'aspect_es', pd.aspect->>'es',
          'population', l.population,
          'inhabitants', l.inhabitants,
          'cultural_family', rg.cultural_family,
          'fraction', ST_LineLocatePoint(leg.geom, ST_ClosestPoint(leg.geom, l.geom)),
          'distance_km', round((ST_Distance(l.geom::geography, leg.geom::geography) / 1000)::numeric, 2),
          'size_radius_km', rad.size_km,
          'influence_radius_km', rad.infl_km,
          'presence', ficha.presence_en,
          -- The ficha's own id and its authored happenings: the pool
          -- the moment fires against (ADR-0024). NULL for places whose
          -- ficha is prose alone — they never execute.
          'narration_id', ficha.ficha_id,
          'happening_situations', ficha.situations,
          -- The ficha of five fields (ADR-0024): when present it REPLACES
          -- the raw presence prose in the narrator's reference material —
          -- es/se_percibe/nunca/firma are the place's discipline, not
          -- texture.
          'brief', ficha.brief,
          -- The regional layer is inherited, never authored on the place:
          -- voice and dominant facts carry underneath, limits accumulate.
          'region_brief', rgd.brief,
          'presence_es', ficha.presence_es,
          -- The conditioned faces ride along: the day's variant order
          -- (snow, rain, season…) picks which — if any — replaces the
          -- base presence when the ficha is read.
          'presence_variants', ficha.variants,
          -- The record's own words for what the place IS — kind and the
          -- closed-registry thematic tags (ruins, danger, melancholy…) —
          -- so a distant sighting can be true to the case, not default.
          'narration_type', COALESCE(ficha.type_en, pd.type->>'en'),
          'record_tags', COALESCE(ficha.tags, pd.tags),
          -- The place's declared force (0-4): a ruin hits harder than a
          -- crossroads. The ficha's word wins; the depiction is fallback.
          'intensity', COALESCE(ficha.intensity, pd.intensity),
          -- Who keeps the door, when the ficha says so — 'una viuda de
          -- smial hondo' names the host's people and gender in prose.
          'keeper', COALESCE(ficha.keeper_en, ficha.keeper_es),
          -- The resident herself: the entity living at this location
          -- (is_npc, tier='resident'), her person-gloss on her ficha.
          -- A real entity row — the traveller's Relation is with her,
          -- not with a blob on the place.
          'host', CASE WHEN host_e.name IS NULL THEN NULL
                       ELSE jsonb_build_object(
                         'name', host_e.name,
                         'slug', host_e.slug,
                         'people', host_e.npc_meta->>'people',
                         'gloss', host_e.npc_meta->>'gloss',
                         'gender', host_e.npc_meta->>'gender')
                  END,
          -- Where the leg first crosses into the influence circle (the
          -- sighting moment) and the compass bearing from there to the
          -- place. NULL when the leg never reaches the circle at all —
          -- the ST_DWithin filter can still admit near-misses.
          'entry_fraction', vis.frac,
          'entry_bearing_deg', CASE WHEN vis.frac IS NOT NULL THEN
            round(degrees(ST_Azimuth(
              ST_LineInterpolatePoint(leg.geom, vis.frac),
              ST_ClosestPoint(l.geom, ST_LineInterpolatePoint(leg.geom, vis.frac))
            ))::numeric, 1) END
        ) ORDER BY ST_LineLocatePoint(leg.geom, ST_ClosestPoint(leg.geom, l.geom))), '[]'::json)
        FROM leg, locations l
        LEFT JOIN regions rg ON rg.id = l.region_id
        LEFT JOIN places_narration rgd ON rgd.id = rg.depiction_id
        LEFT JOIN places_narration pd ON pd.id = l.depiction_id
        -- A place's voice reaches as far as its anchored ficha's influence
        -- radius (authored on the record); without one, the flat 10km window
        -- stands. An influence of 0 means hidden unless crossed exactly.
        LEFT JOIN LATERAL (
          SELECT MAX(p.influence_radius_km) AS infl_km,
                 MAX(p.size_radius_km) AS size_km
            FROM places_narration p WHERE p.location_id = l.id
        ) rad ON true
        -- The anchored place ficha's "being there" prose: once the leg is
        -- inside the size radius the place executes — this text, not a
        -- choice, is what the traveller gets.
        LEFT JOIN LATERAL (
          SELECT f.id AS ficha_id,
                 f.situations AS situations,
                 f.brief AS brief,
                 f.presence->>'en' AS presence_en,
                 f.presence->>'es' AS presence_es,
                 f.variants AS variants,
                 f.type->>'en' AS type_en,
                 f.tags AS tags,
                 f.intensity,
                 f.facts->'keeper'->>'en' AS keeper_en,
                 f.facts->'keeper'->>'es' AS keeper_es
            FROM places_narration f
           WHERE f.location_id = l.id AND f.kind = 'place'
           LIMIT 1
        ) ficha ON true
        LEFT JOIN LATERAL (
          SELECT e.name, e.slug, en.payload->'npc' AS npc_meta
            FROM entities e
            LEFT JOIN entities_narration en
              ON en.entity_id = e.id AND en.kind = 'entity'
           WHERE e.location_id = l.id AND e.is_npc
           ORDER BY (e.tier = 'resident') DESC, e.id
           LIMIT 1
        ) host_e ON true
        LEFT JOIN LATERAL (
          SELECT CASE WHEN ST_Intersects(
                       ST_Buffer(l.geom::geography, COALESCE(rad.infl_km, 10) * 1000)::geometry,
                       ST_StartPoint(leg.geom)) THEN 0.0
                      ELSE MIN(ST_LineLocatePoint(leg.geom, p.geom)) END AS frac
            FROM ST_Dump(ST_Intersection(
              leg.geom,
              ST_Boundary(ST_Buffer(l.geom::geography, COALESCE(rad.infl_km, 10) * 1000)::geometry)
            )) p
           WHERE ST_GeometryType(p.geom) = 'ST_Point'
        ) vis ON true
        WHERE ST_DWithin(l.geom::geography, leg.geom::geography, COALESCE(rad.infl_km, 10) * 1000)
          AND ST_Distance(l.geom::geography, ST_StartPoint(leg.geom)::geography) > 3000) AS locations,
       (SELECT COALESCE(json_agg(json_build_object(
          'name', w.name,
          'type', w.water_type,
          'aspect', wd.aspect->>'en',
          'fraction', ST_LineLocatePoint(
            leg.geom,
            ST_ClosestPoint(leg.geom, ST_Centroid(ST_Intersection(leg.geom, w.geom)))
          )
        ) ORDER BY ST_LineLocatePoint(
            leg.geom,
            ST_ClosestPoint(leg.geom, ST_Centroid(ST_Intersection(leg.geom, w.geom)))
        )), '[]'::json)
        FROM water w
        LEFT JOIN places_narration wd ON wd.id = w.depiction_id
        , leg
        WHERE w.water_type IN ('river', 'stream')
          AND ST_Intersects(w.geom, leg.geom)) AS water_crossings,
       (SELECT COALESCE(json_agg(json_build_object(
          'name', w.name,
          'type', w.water_type,
          'aspect', wd.aspect->>'en',
          'distance_km', round((ST_Distance(w.geom::geography, leg.geom::geography) / 1000)::numeric, 2),
          'fraction', ST_LineLocatePoint(
            leg.geom,
            ST_ClosestPoint(leg.geom, ST_Centroid(w.geom))
          )
        ) ORDER BY ST_Distance(w.geom::geography, leg.geom::geography)), '[]'::json)
        FROM water w
        LEFT JOIN places_narration wd ON wd.id = w.depiction_id
        , leg
        WHERE w.water_type = 'lake'
          AND ST_DWithin(w.geom::geography, leg.geom::geography, 1000)) AS water_sources`,
    [geojson]
  );
  return rows[0];
}

/** Latitude of the real-world climate analog covering a point — the day's
 * sun keeps the analog's hours (Finnmark, the Cairngorms, Finisterre), not
 * the map's own geometry. Returns {analog_lat, analog_location} or nulls
 * when no climate zone covers the point. */
async function climateAnalogAtPoint(lng, lat) {
  try {
    // Climate is its own spatial layer: resolve the zone polygon directly,
    // independent of which region holds the point.
    const { rows } = await pool.query(
      `SELECT cz.analog_lat, cz.analog_location
       FROM climate_zones cz
       WHERE cz.analog_lat IS NOT NULL
         AND cz.geom IS NOT NULL
         AND ST_Intersects(cz.geom, ST_SetSRID(ST_MakePoint($1, $2), 4326))
       LIMIT 1`,
      [lng, lat]
    );
    return rows[0] || { analog_lat: null, analog_location: null };
  } catch {
    return { analog_lat: null, analog_location: null };
  }
}

/** Climate at a point/timestamp using the PostGIS transition function. */
async function climateAtPoint(lng, lat, timestamp) {
  try {
    const { rows } = await pool.query(
      `SELECT get_climate_at_point_with_transition($1, $2, $3) AS result`,
      [lng, lat, timestamp]
    );
    const result = rows[0] && rows[0].result;
    if (!result || result.error) return null;
    return result;
  } catch (e) {
    return null;
  }
}

/**
 * Sample climate aligned to the narrative phases.
 *   - morning   (07:00-13:00): sampled at 07:00, 10:00 on the walking leg
 *   - afternoon (13:00-19:00): sampled at 13:00, 16:00 on the walking leg
 *   - night at camp (19:00 -> 07:00 next day): sampled at 19:00, 22:00,
 *     01:00, 04:00 at the camp position (leg end), so extreme night events
 *     (a midnight storm, a hard frost, wind) can surface in the narration.
 * Hours past midnight roll the date forward one day in the timestamp.
 */
async function sampleHourlyClimate(segments, dayStartSeconds, dayEndSeconds, dateISO, moonPhase = null) {
  // hour, phase, nextDay flag; walking hours use the leg, night uses the camp.
  const specs = [
    { hour: 7, phase: PHASE_MORNING, nextDay: false },
    { hour: 10, phase: PHASE_MORNING, nextDay: false },
    { hour: 13, phase: PHASE_AFTERNOON, nextDay: false },
    { hour: 16, phase: PHASE_AFTERNOON, nextDay: false },
    { hour: 19, phase: PHASE_NIGHT, nextDay: false },
    { hour: 22, phase: PHASE_NIGHT, nextDay: false },
    { hour: 1, phase: PHASE_NIGHT, nextDay: true },
    { hour: 4, phase: PHASE_NIGHT, nextDay: true },
  ];

  const legDuration = dayEndSeconds - dayStartSeconds;
  const campPoint = positionAtSeconds(segments, dayEndSeconds);
  const climateData = [];

  for (const { hour, phase, nextDay } of specs) {
    let point;
    if (phase === PHASE_NIGHT) {
      // Camped: weather is read at the camp, not along the (finished) leg.
      point = campPoint;
    } else {
      // Interpolate position for this hour over the walking window (07:00-19:00).
      const walkFraction = Math.max(0, Math.min(1, (hour - WALK_START_HOUR) / WALKING_HOURS));
      point = positionAtSeconds(segments, dayStartSeconds + walkFraction * legDuration);
    }

    const stampDate = nextDay ? addDaysISO(dateISO, 1) : dateISO;
    const timestamp = `${stamp1950(stampDate)} ${hour.toString().padStart(2, '0')}:00:00`;
    const climate = await climateAtPoint(point[0], point[1], timestamp);

    climateData.push({
      time: timestamp,
      phase,
      climate: climate || null,
      moon: moonPhase,
    });
  }

  return climateData;
}

/**
 * Sample climate overnight at the camp, from dusk until the next morning.
 * Focused on how conditions feel to a sleeping traveller (wind, rain, cold).
 * Hours past midnight roll the date forward one day in the timestamp.
 */
async function sampleNighttimeClimate(segments, dayEndSeconds, dateISO, moonPhase = null) {
  const specs = [
    { hour: 20, nextDay: false },
    { hour: 23, nextDay: false },
    { hour: 2, nextDay: true },
    { hour: 5, nextDay: true },
    { hour: 7, nextDay: true },
  ];

  const campPoint = positionAtSeconds(segments, dayEndSeconds);
  const climateData = [];

  for (const { hour, nextDay } of specs) {
    const stampDate = nextDay ? addDaysISO(dateISO, 1) : dateISO;
    const timestamp = `${stamp1950(stampDate)} ${hour.toString().padStart(2, '0')}:00:00`;
    const climate = await climateAtPoint(campPoint[0], campPoint[1], timestamp);

    climateData.push({
      time: timestamp,
      phase: PHASE_NIGHT,
      climate: climate || null,
      moon: moonPhase,
    });
  }

  return climateData;
}

// ---------------------------------------------------------------------------
// Date helpers
// ---------------------------------------------------------------------------

function addDaysISO(startDateISO, days) {
  const d = new Date(startDateISO);
  d.setUTCDate(d.getUTCDate() + days);
  return d.toISOString().slice(0, 10); // YYYY-MM-DD
}

function noonTimestamp1950(dateISO) {
  // dateISO is YYYY-MM-DD; map to 1950 noon for the climate dataset
  return `${stamp1950(dateISO)} 12:00:00`;
}

// The world clock runs on its own calendar (C30) but the climate dataset
// only covers 1950 — any in-world date samples the same month/day of
// 1950. Feb 29 has no 1950 twin: a leap-day journey reads Feb 28's sky.
export function stamp1950(dateISO) {
  const [, month, day] = dateISO.split('-');
  const safeDay = month === '02' && day === '29' ? '28' : day;
  return `1950-${month}-${safeDay}`;
}

// ---------------------------------------------------------------------------
// Encounter region resolver builders
// ---------------------------------------------------------------------------

/**
 * Find the road_type of the segment active at a given cumulative-seconds offset.
 * Falls back to 'off_road' if no matching segment is found.
 */
function roadTypeAtSeconds(segments, targetSeconds) {
  let acc = 0;
  for (const seg of segments) {
    if (targetSeconds <= acc + seg.seconds) return seg.road_type || 'off_road';
    acc += seg.seconds;
  }
  return segments.length > 0
    ? segments[segments.length - 1].road_type || 'off_road'
    : 'off_road';
}

/**
 * Build a getRegionInfo(elapsed) function for a walking phase: maps elapsed
 * walking hours to a position along the leg, resolves region + entities.
 * Regions and entities are precomputed/cached for the sampled time steps.
 * Also includes road_type and population_ratio for the encounter engine.
 */
async function buildWalkingPhaseResolver(segments, dayStartSeconds, phaseHours, timeStep, presenceLegs = []) {
  const steps = [];
  for (let elapsed = timeStep; elapsed <= phaseHours + 1e-9; elapsed += timeStep) {
    steps.push(Number(elapsed.toFixed(6)));
  }

  const points = steps.map((elapsed) =>
    positionAtSeconds(segments, dayStartSeconds + elapsed * SECONDS_PER_HOUR)
  );

  const regions = await regionsForPoints(points);

  // Attach entities (cached per region name)
  const entityCache = new Map();
  for (const region of regions) {
    if (region && !entityCache.has(region.name)) {
      entityCache.set(region.name, await entitiesForRegion(region.name));
    }
  }

  const phaseOfElapsed = (elapsed) =>
    WALK_START_HOUR + elapsed < MORNING_END_HOUR ? PHASE_MORNING : PHASE_AFTERNOON;

  const byStep = new Map();
  const dayPath = [];
  steps.forEach((elapsed, i) => {
    const region = regions[i];
    const absoluteSeconds = dayStartSeconds + elapsed * SECONDS_PER_HOUR;
    const road_type = roadTypeAtSeconds(segments, absoluteSeconds);
    const phase = phaseOfElapsed(elapsed);
    const point = points[i];
    if (point) {
      dayPath.push({
        lng: point[0],
        lat: point[1],
        hour_float: Number((WALK_START_HOUR + elapsed).toFixed(2)),
        phase,
        region: region?.name ?? null,
        region_id: region?.id ?? null,
      });
    }
    if (region) {
      byStep.set(elapsed, {
        ...region,
        entities: [
          ...(entityCache.get(region.name) || []),
          // Living-map rail: presence legs join the phase pool as
          // synthetic entities carrying their authored level.
          ...presencePoolEntries(presenceLegs, {
            regionName: region.name,
            regionId: region.id,
            road_type,
            phase,
          }),
        ],
        road_type,
      });
    } else {
      byStep.set(elapsed, null);
    }
  });

  return {
    resolve: (elapsed) => byStep.get(Number(elapsed.toFixed(6))) || null,
    dayPath,
  };
}

/**
 * Build a getRegionInfo function for the NIGHT phase: the company is camped at
 * a fixed position, so the region/entities are constant.
 * Night always uses road_type 'off_road' (party is camped, not on a road).
 */
async function buildNightRegionResolver(campPoint) {
  const region = await regionAtPoint(campPoint[0], campPoint[1]);
  if (!region) return () => null;
  const entities = await entitiesForRegion(region.name);
  const info = { ...region, entities, road_type: 'off_road' };
  return () => info;
}

// ---------------------------------------------------------------------------
// Main generator
// ---------------------------------------------------------------------------

/**
 * Generate a single day's object for a trip.
 *
 * @param {Object} params
 * @param {Object} params.trip - trip row ({ route, start_date, ... })
 * @param {number} params.dayNumber - 1-based day index
 * @param {() => number} [params.rng] - RNG (defaults to Math.random)
 * @param {Array<string>} [params.excludedEntityIds] - entity IDs to exclude from encounters
 * @param {number} [params.characterId] - character ID for state lookups
 * @param {Object} [params.character] - character row with resistance stat for rolls
 * @param {Array<string>} [params.recentForms] - forms used in previous chapters (anti-repetition)
 * @returns {Promise<Object|null>} the day object, or null if the trip is complete
 */
export async function generateDay({ trip, dayNumber, rng = Math.random, excludedEntityIds = [], characterId = null, character = {}, recentForms = [], toldPlaceIds = [], shadowFactor = 1, shadowBand = null, usedRegionDescriptions = {}, usedTerrainPhrases = {}, startState = null }) {
  const route = typeof trip.route === 'string' ? JSON.parse(trip.route) : trip.route;
  const segments = flattenRoute(route);
  const routeSeconds = totalSeconds(segments);
  const checkpoints = route?.checkpoints || [];
  const checkpoint = checkpoints[dayNumber - 1] || null;

  let dayStartSeconds;
  let dayEndSeconds;

  if (checkpoints.length > 0) {
    if (dayNumber > checkpoints.length) {
      return null; // all checkpoints consumed; trip is complete
    }
    dayStartSeconds = dayNumber === 1 ? 0 : checkpoints[dayNumber - 2].time_seconds;
    dayEndSeconds = checkpoints[dayNumber - 1].time_seconds;
  } else {
    // Legacy route without checkpoints
    dayStartSeconds = (dayNumber - 1) * WALKING_HOURS * SECONDS_PER_HOUR;
    if (dayStartSeconds >= routeSeconds - 1e-6) {
      return null; // trip already complete
    }
    dayEndSeconds = Math.min(dayNumber * WALKING_HOURS * SECONDS_PER_HOUR, routeSeconds);
  }

  const leg = sliceLeg(segments, dayStartSeconds, dayEndSeconds);
  const walkingHoursThisDay = leg.seconds / SECONDS_PER_HOUR;

  // Leg geometry (need >= 2 points for PostGIS LineString)
  const legCoords = leg.coordinates.length >= 2
    ? leg.coordinates
    : [leg.start, leg.end];
  const legGeoJSON = { type: 'LineString', coordinates: legCoords };

  const startDate = typeof trip.start_date === 'string'
    ? trip.start_date.slice(0, 10)
    : new Date(trip.start_date).toISOString().slice(0, 10);
  const date = addDaysISO(startDate, dayNumber - 1);
  const moonPhase = getMoonPhase(date);

  // --- Climate (sampled hourly along the leg) ---
  // Resolved before region/terrain text: the day's weather and season decide
  // which description variants apply.
  const climate = await sampleHourlyClimate(segments, dayStartSeconds, dayEndSeconds, date, moonPhase);
  const variantOrder = variantOrderForDay(date, climate);

  // Solar anchors from the REAL climate analog at the leg's midpoint — the
  // day's dawn and dusk keep the analog's hours (Forochel keeps Finnmark's
  // sun, Talath Muil keeps the Cairngorms'), not the map geometry's and not
  // the fixed 7/19. Weather samples keep their clock hours; the anchors
  // serve phrasing and the dawn/day/dusk/night variant keys. Polar analogs
  // return {polar:'day'|'night'} — the sun may not rise at all.
  const midPoint = positionAtSeconds(segments, (dayStartSeconds + dayEndSeconds) / 2);
  const analog = await climateAnalogAtPoint(midPoint[0], midPoint[1]);
  const daylight = {
    ...daylightFor(date, analog.analog_lat ?? midPoint[1]),
    analog: analog.analog_location ?? null,
  };

  // --- Geographic sampling ---
  const context = await sampleLegContext(legGeoJSON);

  // --- Living-map rail: movers with an authored agenda today ---
  // Loaded before the walking resolver so presence legs can join the
  // encounter pools, and before encounters so march/resident legs can
  // become crossings and traces along the day's path.
  const activeMoverLegs = await loadActiveLegs(date);
  const trailsByLeg = activeMoverLegs.some((l) => l.leg_kind === 'march')
    ? await marchPositions(date)
    : new Map();

  const timeStep = 0.5; // Fixed time step for region sampling
  const walkingPhase = await buildWalkingPhaseResolver(segments, dayStartSeconds, walkingHoursThisDay, timeStep, activeMoverLegs);
  const walkingResolver = walkingPhase.resolve;

  // Ordered unique regions crossed during the walking phase (with description_summary)
  const orderedRegions = [];
  const seenRegions = new Set(); // Track seen regions to avoid duplicates

  for (let elapsed = timeStep; elapsed <= walkingHoursThisDay + 1e-9; elapsed += timeStep) {
    const info = walkingResolver(Number(elapsed.toFixed(6)));
    const name = info ? info.name : null;

    // Only add if we haven't seen this region before
    if (name && !seenRegions.has(name)) {
      seenRegions.add(name);
      orderedRegions.push({
        id: info.id || null,
        name,
        description_summary: info.description_summary || null,
        cultural_family: info.cultural_family || null,
        intensity: info.intensity ?? null,
        brief: info.brief ?? null,
        variants: info.variants ?? null,
        // When the leg first reads as this land — the crossing moment a
        // `region` event hangs on (toEvents).
        first_seen_hour_float: Number((WALK_START_HOUR + elapsed).toFixed(2)),
      });
    }
  }

  const regionNames = orderedRegions.map((r) => r.name);
  const seasonalSummaries = await loadSeasonalSummaries(regionNames);

  // Rotate region descriptions: pick the next unused summary for each region.
  // When all summaries have been consumed the region is named without description.
  // Legacy keyed seasonal picking remains only for regions not yet migrated to
  // explicit tag-gated variants; migrated regions leave conditionality to the
  // lane-aware materials instead of selecting the same face twice.
  for (const region of orderedRegions) {
    const hasExplicitVariants = (region.variants || [])
      .some((v) => (v?.tags || []).length > 0);
    const seasonal = hasExplicitVariants
      ? null
      : pickSeasonalSummary(seasonalSummaries, region.name, variantOrder, rng);
    if (seasonal) {
      region.description_summary = seasonal;
      continue;
    }

    const summaries = region.description_summary;
    if (!Array.isArray(summaries) || summaries.length === 0) {
      region.description_summary = typeof summaries === 'string' ? summaries : null;
      continue;
    }

    const used = usedRegionDescriptions[region.name] || [];
    const nextIndex = summaries.findIndex((_, i) => !used.includes(i));

    if (nextIndex === -1) {
      region.description_summary = null;
    } else {
      used.push(nextIndex);
      usedRegionDescriptions[region.name] = used;
      region.description_summary = summaries[nextIndex];
    }
  }

  // --- Road type breakdown (km) ---
  // Resolved before phrase loading so the road/trail categories only come
  // from the road the day actually walked.
  const roadTypes = {};
  for (const [type, meters] of Object.entries(leg.roadTypeBreakdown)) {
    roadTypes[type] = Number((meters / 1000).toFixed(3));
  }

  // --- Region-specific terrain phrases for the prompt ---
  // Only the categories the day actually crossed get loaded — an empty
  // category list would otherwise load every category in the region.
  // Terrain summaries use the day-scale tag set; each region adds its own
  // passage tags, since a first crossing and a return are not the same road.
  let regionHistory = [];
  try {
    regionHistory = trip?.id ? await loadRegionHistory(trip.id, dayNumber) : [];
  } catch (err) {
    console.warn('[variants] region history failed (passage tags empty):', err.message);
  }
  const passageTagsByRegion = new Map(
    orderedRegions.map((region) => [
      region.id,
      stayTagsForRegion(regionHistory, region),
    ]),
  );
  const regionByName = new Map(orderedRegions.map((region) => [region.name, region]));
  const terrainDayTags = dayWideTags({
    dateISO: date,
    variantOrder,
    crossedTypes: [
      ...(context.biomes || []).map((b) => b.type),
      ...(context.altitude || []),
    ],
    startState,
  });
  const categoriesToLoad = terrainCategoriesFor(context, roadTypes);
  const terrainDetails = await loadTerrainPhrasesDetailed(
    regionNames,
    categoriesToLoad,
    variantOrder,
    {
      tagSetForRegion: (regionName) => {
        const tags = new Set(terrainDayTags);
        const region = regionByName.get(regionName);
        for (const tag of passageTagsByRegion.get(region?.id) || []) tags.add(tag);
        return tags;
      },
    },
  );
  const terrainPhrases = terrainDetails.phrases;
  const terrainVariantMaterials = terrainDetails.materials;
  rotateTerrainPhrases(terrainPhrases, usedTerrainPhrases, rng);

  // --- Overnight climate at camp (dusk to 7am, sensation-focused) ---
  const nighttimeClimate = await sampleNighttimeClimate(segments, dayEndSeconds, date, moonPhase);

  // --- Overnight location: take it from the day's checkpoint ---
  // Resolved before encounters: once the traveller is inside a settlement
  // the wilderness spawn ends — encounters after arrival are cancelled.
  let overnightLocation = null;
  if (checkpoint && checkpoint.location) {
    overnightLocation = {
      id: checkpoint.location.id,
      name: checkpoint.location.name,
      type: checkpoint.location.type,
      region: checkpoint.location.region,
      region_id: checkpoint.location.region_id,
      // Routes stored before ADR-0015 carry description/description_es.
      aspect: checkpoint.location.aspect ?? checkpoint.location.description ?? null,
      aspect_es: checkpoint.location.aspect_es ?? checkpoint.location.description_es ?? null,
      presence: checkpoint.location.presence ?? null,
      presence_es: checkpoint.location.presence_es ?? null,
      population: checkpoint.location.population,
      inhabitants: checkpoint.location.inhabitants,
      keeper: checkpoint.location.keeper,
      host: checkpoint.location.host ?? null,
      cultural_family: checkpoint.location.cultural_family,
      indoor: INDOOR_REST_TYPES.includes(checkpoint.location.type),
      distance_km: overnightDistanceKm(
        leg.end,
        checkpoint.location.lng != null ? [checkpoint.location.lng, checkpoint.location.lat] : checkpoint.coordinates
      ),
    };
  }

  let overnightContext = 'IN_WILD';
  let overnightRegionId = null;
  if (overnightLocation) {
    overnightContext = 'IN_LOCATION';
    overnightRegionId = overnightLocation.region_id;
  } else {
    const campRegion = await resolveRegionAtPoint(leg.end[0], leg.end[1]);
    if (campRegion) overnightRegionId = campRegion.id;
  }

  const overnightInteraction = await resolveOvernight({
    context: overnightContext,
    locationId: overnightContext === 'IN_LOCATION' ? overnightLocation.id : null,
    locationType: overnightContext === 'IN_LOCATION' ? overnightLocation.type : null,
    regionId: overnightRegionId,
  });

  console.log(
    `[OVERNIGHT] context=${overnightContext} ` +
    `place=${overnightLocation ? overnightLocation.name : 'wild'} ` +
    `scope=${overnightInteraction.scope}`
  );

  // Hour the traveller reaches the overnight spot: end of the walking leg.
  // Inside a settlement every encounter after this point is cancelled —
  // town stories are a later feature; for now a settlement means safety.
  // Landmarks (ruins, watchtowers) don't count: camping by a ruin still
  // belongs to the wild.
  const arrivalHourFloat = WALK_START_HOUR + walkingHoursThisDay;
  const inSettlement = !!overnightLocation && SETTLEMENT_TYPES.includes(overnightLocation.type);

  // --- Mover crossings: the authored agenda meets the walked path ---
  // March legs sit at today's trail point (Crossing within contact radius,
  // Trace within notice radius); resident legs fire at the overnight stop
  // or on a greeting pass-through. Deterministic — the world promised.
  const moverFindings = detectMoverCrossings({
    legs: activeMoverLegs,
    trailsByLeg,
    dayPath: walkingPhase.dayPath,
    overnightLocation,
    arrivalHourFloat,
  });

  const formatClock = (h) => `${String(Math.floor(h)).padStart(2, '0')}:${String(Math.round((h - Math.floor(h)) * 60)).padStart(2, '0')}`;

  // One event per mover entity — a Crossing supersedes a Trace of the same being.
  const moverEventsByEntity = new Map();
  for (const m of moverFindings.traces) {
    if (!moverEventsByEntity.has(m.leg.entity_id)) {
      moverEventsByEntity.set(m.leg.entity_id, { ...m, kind: 'trace' });
    }
  }
  for (const m of moverFindings.crossings) {
    moverEventsByEntity.set(m.leg.entity_id, { ...m, kind: 'crossing' });
  }
  const moverEncounters = [...moverEventsByEntity.values()].map((m) => ({
    hour: formatClock(m.hour_float),
    hour_float: ((m.hour_float % 24) + 24) % 24,
    phase: m.phase ?? null,
    region: m.region ?? null,
    entity: {
      id: m.leg.entity_id,
      name: m.leg.entity_name,
      slug: m.leg.entity_slug,
      type: m.leg.entity_type,
      danger: m.leg.danger,
      family: m.leg.family ?? null,
      shadow_weight: m.leg.shadow_weight ?? 0,
    },
    _mover: { leg: m.leg, kind: m.kind },
  }));
  const scheduledMoverIds = new Set(moverEncounters.map((m) => m.entity.id));

  // --- Encounters ---
  // The shadow loop biases the spawn toward evil entities, capped per day and
  // damped in friendly regions.
  // Morning phase (07:00 - 13:00)
  const morningResult = simulatePhaseEncounters({
    startHour: WALK_START_HOUR,
    phaseHours: MORNING_HOURS,
    phase: PHASE_MORNING,
    getRegionInfo: walkingResolver,
    rng,
    excludedEntityIds,
    shadowFactor,
    excludeEvil: false,
    friendlyFamilies: FRIENDLY_FAMILIES,
  });

  let evilSoFar = countEvilEncounters(morningResult.encounters);

  // Afternoon phase (13:00 - 19:00)
  const afternoonResult = simulatePhaseEncounters({
    startHour: MORNING_END_HOUR,
    phaseHours: AFTERNOON_HOURS,
    phase: PHASE_AFTERNOON,
    // The resolver maps elapsed to absolute walking hours — offset the
    // afternoon lookup so its midpoint samples the 16:00 position, not 10:00.
    getRegionInfo: (elapsed) => walkingResolver(MORNING_HOURS + elapsed),
    rng,
    excludedEntityIds: [...excludedEntityIds, ...morningResult.usedEntityIds],
    shadowFactor,
    excludeEvil: evilSoFar >= MAX_EVIL_ENCOUNTERS_PER_DAY,
    friendlyFamilies: FRIENDLY_FAMILIES,
  });

  evilSoFar += countEvilEncounters(afternoonResult.encounters);

  // Night phase (19:00 - 07:00 next day), split into before-sleep and mid-night timings
  const nightResolver = await buildNightRegionResolver(leg.end);
  const nightRegion = nightResolver(0);
  const nightResult = simulateNightEncounters({
    region: nightRegion,
    rng,
    base: 1.6,
    excludedEntityIds: [...excludedEntityIds, ...morningResult.usedEntityIds, ...afternoonResult.usedEntityIds],
    shadowFactor,
    excludeEvil: evilSoFar >= MAX_EVIL_ENCOUNTERS_PER_DAY,
    friendlyFamilies: FRIENDLY_FAMILIES,
  });

  // Collect raw encounters in phase order, strip internal field.
  // Mover crossings ride along as authored meetings; a presence leg the
  // pool also drew is dropped — the deterministic crossing already stands.
  const rawEncounters = encountersBeforeSettlement(
    [...morningResult.encounters, ...afternoonResult.encounters, ...nightResult.encounters]
      .filter((e) => !(e.entity?._moverLeg && scheduledMoverIds.has(e.entity.id)))
      .concat(moverEncounters),
    arrivalHourFloat,
    inSettlement
  )
    .sort((a, b) => a.hour_float - b.hour_float)
    .map((e) => {
      // Hoist the mover marker off the entity — scheduled crossings carry
      // `e._mover` already; a presence leg drawn by the pool gets one too
      // (kind 'crossing' — the meeting happened).
      const moverLeg = e._mover?.leg ?? e.entity?._moverLeg ?? null;
      const out = {
        ...e,
        entity: {
          ...e.entity,
          probability_by_region: undefined,
          _moverLeg: undefined,
        }
      };
      if (moverLeg && !out._mover) out._mover = { leg: moverLeg, kind: 'crossing' };
      return out;
    });

  // --- Resolve interaction forms for each encounter ---
  const chapterForms = []; // tracks forms used within this chapter
  const encounters = [];

  // Build region name -> cultural_family and region name -> id maps for
  // entities_narration contact queries (specificity scoring + context filters)
  const culturalFamilyByRegion = new Map();
  const regionIdByRegion = new Map();
  for (const r of orderedRegions) {
    if (r.name && r.cultural_family) {
      culturalFamilyByRegion.set(r.name, r.cultural_family);
    }
    if (r.name && r.id != null) {
      regionIdByRegion.set(r.name, r.id);
    }
  }

  for (const e of rawEncounters) {
    const encounterCulturalFamily = culturalFamilyByRegion.get(e.region) || null;
    const encounterRegionId = regionIdByRegion.get(e.region) || null;

    // The living-map rail: a scheduled crossing/trace (or a presence pick)
    // resolves through its own leg contact — aspect for the sign, a picked
    // variant for the meeting — not through the form lottery.
    const moverLeg = e._mover?.leg ?? null;
    const interaction = moverLeg
      ? resolveMoverContact(moverLeg, moverLeg, e._mover?.kind ?? 'crossing', character, rng)
      : await resolveEncounter(
        e.entity,
        character,
        recentForms,
        rng,
        chapterForms,
        {
          shadowBand,
          culturalFamily: encounterCulturalFamily,
          regionId: encounterRegionId,
          nightTiming: e.night_timing ?? null,
        }
      );
    // A race-gated leg contact speaks to no one here — the meeting
    // never happened for this traveller.
    if (!interaction) continue;
    chapterForms.push(interaction.form);
    encounters.push({ ...e, interaction });
  }

  // C27/Wave C: encounter gifts ride the interaction engine now — each
  // picked situation's sole/shared Interactions carry the same effects,
  // applied by resolveDayChoices before resolution (and felt by the mind
  // mid-day). `day.commands` stays the rail they land on.
  const dayCommands = [];

  // --- Biomes: derive the clock hour each is crossed from its leg fraction ---
  const biomesWithTime = (context.biomes || []).map((b) => {
    const frac = typeof b.fraction === 'number' ? Math.max(0, Math.min(1, b.fraction)) : 0;
    const hourFloat = WALK_START_HOUR + frac * walkingHoursThisDay;
    const hh = Math.floor(hourFloat);
    const mm = Math.round((hourFloat - hh) * 60);
    return {
      type: b.type,
      area_km2: b.area_km2,
      total_area_km2: b.total_area_km2,
      fraction: b.fraction,
      hour_float: Number(hourFloat.toFixed(2)),
      hour: `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}`,
    };
  });

/** The conditioned presence text for `lang`, or null when no variant
 * matches the day's order — same-key entries join as authored
 * sections, and a lang the variant lacks falls back to the base face.
 * 'base' is never a winning key: the column's base presence IS it.
 * Legacy keyed picking serves only unmigrated records: once any variant
 * carries explicit tags the lane-aware materials own conditionality —
 * the same face must not be selected twice by two doctrines (ADR-0024). */
function variantPresence(location, lang, keyOrder) {
  const variants = location?.presence_variants;
  if ((variants || []).some((v) => (v?.tags || []).length > 0)) return null;
  const hits = pickVariants(
    { variants },
    (keyOrder || []).filter((k) => k && k !== 'base'));
  const text = (hits || [])
    .map((v) => v?.text?.[lang])
    .filter(Boolean)
    .join('\n');
  return text || null;
}

  // --- Locations: derive the clock hour each is passed from its leg fraction ---
  // Full context rides along (population, inhabitants, both descriptions) —
  // the mind and the narrator need the authored detail, not just a name.
  // `entered` marks the one the traveller actually stopped at; `hostile`
  // flags enemy-kingdom places that are skirted, never entered.
  const momentDay = {
    date,
    climate,
    biomes: biomesWithTime,
    altitude: context.altitude || [],
  };
  for (const region of orderedRegions) {
    const passageTags = passageTagsByRegion.get(region.id) || [];
    region.passage_tags = passageTags;
    const variantResolution = resolveRegionVariantMaterials(region, {
      day: momentDay,
      state: startState,
    });
    region.moment_tags = variantResolution?.momentTags ?? [];
    region.variant_materials = variantResolution?.materials ?? null;
  }
  const locations = (context.locations || []).map((l) => {
    const frac = typeof l.fraction === 'number' ? Math.max(0, Math.min(1, l.fraction)) : 0;
    const hourFloat = WALK_START_HOUR + frac * walkingHoursThisDay;
    const hh = Math.floor(hourFloat);
    const mm = Math.round((hourFloat - hh) * 60);
    const entered = !!overnightLocation && overnightLocation.id === l.id;
    // Inside the authored size radius the place executes: the traveller
    // is IN it, and the ficha speaks — there is no choice to make.
    const visited = !entered && l.distance_km != null
      && (l.distance_km === 0
        || (l.size_radius_km != null && l.distance_km <= l.size_radius_km));
    // A place that stays beyond its size radius is met first as a shape on
    // the horizon: the leg records where it crossed into the influence
    // circle and in which direction the place lies from there.
    const sighted = !entered && !visited
      && l.entry_fraction != null
      && l.distance_km != null
      && l.distance_km > Math.max(l.size_radius_km ?? 0, SIGHTING_MIN_DISTANCE_KM);
    const sFrac = sighted ? Math.max(0, Math.min(1, l.entry_fraction)) : null;
    const sHourFloat = sFrac != null ? WALK_START_HOUR + sFrac * walkingHoursThisDay : null;
    const shh = sHourFloat != null ? Math.floor(sHourFloat) : 0;
    const smm = sHourFloat != null ? Math.round((sHourFloat - shh) * 60) : 0;
    // Passage tags are the region's stay vocabulary plus the place's own
    // return: a ground already told this trip is entered as a return, not
    // a first arrival — `entry:return` is the gate the revisit faces use
    // (ADR-0024). Without it "the return" would fire for anyone re-entering
    // the region even when they have never seen this place, which is false.
    const told = toldPlaceIds.has(l.id);
    const passageTags = [
      ...(passageTagsByRegion.get(l.region_id) || []),
      ...(told ? ['entry:return'] : []),
    ];
    const variantResolution = resolvePlaceVariantMaterials({
      hour_float: hourFloat,
      passage_tags: passageTags,
      presence_variants: l.presence_variants,
    }, {
      day: momentDay,
      state: startState,
    });
    return {
      id: l.id,
      name: l.name,
      type: l.type,
      region: l.region,
      region_id: l.region_id,
      aspect: l.aspect,
      aspect_es: l.aspect_es,
      population: l.population,
      inhabitants: l.inhabitants,
      cultural_family: l.cultural_family,
      distance_km: l.distance_km,
      size_radius_km: l.size_radius_km,
      influence_radius_km: l.influence_radius_km,
      hour_float: Number(hourFloat.toFixed(2)),
      hour: `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}`,
      sighted,
      sighted_hour_float: sighted ? Number(sHourFloat.toFixed(2)) : null,
      sighted_hour: sighted ? `${String(shh).padStart(2, '0')}:${String(smm).padStart(2, '0')}` : null,
      sighted_direction: sighted ? compassDirection(l.entry_bearing_deg) : null,
      visited,
      // The ficha's id and its authored happenings — the pool the
      // moment fires against when the traveller is in the place.
      narration_id: l.narration_id ?? null,
      happening_situations: l.happening_situations ?? [],
      // Generation resolves the world/passage facts it knows; the scene
      // player refreshes the selection with the body and running mood at
      // the exact moment the place is lived.
      presence_variants: l.presence_variants ?? null,
      passage_tags: passageTags,
      moment_tags: variantResolution?.momentTags ?? [],
      variant_materials: variantResolution?.materials ?? null,
      // The day's conditioned face wins over the base prose: the
      // meadow's six-week bloom is a summer text, its buried grey a
      // winter one — the ficha says which day each belongs to. The
      // solar key (dawn|day|dusk|night at the passing hour) leads the
      // order, ahead of weather and season.
      presence: variantPresence(l, 'en', [solarKey(hourFloat, daylight), ...variantOrder]) ?? l.presence ?? null,
      presence_es: variantPresence(l, 'es', [solarKey(hourFloat, daylight), ...variantOrder]) ?? l.presence_es ?? null,
      narration_type: l.narration_type ?? null,
      record_tags: l.record_tags || [],
      intensity: l.intensity ?? null,
      // The ficha's own layer plus the inherited regional layer — the
      // narrator receives the two separately and the composer layers them.
      brief: l.brief ?? null,
      region_brief: l.region_brief ?? null,
      // Already met this trip (visited or slept in on an earlier day):
      // the road crossing its ground again is a return, not a first
      // arrival — the scene itself stays with its first telling.
      told,
      // The resident entity joined by location — a keeper met at her
      // own door, not only at the overnight stop.
      host: l.host ?? null,
      entered,
      hostile: isHostileLocation(l),
    };
  });

  // The overnight row comes from the checkpoint cache, not from the
  // leg-context query. When that checkpoint is also one of today's context
  // locations, copy its authored layers across so the night's scene carries
  // the same discipline as the arrival scene.
  if (overnightLocation) {
    const contextLocation = locations.find((l) => l.id === overnightLocation.id);
    if (contextLocation) {
      overnightLocation.brief = contextLocation.brief ?? null;
      overnightLocation.region_brief = contextLocation.region_brief ?? null;
    }
  }

  // --- Water crossings: rivers and streams intersecting the leg ---
  const waterCrossings = (context.water_crossings || []).map((w) => {
    const frac = typeof w.fraction === 'number' ? Math.max(0, Math.min(1, w.fraction)) : 0;
    const hourFloat = WALK_START_HOUR + frac * walkingHoursThisDay;
    const hh = Math.floor(hourFloat);
    const mm = Math.round((hourFloat - hh) * 60);
    const crossingType = w.type === 'river' ? 'bridge' : 'ford';
    return {
      name: w.name || null,
      type: w.type,
      aspect: w.aspect || null,
      crossing_type: crossingType,
      hour_float: Number(hourFloat.toFixed(2)),
      hour: `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}`,
    };
  });

  // --- Water sources: lakes and shores within reach of the day's leg ---
  const waterSources = (context.water_sources || []).map((w) => {
    const frac = typeof w.fraction === 'number' ? Math.max(0, Math.min(1, w.fraction)) : 0;
    const hourFloat = WALK_START_HOUR + frac * walkingHoursThisDay;
    const hh = Math.floor(hourFloat);
    const mm = Math.round((hourFloat - hh) * 60);
    return {
      name: w.name || null,
      type: w.type,
      aspect: w.aspect || null,
      distance_km: w.distance_km,
      hour_float: Number(hourFloat.toFixed(2)),
      hour: `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}`,
    };
  });

  // --- Ambient voice: tag-gated situations of the regions crossed today ---
  // The world emits the day's tag set (stay counts, entry, season, weather,
  // ground, body/mind); each ambient record's situations fire against it.
  const crossedTypes = [
    ...(context.biomes || []).map((b) => b.type),
    ...(context.altitude || []),
  ];
  const ambientSituations = await resolveAmbientSituations({
    tripId: trip.id,
    dayNumber,
    todayRegions: orderedRegions,
    dateISO: date,
    variantOrder,
    crossedTypes,
    startState,
    rng,
  });

  // --- Elevation profile: 3-point DEM sampling ---
  const elevationProfile = await sampleElevationProfile(segments, dayStartSeconds, dayEndSeconds);

  return {
    day_number: dayNumber,
    date,
    moon_phase: moonPhase,
    daylight,
    start: leg.start,
    end: leg.end,
    distance_km: Number((leg.distance_m / 1000).toFixed(3)),
    walking_hours: Number(walkingHoursThisDay.toFixed(2)),
    is_last_day: dayEndSeconds >= routeSeconds - 1e-6,
    geometry: legGeoJSON,
    regions: orderedRegions,
    terrain_phrases: terrainPhrases,
    terrain_variant_materials: terrainVariantMaterials,
    terrain_variant_rows: terrainDetails.rows,
    biomes: biomesWithTime,
    altitude: context.altitude || [],
    road_types: roadTypes,
    locations,
    climate,
    nighttime_climate: nighttimeClimate,
    encounters,
    water_crossings: waterCrossings,
    water_sources: waterSources,
    overnight_location: overnightLocation,
    overnight_interaction: overnightInteraction,
    ambient: [],
    ambient_situations: ambientSituations,
    // The day's conditioning order (snow, rain, season…): the happening
    // gate rebuilds the wide tag set from it at resolution time.
    variant_order: variantOrder,
    commands: dayCommands,
    elevation_profile: elevationProfile || null,
    rng,
  };
}
