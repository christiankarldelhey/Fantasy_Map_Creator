// ============================================================================
// Terrain phrases service
// ----------------------------------------------------------------------------
// Loads region-specific narrative phrases for terrain/road categories from
// scope-bound kind='ambient' records in places_narration. Returns null when
// no phrase exists, letting callers keep their default descriptions.
//
// NOTE: the pure lookup helpers (pickPhrase, pickPhraseForRegions) are back
// at home in this file — the world-voice migration (#52) moved phrasing out
// of the mind-engine, so their Python copy
// (mind-engine/app/natural_language/terrain_phrases.py) was removed in #54.
// The DB read stays because the Game domain calls it during day generation
// (domains/game/services/world/tripDay.js, via
// domains/game/adapters/storyClient.js).
// ============================================================================

import pool from '../../../../db.js';
import { selectVariants, materialiseVariantSelection } from './variantSelection.js';

/**
 * Pick a random phrase for a region/category combination.
 * @param {Object} phrasesMap { regionName: { category: [phrase, ...] } }
 * @param {string} regionName
 * @param {string} category
 * @param {() => number} [rng]
 * @returns {string|null}
 */
export function pickPhrase(phrasesMap, regionName, category, rng = Math.random) {
  const phrases = phrasesMap?.[regionName]?.[category];
  if (!Array.isArray(phrases) || phrases.length === 0) {
    return null;
  }
  return phrases[Math.floor(rng() * phrases.length)];
}

/**
 * Pick a phrase from the first region in the list that has one for the category.
 * @param {Object} phrasesMap
 * @param {string[]} regionNames
 * @param {string} category
 * @param {() => number} [rng]
 * @returns {string|null}
 */
export function pickPhraseForRegions(phrasesMap, regionNames, category, rng = Math.random) {
  if (!Array.isArray(regionNames)) {
    return null;
  }
  for (const name of regionNames) {
    const phrase = pickPhrase(phrasesMap, name, category, rng);
    if (phrase) {
      return phrase;
    }
  }
  return null;
}

function variantIds(variant) {
  return [variant?.id, variant?.key]
    .flatMap((x) => (Array.isArray(x) ? x : [x]))
    .filter(Boolean);
}

function legacyVariantHit(variants, variantOrder) {
  for (const key of [...(variantOrder || []), 'base']) {
    const hit = (variants || []).find((v) => variantIds(v).includes(key));
    if (Array.isArray(hit?.phrases) && hit.phrases.length > 0) return hit;
  }
  return null;
}

function materialPhrases(material) {
  if (!material) return null;
  if (Array.isArray(material.phrases) && material.phrases.length) return material.phrases;
  if (typeof material.text === 'string' && material.text) return [material.text];
  return null;
}

/**
 * Resolve raw terrain depiction rows lane-aware. `phrases` keeps the legacy
 * single exterior face used by terrain/road notes; `materials` keeps every
 * lane-winning face separate for the narrator. Untagged legacy variants remain
 * a migration fallback, but never produce lane materials.
 */
export function resolveTerrainVariantRows(rows, {
  tagSet = new Set(),
  tagSetForRegion = null,
  moodWord = null,
  lang = 'en',
  variantOrder = ['base'],
} = {}) {
  const phrases = {};
  const materials = {};

  for (const row of rows || []) {
    const regionName = row.region_name;
    const category = row.category;
    if (!regionName || !category) continue;
    const rowTags = tagSetForRegion ? tagSetForRegion(regionName, row) : tagSet;
    const selection = selectVariants(row.variants || [], rowTags, { moodWord });
    const materialised = materialiseVariantSelection(selection, { lang });
    const hasWinner = !!(materialised.world || materialised.passage || materialised.inner);

    if (hasWinner) {
      ((materials[regionName] ||= {})[category] = materialised);
    }

    const exteriorPhrases = materialPhrases(materialised.world)
      || materialPhrases(materialised.passage)
      || materialPhrases(legacyVariantHit(row.variants, variantOrder))
      || materialPhrases(materialised.base);
    if (exteriorPhrases) {
      (phrases[regionName] ||= {})[category] = exteriorPhrases;
    }
  }

  return { phrases, materials };
}

/**
 * Build a lookup map of region-specific phrases.
 * @param {string[]} regionNames
 * @param {string[]} [categories]
 * @param {string[]} [variantOrder] ordered variant keys (see
 *   seasonalVariants.variantOrderForDay); defaults to ['base']. For each
 *   region/category cell the first variant with seeded phrases wins.
 * @returns {Promise<Object>} { regionName: { category: [phrase, ...] } }
 */
export async function loadTerrainPhrases(regionNames, categories = [], variantOrder = ['base']) {
  const detailed = await loadTerrainPhrasesDetailed(regionNames, categories, variantOrder);
  return detailed.phrases;
}

/**
 * Load raw terrain depiction rows and resolve them lane-aware. `rows` rides
 * along for provenance/debugging; the legacy caller can still consume only
 * `phrases`, while the day wire can carry `materials` separately.
 */
export async function loadTerrainPhrasesDetailed(
  regionNames,
  categories = [],
  variantOrder = ['base'],
  opts = {},
) {
  if (!Array.isArray(regionNames) || regionNames.length === 0) {
    return { phrases: {}, materials: {}, rows: [] };
  }

  try {
    const rows = await loadTerrainRowsFromNarration(regionNames, categories);
    const resolved = resolveTerrainVariantRows(rows, { ...opts, variantOrder });
    return { ...resolved, rows };
  } catch (err) {
    console.warn('⚠️ Could not load terrain phrases from places_narration:', err.message);
    return { phrases: {}, materials: {}, rows: [] };
  }
}

/**
 * Reads scope-bound biome depictions (kind='depiction', origin
 * 'backfill:region_biome_descriptions'). Returns raw rows; selection lives in
 * resolveTerrainVariantRows so legacy and lane-aware callers share one query.
 */
async function loadTerrainRowsFromNarration(regionNames, categories) {
  const categoryFilter =
    Array.isArray(categories) && categories.length > 0
      ? 'AND p.payload->>\'category\' = ANY($2::text[])'
      : '';
  const params = categories.length > 0 ? [regionNames, categories] : [regionNames];

  const { rows } = await pool.query(
    `SELECT p.payload->>'region_name' AS region_name,
            p.payload->>'category' AS category,
            p.variants AS variants
       FROM places_narration p
      WHERE p.kind = 'depiction'
        AND p.payload->>'origin' = 'backfill:region_biome_descriptions'
        AND p.payload->>'region_name' = ANY($1::text[])
        ${categoryFilter}`,
    params
  );
  return rows;
}
