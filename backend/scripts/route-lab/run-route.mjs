#!/usr/bin/env node
// ============================================================================
// route-lab runner — local-only harness for frozen routes
// ----------------------------------------------------------------------------
// Instantiates a frozen route fixture with a freshly cloned character, then
// plays it through the real generateDay/daySession pipeline. Forks are ceded
// to the mind. Artifacts are written under data/route-lab/runs/<run>/.
//
// Usage:
//   node backend/scripts/route-lab/run-route.mjs \
//     --fixture data/route-lab/fixtures/aranath-to-talath-uichel-d63e7c97.json \
//     --days 3 --seed-base 42100 --language spanish
// ============================================================================
import fs from 'fs/promises';
import path from 'path';
import crypto from 'crypto';
import { fileURLToPath } from 'url';

import pool from '../../db.js';
import { generateDay } from '../../domains/game/services/world/tripDay.js';
import { createSeededRng } from '../../domains/game/services/world/encounters.js';
import {
  createDaySession,
  cedeInSession,
} from '../../domains/game/services/world/daySession.js';
import { loadRecentEncounterForms } from '../../domains/game/adapters/storyClient.js';
import { loadNarratorCharacter } from '../../domains/game/services/character/narratorCharacter.js';
import { loadPreviousLocationRows } from '../../domains/game/services/world/tripHistoryReads.js';
import {
  loadCharacterState,
  shadowSpawnFactor,
  shadowBand,
  SETTLEMENT_TYPES,
} from '../../domains/game/services/character/index.js';
import { provisionForTrip } from '../../domains/game/services/character/inventory.js';
import { inspectRun } from './inspect-run.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, '../../..');

function parseArgs(argv) {
  const args = {
    days: 3,
    seedBase: 42100,
    language: 'spanish',
    backendUrl: process.env.BACKEND_URL || 'http://localhost:5001',
  };
  for (let i = 0; i < argv.length; i += 1) {
    const key = argv[i];
    const value = argv[i + 1];
    if (key === '--fixture') args.fixture = value;
    else if (key === '--days') args.days = parseInt(value, 10);
    else if (key === '--seed-base') args.seedBase = parseInt(value, 10);
    else if (key === '--language') args.language = value;
    else if (key === '--backend-url') args.backendUrl = value;
    else if (key === '--out') args.out = value;
    else if (key === '--help' || key === '-h') args.help = true;
  }
  return args;
}

function usage() {
  console.log(`usage: node backend/scripts/route-lab/run-route.mjs --fixture <frozen-route.json> [--days 3] [--seed-base 42100] [--language spanish] [--out <dir>]`);
}

function resolveRepoPath(p) {
  return path.isAbsolute(p) ? p : path.join(REPO_ROOT, p);
}

async function readJson(p) {
  return JSON.parse(await fs.readFile(p, 'utf8'));
}

async function writeJson(p, value) {
  await fs.mkdir(path.dirname(p), { recursive: true });
  await fs.writeFile(p, `${JSON.stringify(value, null, 2)}\n`);
}

async function writeText(p, value) {
  await fs.mkdir(path.dirname(p), { recursive: true });
  await fs.writeFile(p, value ?? '');
}

async function apiPost(baseUrl, endpoint, body, token = null) {
  const response = await fetch(`${baseUrl}${endpoint}`, {
    method: 'POST',
    headers: {
      'content-type': 'application/json',
      ...(token ? { authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(body ?? {}),
  });
  const text = await response.text();
  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch { data = { raw: text }; }
  if (!response.ok) {
    throw new Error(`${endpoint} failed (${response.status}): ${text}`);
  }
  return data;
}

async function loadTrip(tripId) {
  const { rows } = await pool.query('SELECT * FROM trips WHERE id = $1', [tripId]);
  return rows[0] ?? null;
}

async function loadTripDay(rowId) {
  const { rows } = await pool.query('SELECT * FROM trip_days WHERE id = $1', [rowId]);
  return rows[0] ?? null;
}

async function lastCompletedDayEnd(tripId) {
  const { rows } = await pool.query(
    `SELECT end_lng, end_lat FROM trip_days
     WHERE trip_id = $1 AND status = 'completed'
     ORDER BY day_number DESC LIMIT 1`,
    [tripId]
  );
  return rows[0] ?? null;
}

function padDay(n) {
  return String(n).padStart(3, '0');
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

function publicSummary(publicState) {
  return {
    status: publicState?.status ?? null,
    episodeId: publicState?.episodeId ?? null,
    dayNumber: publicState?.dayNumber ?? null,
    isLastDay: publicState?.isLastDay ?? false,
    ceded: publicState?.ceded ?? false,
    pendingFork: publicState?.pendingFork ?? null,
    decisions: publicState?.decisions ?? [],
    fate: publicState?.fate ?? null,
    meals: publicState?.meals ?? [],
  };
}

function dayRowSummary(row) {
  return {
    trip_day_id: row.id,
    trip_id: row.trip_id,
    day_number: row.day_number,
    date: dateOnly(row.date),
    status: row.status,
    is_last_day: row.is_last_day,
    start: [row.start_lng, row.start_lat],
    end: [row.end_lng, row.end_lat],
    distance_km: row.distance_km,
    walking_hours: row.walking_hours,
    regions: row.regions,
    climate: row.climate,
    encounters: row.encounters,
    locations: row.locations,
    overnight_location: row.overnight_location,
    energy_start: row.energy_start,
    energy_end: row.energy_end,
    shadow_start: row.shadow_start,
    shadow_end: row.shadow_end,
    meals: row.meals,
    rest_quality: row.rest_quality,
    shadow_effect: row.shadow_effect,
  };
}

async function writeDayArtifacts(runDir, row, { initialPendingFork, publicState, characterBefore, characterAfter, seed }) {
  const state = row.live_state ?? {};
  const dir = path.join(runDir, `day-${padDay(row.day_number)}`);
  await writeJson(path.join(dir, 'day.json'), {
    ...dayRowSummary(row),
    seed,
  });
  await writeJson(path.join(dir, 'events.json'), state.eventLog ?? []);
  await writeJson(path.join(dir, 'mind-open.json'), row.mind_open ?? null);
  await writeJson(path.join(dir, 'mind-close.json'), row.mind_close ?? null);
  await writeText(path.join(dir, 'prompts.md'), row.prompt ?? '');
  await writeText(path.join(dir, 'narrative.md'), row.narrative ?? '');
  await writeJson(path.join(dir, 'forks.json'), {
    initialPendingFork: initialPendingFork ?? null,
    decisions: state.decisions ?? [],
    ceded: state.ceded ?? false,
    finalPendingFork: state.pendingFork ?? null,
  });
  await writeJson(path.join(dir, 'state.json'), {
    seed,
    public: publicSummary(publicState),
    machine: {
      status: state.status ?? null,
      error: state.error ?? null,
      episodeId: state.episodeId ?? null,
      sceneCursor: state.sceneCursor ?? null,
      sceneCount: state.scenes?.length ?? 0,
      decisions: state.decisions ?? [],
      ceded: state.ceded ?? false,
      heavyReady: state.heavyReady ?? false,
    },
    characterBefore,
    characterAfter,
  });
  return dir;
}

async function createLabActor({ backendUrl, fixture, runId }) {
  const email = `route-lab+${runId}@example.com`;
  const password = crypto.randomBytes(12).toString('hex');
  const registered = await apiPost(backendUrl, '/api/auth/register', {
    email,
    password,
    username: `route-lab-${runId}`,
  });
  const templateId = fixture.character?.template_id;
  if (!templateId) throw new Error('fixture has no character.template_id');
  const clone = await apiPost(
    backendUrl,
    `/api/character/clone/${templateId}`,
    {},
    registered.token
  );
  return {
    userId: registered.user.id,
    email,
    characterId: clone.id,
    templateId,
    clone,
  };
}

async function instantiateFixtureTrip({ fixture, characterId, runId }) {
  const input = fixture.input;
  const { rows } = await pool.query(
    `INSERT INTO trips
       (name, start_lng, start_lat, end_lng, end_lat, transport_mode, start_date,
        route, total_distance_km, total_time_hours, character_id)
     VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11)
     RETURNING *`,
    [
      input.name,
      input.start.lng,
      input.start.lat,
      input.end.lng,
      input.end.lat,
      input.transport_mode ?? 'walk',
      input.start_date,
      JSON.stringify(fixture.route),
      fixture.summary?.total_distance_km ?? fixture.route?.summary?.total_distance_km ?? null,
      fixture.summary?.total_time_hours ?? fixture.route?.summary?.total_time_hours ?? null,
      characterId,
    ]
  );
  const trip = rows[0];

  // Same provisioning rule as POST /api/trips: if the journey starts in a
  // settlement, the traveller leaves with the standard consumables.
  const { rows: startLocRows } = await pool.query(
    `SELECT l.location_type FROM locations l
     WHERE ST_DWithin(l.geom, ST_SetSRID(ST_MakePoint($1, $2), 4326), 0.05)
     ORDER BY ST_Distance(l.geom, ST_SetSRID(ST_MakePoint($1, $2), 4326)) ASC
     LIMIT 1`,
    [input.start.lng, input.start.lat]
  );
  const startType = startLocRows[0]?.location_type;
  let provisioning = { skipped: true, reason: `start type ${startType ?? 'none'} is not a settlement` };
  if (startType && SETTLEMENT_TYPES.includes(startType)) {
    provisioning = await provisionForTrip(characterId);
  }
  return { trip, provisioning, startType };
}

function makeRunId() {
  const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\..+/, '').replace('T', '-');
  return `${stamp}-${crypto.randomBytes(3).toString('hex')}`;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help || !args.fixture) {
    usage();
    process.exit(args.help ? 0 : 1);
  }

  const fixturePath = resolveRepoPath(args.fixture);
  const fixture = await readJson(fixturePath);
  const runId = makeRunId();
  const outDir = args.out
    ? resolveRepoPath(args.out)
    : path.join(REPO_ROOT, 'data/route-lab/runs', `${runId}-${fixture.character?.mold ?? 'route'}`);

  const run = {
    run_id: runId,
    fixture: path.relative(REPO_ROOT, fixturePath),
    fixture_name: fixture.input?.name ?? null,
    mold: fixture.character?.mold ?? null,
    template_id: fixture.character?.template_id ?? null,
    seed_base: args.seedBase,
    max_days: args.days,
    language: args.language,
    started_at: new Date().toISOString(),
    out_dir: path.relative(REPO_ROOT, outDir),
    end_reason: 'running',
    days: [],
  };

  console.log(`[route-lab] run ${runId}`);
  console.log(`[route-lab] artifacts: ${path.relative(REPO_ROOT, outDir)}`);

  try {
    const actor = await createLabActor({ backendUrl: args.backendUrl, fixture, runId });
    run.actor = {
      user_id: actor.userId,
      email: actor.email,
      character_id: actor.characterId,
      template_id: actor.templateId,
      name: actor.clone?.name ?? null,
    };
    console.log(`[route-lab] lab user ${actor.userId}, clone ${actor.characterId} (${actor.clone?.name})`);

    const instantiated = await instantiateFixtureTrip({
      fixture,
      characterId: actor.characterId,
      runId,
    });
    const tripId = instantiated.trip.id;
    run.trip = {
      id: tripId,
      name: instantiated.trip.name,
      start_type: instantiated.startType ?? null,
      provisioning: instantiated.provisioning,
    };
    await writeJson(path.join(outDir, 'run.json'), run);
    console.log(`[route-lab] trip ${tripId}; provisioning ${JSON.stringify(instantiated.provisioning)}`);

    let endReason = 'max_days_reached';
    for (let i = 0; i < args.days; i += 1) {
      const trip = await loadTrip(tripId);
      if (!trip) throw new Error('instantiated trip disappeared');
      if (trip.status !== 'active') {
        endReason = `trip_${trip.status}`;
        break;
      }

      const characterState = await loadCharacterState(actor.characterId);
      const { rows: characterStatusRows } = await pool.query(
        'SELECT status FROM character_state WHERE id = $1',
        [actor.characterId]
      );
      const characterStatus = characterStatusRows[0]?.status ?? null;
      if (!characterState || characterStatus !== 'alive') {
        endReason = `character_${characterStatus ?? 'missing'}`;
        break;
      }

      const narratorCharacter = await loadNarratorCharacter(actor.characterId);
      const dayNumber = (trip.current_day ?? 0) + 1;
      const recentForms = await loadRecentEncounterForms(trip.id, dayNumber);
      const toldPlaceIds = new Set(
        (await loadPreviousLocationRows(trip.id, dayNumber))
          .flat()
          .filter((l) => l && (l.entered || l.visited))
          .map((l) => l.id)
          .filter((id) => id != null)
      );
      const seed = args.seedBase + dayNumber;
      const rng = createSeededRng(seed);
      const encounteredEntities = trip.encountered_entities || [];
      const usedRegionDescriptions = trip.used_region_descriptions || {};
      const usedTerrainPhrases = trip.used_terrain_phrases || {};

      console.log(`[route-lab] generating day ${dayNumber} (seed ${seed})`);
      const day = await generateDay({
        trip,
        dayNumber,
        rng,
        excludedEntityIds: encounteredEntities,
        characterId: narratorCharacter.id || null,
        usedRegionDescriptions,
        usedTerrainPhrases,
        character: narratorCharacter,
        recentForms,
        toldPlaceIds,
        shadowFactor: shadowSpawnFactor(characterState.shadow ?? 0),
        shadowBand: shadowBand(characterState.shadow ?? 0),
        startState: characterState,
      });
      if (!day) {
        endReason = 'route_complete';
        break;
      }

      const session = await createDaySession({
        trip,
        day,
        character: narratorCharacter,
        language: args.language,
        startState: characterState,
        rng,
        userId: actor.userId,
        encounteredEntities: trip.encountered_entities || [],
        usedRegionDescriptions: trip.used_region_descriptions || {},
        usedTerrainPhrases: trip.used_terrain_phrases || {},
      });

      let rowRef = session.row;
      let finalPublic = session.publicState;
      const initialPendingFork = finalPublic?.pendingFork ?? null;

      if (finalPublic?.status === 'awaiting_choice') {
        console.log(`[route-lab] day ${dayNumber} paused at fork; ceding to the mind`);
        const freshRow = await loadTripDay(rowRef.id);
        const ceded = await cedeInSession(freshRow, {
          language: args.language,
          rng,
          trip,
          userId: actor.userId,
          startState: characterState,
        });
        finalPublic = ceded.publicState;
      }

      const storedRow = await loadTripDay(rowRef.id);
      const characterAfter = await loadCharacterState(actor.characterId);
      const dayDir = await writeDayArtifacts(outDir, storedRow, {
        initialPendingFork,
        publicState: finalPublic,
        characterBefore: characterState,
        characterAfter,
        seed,
      });

      const dayRecord = {
        day_number: dayNumber,
        seed,
        status: storedRow.status,
        end_reason: storedRow.status === 'completed' ? 'completed' : (storedRow.live_state?.error ?? storedRow.status),
        is_last_day: storedRow.is_last_day,
        fate: finalPublic?.fate ?? null,
        energy: [storedRow.energy_start, storedRow.energy_end],
        shadow: [storedRow.shadow_start, storedRow.shadow_end],
        scenes: storedRow.live_state?.scenes?.length ?? 0,
        decisions: storedRow.live_state?.decisions ?? [],
        artifacts: path.relative(outDir, dayDir),
      };
      run.days.push(dayRecord);
      await writeJson(path.join(outDir, 'run.json'), run);
      console.log(`[route-lab] day ${dayNumber}: ${storedRow.status}, energy ${storedRow.energy_start}→${storedRow.energy_end}, shadow ${storedRow.shadow_start}→${storedRow.shadow_end}`);

      if (storedRow.status !== 'completed') {
        endReason = `day_${storedRow.status}`;
        break;
      }
      if (!storedRow.live_state?.episodeId) {
        endReason = 'episode_open_failed';
        break;
      }

      const halted = finalPublic?.fate?.halted === true;
      if (halted) {
        endReason = finalPublic.fate?.fate ?? 'halted';
        break;
      }
      if (day.is_last_day) {
        await pool.query(
          "UPDATE trips SET status = 'arrived', ended_at = NOW() WHERE id = $1",
          [trip.id]
        );
        endReason = 'arrived';
        break;
      }
    }

    run.end_reason = endReason;
    run.finished_at = new Date().toISOString();
    await writeJson(path.join(outDir, 'run.json'), run);

    const reportLines = [
      `# route-lab run ${runId}`,
      '',
      `- fixture: \`${run.fixture}\``,
      `- character: ${run.actor?.name ?? '—'} (clone ${run.actor?.character_id ?? '—'})`,
      `- trip: \`${run.trip?.id ?? '—'}\``,
      `- seed base: ${run.seed_base}`,
      `- language: ${run.language}`,
      `- end reason: **${run.end_reason}**`,
      '',
      '| day | status | energy | shadow | scenes | decisions |',
      '| ---: | --- | --- | --- | ---: | ---: |',
      ...run.days.map((d) => `| ${d.day_number} | ${d.status} | ${d.energy?.[0] ?? '—'}→${d.energy?.[1] ?? '—'} | ${d.shadow?.[0] ?? '—'}→${d.shadow?.[1] ?? '—'} | ${d.scenes} | ${d.decisions?.length ?? 0} |`),
      '',
    ];
    await writeText(path.join(outDir, 'report.md'), reportLines.join('\n'));
    const findings = await inspectRun(outDir);
    console.log(`[route-lab] finished: ${endReason}`);
    console.log(`[route-lab] findings: ${findings.length}`);
    console.log(`[route-lab] report: ${path.join(path.relative(REPO_ROOT, outDir), 'report.md')}`);
  } catch (error) {
    run.end_reason = 'runner_error';
    run.error = error.stack || error.message;
    run.finished_at = new Date().toISOString();
    await writeJson(path.join(outDir, 'run.json'), run).catch(() => {});
    console.error(`[route-lab] failed: ${error.message}`);
    process.exitCode = 1;
  } finally {
    await pool.end().catch(() => {});
  }
}

await main();
