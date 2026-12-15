// Verification: encounter matrix state for Rohan after the Wold merge
import pg from 'pg';
import dotenv from 'dotenv';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
dotenv.config({ path: path.join(__dirname, '../../../backend/.env') });
const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });

// entities whose probability_by_region mentions Wold or Rohan
const { rows } = await pool.query(`
  SELECT id, name, probability_by_region
  FROM entities
  WHERE probability_by_region::text LIKE '%"Wold"%'
     OR probability_by_region::text LIKE '%"Rohan"%'
  ORDER BY name`);

let woldOnly = 0, rohanOnly = 0, both = 0, neither = 0;
const dupes = [];
const samples = [];
for (const r of rows) {
  let arr;
  try { arr = typeof r.probability_by_region === 'string' ? JSON.parse(r.probability_by_region) : r.probability_by_region; }
  catch { continue; }
  if (!Array.isArray(arr)) continue;
  const hasW = arr.some(e => e.region === 'Wold');
  const hasR = arr.some(e => e.region === 'Rohan');
  const rCount = arr.filter(e => e.region === 'Rohan').length;
  if (hasW && hasR) both++;
  else if (hasW) woldOnly++;
  else if (hasR) rohanOnly++;
  if (rCount > 1) dupes.push(r.name);
  if (samples.length < 5 && (hasW || hasR)) {
    samples.push({ name: r.name, entries: arr.filter(e => ['Wold','Rohan'].includes(e.region)) });
  }
}
console.log('entities mentioning Wold/Rohan:', rows.length);
console.log({ woldOnly, rohanOnly, both, neither });
console.log('duplicate Rohan entries:', dupes);
console.log('samples:', JSON.stringify(samples, null, 1).slice(0, 1200));

// also check region_ids arrays on entities (int array column)
const rid = await pool.query(`
  SELECT COUNT(*) AS n FROM entities WHERE 63 = ANY(region_ids)`);
const rid62 = await pool.query(`
  SELECT COUNT(*) AS n FROM entities WHERE 62 = ANY(region_ids)`);
console.log('entities with region_ids containing 63:', rid.rows[0].n, '| containing 62:', rid62.rows[0].n);
await pool.end();
