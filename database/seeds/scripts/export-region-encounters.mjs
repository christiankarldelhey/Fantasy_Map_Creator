// Regenerates backend/region-encounters.csv — the derived snapshot the region
// profiles read (docs/perfiles-regiones/INSTRUCCIONES.md). Read-only on the DB;
// levels use the encounter engine's phase adjustment only (no road/population).
// Run from database/seeds/scripts after a seed-load: node export-region-encounters.mjs
import fs from 'fs';
import pg from 'pg';
import dotenv from 'dotenv';
import path from 'path';
import { fileURLToPath } from 'url';
import { adjustLevelForPhase, levelToWeight, ENCOUNTER_CHANCE } from '../../../backend/domains/game/services/world/encounters.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
dotenv.config({ path: path.join(__dirname, '../../../backend/.env') });
const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });

const { rows: regions } = await pool.query('SELECT name, region_type, chance_of_encounter FROM regions ORDER BY name');
const { rows: entities } = await pool.query('SELECT name, type, active, danger, probability_by_region FROM entities');
const phases = ['morning', 'afternoon', 'night'];
const q = (v) => (/[",\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : String(v));
const out = ['region,region_type,phase,base_encounter_chance_pct,entity_name,entity_type,active,danger,raw_level,adjusted_level,conditional_probability_pct,absolute_probability_pct'];

for (const r of regions) {
  const chance = Number(r.chance_of_encounter) > 0 ? Number(r.chance_of_encounter) : ENCOUNTER_CHANCE;
  for (const phase of phases) {
    const pool_ = [];
    for (const e of entities) {
      const m = (e.probability_by_region || []).find((p) => p.region === r.name);
      if (!m || !Number.isFinite(Number(m.probability))) continue;
      const raw = Number(m.probability);
      const level = adjustLevelForPhase(raw, e.active, phase);
      pool_.push({ e, raw, level, w: levelToWeight(level) });
    }
    const total = pool_.reduce((s, x) => s + x.w, 0);
    pool_.sort((a, b) => b.w - a.w || a.e.name.localeCompare(b.e.name));
    for (const x of pool_) {
      const cond = (x.w / total) * 100;
      out.push([r.name, r.region_type ?? '', phase, chance, x.e.name, x.e.type, x.e.active, x.e.danger ?? 0, x.raw, x.level, cond.toFixed(2), ((cond * chance) / 100).toFixed(2)].map(q).join(','));
    }
  }
}
fs.writeFileSync(path.join(__dirname, '../../../backend/region-encounters.csv'), out.join('\n') + '\n');
console.log('rows', out.length - 1, 'regions', regions.length);
await pool.end();
