// Export locations → data/sql/locations.sql, replicating the logic of
// export-current-data.js for this one table. Standalone because the full
// exporter is currently broken upstream (entities.description no longer
// exists in the schema) and regenerating entities.csv from the DB would
// drop the hand-curated `description` column the extractors read.
import fs from 'fs/promises';
import path from 'path';
import { fileURLToPath } from 'url';
import pg from 'pg';
import dotenv from 'dotenv';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
dotenv.config({ path: path.join(__dirname, '../../../backend/.env') });
const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });

const columns = ['id', 'name', 'location_type', 'population', 'inhabitants', 'region', 'region_id', 'visible_in_map', 'image_url', 'external_id', 'source', 'geom'];
const selectColumns = columns.map((col) => (col === 'geom' ? 'ST_AsText(geom) as geom' : col));

const result = await pool.query(`SELECT ${selectColumns.join(', ')} FROM locations ORDER BY id`);
const sqlLines = [
  '-- Seed data for locations',
  `-- Generated: ${new Date().toISOString()}`,
  '',
];
for (const row of result.rows) {
  const columnNames = [];
  const values = [];
  for (const col of columns) {
    const value = row[col];
    if (value === null || value === undefined) continue;
    columnNames.push(col);
    if (col === 'geom') {
      values.push(`ST_GeomFromText('${value}', 4326)`);
    } else if (typeof value === 'string') {
      values.push(`'${value.replace(/'/g, "''")}'`);
    } else if (value instanceof Date) {
      values.push(`'${value.toISOString()}'`);
    } else {
      values.push(value);
    }
  }
  if (columnNames.length > 0) {
    sqlLines.push(`INSERT INTO locations (${columnNames.join(', ')}) VALUES (${values.join(', ')});`);
  }
}
const filePath = path.join(__dirname, '../data/sql/locations.sql');
await fs.writeFile(filePath, sqlLines.join('\n'));
console.log(`✅ Exported ${result.rows.length} rows to locations.sql`);
await pool.end();
