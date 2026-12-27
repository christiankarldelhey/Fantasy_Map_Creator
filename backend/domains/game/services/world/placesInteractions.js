// ============================================================================
// Places Interactions resolver
// ----------------------------------------------------------------------------
// Resolves the single best place/region interaction record (currently only
// 'overnight') by reading the region's cultural_family from the database and
// matching against the priority scopes defined in places_narration
// (records whose situations[] carries a 'context:overnight' situation).
//
// No cultural family is ever hard-coded here; it is always fetched from
// regions.cultural_family for the supplied region_id.
// ============================================================================

import pool from '../../../../db.js';
import { loadScoped } from './resolveNarrative.js';

const CACHE = new Map();

export function clearPlacesInteractionsCache() {
  CACHE.clear();
}

// Map a record to the flat row shape the ladder consumes. This ladder's only
// job now is SITUATION selection — which 'ovn:*' record owns tonight. The
// executable outcome (rest, shadow, sleep prose) lives in `interactions`
// and is applied by the engine's overnight pool before dayState resolves;
// the fields below stay null until that application lands.
// `id` is the narration record id ('ovn:*') — trip_days.places_narration_id
// points at it.
function overnightRecordToRow(r) {
  return {
    id: r.id,
    interaction_type: 'overnight',
    location_id: r.location_id,
    location_type: typeof r.type === 'object' && r.type !== null
      ? (r.type.en ?? r.type.es) : r.type,
    region_ids: Array.isArray(r.region_ids) ? r.region_ids : null,
    cultural_family: r.cultural_family,
    title: r.name?.en ?? r.name ?? r.payload?.title ?? null,
    description: r.presence?.en ?? null,
    rest_quality: null,
    shadow_effect: null,
    priority: r.priority,
  };
}

async function loadInteractions(interactionType) {
  if (CACHE.has(interactionType)) return CACHE.get(interactionType);

  let rows = [];
  if (interactionType === 'overnight') {
    rows = (await loadScoped(null, 'context:overnight')).map(overnightRecordToRow);
  }

  CACHE.set(interactionType, rows);
  return rows;
}

async function fetchCulturalFamily(regionId) {
  const { rows } = await pool.query(
    `SELECT r.id, r.name, r.cultural_family, rd.brief
     FROM regions r
     LEFT JOIN places_narration rd ON rd.id = r.depiction_id
     WHERE r.id = $1`,
    [regionId]
  );
  return rows[0] || null;
}

export async function resolveRegionAtPoint(lng, lat) {
  const { rows } = await pool.query(
    `SELECT id, name, cultural_family
     FROM regions
     WHERE ST_Contains(geom, ST_SetSRID(ST_MakePoint($1, $2), 4326))
     LIMIT 1`,
    [lng, lat]
  );
  return rows[0] || null;
}

const FALLBACK = {
  id: null,
  title: null,
  // No prose here (C13): an open-sky night is a fact; the mind-engine
  // NL pack owns how it reads (rest.open_sky).
  description: null,
  rest_quality: 1,
  shadow_effect: 0,
  priority: -1,
  scope: 'hardcoded_fallback',
};

/**
 * Resolve the best overnight interaction record.
 *
 * @param {Object} params
 * @param {'IN_LOCATION'|'IN_WILD'} params.context
 * @param {number|null} params.locationId
 * @param {string|null} params.locationType
 * @param {number} params.regionId
 * @returns {Promise<Object>}
 */
export async function resolveOvernight({ context, locationId, locationType, regionId }) {
  if (!regionId) {
    console.warn('[PLACES_INTERACTIONS] No region_id provided; returning fallback');
    return { ...FALLBACK };
  }

  const region = await fetchCulturalFamily(regionId);
  if (!region) {
    console.warn(`[PLACES_INTERACTIONS] Region ${regionId} not found; returning fallback`);
    return { ...FALLBACK };
  }

  const family = region.cultural_family || null;
  const rows = await loadInteractions('overnight');

  let candidates = [];

  const regionMatch = (r) => (r.region_ids || []).includes(Number(regionId));

  if (context === 'IN_LOCATION') {
    candidates = rows.filter((r) => {
      // L1: named location
      if (r.location_id != null && r.location_id === locationId) return true;
      if (r.location_type == null || r.location_type !== locationType) return false;
      // L2: type + unique region
      if (r.region_ids != null && regionMatch(r)) return true;
      // L3: type + family
      if (r.cultural_family != null && r.cultural_family === family) return true;
      // L0: generic type
      if (r.region_ids == null && r.cultural_family == null) return true;
      return false;
    });
  } else if (context === 'IN_WILD') {
    candidates = rows.filter((r) =>
      r.location_id == null &&
      r.location_type == null &&
      ((r.region_ids != null && regionMatch(r)) ||
       (r.cultural_family != null && r.cultural_family === family))
    );
  }

  candidates.sort((a, b) => b.priority - a.priority);
  let chosen = candidates[0] || null;
  let scope = chosen ? detectScope(chosen) : null;

  if (!chosen && context === 'IN_WILD') {
    chosen = rows.find((r) =>
      r.location_id == null &&
      r.location_type == null &&
      r.cultural_family === 'wild'
    ) || null;
    if (chosen) scope = 'family_wild';
  }

  if (!chosen && context === 'IN_LOCATION' && locationType) {
    chosen = rows.find((r) =>
      r.location_type === locationType &&
      r.region_ids == null &&
      r.cultural_family == null
    ) || null;
    if (chosen) scope = 'generic_type';
  }

  if (!chosen) {
    console.warn(
      `[PLACES_INTERACTIONS] No match for context=${context} ` +
      `locationId=${locationId} locationType=${locationType} regionId=${regionId} family=${family}`
    );
    return { ...FALLBACK };
  }

  return {
    id: chosen.id,
    interaction_type: chosen.interaction_type,
    title: chosen.title,
    description: chosen.description,
    rest_quality: chosen.rest_quality,
    shadow_effect: chosen.shadow_effect,
    priority: chosen.priority,
    scope,
    region: { id: region.id, name: region.name, cultural_family: family, brief: region.brief ?? null },
  };
}

function detectScope(row) {
  const scoped = (row.region_ids || []).length > 0;
  if (row.location_id != null) return 'location';
  if (row.location_type != null && scoped) return 'type_region';
  if (row.location_type != null && row.cultural_family != null) return 'type_family';
  if (row.location_type != null && !scoped && row.cultural_family == null) return 'generic_type';
  if (row.location_type == null && scoped) return 'region';
  if (row.location_type == null && row.cultural_family != null) return 'family';
  return 'unknown';
}
