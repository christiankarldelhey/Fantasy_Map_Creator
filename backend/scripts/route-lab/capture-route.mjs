// ============================================================================
// Capture a trip's immutable route shell as a portable fixture
// ----------------------------------------------------------------------------
// Freezes the computed itinerary — not the consumed journey. Mutable travel
// state (`current_day`, status, route_completed) and every trip_days row are
// deliberately omitted so the fixture can be instantiated again under fresh
// test conditions.
//
//   node backend/scripts/route-lab/capture-route.mjs <outDir> <tripIdOrPrefix>...
// ============================================================================
import fs from 'fs/promises';
import path from 'path';
import pool from '../../db.js';

const [, , outDir, ...prefixes] = process.argv;
if (!outDir || prefixes.length === 0) {
  console.error('usage: node backend/scripts/route-lab/capture-route.mjs <outDir> <tripIdOrPrefix>...');
  process.exit(1);
}

function dateOnly(value) {
  if (!value) return null;
  if (value instanceof Date) {
    const y = value.getFullYear();
    const m = String(value.getMonth() + 1).padStart(2, '0');
    const d = String(value.getDate()).padStart(2, '0');
    return `${y}-${m}-${d}`;
  }
  return String(value).slice(0, 10);
}

function numberOrNull(value) {
  return value == null ? null : Number(value);
}

function slugify(value) {
  return String(value || 'trip')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '') || 'trip';
}

async function capture(prefix) {
  const { rows } = await pool.query(
    `SELECT t.id, t.name, t.character_id,
            t.start_lng, t.start_lat, t.end_lng, t.end_lat,
            t.transport_mode, t.start_date, t.route,
            t.total_distance_km, t.total_time_hours,
            c.name AS character_name, c.slug AS character_slug,
            c.template_id AS character_template_id,
            (SELECT COUNT(*)::int FROM trip_days td WHERE td.trip_id = t.id) AS attempted_days
       FROM trips t
       LEFT JOIN character_state c ON c.id = t.character_id
      WHERE t.id::text LIKE $1`,
    [`${prefix}%`]
  );
  if (rows.length !== 1) {
    throw new Error(`${prefix}: expected exactly one trip, found ${rows.length}`);
  }
  const t = rows[0];
  const characterMold = t.character_slug?.replace(/-user-.*$/, '') || null;
  const fixture = {
    format: 'frozen-route/v1',
    captured_at: new Date().toISOString(),
    source: {
      trip_id: t.id,
      captured_from: 'local middle_earth',
      attempted_trip_days_at_capture: t.attempted_days,
      note: 'Mutable travel state and trip_days are deliberately omitted.',
    },
    character: {
      source_id: t.character_id,
      name: t.character_name,
      slug: t.character_slug,
      mold: characterMold,
      template_id: t.character_template_id,
    },
    input: {
      name: t.name,
      start: { lng: numberOrNull(t.start_lng), lat: numberOrNull(t.start_lat) },
      end: { lng: numberOrNull(t.end_lng), lat: numberOrNull(t.end_lat) },
      transport_mode: t.transport_mode,
      start_date: dateOnly(t.start_date),
    },
    summary: {
      total_distance_km: numberOrNull(t.total_distance_km),
      total_time_hours: numberOrNull(t.total_time_hours),
    },
    route: t.route,
  };
  const filename = `${slugify(t.name)}-${String(t.id).slice(0, 8)}.json`;
  const target = path.join(outDir, filename);
  await fs.writeFile(target, `${JSON.stringify(fixture)}\n`);
  return { target, fixture };
}

await fs.mkdir(outDir, { recursive: true });
try {
  for (const prefix of prefixes) {
    const { target, fixture } = await capture(prefix);
    console.log(
      `captured ${fixture.source.trip_id} → ${target} `
      + `(${fixture.summary.total_distance_km} km, `
      + `${fixture.source.attempted_trip_days_at_capture} attempted days omitted)`
    );
  }
} finally {
  await pool.end();
}
