// export-place-anchors.mjs — make georef positioning durable in seeds.
//
// The georef tool writes spatial truth to the live DB: the anchor link, the
// radii, the visible flag. Positions and names already survive via
// locations.sql (export-locations-sql.mjs), but two things were lost on a
// fresh rebuild:
//   1. the tuned radii — the loader recomputed them from the location type
//      (now fixed: explicit seed radii win — but only if they are IN the seed)
//   2. the anchor was only as strong as the exact-name match; a rename on
//      either side silently unanchored the ficha
//
// This script writes back into places.json, with surgical text edits so the
// hand-curated file keeps its formatting:
//   - payload.location_ref {id, name} for places anchored to georef-created
//     locations (the loader prefers it over the name match)
//   - size_radius_km / influence_radius_km wherever the live values differ
//     from what the loader would recompute from the location type
//
// Run after a georef session, together with export-locations-sql.mjs.
import fs from 'fs/promises';
import path from 'path';
import { fileURLToPath } from 'url';
import pg from 'pg';
import dotenv from 'dotenv';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
dotenv.config({ path: path.join(__dirname, '../../../backend/.env') });
const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });

// Keep in sync with load-seeds.js
const LOCATION_TYPE_RADII = {
  'city': [3.0, 70], 'fortified city': [2.5, 60], 'fortified town': [0.8, 40],
  'town': [0.7, 35], 'village': [0.4, 20], 'hamlet': [0.3, 18], 'inn': [0.1, 12],
  'crossroads': [0.3, 15], 'manor': [0.3, 20], 'fortified manor': [0.3, 25],
  'castle': [0.3, 20], 'keep': [0.3, 20], 'citadel': [0.4, 50], 'fortress': [0.4, 50],
  'palace': [0.4, 50], 'tower': [0.2, 25], 'watchtower': [0.2, 25], 'camp': [0.2, 12],
  'dwarven mine': [0.4, 30], 'mine': [0.3, 20], 'cavern': [0.3, 10], 'dungeon': [0.2, 8],
  'cemetery': [0.2, 8], 'burial': [0.2, 8], 'cultivated glade': [0.4, 10],
  'bridge': [0.3, 20], 'ruins': [0.2, 10], 'point of interest': [1.0, 15],
  'point_of_interest': [1.0, 15], 'fortified_town': [0.8, 40], 'fortified_city': [2.5, 60],
  'fortified_manor': [0.3, 25], 'dwarven_mine': [0.4, 30],
};
const DEFAULT_PLACE_RADII = [0.5, 15];

const PLACES_JSON = path.join(__dirname, '../data/json/places.json');

const { rows } = await pool.query(`
  SELECT p.id, p.size_radius_km::float AS sz, p.influence_radius_km::float AS infl,
         l.id AS loc_id, l.name AS loc_name, l.source AS loc_source, l.location_type AS loc_type
  FROM places_narration p
  JOIN locations l ON l.id = p.location_id
  WHERE p.kind = 'place'
  ORDER BY p.id`);

const num = (v) => (v === null || v === undefined ? null : Number(v));
const fmt = (v) => String(Number.isInteger(v) ? v : v);

let text = await fs.readFile(path.join(PLACES_JSON), 'utf8');
const data = JSON.parse(text);
const recs = data.records ?? data;
const byId = new Map(recs.map((r) => [r.id, r]));

const changes = [];
const warnings = [];

for (const row of rows) {
  const rec = byId.get(row.id);
  if (!rec) continue;

  const def = LOCATION_TYPE_RADII[row.loc_type] || DEFAULT_PLACE_RADII;
  const sz = num(row.sz);
  const infl = num(row.infl);
  const radiiDiffer = sz !== null && infl !== null && (sz !== def[0] || infl !== def[1]);
  const needsRef = row.loc_source === 'georef';
  if (!radiiDiffer && !needsRef) continue;

  // locate the record block: from `"id": "<id>"` at indent 3 to the closing
  // brace of the record (indent 2) — records are array items at that depth.
  const idMark = `\n   "id": ${JSON.stringify(row.id)},`;
  const start = text.indexOf(idMark);
  if (start === -1) { warnings.push(`${row.id}: record not found in places.json`); continue; }
  const endMark = '\n  }';
  const end = text.indexOf(endMark, start);
  if (end === -1) { warnings.push(`${row.id}: record end not found`); continue; }
  let block = text.slice(start, end);
  const origBlock = block;

  if (radiiDiffer) {
    const setRadius = (b, key, value) => {
      const re = new RegExp(`(\\n   "${key}": )(null|-?[\\d.]+)(,?)`);
      if (!re.test(b)) return null;
      return b.replace(re, `$1${fmt(value)}$3`);
    };
    const b1 = setRadius(block, 'size_radius_km', sz);
    const b2 = b1 && setRadius(b1, 'influence_radius_km', infl);
    if (!b2) {
      warnings.push(`${row.id}: radius keys missing in seed record — skipped radii`);
    } else {
      block = b2;
    }
  }

  if (needsRef) {
    // replace in place when a ref already exists (wherever it sits in the
    // payload — removing it would corrupt commas); insert as first key only
    // when the record has none
    const existing = /("location_ref": \{\n     "id": )[^,\n]+(,\n     "name": )"[^"]*"/;
    if (existing.test(block)) {
      block = block.replace(existing, `$1${row.loc_id}$2${JSON.stringify(row.loc_name)}`);
    } else if (block.includes('"location_ref"')) {
      warnings.push(`${row.id}: location_ref in unexpected format — left untouched`);
    } else {
      const payloadMark = '\n   "payload": {';
      const pIdx = block.indexOf(payloadMark);
      if (pIdx === -1) {
        warnings.push(`${row.id}: no payload object — location_ref skipped`);
      } else {
        const ref = `\n    "location_ref": {\n     "id": ${row.loc_id},\n     "name": ${JSON.stringify(row.loc_name)}\n    },`;
        block = block.slice(0, pIdx + payloadMark.length) + ref + block.slice(pIdx + payloadMark.length);
      }
    }
  }

  if (block !== origBlock) {
    text = text.slice(0, start) + block + text.slice(end);
    changes.push({
      id: row.id,
      ref: needsRef ? `location_ref → ${row.loc_id} '${row.loc_name}'` : null,
      radii: radiiDiffer ? `radii ${sz}/${infl} (default would be ${def[0]}/${def[1]})` : null,
    });
  }
}

if (changes.length) {
  // sanity: the result must still parse
  JSON.parse(text);
  await fs.writeFile(PLACES_JSON, text);
}

console.log(`✅ ${changes.length} records updated in places.json`);
for (const c of changes) console.log(`   ${c.id}: ${[c.ref, c.radii].filter(Boolean).join(' · ')}`);
if (warnings.length) {
  console.log('⚠️ warnings:');
  for (const w of warnings) console.log('   ' + w);
}
await pool.end();
