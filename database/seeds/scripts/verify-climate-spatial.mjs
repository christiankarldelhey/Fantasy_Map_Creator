// Temporary verification: spatial climate layer behavior after Wold→Rohan merge
import pg from 'pg';
import dotenv from 'dotenv';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
dotenv.config({ path: path.join(__dirname, '../../../backend/.env') });
const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });

const rc = await pool.query('SELECT COUNT(*) AS n FROM regions');
const r63 = await pool.query('SELECT id FROM regions WHERE id = 63');
console.log('regions in DB:', rc.rows[0].n, '| region 63 present:', r63.rows.length > 0);

const ws = await pool.query(`
  SELECT r.name AS region, cz.id AS climate_zone, cz.koppen, cz.analog_location
  FROM climate_zones cz, regions r
  WHERE ST_Contains(cz.geom, ST_SetSRID(ST_MakePoint(13.773, 47.41), 4326))
    AND ST_Contains(r.geom, ST_SetSRID(ST_MakePoint(13.773, 47.41), 4326))`);
console.log('Wold spring point:', ws.rows[0]);

const cr = await pool.query(`
  SELECT cz.id AS climate_zone, cz.koppen, cz.analog_location
  FROM climate_zones cz
  WHERE ST_Contains(cz.geom, ST_SetSRID(ST_MakePoint(12.5, 45.0), 4326))`);
console.log('central Rohan point climate:', cr.rows[0]);

const tr = await pool.query(`SELECT get_climate_at_point_with_transition(13.773, 47.41, '1950-06-15 12:00:00') AS result`);
const res = tr.rows[0].result;
console.log('function at Wold spring:', JSON.stringify({
  error: res.error, region: res.region_name, climate_zone: res.climate_zone_id,
  is_transition: res.is_transition_zone, neighbors: (res.neighboring_zones || []).length,
  temp: res.climate && res.climate.temperature_2m
}));
await pool.end();
