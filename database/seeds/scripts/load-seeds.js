#!/usr/bin/env node

/**
 * Middle Earth Database Seed Loader
 *
 * Loads all seed data into the database entirely from Node.js.
 * Does NOT use PostgreSQL COPY FROM, \i, or pg_read_file — those require
 * the files to live on the DB server filesystem, which is not the case in
 * Railway or any managed Postgres environment.
 *
 * Strategy by data type:
 *   CSV  → parse in Node, INSERT via parameterized queries
 *   SQL  → read in Node, execute via pool.query (locations, roads are pure INSERTs)
 *   GeoJSON → parse in Node, INSERT with ST_GeomFromGeoJSON()
 */

import fs from 'fs/promises';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';
import pg from 'pg';
import dotenv from 'dotenv';
import yaml from 'js-yaml';
import { canonicalType, typeFromName } from './physical-types.js';
import { mintPlaceHost } from './npc-names.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

dotenv.config({ path: path.join(__dirname, '../../../backend/.env') });

const { Pool } = pg;

const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
});

const DATA_DIR = path.join(__dirname, '../data');

// ---------------------------------------------------------------------------
// CSV parser (handles quoted fields with commas and newlines)
// ---------------------------------------------------------------------------
function parseCsv(text) {
  const lines = [];
  let current = '';
  let inQuotes = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (ch === '"') {
      inQuotes = !inQuotes;
      current += ch;
    } else if (ch === '\n' && !inQuotes) {
      lines.push(current.replace(/\r$/, ''));
      current = '';
    } else {
      current += ch;
    }
  }
  if (current.trim()) lines.push(current);

  const headers = splitCsvLine(lines[0]);
  return lines.slice(1).filter(l => l.trim()).map(line => {
    const values = splitCsvLine(line);
    const obj = {};
    headers.forEach((h, i) => { obj[h] = values[i] ?? null; });
    return obj;
  });
}

function splitCsvLine(line) {
  const fields = [];
  let field = '';
  let inQ = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (ch === '"') {
      if (inQ && line[i + 1] === '"') { field += '"'; i++; }
      else inQ = !inQ;
    } else if (ch === ',' && !inQ) {
      fields.push(field);
      field = '';
    } else {
      field += ch;
    }
  }
  fields.push(field);
  return fields.map(f => {
    f = f.trim();
    if (f.startsWith('"') && f.endsWith('"')) f = f.slice(1, -1).replace(/""/g, '"');
    return f === '' ? null : f;
  });
}

function nullIfEmpty(v) {
  return (v === null || v === undefined || v === '' || v === '""') ? null : v;
}

// uuid[] whitelist — CSV holds a Postgres array literal "{a,b,c}" or
// semicolon-separated ids; empty stays NULL (= type-generic row).
function parseUuidList(v) {
  const s = nullIfEmpty(v);
  if (!s) return null;
  const inner = s.startsWith('{') && s.endsWith('}') ? s.slice(1, -1) : s;
  const ids = inner.split(/[;,]/).map((x) => x.trim()).filter(Boolean);
  return ids.length ? `{${ids.join(',')}}` : null;
}

// ---------------------------------------------------------------------------
// Seed: kingdoms
// ---------------------------------------------------------------------------
async function seedKingdoms() {
  console.log('👑 Seeding kingdoms...');
  const text = await fs.readFile(path.join(DATA_DIR, 'csv/kingdoms.csv'), 'utf8');
  const rows = parseCsv(text);
  for (const r of rows) {
    await pool.query(
      `INSERT INTO kingdoms (id, name, created_at)
       VALUES ($1, $2, $3)
       ON CONFLICT (id) DO UPDATE SET
         name = EXCLUDED.name`,
      [parseInt(r.id), r.name, nullIfEmpty(r.created_at) ?? new Date()]
    );
  }
  const { rows: [{ count }] } = await pool.query('SELECT COUNT(*) AS count FROM kingdoms');
  console.log(`✅ kingdoms: ${count} rows`);
}

// ---------------------------------------------------------------------------
// Climate infrastructure: the spatial layer the climate seeding depends on.
// Idempotent — the geom column, its index and the transition function are
// created or replaced, never duplicated. The function body is extracted from
// migrations/railway_critical_objects.sql so there is exactly one source.
// ---------------------------------------------------------------------------
async function ensureClimateInfrastructure() {
  await pool.query('ALTER TABLE climate_zones ADD COLUMN IF NOT EXISTS geom GEOMETRY(GEOMETRY, 4326)');
  await pool.query('CREATE INDEX IF NOT EXISTS idx_climate_zones_geom ON climate_zones USING GIST(geom)');
  const migPath = path.join(__dirname, '../../migrations/railway_critical_objects.sql');
  const mig = await fs.readFile(migPath, 'utf8');
  const start = mig.indexOf('CREATE OR REPLACE FUNCTION get_climate_at_point_with_transition(');
  const commentMarker = 'COMMENT ON FUNCTION get_climate_at_point_with_transition';
  const end = mig.indexOf(commentMarker);
  if (start === -1 || end === -1) throw new Error('climate function block not found in railway_critical_objects.sql');
  await pool.query(mig.slice(start, end));
  console.log('🌡️  Climate infrastructure ready (spatial layer + transition function)');
}

// ---------------------------------------------------------------------------
// Seed: climate_zones
// ---------------------------------------------------------------------------
async function seedClimateZones() {
  console.log('🌡️  Seeding climate_zones...');
  const text = await fs.readFile(path.join(DATA_DIR, 'csv/climate_zones.csv'), 'utf8');
  const rows = parseCsv(text);
  for (const r of rows) {
    await pool.query(
      `INSERT INTO climate_zones (id, "desc", temperature, precipitation, koppen, analog_location, analog_lat, analog_lon, created_at)
       VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
       ON CONFLICT (id) DO UPDATE SET
         "desc" = EXCLUDED."desc",
         temperature = EXCLUDED.temperature,
         precipitation = EXCLUDED.precipitation,
         koppen = EXCLUDED.koppen,
         analog_location = EXCLUDED.analog_location,
         analog_lat = EXCLUDED.analog_lat,
         analog_lon = EXCLUDED.analog_lon`,
      [
        parseInt(r.id),
        nullIfEmpty(r.desc),
        nullIfEmpty(r.temperature),
        nullIfEmpty(r.precipitation),
        nullIfEmpty(r.koppen),
        nullIfEmpty(r.analog_location),
        nullIfEmpty(r.analog_lat) !== null ? parseFloat(r.analog_lat) : null,
        nullIfEmpty(r.analog_lon) !== null ? parseFloat(r.analog_lon) : null,
        nullIfEmpty(r.created_at) ?? new Date(),
      ]
    );
  }
  const { rows: [{ count }] } = await pool.query('SELECT COUNT(*) AS count FROM climate_zones');
  console.log(`✅ climate_zones: ${count} rows`);
}

// ---------------------------------------------------------------------------
// Seed: entities
// ---------------------------------------------------------------------------
async function seedEntities() {
  console.log('🐉 Seeding entities...');
  const text = await fs.readFile(path.join(DATA_DIR, 'csv/entities.csv'), 'utf8');
  const rows = parseCsv(text);
  let inserted = 0;
  let skipped = 0;
  const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

  // parent_id FK: the CSV does not order parents before children. Rows whose
  // parent hasn't landed yet retry until a pass inserts nothing new; only
  // then are they counted as skipped.
  let pending = rows.filter((r) => {
    const id = nullIfEmpty(r.id);
    if (!id || !uuidRegex.test(id)) { skipped++; return false; }
    return true;
  });
  while (pending.length) {
    const next = [];
    for (const r of pending) {
      const id = nullIfEmpty(r.id);
      const parentId = nullIfEmpty(r.parent_id);
    const validParent = parentId && uuidRegex.test(parentId) ? parentId : null;

    let biomesArray = null;
    const rawBiomes = nullIfEmpty(r.biomes);
    if (rawBiomes) {
      try {
        const cleaned = rawBiomes.replace(/^{|}$/g, '').split(',').map(b => b.trim().replace(/^"|"$/g, '')).filter(Boolean);
        biomesArray = cleaned.length > 0 ? cleaned : null;
      } catch { biomesArray = null; }
    }

    const shadowWeight = nullIfEmpty(r.shadow_weight) !== null ? parseInt(r.shadow_weight, 10) : 0;

    const NPC_TYPES = ['humans', 'elves', 'dwarves', 'hobbits', 'orcs', 'maiar', 'living_trees', 'undead', 'drakes'];
    const isNpc = r.is_npc !== undefined && r.is_npc !== null && r.is_npc !== ''
      ? r.is_npc === 'true' || r.is_npc === 't'
      : NPC_TYPES.includes(r.type);

    // Optional columns: region_ids ({1,2,3}), probability_by_region (JSON), danger (int).
    // On conflict, COALESCE keeps existing values when the CSV leaves them empty.
    let regionIds = null;
    const rawRegionIds = nullIfEmpty(r.region_ids);
    if (rawRegionIds) {
      const cleaned = rawRegionIds.replace(/^{|}$/g, '').split(',').map(v => parseInt(v.trim(), 10)).filter(Number.isFinite);
      regionIds = cleaned.length > 0 ? cleaned : null;
    }
    let probByRegion = null;
    const rawProb = nullIfEmpty(r.probability_by_region);
    if (rawProb) {
      try { probByRegion = JSON.parse(rawProb); } catch { probByRegion = null; }
    }
    const danger = nullIfEmpty(r.danger) !== null ? parseInt(r.danger, 10) : null;

    try {
      await pool.query(
        `INSERT INTO entities (id, name, slug, type, active, tier, parent_id, url_path, biomes, shadow_weight, is_npc, created_at, region_ids, probability_by_region, danger)
         VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15)
         ON CONFLICT (id) DO UPDATE SET
           name = EXCLUDED.name,
           slug = EXCLUDED.slug,
           type = EXCLUDED.type,
           active = EXCLUDED.active,
           tier = EXCLUDED.tier,
           parent_id = EXCLUDED.parent_id,
           url_path = EXCLUDED.url_path,
           biomes = EXCLUDED.biomes,
           shadow_weight = EXCLUDED.shadow_weight,
           is_npc = EXCLUDED.is_npc,
           region_ids = COALESCE(EXCLUDED.region_ids, entities.region_ids),
           probability_by_region = COALESCE(EXCLUDED.probability_by_region, entities.probability_by_region),
           danger = COALESCE(EXCLUDED.danger, entities.danger)`,
        [
          id,
          r.name,
          r.slug,
          r.type,
          nullIfEmpty(r.active) ?? 'all-day',
          nullIfEmpty(r.tier),
          validParent,
          nullIfEmpty(r.url_path),
          biomesArray,
          Number.isFinite(shadowWeight) ? shadowWeight : 0,
          isNpc,
          nullIfEmpty(r.created_at) ?? new Date(),
          regionIds,
          probByRegion ? JSON.stringify(probByRegion) : null,
          Number.isFinite(danger) ? danger : null,
        ]
      );
      inserted++;
    } catch (err) {
      next.push(r);
    }
    }
    if (next.length === pending.length) {
      skipped += next.length;
      break;
    }
    pending = next;
  }
  const { rows: [{ count }] } = await pool.query('SELECT COUNT(*) AS count FROM entities');
  console.log(`✅ entities: ${count} rows (inserted/updated: ${inserted}, skipped: ${skipped})`);
}

// ---------------------------------------------------------------------------
// Backfill: entities.family (migration: add_family_to_entities.sql)
// Runs after seedEntities so every deploy (and a fresh DB) ends classified:
//   1. races inherit their parent's slug as family (noldor, common_orcs...);
//   2. flat groups — animals, monsters, no parent — get a declared family
//      (foxes inside carnivores, wargs kept apart from plain wolves).
// The declared map is the source of truth for those slugs and re-asserts;
// the parent fill only touches family IS NULL so hand-tuned rows keep theirs.
// ---------------------------------------------------------------------------
const DECLARED_FAMILIES = [
  ['foxes', 'foxes'], ['red_foxes_of_calenardhon', 'foxes'], ['white_foxes', 'foxes'],
  ['wolves', 'wolves'], ['grey_wolves', 'wolves'], ['red_wolves', 'wolves'],
  ['white_wolves', 'wolves'], ['dire_wolves', 'wolves'],
  ['warg_pack', 'wargs'], ['war_wolves', 'wargs'], ['werewolves', 'wargs'],
  ['hounds', 'dogs'], ['sheep_hounds', 'dogs'], ['wild_dogs', 'dogs'],
  ['dunmen_s_dogs', 'dogs'],
  ['eagle', 'eagles'], ['great_eagles', 'eagles'], ['golden_eagle', 'eagles'],
  ['sea_eagles', 'eagles'], ['red_eagles', 'eagles'], ['vereut_eagles', 'eagles'],
  ['crows', 'crows'], ['crebain', 'crows'], ['gorcrows', 'crows'],
  ['green_winged_crows', 'crows'],
  ['owls', 'owls'], ['barrow_owls', 'owls'], ['short_eared_owls', 'owls'],
  ['bats', 'bats'], ['great_bats', 'bats'], ['giant_vampire_bat', 'bats'],
  ['hunting_bats', 'bats'], ['pond_bats', 'bats'], ['flying_foxes', 'bats'],
  ['black_swans', 'swans'], ['pied_swans', 'swans'],
  ['birds', 'birds'], ['chamber_birds', 'birds'], ['waterfowl', 'birds'],
  ['woodland_birds_of_rhosgobel', 'birds'],
  ['deer', 'deer'], ['dappled_deer', 'deer'], ['elk', 'deer'], ['great_elk', 'deer'],
  ['elven_horses', 'horses'], ['horses_of_mordor', 'horses'],
  ['horses_of_rohan', 'horses'], ['wild_horses', 'horses'], ['horse_herds', 'horses'],
  ['goats', 'goats'], ['wild_goats', 'goats'], ['mountain_goat', 'goats'],
  ['sheep', 'sheep'], ['sheep_pastures', 'sheep'],
  ['cattle_herds', 'cattle'], ['mordor_cattle', 'cattle'],
  ['boars', 'boars'], ['fen_boars', 'boars'],
  ['bears', 'bears'], ['black_bears', 'bears'], ['blue_bears', 'bears'],
  ['cave_bears', 'bears'], ['north_bears', 'bears'], ['sloth_bear', 'bears'],
  ['cats', 'cats'], ['fishing_cats', 'cats'], ['grass_cats', 'cats'], ['cathfiar', 'cats'],
  ['mammals_otters_minks_rodents', 'small_mammals'],
  ['spiders', 'spiders'], ['giant_spiders', 'spiders'], ['king_spiders', 'spiders'],
  ['trolls', 'trolls'], ['cave-trolls', 'trolls'], ['forest_trolls', 'trolls'],
  ['half-trolls', 'trolls'], ['hill_troll', 'trolls'], ['snow_troll', 'trolls'],
  ['stone-trolls', 'trolls'], ['tereg_trolls_of_dol_guldur', 'trolls'],
  ['young_trolls', 'trolls'],
  ['dragons', 'dragons'], ['greater_dragon', 'dragons'], ['lesser_dragon', 'dragons'],
  ['balrogs', 'demons'],
  ['undead', 'undead'], ['barrow_wights', 'undead'], ['ghosts', 'undead'],
  ['great_serpent', 'serpents'],
  ['ancient_mountain_pines_of_rhudaur', 'trees'],
];

async function backfillEntityFamilies() {
  // Children inherit the parent's kind: elves_of_rivendell -> noldor,
  // huorn -> ents, orc_patrol -> common_orcs.
  const parents = await pool.query(`
    UPDATE entities child
    SET family = parent.slug
    FROM entities parent
    WHERE child.parent_id = parent.id
      AND child.family IS NULL
  `);
  const declared = await pool.query(
    `UPDATE entities e SET family = m.family
     FROM (SELECT * FROM unnest($1::text[], $2::text[])) AS m(slug, family)
     WHERE e.slug = m.slug`,
    [
      DECLARED_FAMILIES.map(([slug]) => slug),
      DECLARED_FAMILIES.map(([, family]) => family),
    ]
  );
  console.log(`✅ entities family: ${parents.rowCount} inherited from parent, ${declared.rowCount} declared`);
}

// ---------------------------------------------------------------------------
// Seed: locations & roads (pure SQL INSERT files — safe to run via pool.query)
// Uses ON CONFLICT (id) DO UPDATE to avoid TRUNCATE CASCADE, which would wipe
// dependent tables like places_narration and trip_days on every deploy.
// For tables with no dependent data (e.g. roads), a plain TRUNCATE + INSERT is
// still used for efficiency.
// ---------------------------------------------------------------------------
async function seedFromSqlFile(label, filePath) {
  console.log(`🗺️  Seeding ${label}...`);
  const table = label.split(' ')[0];
  let sql = await fs.readFile(filePath, 'utf8');

  // Tables that are safe to TRUNCATE (no dependent data via FK CASCADE)
  const safeToTruncate = new Set(['roads']);

  const client = await pool.connect();
  try {
    await client.query('BEGIN');

    if (safeToTruncate.has(table)) {
      await client.query(`TRUNCATE TABLE ${table} RESTART IDENTITY CASCADE`);
      await client.query(sql);
    } else {
      // Transform INSERT INTO ... VALUES (...) into upserts.
      // Each INSERT line gets ON CONFLICT (id) DO UPDATE SET <cols> = EXCLUDED.<cols>
      sql = transformToUpsert(sql, table);
      await client.query(sql);
      // Explicit-id upserts never advance the serial sequence: re-sync it or
      // runtime INSERTs (e.g. georef POST /locations) hit duplicate pkeys.
      await client.query(
        `SELECT setval(pg_get_serial_sequence($1, 'id'), COALESCE(MAX(id), 1))
         FROM ${table}
         WHERE pg_get_serial_sequence($1, 'id') IS NOT NULL`,
        [`public.${table}`]
      );
    }

    await client.query('COMMIT');
  } catch (err) {
    await client.query('ROLLBACK');
    throw err;
  } finally {
    client.release();
  }
  const { rows: [{ count }] } = await pool.query(`SELECT COUNT(*) AS count FROM ${table}`);
  console.log(`✅ ${label}: ${count} rows`);
}

/**
 * Transforms a file of `INSERT INTO <table> (...) VALUES (...);` statements
 * into `INSERT INTO <table> (...) VALUES (...) ON CONFLICT (id) DO UPDATE SET
 * col1 = EXCLUDED.col1, col2 = EXCLUDED.col2, ...;` statements.
 *
 * Only operates on lines that start with `INSERT INTO` (case-insensitive).
 * Other lines (comments, blanks) are passed through unchanged.
 */
function transformToUpsert(sql, table) {
  const lines = sql.split('\n');
  const out = [];
  for (const line of lines) {
    const trimmed = line.trim();
    if (!/^INSERT INTO /i.test(trimmed)) {
      out.push(line);
      continue;
    }
    // Extract column list between the first ( and the first ) VALUES
    const openParen = line.indexOf('(');
    const closeParen = line.indexOf(')', openParen);
    if (openParen === -1 || closeParen === -1) {
      out.push(line);
      continue;
    }
    const colList = line.slice(openParen + 1, closeParen);
    const cols = colList.split(',').map(c => c.trim().replace(/`/g, ''));
    const setClause = cols
      .map(c => `${c} = EXCLUDED.${c}`)
      .join(', ');
    // Insert ON CONFLICT clause before the final semicolon
    const stmt = line.replace(/;$/, ` ON CONFLICT (id) DO UPDATE SET ${setClause};`);
    out.push(stmt);
  }
  return out.join('\n');
}

// ---------------------------------------------------------------------------
// Seed: GeoJSON tables (regions, biomes, water)
// ---------------------------------------------------------------------------
async function seedGeoJson({ label, file, table, getParams }) {
  console.log(`🌍 Seeding ${label}...`);
  const text = await fs.readFile(file, 'utf8');
  const geojson = JSON.parse(text);
  let inserted = 0;
  let skipped = 0;
  for (const feature of geojson.features) {
    try {
      const { sql, params } = getParams(feature);
      await pool.query(sql, params);
      inserted++;
    } catch (err) {
      skipped++;
    }
  }
  const { rows: [{ count }] } = await pool.query(`SELECT COUNT(*) AS count FROM ${table} WHERE geom IS NOT NULL`);
  console.log(`✅ ${label}: ${count} rows (processed: ${inserted}, skipped: ${skipped})`);
}


// ---------------------------------------------------------------------------
// Retired regions: rows absorbed by merges must not survive in the table.
// References still pointing at them are moved to the surviving region first;
// anything that cannot move blocks the delete and surfaces as a loud error —
// that is the point: a stale reference should be visible, never silent.
// ---------------------------------------------------------------------------
// Encounter matrix entries are keyed by region NAME. Merging/renaming a
// region means folding one name into another with max-level dedupe.
async function mergeEncounterName(oldName, newName, copyMode = false) {
  if (oldName === newName) return 0; // self-merge would delete the entries
  const { rows: entRows } = await pool.query(
    `SELECT id, probability_by_region FROM entities WHERE probability_by_region::text LIKE $1`,
    [`%"${oldName}"%`]
  );
  let mergedCount = 0;
  for (const ent of entRows) {
    let arr;
    try {
      arr = typeof ent.probability_by_region === 'string' ? JSON.parse(ent.probability_by_region) : ent.probability_by_region;
    } catch { continue; }
    if (!Array.isArray(arr)) continue;
    const oldEntry = arr.find((e) => e.region === oldName);
    if (!oldEntry) continue;
    const newEntry = arr.find((e) => e.region === newName);
    const oldLevel = parseInt(oldEntry.probability) || 0;
    if (newEntry) {
      newEntry.probability = Math.max(parseInt(newEntry.probability) || 0, oldLevel);
      if (!copyMode) arr = arr.filter((e) => e.region !== oldName);
    } else if (copyMode) {
      arr.push({ ...oldEntry, region: newName, probability: oldLevel });
    } else {
      oldEntry.region = newName;
      oldEntry.probability = oldLevel;
    }
    await pool.query('UPDATE entities SET probability_by_region = $1 WHERE id = $2', [JSON.stringify(arr), ent.id]);
    mergedCount++;
  }
  return mergedCount;
}

async function retireRegions() {
  const retiredPath = path.join(DATA_DIR, 'json/retired_regions.json');
  let retired = {};
  try {
    retired = JSON.parse(await fs.readFile(retiredPath, 'utf8')).retired || {};
  } catch {
    return;
  }
  for (const [oldId, info] of Object.entries(retired)) {
    const surviving = info.surviving;
    const moved = await pool.query('UPDATE locations SET region_id = $1 WHERE region_id = $2', [surviving, parseInt(oldId)]);
    if (moved.rowCount > 0) {
      console.log(`   ↳ ${moved.rowCount} locations moved from retired region ${oldId} to ${surviving}`);
    }
    const movedEN = await pool.query('UPDATE entities_narration SET region_id = $1 WHERE region_id = $2', [surviving, parseInt(oldId)]);
    if (movedEN.rowCount > 0) {
      console.log(`   ↳ ${movedEN.rowCount} entities_narration rows moved from retired region ${oldId} to ${surviving}`);
    }
    try {
      const del = await pool.query('DELETE FROM regions WHERE id = $1', [parseInt(oldId)]);
      if (del.rowCount > 0) {
        console.log(`🗑️  Retired region ${oldId} ("${info.name}") removed — merged into ${surviving} ("${info.surviving_name}")`);
      }
    } catch (err) {
      console.error(`❌ RETIRED REGION ${oldId} ("${info.name}") could not be deleted — stale references remain: ${err.message}`);
      throw err;
    }

    // Encounter matrix: probability_by_region is keyed by region NAME, so the
    // retired name would be dead weight. Merge into the surviving name with
    // max-level dedupe (the agreed rule) and drop the retired entry.
    const mergedCount = await mergeEncounterName(info.name, info.surviving_name);
    if (mergedCount > 0) {
      console.log(`   ↳ encounters: ${mergedCount} entities merged "${info.name}" → "${info.surviving_name}" (max-level dedupe)`);
    }

    // region_ids int arrays: swap the retired id for the surviving one, deduped.
    const swap = await pool.query(
      `UPDATE entities
       SET region_ids = (SELECT array_agg(DISTINCT x ORDER BY x) FROM unnest(array_append(region_ids, $2::int)) AS x WHERE x <> $1)
       WHERE region_ids @> ARRAY[$1]::int[]`,
      [parseInt(oldId), surviving]
    );
    if (swap.rowCount > 0) {
      console.log(`   ↳ region_ids: ${swap.rowCount} entities moved ${oldId} → ${surviving}`);
    }
  }

  // Renamed regions (survivors whose display name changed): same matrix fold,
  // keyed purely by name — no rows to delete.
  let renamed = {};
  try {
    renamed = JSON.parse(await fs.readFile(retiredPath, 'utf8')).renamed || {};
  } catch { /* optional section */ }
  for (const [oldName, target] of Object.entries(renamed)) {
    if (Array.isArray(target)) {
      // Fork rename: the old name covered several regions that were never
      // distinguished in the matrix (e.g. both Ered Luin halves). Duplicate
      // the entries to every new name — copying, not moving, for all but the
      // last target, which absorbs the originals.
      const targets = target;
      for (let i = 0; i < targets.length; i++) {
        const copyMode = i < targets.length - 1;
        const n = await mergeEncounterName(oldName, targets[i], copyMode);
        if (n > 0) {
          console.log(`✏️  Forked region "${oldName}" → "${targets[i]}": ${n} encounter entries ${copyMode ? 'copied' : 'moved'}`);
        }
      }
    } else {
      const n = await mergeEncounterName(oldName, target);
      if (n > 0) {
        console.log(`✏️  Renamed region "${oldName}" → "${target}": ${n} encounter entries moved`);
      }
    }
  }
}

// ---------------------------------------------------------------------------
// Editorial encounter overrides (data/json/encounter_overrides.json). The
// matrix lives in the DB and is keyed by region NAME, so editorial curation
// (cuts of merge noise, level rebalances, connecting existing entities that
// obviously belong) must be reproducible data applied at every seed-load —
// never hand-edits that only exist in one environment. Idempotent by
// construction: remove deletes, set_level writes the exact target value.
// ---------------------------------------------------------------------------
async function applyEncounterOverrides() {
  const filePath = path.join(DATA_DIR, 'json/encounter_overrides.json');
  let overrides = [];
  try {
    overrides = JSON.parse(await fs.readFile(filePath, 'utf8')).overrides || [];
  } catch {
    return;
  }
  let applied = 0;
  for (const ov of overrides) {
    const { rows } = await pool.query('SELECT id, probability_by_region FROM entities WHERE name = $1', [ov.entity]);
    if (rows.length === 0) {
      console.error(`❌ encounter override: entity "${ov.entity}" not found`);
      continue;
    }
    for (const ent of rows) {
      let arr;
      try {
        arr = typeof ent.probability_by_region === 'string' ? JSON.parse(ent.probability_by_region) : ent.probability_by_region;
      } catch { continue; }
      if (!Array.isArray(arr)) arr = [];
      const entry = arr.find((e) => e.region === ov.region);
      if (ov.action === 'remove') {
        if (!entry) continue; // already absent — idempotent no-op
        arr = arr.filter((e) => e.region !== ov.region);
      } else if (ov.action === 'set_level') {
        if (entry) {
          if (parseInt(entry.probability) === ov.level) continue; // already applied
          entry.probability = ov.level;
        } else {
          arr.push({ region: ov.region, probability: ov.level });
        }
      } else {
        console.error(`❌ encounter override: unknown action "${ov.action}" for ${ov.entity}/${ov.region}`);
        continue;
      }
      await pool.query('UPDATE entities SET probability_by_region = $1 WHERE id = $2', [JSON.stringify(arr), ent.id]);
      applied++;
    }
  }
  if (applied > 0) {
    console.log(`🎯 encounter overrides: ${applied} editorial adjustments applied`);
  }
}

// ---------------------------------------------------------------------------
// Backfill locations.region_id from point-in-polygon after regions are loaded
// ---------------------------------------------------------------------------
async function backfillLocationRegions() {
  console.log('🗺️  Backfilling location region_ids...');
  const result = await pool.query(
    `UPDATE locations l
     SET region_id = r.id
     FROM regions r
     WHERE ST_Contains(r.geom, l.geom)`
  );
  const { rows: [{ total }] } = await pool.query('SELECT COUNT(*) AS total FROM locations');
  const { rows: [{ filled }] } = await pool.query('SELECT COUNT(*) AS filled FROM locations WHERE region_id IS NOT NULL');
  console.log(`✅ locations region_id backfill: ${filled}/${total} matched (${result.rowCount} updated)`);
}

// ---------------------------------------------------------------------------
// Places: authored narrative records (fichas) layered over locations — ADR-0013/0014.
// Loads data/json/places.json into `places_narration`; anchors records whose name exactly
// matches a location (location_id + inherited geom); infers the two radii from
// type tables; then replaces the anchored location's description with the
// ficha `base` (canonical TA 3018 text). Writes an anchor-candidates report for
// the manual georeferencing pass.
// ---------------------------------------------------------------------------

// Radii midpoints, in km. [size_radius, influence_radius] — editable later.
const LOCATION_TYPE_RADII = {
  'city':              [3.0, 70],
  'fortified city':    [2.5, 60],
  'fortified town':    [0.8, 40],
  'town':              [0.7, 35],
  'village':           [0.4, 20],
  'hamlet':            [0.3, 18],
  'inn':               [0.1, 12],
  'crossroads':        [0.3, 15],
  'manor':             [0.3, 20],
  'fortified manor':   [0.3, 25],
  'castle':            [0.3, 20],
  'keep':              [0.3, 20],
  'citadel':           [0.4, 50],
  'fortress':          [0.4, 50],
  'palace':            [0.4, 50],
  'tower':             [0.2, 25],
  'watchtower':        [0.2, 25],
  'camp':              [0.2, 12],
  'dwarven mine':      [0.4, 30],
  'mine':              [0.3, 20],
  'cavern':            [0.3, 10],
  'dungeon':           [0.2, 8],
  'cemetery':          [0.2, 8],
  'burial':            [0.2, 8],
  'cultivated glade':  [0.4, 10],
  'bridge':            [0.3, 20],
  'ruins':             [0.2, 10],
  'point of interest': [1.0, 15],
  // the live type vocabulary uses underscores — without the aliases these
  // rows never matched and every such anchor silently took the default
  'point_of_interest': [1.0, 15],
  'fortified_town':    [0.8, 40],
  'fortified_city':    [2.5, 60],
  'fortified_manor':   [0.3, 25],
  'dwarven_mine':      [0.4, 30],
};

// Ficha `type` → radii via ordered keyword rules (first match wins).
// The ficha type vocabulary is freeform narrative ("apparent refuge",
// "poisoned resource", "recycled fortress"), so we classify by the most
// meaningful keyword present, not by exact string.
const PLACE_TYPE_RULES = [
  [/\b(danger|trap|hostile|accident|conflict|warning|obstacle)\b/, [0.2, 5]],
  [/\b(fortified village|garrison-village)\b/,                 [0.5, 30]],
  [/\b(village|hamlet|settlements?|homestead|port village)\b/, [0.4, 20]],
  [/\b(town|shrinking town)\b/,                                [0.7, 35]],
  [/\bcity\b/,                                                 [3.0, 70]],
  [/\bruin|barrow|battlefield\b/,                              [0.2, 10]],
  [/\b(fortress|fortified|garrison|castle|citadel|defended)\b/,[0.4, 45]],
  [/\b(harbour|haven|port)\b/,                                 [0.4, 50]],
  [/\b(manor|seat|noble)\b/,                                   [0.3, 25]],
  [/\btower\b/,                                                [0.2, 25]],
  [/\b(inn|lodging|shelter|refuge|relief|camp|hidden place)\b/,[0.15, 10]],
  [/\b(crossing|passage|pass|exit|bridge|road|transport|border|boundary|territory|limit|threshold|transition|navigation)\b/, [0.4, 15]],
  [/\b(landmark|monument|marker|sign|destination|memorial|oracle|lookout)\b/, [0.3, 18]],
  [/\b(sacred|taboo|cult|legend)\b/,                           [0.3, 15]],
  [/\b(landscape|terrain|valley|coast|desert|forest|clearing|flora|natural|ground|mountain|water)\b/, [1.2, 12]],
  [/\b(resource|work|industry|economy|trade)\b/,               [0.3, 10]],
  [/\b(encounter|event|meeting|presence|ambient|fauna|social|cultural|curiosity|find|finding|knowledge|phenomenon|deception|decision)\b/, [0.2, 8]],
];
const DEFAULT_PLACE_RADII = [0.5, 15];

// refs key → gazetteer table (ADR-0014): singular and plural spellings both
// accepted; keep in sync with the copy in validate-seeds.js.
const REF_TABLES = {
  water: 'water',
  biome: 'biomes', biomes: 'biomes',
  road: 'roads', roads: 'roads',
  location: 'locations', locations: 'locations',
  region: 'regions', regions: 'regions',
  kingdom: 'kingdoms', kingdoms: 'kingdoms',
};
const DEPICTION_TABLES = [...new Set(Object.values(REF_TABLES))];

// The narration-v2 spec (ADR-0015): JSON records map 1:1 to columns; payload
// is provenance only (origin, legacy_id, anchor_hint, location_ref…).
// #187: the runtime voice columns stay columns; authoring-only fields
// (read by the georef admin, never by services) fold into
// payload.authoring instead of carrying a column each.
const PROSE_COLUMNS = [
  'aspect', 'presence', 'lore', 'facts', 'variants', 'rotation', 'situations',
  'brief',
];
const PN_AUTHORING = ['notes', 'channel', 'traveller_use', 'secret', 'sections'];

function withAuthoring(payload, record, fields) {
  const authoring = {};
  for (const k of fields) if (record[k] != null) authoring[k] = record[k];
  return Object.keys(authoring).length ? { ...(payload || {}), authoring } : (payload || {});
}

function placeTypeRadii(typeText) {
  const head = (typeText || '').toLowerCase();
  for (const [re, radii] of PLACE_TYPE_RULES) {
    if (re.test(head)) return radii;
  }
  return DEFAULT_PLACE_RADII;
}

// ---------------------------------------------------------------------------
// Tag registry seed (ADR-0015/0016): tags.json → narration_tags. The closed
// vocabulary every gating/driver tag must belong to; pattern families land as
// a single '*' row. `consumers` rides inside description so the admin view
// can show who reads each family.
// ---------------------------------------------------------------------------
async function seedNarrationTags() {
  const file = path.join(DATA_DIR, 'json/tags.json');
  const { families } = JSON.parse(await fs.readFile(file, 'utf8'));
  let n = 0;
  for (const [family, def] of Object.entries(families || {})) {
    const values = def.pattern ? ['*'] : (def.values || []);
    const description = {
      ...(def.description ?? {}),
      ...(def.consumers ? { consumers: def.consumers } : {}),
    };
    for (const value of values) {
      await pool.query(
        `INSERT INTO narration_tags (family, value, description)
         VALUES ($1, $2, $3::jsonb)
         ON CONFLICT (family, value) DO UPDATE SET description = EXCLUDED.description`,
        [family, value, JSON.stringify(description)]
      );
      n++;
    }
  }
  console.log(`   🏷️  narration_tags: ${n} values across ${Object.keys(families || {}).length} families`);
}

// ---------------------------------------------------------------------------
// Shared upsert for the narration-v2 spec (ADR-0015): every record maps 1:1
// to columns. `extras` lets callers pin spatial fields computed at load time
// (anchor location + radii for fichas).
// ---------------------------------------------------------------------------
async function upsertNarrationRecord(r, extras = {}) {
  const locationId = extras.locationId !== undefined ? extras.locationId : (r.location_id ?? null);
  // region_ids is the canonical scope (a record can span borders);
  // region_id as a scalar was a duplicate — gone since #187.
  const scalar = extras.regionId !== undefined ? extras.regionId
    : ((r.region_ids || [])[0] ?? r.region_id ?? null);
  const regionIds = Array.isArray(r.region_ids) && r.region_ids.length ? r.region_ids
    : (scalar != null ? [scalar] : null);
  const sizeR = extras.sizeRadius !== undefined ? extras.sizeRadius : (r.size_radius_km ?? null);
  const inflR = extras.inflRadius !== undefined ? extras.inflRadius : (r.influence_radius_km ?? null);
  const proseCols = PROSE_COLUMNS.map((k) => r[k] ?? null);
  const proseNames = PROSE_COLUMNS.join(', ');
  const proseSet = PROSE_COLUMNS.map((k) => `${k}=EXCLUDED.${k}`).join(', ');
  const params = [
    r.id, r.kind, locationId, regionIds,
    r.name ? JSON.stringify(r.name) : null,
    r.type ? JSON.stringify(r.type) : null,
    r.cultural_family ?? null, r.priority ?? 0, r.tags ?? [],
    sizeR, inflR,
    ...proseCols.map((v) => (v == null ? null : JSON.stringify(v))),
    r.refs ? JSON.stringify(r.refs) : null,
    JSON.stringify(withAuthoring(r.payload, r, PN_AUTHORING)),
    r.intensity ?? null,
  ];
  // Once a place is anchored, the georef tool owns its spatial fields
  // (location_id, region_ids, type, radii): a reseed must not wipe them. The
  // "unanchored" marker is location_id IS NULL (#104 — record geom is gone).
  const spatialSet = extras.preserveSpatial
    ? `location_id = CASE WHEN places_narration.location_id IS NULL THEN EXCLUDED.location_id ELSE places_narration.location_id END,
       region_ids  = CASE WHEN places_narration.location_id IS NULL THEN EXCLUDED.region_ids  ELSE places_narration.region_ids  END,
       type        = CASE WHEN places_narration.location_id IS NULL THEN EXCLUDED.type        ELSE places_narration.type        END,
       size_radius_km      = CASE WHEN places_narration.location_id IS NULL THEN EXCLUDED.size_radius_km      ELSE places_narration.size_radius_km      END,
       influence_radius_km = CASE WHEN places_narration.location_id IS NULL THEN EXCLUDED.influence_radius_km ELSE places_narration.influence_radius_km END`
    : `location_id=EXCLUDED.location_id, region_ids=EXCLUDED.region_ids,
       type=EXCLUDED.type, size_radius_km=EXCLUDED.size_radius_km,
       influence_radius_km=EXCLUDED.influence_radius_km`;
  await pool.query(
    `INSERT INTO places_narration
       (id, kind, location_id, region_ids, name, type,
        cultural_family, priority, tags, size_radius_km, influence_radius_km,
        ${proseNames}, refs, payload, intensity)
     VALUES ($1,$2,$3,$4,$5::jsonb,$6::jsonb,$7,$8,$9,$10,$11,
             ${proseCols.map((_, i) => `$${12 + i}::jsonb`).join(',')},
             $${12 + proseCols.length}::jsonb, $${13 + proseCols.length}::jsonb,
             $${14 + proseCols.length})
     ON CONFLICT (id) DO UPDATE SET
       kind=EXCLUDED.kind,
       name=EXCLUDED.name,
       cultural_family=EXCLUDED.cultural_family, priority=EXCLUDED.priority,
       tags=EXCLUDED.tags,
       ${spatialSet},
       ${proseSet},
       refs=COALESCE(EXCLUDED.refs, places_narration.refs),
       payload=EXCLUDED.payload, intensity=EXCLUDED.intensity`,
    params
  );
}

// ---------------------------------------------------------------------------
// entities_narration seed — the voice of beings, sibling of places_narration.
// JSON source: data/json/entities_narration.json (converted from
// encounter_forms / npc_interactions / entities / mover YAMLs).
// Stable refs are resolved to real FKs here: entity_slug → entities.id,
// leg_ref {mover, leg_index} → mover_legs.id (legs regenerate each seed).
// ---------------------------------------------------------------------------
// #187: contact/entity voice columns; authoring-only fields fold into
// payload.authoring. kind='form' records are not narration at all —
// they seed the encounter_forms table instead.
const EN_PROSE = [
  'aspect', 'presence', 'lore', 'facts', 'channel', 'variants',
  'situations', 'disposition',
];
const EN_AUTHORING = ['notes', 'secret', 'sections', 'rotation', 'traveller_use'];

async function seedEntitiesNarration(extraRecords = []) {
  console.log('🧝 Seeding entities_narration (voice of beings)...');
  const file = path.join(DATA_DIR, 'json/entities_narration.json');
  // JSON records plus generated ones — the place hosts minted by
  // seedPlaces ride the same insert + prune pass ('ent:npc_*' fichas).
  const records = [
    ...JSON.parse(await fs.readFile(file, 'utf8')),
    ...extraRecords,
  ];

  const { rows: entRows } = await pool.query('SELECT id, slug FROM entities');
  const entBySlug = new Map(entRows.map((e) => [e.slug, e.id]));
  const { rows: legRows } = await pool.query(
    `SELECT l.id, e.slug AS mover, l.leg_index
       FROM mover_legs l JOIN entities e ON e.id = l.entity_id`
  );
  const legByKey = new Map(legRows.map((l) => [`${l.mover}:${l.leg_index}`, l.id]));

  const unresolved = new Set();
  const proseNames = EN_PROSE.join(', ');
  const forms = records.filter((r) => r.kind === 'form');
  const voices = records.filter((r) => r.kind !== 'form');

  // Encounter-form templates are mechanics, not a being's voice (#187).
  for (const r of forms) {
    await pool.query(
      `INSERT INTO encounter_forms
         (id, entity_type, form, aspect, intensity, weight,
          min_danger, max_danger, triggers_roll, tags, payload)
       VALUES ($1,$2,$3,$4::jsonb,$5,$6,$7,$8,$9,$10,$11::jsonb)
       ON CONFLICT (id) DO UPDATE SET
         entity_type=EXCLUDED.entity_type, form=EXCLUDED.form,
         aspect=EXCLUDED.aspect, intensity=EXCLUDED.intensity,
         weight=EXCLUDED.weight, min_danger=EXCLUDED.min_danger,
         max_danger=EXCLUDED.max_danger, triggers_roll=EXCLUDED.triggers_roll,
         tags=EXCLUDED.tags, payload=EXCLUDED.payload`,
      [
        r.id, r.entity_type ?? null, r.form ?? null,
        r.aspect ? JSON.stringify(r.aspect) : null,
        r.intensity ?? null, r.weight ?? null, r.min_danger ?? null,
        r.max_danger ?? null, r.triggers_roll ?? null, r.tags ?? [],
        JSON.stringify(withAuthoring(r.payload, r, EN_AUTHORING)),
      ]
    );
  }
  const formIds = forms.map((r) => r.id);
  const prunedForms = await pool.query(
    'DELETE FROM encounter_forms WHERE id <> ALL($1) RETURNING id', [formIds]
  );

  for (const r of voices) {
    const entityId = r.entity_id ?? (r.entity_slug ? entBySlug.get(r.entity_slug) : null);
    const legId = r.leg_ref ? legByKey.get(`${r.leg_ref.mover}:${r.leg_ref.leg_index}`) : null;
    if (r.entity_slug && !entityId) unresolved.add(`entity:${r.entity_slug}`);
    if (r.leg_ref && !legId) unresolved.add(`leg:${r.leg_ref.mover}:${r.leg_ref.leg_index}`);

    const proseCols = EN_PROSE.map((k) => (r[k] == null ? null : JSON.stringify(r[k])));
    await pool.query(
      `INSERT INTO entities_narration
         (id, kind, entity_id, entity_ids, entity_type, mover_leg_id,
          region_id, location_id, cultural_family, form,
          priority, tags, ${proseNames}, payload)
       VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,
               ${proseCols.map((_, i) => `$${13 + i}::jsonb`).join(',')},
               $${13 + EN_PROSE.length}::jsonb)
       ON CONFLICT (id) DO UPDATE SET
         kind=EXCLUDED.kind, entity_id=EXCLUDED.entity_id,
         entity_ids=EXCLUDED.entity_ids, entity_type=EXCLUDED.entity_type,
         mover_leg_id=EXCLUDED.mover_leg_id,
         region_id=EXCLUDED.region_id,
         location_id=EXCLUDED.location_id,
         cultural_family=EXCLUDED.cultural_family, form=EXCLUDED.form,
         priority=EXCLUDED.priority, tags=EXCLUDED.tags,
         ${EN_PROSE.map((k) => `${k}=EXCLUDED.${k}`).join(', ')},
         payload=EXCLUDED.payload`,
      [
        r.id, r.kind, entityId, r.entity_ids ?? null, r.entity_type ?? null,
        legId, r.region_id ?? null,
        r.location_id ?? null, r.cultural_family ?? null, r.form ?? null,
        r.priority ?? 0, r.tags ?? [],
        ...proseCols,
        JSON.stringify(withAuthoring(r.payload, r, EN_AUTHORING)),
      ]
    );
  }

  const ids = voices.map((r) => r.id);
  const pruned = await pool.query(
    'DELETE FROM entities_narration WHERE id <> ALL($1) RETURNING id', [ids]
  );
  if (unresolved.size)
    console.warn(`   ⚠️ unresolved refs (kept, NULL fk): ${[...unresolved].slice(0, 10).join(', ')}${unresolved.size > 10 ? ` +${unresolved.size - 10}` : ''}`);
  console.log(`✅ entities_narration: ${voices.length} records + ${forms.length} encounter_forms${pruned.rowCount + prunedForms.rowCount ? ` (pruned ${pruned.rowCount + prunedForms.rowCount})` : ''}${extraRecords.length ? ` — ${extraRecords.length} minted place-host fichas` : ''}`);
}

// ---------------------------------------------------------------------------
// interactions seed — a db madre like every other: data/json/interactions.json
// is the authored source (acts, labels, need_tags, typed effects). Situations
// stay in the narration tables' situations[] as pure descriptors — the
// executable keys were stripped when this file was generated
// (scripts/derive-interactions.mjs). Ids are stable ('<situation>:<option>' /
// '<situation>:sole') so re-runs are idempotent; the prune only touches
// seed-owned rows — hand-authored interactions are safe.
// ---------------------------------------------------------------------------
async function seedInteractions() {
  console.log('🤝 Seeding interactions (authored Interaction rows)...');
  const file = path.join(DATA_DIR, 'json/interactions.json');
  const interactions = JSON.parse(await fs.readFile(file, 'utf8'));

  const actCount = {};
  for (const i of interactions) {
    await pool.query(
      `INSERT INTO interactions
         (id, places_narration_id, entities_narration_id, act, label, need_tags, skill, outcomes, payload, intensity)
       VALUES ($1, $2, $3, $4, $5::jsonb, $6, $7::jsonb, $8::jsonb, $9::jsonb, $10)
       ON CONFLICT (id) DO UPDATE SET
         places_narration_id = EXCLUDED.places_narration_id,
         entities_narration_id = EXCLUDED.entities_narration_id,
         act = EXCLUDED.act, label = EXCLUDED.label, need_tags = EXCLUDED.need_tags,
         skill = EXCLUDED.skill, outcomes = EXCLUDED.outcomes, payload = EXCLUDED.payload,
         intensity = EXCLUDED.intensity`,
      [
        i.id, i.places_narration_id, i.entities_narration_id, i.act,
        JSON.stringify(i.label), i.need_tags,
        i.skill ? JSON.stringify(i.skill) : null,
        JSON.stringify(i.outcomes), JSON.stringify(i.payload),
        i.intensity ?? null,
      ]
    );
    actCount[i.act] = (actCount[i.act] ?? 0) + 1;
  }

  const ids = interactions.map((i) => i.id);
  const pruned = await pool.query(
    `DELETE FROM interactions
     WHERE payload->>'origin' IN ('backfill:interactive', 'seed:interactions')
       AND id <> ALL($1)
     RETURNING id`, [ids]
  );
  const byActs = Object.entries(actCount).map(([a, n]) => `${a}:${n}`).join(' ');
  console.log(`✅ interactions: ${interactions.length} rows (${byActs})${pruned.rowCount ? ` — pruned ${pruned.rowCount}` : ''}`);
}

// ---------------------------------------------------------------------------
// Narration records seed (ADR-0014 → #104): every generated record (dep:*,
// ovn:*) upserts from data/json/narration.json — the canonical source since
// the legacy prose stores dropped. Idempotent; records gone from the file are
// pruned, and refs materialize to depiction_id right after in seedPlaces.
// ---------------------------------------------------------------------------
async function seedNarrationRecords() {
  const file = path.join(DATA_DIR, 'json/narration.json');
  const { records } = JSON.parse(await fs.readFile(file, 'utf8'));
  let upserted = 0;
  for (const r of records) {
    await upsertNarrationRecord(r);
    upserted++;
  }
  const ids = records.map((r) => r.id);
  // Prune only generated records (origin 'backfill:*') absent from the file;
  // runtime-created records (admin:georef depictions and future writers)
  // are never the file's to delete.
  const stale = await pool.query(
    `DELETE FROM places_narration p WHERE p.id <> ALL($1)
       AND p.payload->>'origin' LIKE 'backfill:%'
       AND (p.id LIKE 'dep:%' OR p.id LIKE 'ovn:%') RETURNING p.id`,
    [ids]
  );

  // trip_days.places_narration_id FK: the drop migration rewrote the ids but
  // cannot add the constraint until the ovn:* records exist — which is now.
  // Orphaned pointers (a trip day whose interaction never backfilled) are
  // cleared loudly, then the FK lands idempotently.
  const orphans = await pool.query(
    `UPDATE trip_days td SET places_narration_id = NULL
      WHERE td.places_narration_id IS NOT NULL
        AND NOT EXISTS (SELECT 1 FROM places_narration p
                         WHERE p.id = td.places_narration_id)
      RETURNING td.id`
  );
  if (orphans.rowCount) {
    console.warn(`   ⚠️ ${orphans.rowCount} trip_days point at missing narration records — places_narration_id cleared`);
  }
  await pool.query(`
    DO $$
    BEGIN
      IF NOT EXISTS (SELECT 1 FROM pg_constraint
                      WHERE conname = 'trip_days_places_narration_id_fkey') THEN
        ALTER TABLE trip_days
          ADD CONSTRAINT trip_days_places_narration_id_fkey
          FOREIGN KEY (places_narration_id) REFERENCES places_narration(id)
          ON DELETE SET NULL;
      END IF;
    END $$;
  `);

  console.log(
    `   📖 narration records: ${upserted} upserted` +
    (stale.rowCount ? `, ${stale.rowCount} stale dropped` : '')
  );
}


// ---------------------------------------------------------------------------
// Location normalization (ADR-0014, #103)
// - provenance: georef-created anchors (name matches a ficha, no gazetteer
//   type) get source='georef'; everything else source='gazetteer'. Set once
//   and never overwritten — anchors stay distinguishable after typing.
// - canonical types: legacy multiword values fold into the canonical set;
//   null types inherit the anchored ficha's type when physical, else match
//   name-obvious patterns, else point_of_interest.
// ---------------------------------------------------------------------------
async function normalizeLocations() {
  const { rows: marked } = await pool.query(
    `UPDATE locations l SET source = 'georef'
     WHERE l.source IS DISTINCT FROM 'georef'
       AND l.location_type IS NULL
       AND EXISTS (SELECT 1 FROM places_narration p WHERE p.name->>'en' = l.name)
     RETURNING l.id`
  );
  await pool.query(`UPDATE locations SET source = 'gazetteer' WHERE source IS NULL`);

  const { rows: nonCanonical } = await pool.query(
    `SELECT id, name, location_type FROM locations
     WHERE location_type IS NOT NULL`
  );
  let normalized = 0;
  for (const l of nonCanonical) {
    const canon = canonicalType(l.location_type);
    if (canon && canon !== l.location_type) {
      await pool.query('UPDATE locations SET location_type = $1 WHERE id = $2', [canon, l.id]);
      normalized++;
    }
  }

  const { rows: untyped } = await pool.query(
    `SELECT l.id, l.name, l.region_id,
            (SELECT p.type->>'en' FROM places_narration p
              WHERE p.location_id = l.id AND p.type IS NOT NULL
              ORDER BY p.kind = 'place' DESC, p.id LIMIT 1) AS ficha_type
       FROM locations l WHERE l.location_type IS NULL`
  );
  const byRule = {};
  for (const l of untyped) {
    const type = canonicalType(l.ficha_type) || typeFromName(l.name) || 'point_of_interest';
    await pool.query('UPDATE locations SET location_type = $1 WHERE id = $2', [type, l.id]);
    byRule[type] = (byRule[type] || 0) + 1;
  }

  console.log(
    `   🧭 locations normalized: ${marked.length} georef anchors, ` +
    `${normalized} types canonicalized, ${untyped.length} nulls typed` +
    (untyped.length ? ` (${Object.entries(byRule).sort((a, b) => b[1] - a[1]).map(([t, n]) => `${t}:${n}`).join(', ')})` : '')
  );
}

async function seedPlaces() {
  console.log('🗺️  Seeding places (authored fichas)...');
  const file = path.join(DATA_DIR, 'json/places.json');
  const { records } = JSON.parse(await fs.readFile(file, 'utf8'));

  // locations name → row, for the exact-name anchor pass
  const { rows: locs } = await pool.query(
    'SELECT id, name, location_type FROM locations ORDER BY id'
  );
  const locByName = new Map(locs.map((l) => [l.name.toLowerCase(), l]));
  const locById = new Map(locs.map((l) => [l.id, l]));

  // Region → cultural family, so a kept place's host draws from its
  // people's pool when the record's own words don't say who keeps it.
  const { rows: famRows } = await pool.query(
    'SELECT id, cultural_family FROM regions'
  );
  const famByRegion = new Map(famRows.map((r) => [r.id, r.cultural_family]));

  let anchored = 0;
  const candidates = [];
  const hostEntities = [];
  const hostFichas = [];

  for (const r of records) {
    const name = typeof r.name === 'string'
      ? r.name
      : (r.name?.en || r.name?.es || r.id);
    const typeText = typeof r.type === 'string'
      ? r.type
      : (r.type?.en || r.type?.es || null);
    const regionId = (r.region_ids || [])[0] || null;

    let locationId = null;
    let radii = [null, null];
    if (r.kind === 'place') {
      // explicit location_ref ({id, name}, kept in payload) wins over the
      // exact-name match
      const ref = r.payload?.location_ref ?? r.location_ref;
      const loc = (ref && (locById.get(ref.id) || locByName.get(ref.name?.toLowerCase())))
        || locByName.get(name.toLowerCase());
      if (loc) {
        locationId = loc.id;
        radii = LOCATION_TYPE_RADII[loc.location_type] || DEFAULT_PLACE_RADII;
        anchored += 1;
      } else {
        radii = placeTypeRadii(typeText);
        // fuzzy candidates for the manual pass: location names mentioned in the record
        const blob = JSON.stringify(r).toLowerCase();
        const hits = locs
          .filter((l) => l.name.length > 4 && blob.includes(l.name.toLowerCase()))
          .map((l) => `${l.id}:${l.name}`);
        if (hits.length) candidates.push({ id: r.id, name, candidates: hits });
      }
    }

    // A kept place keeps a PERSON: the widow of the deep smial is a
    // real entity (is_npc, location-anchored) with her own ficha — the
    // traveller's Relation is with Mimosa, not with the smial's walls.
    // Only anchored places mint: no coordinates, no resident.
    if (locationId) {
      const mint = mintPlaceHost(r, locationId, famByRegion.get(regionId));
      if (mint) {
        hostEntities.push(mint.entity);
        hostFichas.push(mint.ficha);
      }
    }

    await upsertNarrationRecord(r, {
      locationId,
      regionId,
      // Explicit seed radii win over type defaults: the georef export writes
      // the tuned values back into places.json, and losing them to a generic
      // type table on every fresh rebuild made positioning non-durable.
      sizeRadius: r.size_radius_km ?? radii[0],
      inflRadius: r.influence_radius_km ?? radii[1],
      preserveSpatial: true,
    });
  }

  // Minted residents are entities like any other — inserted here, and
  // pruned when their place loses its anchor or stops keeping someone.
  for (const e of hostEntities) {
    await pool.query(
      `INSERT INTO entities (id, name, slug, type, active, tier, is_npc,
                             shadow_weight, location_id, created_at)
       VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,NOW())
       ON CONFLICT (id) DO UPDATE SET
         name=EXCLUDED.name, slug=EXCLUDED.slug, type=EXCLUDED.type,
         tier=EXCLUDED.tier, is_npc=EXCLUDED.is_npc,
         location_id=EXCLUDED.location_id`,
      [e.id, e.name, e.slug, e.type, e.active, e.tier,
       e.is_npc, e.shadow_weight, e.location_id]
    );
  }
  if (hostEntities.length)
    console.log(`   🧝 ${hostEntities.length} kept places keep a resident entity`);
  const mintedIds = hostEntities.map((e) => e.id);
  const mintedFichaIds = hostFichas.map((f) => f.id);
  await pool.query(
    `DELETE FROM entities_narration WHERE id LIKE 'ent:npc\_%' AND id <> ALL($1::text[])`,
    [mintedFichaIds.length ? mintedFichaIds : ['∅']]
  );
  await pool.query(
    `DELETE FROM entities WHERE slug LIKE 'npc\_%' AND id <> ALL($1::uuid[])`,
    [mintedIds.length ? mintedIds : ['00000000-0000-0000-0000-000000000000']]
  );

  // Records removed from the JSON (merged, moved to encounter-candidates.json)
  // are pruned only while unanchored; anchored orphans are reported, not
  // deleted. Generated records (dep:*/ovn:* ids) belong to narration.json's
  // prune pass, not this one.
  const ids = records.map((r) => r.id);
  const pruned = await pool.query(
    `DELETE FROM places_narration WHERE id <> ALL($1) AND location_id IS NULL
       AND id NOT LIKE 'dep:%' AND id NOT LIKE 'ovn:%' RETURNING id`, [ids]
  );
  const { rows: orphans } = await pool.query(
    `SELECT id FROM places_narration WHERE id <> ALL($1)
       AND location_id IS NOT NULL
       AND id NOT LIKE 'dep:%' AND id NOT LIKE 'ovn:%'`, [ids]
  );
  if (pruned.rowCount) console.log(`   🧹 pruned ${pruned.rowCount} unpositioned places no longer in JSON`);
  if (orphans.length) console.warn(`   ⚠️ positioned places no longer in JSON (kept): ${orphans.map((o) => o.id).join(', ')}`);

  // Canonical physical types + anchor provenance (#103) — runs here, after
  // the anchor-by-name pass, so anchors can inherit their ficha's type and
  // depiction records copy the normalized type below.
  await normalizeLocations();

  // Generated narration records (dep:*, ovn:*) ← data/json/narration.json,
  // then materialize depiction_id from the refs column.
  await seedNarrationRecords();

  // Materialize depiction_id from the refs column (ADR-0014 → #106). refs is
  // the authored truth — read from the table so generated records (depictive
  // backfill) and runtime-created ones participate, not only the JSON just
  // upserted. The FK column is a derived link rebuilt on every seed:
  // clearing first makes reseeds and gazetteer re-imports converge to the
  // refs, never to drift.
  const { rows: refRows } = await pool.query(
    `SELECT id, refs FROM places_narration WHERE refs IS NOT NULL`
  );
  const claims = [];
  for (const r of refRows) {
    for (const [key, ids] of Object.entries(r.refs || {})) {
      const table = REF_TABLES[key];
      if (!table) {
        console.warn(`   ⚠️ ${r.id}: unknown refs key '${key}' (skipped)`);
        continue;
      }
      for (const fid of ids || []) claims.push({ table, fid, rid: r.id });
    }
  }
  for (const table of DEPICTION_TABLES) {
    await pool.query(`UPDATE ${table} SET depiction_id = NULL WHERE depiction_id IS NOT NULL`);
  }
  let linked = 0, missing = 0;
  const conflicts = [];
  for (const { table, fid, rid } of claims) {
    const res = await pool.query(
      `UPDATE ${table} SET depiction_id = $1 WHERE id = $2 AND depiction_id IS NULL`,
      [rid, fid]
    );
    if (res.rowCount === 1) { linked += 1; continue; }
    const { rows } = await pool.query(
      `SELECT depiction_id FROM ${table} WHERE id = $1`, [fid]
    );
    if (!rows.length) missing += 1;
    else conflicts.push({ record: rid, table, feature: fid, claimedBy: rows[0].depiction_id });
  }
  if (conflicts.length || missing) {
    console.warn(`   ⚠️ depiction links: ${conflicts.length} conflicts, ${missing} refs to missing feature ids`);
    for (const c of conflicts) console.warn(`      ${c.record} → ${c.table}#${c.feature} already claimed by ${c.claimedBy}`);
  }

  const reportPath = path.join(DATA_DIR, 'json/place-anchor-candidates.json');
  await fs.writeFile(reportPath, JSON.stringify(candidates, null, 2));
  console.log(
    `✅ places: ${records.length} records, ${anchored} anchored by name, ` +
    `${linked} depiction links, ` +
    `${candidates.length} anchor candidates → data/json/place-anchor-candidates.json`
  );
  // The minted fichas ride seedEntitiesNarration's own insert + prune
  // pass — caller forwards them.
  return hostFichas;
}

// ---------------------------------------------------------------------------
// Ensure schema that lives in migrations (not in the base schema applied to
// prod). Idempotent: runs on every deploy so local and prod pick up recent
// migration DDL automatically. Must run BEFORE the seeds that depend on it
// (seedEntities → shadow_weight, backfillLocationRegions → locations.region_id).
// ---------------------------------------------------------------------------
async function ensureSchema() {
  console.log('🔧 Ensuring schema (migrations: region_id, narration shape, energy/shadow, regions cols)...');

  // --- Base app tables (idempotent create migrations) ---------------------
  // The ALTERs below assume these exist; running their create files first is
  // what lets a fresh DB (schema.sql alone) bootstrap end-to-end. Order:
  // character_state + trips before users (users FKs into both).
  await runMigrationFile('create_character_state_table.sql');
  await runMigrationFile('create_trips_and_trip_days.sql');
  await runMigrationFile('create_users_and_seed_admin.sql');
  await runMigrationFile('add_auth_to_users.sql');
  await runMigrationFile('create_npc_interactions_table.sql'); // no-op: the table dies in drop_legacy_encounter_tables

  // --- regions columns (migrations: add_cultural_family_to_regions.sql, add_population_ratio_to_regions.sql) ---
  await pool.query(`
    ALTER TABLE regions
      ADD COLUMN IF NOT EXISTS cultural_family   TEXT,
      ADD COLUMN IF NOT EXISTS population_ratio  NUMERIC(3,2) DEFAULT 0.5 CHECK (population_ratio BETWEEN 0 AND 1)
  `);
  await pool.query(`
    CREATE INDEX IF NOT EXISTS idx_regions_cultural_family ON regions(cultural_family)
  `);


  // --- locations.region_id (migration: add_region_id_to_locations.sql) ---
  await pool.query(`
    ALTER TABLE locations
      ADD COLUMN IF NOT EXISTS region_id INTEGER REFERENCES regions(id)
  `);
  await pool.query(`
    CREATE INDEX IF NOT EXISTS idx_locations_region_id ON locations(region_id)
  `);

  // --- trip_days rest tracking columns ---
  // The overnight pointer is places_narration_id
  // (add_places_narration_id_to_trip_days.sql, #104).
  await pool.query(`
    ALTER TABLE trip_days
      ADD COLUMN IF NOT EXISTS rest_quality  SMALLINT,
      ADD COLUMN IF NOT EXISTS shadow_effect SMALLINT
  `);

  // --- trip_days energy/shadow tracking columns ---
  await pool.query(`
    ALTER TABLE trip_days
      ADD COLUMN IF NOT EXISTS energy_start INT,
      ADD COLUMN IF NOT EXISTS energy_end   INT,
      ADD COLUMN IF NOT EXISTS shadow_start INT,
      ADD COLUMN IF NOT EXISTS shadow_end   INT
  `);

  // --- trip_days.meals (migration: add_meals_to_trip_days.sql) ---
  // The day's two meals: midday halt and supper at camp, with what was eaten
  // and drunk, so a chapter can be re-narrated with the same food.
  await pool.query(`
    ALTER TABLE trip_days
      ADD COLUMN IF NOT EXISTS meals JSONB DEFAULT '[]'::jsonb
  `);

  // character_state: energy + shadow live values, per-character initial values.
  await pool.query(`
    ALTER TABLE character_state
      ADD COLUMN IF NOT EXISTS energy         INT NOT NULL DEFAULT 100,
      ADD COLUMN IF NOT EXISTS shadow         INT NOT NULL DEFAULT 0,
      ADD COLUMN IF NOT EXISTS energy_initial INT NOT NULL DEFAULT 100,
      ADD COLUMN IF NOT EXISTS shadow_initial INT NOT NULL DEFAULT 0,
      ADD COLUMN IF NOT EXISTS last_rest_at   TIMESTAMP,
      ADD COLUMN IF NOT EXISTS resistance     INT NOT NULL DEFAULT 0,
      ADD COLUMN IF NOT EXISTS permadeath     BOOLEAN NOT NULL DEFAULT false,
      ADD COLUMN IF NOT EXISTS status         TEXT NOT NULL DEFAULT 'alive'
  `);
  await pool.query(`
    DO $$
    BEGIN
      IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'chk_character_state_status') THEN
        ALTER TABLE character_state
          ADD CONSTRAINT chk_character_state_status CHECK (status IN ('alive', 'dead'));
      END IF;
    END $$;
  `);

  // entities: signed shadow_weight.
  await pool.query(`
    ALTER TABLE entities
      ADD COLUMN IF NOT EXISTS shadow_weight INT NOT NULL DEFAULT 0
  `);

  // entities: is_npc flag (humans, elves, dwarves, hobbits, orcs, maiar).
  await pool.query(`
    ALTER TABLE entities
      ADD COLUMN IF NOT EXISTS is_npc BOOLEAN NOT NULL DEFAULT false
  `);

  // entities: family — kind-of-being between type and entity
  // (migration: add_family_to_entities.sql). The mind reads it as
  // tag:family:* for attitude specificity (entity > family > type).
  await pool.query(`
    ALTER TABLE entities
      ADD COLUMN IF NOT EXISTS family TEXT
  `);

  // entities: encounter-engine columns (migrations:
  // add_active_column_and_import_entities.sql, add_danger_column_and_import_entities.sql).
  // Needed by the encounter pool: probability_by_region feeds buildRegionPool.
  await pool.query(`
    ALTER TABLE entities
      ADD COLUMN IF NOT EXISTS active                VARCHAR,
      ADD COLUMN IF NOT EXISTS danger                INTEGER DEFAULT 0,
      ADD COLUMN IF NOT EXISTS region_ids            INTEGER[],
      ADD COLUMN IF NOT EXISTS probability_by_region JSONB
  `);
  await pool.query(`
    UPDATE entities
      SET is_npc = true
      WHERE type IN ('humans', 'elves', 'dwarves', 'hobbits', 'orcs', 'maiar', 'living_trees', 'undead', 'drakes')
        AND is_npc = false
  `);

  // character_state_log: per-day trail.
  await pool.query(`
    CREATE TABLE IF NOT EXISTS character_state_log (
      id           SERIAL PRIMARY KEY,
      character_id INT  NOT NULL REFERENCES character_state(id),
      trip_id      UUID NOT NULL,
      day_number   INT  NOT NULL,
      energy       INT  NOT NULL,
      shadow       INT  NOT NULL,
      note         TEXT,
      created_at   TIMESTAMP DEFAULT NOW(),
      UNIQUE (character_id, trip_id, day_number)
    )
  `);
  await pool.query(`
    CREATE INDEX IF NOT EXISTS idx_character_state_log_char
      ON character_state_log(character_id, trip_id, day_number)
  `);

  await pool.query(`
    ALTER TABLE character_state_log
      ADD COLUMN IF NOT EXISTS fate TEXT
  `);

  // Base-template starting values (Aranath 100/0, Celebrian 100/20).
  await pool.query(`
    UPDATE character_state SET energy_initial = 100, shadow_initial = 0, energy = 100, shadow = 0
    WHERE id = 1 AND template_id IS NULL AND owner_user_id IS NULL
  `);
  await pool.query(`
    UPDATE character_state SET energy_initial = 100, shadow_initial = 20, energy = 100, shadow = 20
    WHERE id = 2 AND template_id IS NULL AND owner_user_id IS NULL
  `);

  await pool.query(`
    ALTER TABLE trips
      ADD COLUMN IF NOT EXISTS used_region_descriptions JSONB DEFAULT '{}',
      ADD COLUMN IF NOT EXISTS used_terrain_phrases    JSONB DEFAULT '{}',
      ADD COLUMN IF NOT EXISTS status    TEXT NOT NULL DEFAULT 'active',
      ADD COLUMN IF NOT EXISTS end_cause TEXT,
      ADD COLUMN IF NOT EXISTS ended_at  TIMESTAMP,
      ADD COLUMN IF NOT EXISTS character_id INTEGER
  `);
  await pool.query(`
    DO $$
    BEGIN
      IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'chk_trips_status') THEN
        ALTER TABLE trips
          ADD CONSTRAINT chk_trips_status CHECK (status IN ('active', 'dead', 'completed'));
      END IF;
      -- add_character_id_to_trips.sql is not re-runnable (drops the column);
      -- the column + FK are ensured here instead.
      IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'trips_character_id_fkey') THEN
        ALTER TABLE trips
          ADD CONSTRAINT trips_character_id_fkey
          FOREIGN KEY (character_id) REFERENCES character_state(id) ON DELETE SET NULL;
      END IF;
    END $$;
  `);

  await pool.query(`
    DROP TABLE IF EXISTS conversation_topics, character_voice
  `);

  // --- Inventory, food and water ---
  // These migrations are long and already idempotent, so they are executed
  // from their .sql files rather than duplicated here. Order matters: the
  // food/water migration extends the tables the first one creates.
  await runMigrationFile('create_items_and_inventory.sql');
  await runMigrationFile('add_food_water_and_item_effects.sql');
  await runMigrationFile('add_skills_and_conditions.sql');
  await runMigrationFile('add_stealth_endurance_skills.sql');
  await runMigrationFile('add_social_skills.sql');
  await runMigrationFile('add_description_es_to_character_state.sql');
  await runMigrationFile('fix_harvest_shelter_stance_c25.sql');
  await runMigrationFile('npc_interactions_entity_ids_c26.sql');
  await runMigrationFile('npc_interactions_commands_c27.sql');
  await runMigrationFile('add_trip_days_mind_calls.sql');
  await runMigrationFile('add_world_date_to_users.sql');
  await runMigrationFile('add_portrait_url_to_character_state.sql');
  await runMigrationFile('create_movers_tables.sql');
  await runMigrationFile('create_places_narration_table.sql');
  await runMigrationFile('add_depiction_id_to_geometry_tables.sql');
  await runMigrationFile('add_depiction_id_to_kingdoms.sql');
  await runMigrationFile('add_visible_in_map_to_locations.sql');
  await runMigrationFile('add_source_to_locations.sql');
  await runMigrationFile('normalize_narration_shape.sql');
  await runMigrationFile('normalize_narration_columns.sql');
  await runMigrationFile('unify_narration_model.sql');
  await runMigrationFile('add_places_narration_id_to_trip_days.sql');
  // Fossil {en:{en:…}} corruption: unwrap type/name to the innermost leaf.
  await runMigrationFile('fix_places_narration_nested_lang.sql');
  await runMigrationFile('create_entities_narration_table.sql');
  await runMigrationFile('add_sighted_far_to_places_narration.sql');
  await runMigrationFile('movers_identity_into_entities.sql');
  await runMigrationFile('add_location_id_to_entities.sql');
  await runMigrationFile('add_brief_to_places_narration.sql');

  // Legacy prose stores drop last (#104): everything above is additive and
  // convergent; this tears down what the narration records replaced. All
  // guards are idempotent — a fresh DB ends with the same shape.
  await runMigrationFile('drop_legacy_narrative_tables.sql');
  await runMigrationFile('drop_legacy_encounter_tables.sql');

  // interactions goes after the legacy drops on purpose: a very old DB may
  // still carry an unrelated ancestor table named `interactions`, which the
  // shape-guarded drop above removes first so the new table can take the name.
  await runMigrationFile('create_interactions_table.sql');
  await runMigrationFile('rename_interactive_to_situations.sql');
  await runMigrationFile('add_character_race.sql');
  // #187 — last: shrinks the narration tables the earlier files created.
  await runMigrationFile('narration_schema_cleanup_187.sql');
  await runMigrationFile('add_intensity_to_interactions.sql');
  await runMigrationFile('drop_dead_encounter_metrics.sql');
  await runMigrationFile('drop_temp_entities.sql');

  // ADR-0023: the scene-played day needs status/live_state on trip_days.
  // Without this, every deploy of the scene flow breaks the day machine
  // in prod — the day player writes live_state on every scene.
  await runMigrationFile('add_trip_days_scene_state.sql');

  // #220 — three more live columns the code writes today that were never
  // wired anywhere: the route playback trail, the per-day generation
  // params the System tab reads, and the terrain anti-repetition map.
  await runMigrationFile('add_route_completed_to_trips.sql');
  await runMigrationFile('add_generation_params_to_trip_days.sql');
  await runMigrationFile('add_terrain_phrases_to_trip_days.sql');

  console.log('✅ Schema ready\n');
}

// ---------------------------------------------------------------------------
// Execute an idempotent migration file from database/migrations.
// ---------------------------------------------------------------------------
async function runMigrationFile(fileName) {
  const filePath = path.join(__dirname, '../../migrations', fileName);
  const sql = await fs.readFile(filePath, 'utf-8');
  // Log BEFORE running: 'applied' only prints on success, so a crash
  // mid-chain otherwise leaves no trace of which file died.
  console.log(`   ↳ applying ${fileName}`);
  await pool.query(sql);
  console.log(`   ↳ applied ${fileName}`);
}

// ---------------------------------------------------------------------------
// Ensure PKs and unique constraints exist before upserts
// ---------------------------------------------------------------------------
async function ensureConstraints() {
  console.log('🔧 Ensuring primary keys and constraints...');

  const checks = [
    {
      table: 'kingdoms',
      constraint: 'kingdoms_pkey',
      sql: 'ALTER TABLE kingdoms ADD PRIMARY KEY (id)',
    },
    {
      table: 'climate_zones',
      constraint: 'climate_zones_pkey',
      sql: 'ALTER TABLE climate_zones ADD PRIMARY KEY (id)',
    },
    {
      table: 'entities',
      constraint: 'entities_pkey',
      sql: 'ALTER TABLE entities ADD PRIMARY KEY (id)',
    },
    {
      table: 'locations',
      constraint: 'locations_pkey',
      sql: 'ALTER TABLE locations ADD PRIMARY KEY (id)',
    },
    {
      table: 'roads',
      constraint: 'roads_pkey',
      sql: 'ALTER TABLE roads ADD PRIMARY KEY (id)',
    },
    {
      table: 'regions',
      constraint: 'regions_pkey',
      sql: 'ALTER TABLE regions ADD PRIMARY KEY (id)',
    },
    {
      table: 'biomes',
      constraint: 'biomes_pkey',
      sql: 'ALTER TABLE biomes ADD PRIMARY KEY (id)',
    },
    {
      table: 'water',
      constraint: 'water_pkey',
      sql: 'ALTER TABLE water ADD PRIMARY KEY (id)',
    },
    // ON CONFLICT (slug) upserts in seedMovers need a unique index on
    // entities.slug / campaigns.slug — declared inline in schema.sql, but a
    // table that predates the constraint (or lost it to a rebuild) makes the
    // upsert fail with 'no unique or exclusion constraint matching'.
    {
      table: 'entities',
      constraint: 'entities_slug_key',
      sql: 'ALTER TABLE entities ADD CONSTRAINT entities_slug_key UNIQUE (slug)',
    },
    {
      table: 'campaigns',
      constraint: 'campaigns_slug_key',
      sql: 'ALTER TABLE campaigns ADD CONSTRAINT campaigns_slug_key UNIQUE (slug)',
    },
    {
      table: 'entities_narration',
      constraint: 'entities_narration_pkey',
      sql: 'ALTER TABLE entities_narration ADD PRIMARY KEY (id)',
    },
  ];

  for (const { table, constraint, sql } of checks) {
    // Runs before ensureSchema: tables a migration creates later may not
    // exist yet on a fresh DB — skip them rather than abort the seed.
    const { rows } = await pool.query(
      `SELECT to_regclass($2) AS tbl,
              EXISTS (SELECT 1 FROM pg_constraint
                       WHERE conname = $1 AND conrelid = to_regclass($2)) AS has`,
      [constraint, `public.${table}`]
    );
    if (!rows[0].tbl) {
      console.log(`  ⏭️  ${table} not present yet — created by a later migration`);
      continue;
    }
    if (!rows[0].has) {
      try {
        await pool.query(sql);
        console.log(`  ✅ Added constraint ${constraint}`);
      } catch (err) {
        console.log(`  ⚠️  Could not add ${constraint}: ${err.message}`);
      }
    }
  }

  console.log('✅ Constraints check complete\n');
}

// ---------------------------------------------------------------------------
// Seed: movers (Living Map)
// ----------------------------------------------------------------------------
// Authored YAML in data/movers/<slug>.yml + campaigns in campaigns.yml +
// hand-drawn GeoJSON LineStrings in data/movers/trails/.
// The bake happens here: each march LineString is resampled in PostGIS into
// one mover_trails row per day of the leg window. Deterministic by
// construction: same YAML + GeoJSON in, same rows out.
// ---------------------------------------------------------------------------
const MOVERS_DIR = path.join(DATA_DIR, 'movers');
const DAY_PHASES = ['morning', 'afternoon', 'before_sleep', 'mid_night'];

function failMover(file, legIdx, msg) {
  throw new Error(`movers/${file}${legIdx != null ? ` leg #${legIdx}` : ''}: ${msg}`);
}

function normDate(v, file, legIdx) {
  // YAML unquoted dates arrive as Date objects; quoted stay strings.
  if (v instanceof Date) return v.toISOString().slice(0, 10);
  const s = String(v ?? '').trim();
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) failMover(file, legIdx, `bad date '${v}' (want YYYY-MM-DD)`);
  return s;
}

async function seedMovers() {
  console.log('🚶 Seeding movers (Living Map)...');

  let entries;
  try {
    entries = await fs.readdir(MOVERS_DIR);
  } catch {
    console.log('   (no data/movers directory — skipping)');
    return;
  }

  // --- campaigns first: legs reference them by slug -------------------------
  const campaignIds = new Map();
  try {
    const doc = yaml.load(await fs.readFile(path.join(MOVERS_DIR, 'campaigns.yml'), 'utf8'));
    for (const c of doc?.campaigns ?? []) {
      const { rows: [row] } = await pool.query(
        `INSERT INTO campaigns (slug, name, description) VALUES ($1, $2, $3)
         ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name, description = EXCLUDED.description
         RETURNING id`,
        [c.slug, c.name, c.description ?? null]
      );
      campaignIds.set(c.slug, row.id);
    }
  } catch (e) {
    if (e.code !== 'ENOENT') throw e;
  }

  const campaignId = async (slug, file, legIdx) => {
    if (!slug) return null;
    if (!campaignIds.has(slug)) {
      const { rows } = await pool.query('SELECT id FROM campaigns WHERE slug = $1', [slug]);
      if (rows[0]) campaignIds.set(slug, rows[0].id);
      else failMover(file, legIdx, `unknown campaign '${slug}' (declare it in campaigns.yml)`);
    }
    return campaignIds.get(slug);
  };

  const resolveRegionId = async (leg, file, i) => {
    if (leg.region_id != null) return Number(leg.region_id);
    if (leg.region) {
      const { rows } = await pool.query('SELECT id, name FROM regions WHERE name ILIKE $1', [leg.region]);
      if (rows.length === 0) failMover(file, i, `unknown region '${leg.region}'`);
      if (rows.length > 1) failMover(file, i, `region '${leg.region}' is ambiguous (${rows.map(r => r.name).join(', ')}) — use region_id`);
      return rows[0].id;
    }
    return null;
  };

  const resolveLocationId = async (leg, file, i) => {
    if (leg.location_id != null) return Number(leg.location_id);
    if (leg.location) {
      const { rows } = await pool.query('SELECT id, name FROM locations WHERE name ILIKE $1', [leg.location]);
      if (rows.length === 0) failMover(file, i, `unknown location '${leg.location}'`);
      if (rows.length > 1) failMover(file, i, `location '${leg.location}' is ambiguous (${rows.map(r => r.name).join(', ')}) — use location_id`);
      return rows[0].id;
    }
    return null;
  };

  const moverFiles = entries.filter((f) => f.endsWith('.yml') && f !== 'campaigns.yml');
  for (const file of moverFiles) {
    const doc = yaml.load(await fs.readFile(path.join(MOVERS_DIR, file), 'utf8'));
    const m = doc?.mover;
    if (!m?.slug || !m.name) failMover(file, null, 'mover needs slug and name');
    if (!m.type) failMover(file, null, "mover needs 'type' (an entities.type vocabulary value)");

    // Legs are regenerated wholesale: seed data is rebuilt per deploy.
    const legs = Array.isArray(doc.legs) ? doc.legs : [];
    if (legs.length === 0) failMover(file, null, 'no legs declared');

    // Pass 1: validate + resolve everything BEFORE writing, so a bad file
    // never leaves a half-seeded mover.
    const spans = legs.map((l, i) => ({
      i: i + 1,
      from: normDate(l.from, file, i + 1),
      to: normDate(l.to, file, i + 1),
    }));
    for (const s of spans) if (s.to < s.from) failMover(file, s.i, `reversed window ${s.from} → ${s.to}`);
    spans.sort((a, b) => a.from.localeCompare(b.from));
    for (let k = 1; k < spans.length; k++) {
      if (spans[k].from <= spans[k - 1].to)
        failMover(file, spans[k].i, `overlaps leg #${spans[k - 1].i}`);
    }

    const resolved = [];
    for (let i = 0; i < legs.length; i++) {
      const leg = legs[i];
      const n = i + 1;
      const kind = leg.kind;
      if (!['march', 'presence', 'resident'].includes(kind)) failMover(file, n, `bad leg kind '${kind}'`);

      const phases = leg.active_phases ?? DAY_PHASES;
      if (!Array.isArray(phases) || phases.length === 0 || phases.some((p) => !DAY_PHASES.includes(p)))
        failMover(file, n, `active_phases must be a non-empty subset of ${DAY_PHASES.join('/')}`);

      const camp = await campaignId(leg.campaign ?? m.campaign, file, n);
      const regionId = await resolveRegionId(leg, file, n);
      const locationId = await resolveLocationId(leg, file, n);

      if (kind === 'presence' && (regionId == null || leg.level == null))
        failMover(file, n, "presence legs need 'region' (or region_id) and 'level'");
      if (kind === 'resident' && locationId == null && leg.location_type == null)
        failMover(file, n, "resident legs need 'location'/'location_id' or 'location_type'");
      if (kind === 'march' && (leg.notice_radius_km == null || leg.contact_radius_km == null))
        failMover(file, n, "march legs need 'notice_radius_km' and 'contact_radius_km'");

      let trailGeom = null;
      let trailDays = 0;
      if (kind === 'march') {
        if (!leg.trail) failMover(file, n, "march legs need 'trail' (a file in trails/)");
        const gj = JSON.parse(await fs.readFile(path.join(MOVERS_DIR, 'trails', `${leg.trail}.geojson`), 'utf8'));
        trailGeom = (gj.type === 'LineString' ? gj : (gj.features ?? []).map((f) => f.geometry).find((g) => g?.type === 'LineString'));
        if (!trailGeom) failMover(file, n, `trail '${leg.trail}' has no LineString`);
        const s = spans.find((sp) => sp.i === n);
        trailDays = Math.round((new Date(s.to) - new Date(s.from)) / 86400000);
      }

      resolved.push({ leg, n, kind, phases, camp, regionId, locationId, trailGeom, trailDays });
    }

    // Pass 2: write. Identity lives in entities (tier='mover'): the being row.
    // A slug collision with a non-mover entity means the YAML is naming an
    // already-existing species/type — rename the mover's slug, don't hijack.
    const { rows: [collision] } = await pool.query(
      'SELECT 1 FROM entities WHERE slug = $1 AND tier IS DISTINCT FROM $2',
      [m.slug, 'mover']
    );
    if (collision) failMover(file, null, `slug '${m.slug}' collides with an existing entity (tier<>'mover')`);

    const { rows: [mrow] } = await pool.query(
      `INSERT INTO entities (slug, name, type, is_npc, tier)
       VALUES ($1, $2, $3, true, 'mover')
       ON CONFLICT (slug) DO UPDATE SET
         name = EXCLUDED.name, type = EXCLUDED.type,
         is_npc = true, tier = 'mover'
       RETURNING id`,
      [m.slug, m.name, m.type]
    );
    const moverId = mrow.id;
    await pool.query('DELETE FROM mover_legs WHERE entity_id = $1', [moverId]); // cascades beats + trails

    for (const r of resolved) {
      const s = spans.find((sp) => sp.i === r.n);
      const { rows: [lrow] } = await pool.query(
        `INSERT INTO mover_legs
           (entity_id, campaign_id, leg_index, kind, date_from, date_to,
            region_id, location_id, location_type, level, road_bias,
            notice_radius_km, contact_radius_km, visibility, greeting,
            active_phases, hostile)
         VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15,$16,$17)
         RETURNING id`,
        [
          moverId, r.camp, Number(r.leg.index ?? r.n), r.kind, s.from, s.to,
          r.regionId, r.locationId, r.leg.location_type ?? null,
          r.kind === 'presence' ? Number(r.leg.level) : null,
          JSON.stringify(r.leg.road_bias ?? {}),
          r.leg.notice_radius_km ?? null, r.leg.contact_radius_km ?? null,
          r.leg.visibility ?? 'signs', Boolean(r.leg.greeting),
          r.phases, Boolean(r.leg.hostile),
        ]
      );
      const legId = lrow.id;

      if (r.kind === 'march') {
        await pool.query(
          `INSERT INTO mover_trails (leg_id, date, geom)
           SELECT $1, ($2::date + d)::date,
                  ST_LineInterpolatePoint(ST_GeomFromGeoJSON($3), d::float / $4::float)
           FROM generate_series(0, $4) d`,
          [legId, s.from, JSON.stringify(r.trailGeom), r.trailDays]
        );
      }
    }
    console.log(`   ↳ ${m.slug}: ${legs.length} leg(s)`);
  }

  const { rows: [{ count }] } = await pool.query("SELECT COUNT(*) AS count FROM entities WHERE tier = 'mover'");
  const { rows: [{ tcount }] } = await pool.query('SELECT COUNT(*) AS tcount FROM mover_trails');
  console.log(`✅ movers: ${count} movers, ${tcount} trail points`);
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
async function main() {
  console.log('🌱 Starting Middle Earth Database Seed Loading...\n');

  try {
    await pool.query('SELECT NOW()');
    console.log('✅ Database connection established\n');

    await ensureConstraints();
    await ensureSchema();
    await seedKingdoms();
    await ensureClimateInfrastructure();
    await seedClimateZones();
    await seedEntities();
    await backfillEntityFamilies();

    // Polygon layers first: locations.sql rows already carry region_id, so
    // regions must exist before them (FK). Roads are independent.
    await seedGeoJson({
      label: 'regions',
      file: path.join(DATA_DIR, 'geojson/regions.geojson'),
      table: 'regions',
      getParams: (f) => ({
        sql: `INSERT INTO regions (id, name, region_type, kingdom_id, climate_zone_id,
                area_km2, chance_of_encounter,
                population_ratio, cultural_family, geom, created_at)
              VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,ST_GeomFromGeoJSON($10),NOW())
              ON CONFLICT (id) DO UPDATE SET
                name=EXCLUDED.name, region_type=EXCLUDED.region_type,
                kingdom_id=EXCLUDED.kingdom_id, climate_zone_id=EXCLUDED.climate_zone_id,
                area_km2=EXCLUDED.area_km2,
                chance_of_encounter=EXCLUDED.chance_of_encounter,
                population_ratio=EXCLUDED.population_ratio, cultural_family=EXCLUDED.cultural_family, geom=EXCLUDED.geom`,
        params: [
          f.properties.id,
          f.properties.name,
          nullIfEmpty(f.properties.region_type),
          nullIfEmpty(f.properties.kingdom_id) !== null ? parseInt(f.properties.kingdom_id) : null,
          nullIfEmpty(f.properties.climate_zone_id) !== null ? parseInt(f.properties.climate_zone_id) : null,
          nullIfEmpty(f.properties.area_km2) !== null ? parseFloat(f.properties.area_km2) : null,
          nullIfEmpty(f.properties.chance_of_encounter) !== null ? parseFloat(f.properties.chance_of_encounter) : null,
          nullIfEmpty(f.properties.population_ratio) !== null ? parseFloat(f.properties.population_ratio) : 0.5,
          nullIfEmpty(f.properties.cultural_family),
          JSON.stringify(f.geometry),
        ],
      }),
    });

    // Climate zones are their own spatial layer, independent of regions:
    // geometry comes from the geojson, attributes from the CSV seed above.
    await retireRegions();
    await applyEncounterOverrides();

    await seedGeoJson({
      label: 'climate-zone geometry',
      file: path.join(DATA_DIR, 'geojson/climate_zones.geojson'),
      table: 'climate_zones',
      getParams: (f) => ({
        sql: `UPDATE climate_zones SET geom = ST_GeomFromGeoJSON($2) WHERE id = $1`,
        params: [
          parseInt(f.properties.climate_zone_id),
          JSON.stringify(f.geometry),
        ],
      }),
    });

    await seedGeoJson({
      label: 'biomes',
      file: path.join(DATA_DIR, 'geojson/biomes.geojson'),
      table: 'biomes',
      getParams: (f) => ({
        sql: `INSERT INTO biomes (id, name, type, area_km2, geom, created_at)
              VALUES ($1,$2,$3,$4,ST_GeomFromGeoJSON($5),NOW())
              ON CONFLICT (id) DO UPDATE SET
                name=EXCLUDED.name, type=EXCLUDED.type,
                area_km2=EXCLUDED.area_km2, geom=EXCLUDED.geom`,
        params: [
          f.properties.id,
          f.properties.name,
          nullIfEmpty(f.properties.type),
          nullIfEmpty(f.properties.area_km2) !== null ? parseFloat(f.properties.area_km2) : null,
          JSON.stringify(f.geometry),
        ],
      }),
    });

    await seedGeoJson({
      label: 'water',
      file: path.join(DATA_DIR, 'geojson/water.geojson'),
      table: 'water',
      getParams: (f) => ({
        sql: `INSERT INTO water (id, name, water_type, geom, created_at)
              VALUES ($1,$2,$3,ST_GeomFromGeoJSON($4),NOW())
              ON CONFLICT (id) DO UPDATE SET
                name=EXCLUDED.name, water_type=EXCLUDED.water_type,
                geom=EXCLUDED.geom`,
        params: [
          f.properties.id,
          f.properties.name,
          f.properties.water_type,
          JSON.stringify(f.geometry),
        ],
      }),
    });

    await seedFromSqlFile(
      'locations',
      path.join(DATA_DIR, 'sql/locations.sql')
    );
    await seedFromSqlFile(
      'roads',
      path.join(DATA_DIR, 'sql/roads.sql')
    );

    await backfillLocationRegions();

    await seedNarrationTags();

    // seedPlaces also upserts the generated narration records (dep:*, ovn:*)
    // from data/json/narration.json — the canonical prose source since #104.
    const hostFichas = await seedPlaces();

    await seedMovers();

    // Entities narration — after movers so leg_ref resolves to live legs.
    await seedEntitiesNarration(hostFichas);

    // Interactions — last: the authored table needs both narration tables
    // in place for its parent FKs.
    await seedInteractions();

    console.log('\n🎉 All seed data loaded successfully!');

  } catch (error) {
    console.error('💥 Fatal error during seed loading:', error.message);
    process.exit(1);
  } finally {
    await pool.end();
  }
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  main();
}

export { main as loadSeeds, seedMovers, pool };
