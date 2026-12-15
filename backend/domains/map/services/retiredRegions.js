// Retired region ids — regions absorbed by merges (see
// database/seeds/data/json/retired_regions.json). When a retired id is
// referenced we surface an explicit error naming the merge, instead of a
// bare "not found" that hides what happened.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const RETIRED_PATH = path.resolve(
  __dirname,
  '../../../database/seeds/data/json/retired_regions.json'
);

let cache = null;

function loadRetired() {
  if (cache) return cache;
  try {
    const data = JSON.parse(fs.readFileSync(RETIRED_PATH, 'utf8'));
    cache = data.retired || {};
  } catch {
    cache = {};
  }
  return cache;
}

/** Returns { surviving, name, surviving_name } when the id was retired by a merge, else null. */
export function retiredRegionInfo(id) {
  const entry = loadRetired()[String(id)];
  return entry || null;
}

/** Throws an explicit error when the id belongs to a merged-away region. */
export function assertRegionNotRetired(id) {
  const info = retiredRegionInfo(id);
  if (info) {
    const err = new Error(
      `Region ${id} ("${info.name}") was retired: merged into region ${info.surviving} ("${info.surviving_name}"). Update the reference to the surviving region.`
    );
    err.status = 410;
    err.code = 'REGION_RETIRED';
    err.retired = info;
    throw err;
  }
}
