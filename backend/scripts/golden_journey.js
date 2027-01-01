// ============================================================================
// Golden journeys — the standing acceptance harness (ADR-0024)
// ----------------------------------------------------------------------------
// Runs contrasted characters through controlled synthetic days, for real:
// the dayPlayer machine, the live DB and the live Mind Engine. Two
// archetypes — a frightened, exhausted traveller and a serene one — are
// preconditioned through ordeal / calm days and then walk THE SAME golden
// day: a stretch of Eregion ending at the hollow (E-04). Transcripts are
// written to docs/golden-journeys/<run>/: what the engine chose, what the
// narrator received, what it wrote, what memory remained.
//
// The baseline run (before stage-one implementation) is what the after
// run is judged against. Costs real narrations: ~3 days x 2 characters.
//
//   node scripts/golden_journey.js [--run=baseline] [--pre-only|--golden-only]
//
// Prerequisites: the mind-engine on :8001, seeds loaded. Mind state is
// real and persists: re-runs use fresh throwaway character ids.
// ============================================================================
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import crypto from 'node:crypto';
import pool from '../db.js';
import {
  startDay, chooseAtFork, cedeDay, bucketEpilogue, closeDay,
} from '../domains/game/services/world/dayPlayer.js';

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT_ROOT = join(HERE, '..', '..', 'docs', 'golden-journeys');

const RUN = process.argv.find((a) => a.startsWith('--run='))?.slice(6)
  ?? `run-${Date.now()}`;
// A stable uuid per run — the happenings' fired-scan and region history
// read trip_days by the trip's uuid column.
const TRIP_UUID = crypto.randomUUID();
const OUT_DIR = join(OUT_ROOT, RUN);
mkdirSync(OUT_DIR, { recursive: true });

const MIND = process.env.MIND_ENGINE_URL || 'http://localhost:8001';

// --- content ---------------------------------------------------------------

const WOLF_CNT = 'cnt:fb19da18-c124-4dba-9763-c885ac9e7749';
const SINGING_CNT = 'cnt:eregion_singing:sound';
const OVERNIGHT_OPEN = 'ovn:37';      // a night in the open country

async function loadContact(id) {
  const { rows: [cnt] } = await pool.query(
    'SELECT id, entity_id, form, situations FROM entities_narration WHERE id = $1', [id]);
  if (!cnt) throw new Error(`contact not found: ${id}`);
  const { rows: [entity] } = await pool.query(
    'SELECT id, slug, name, type, danger FROM entities WHERE id = $1', [cnt.entity_id]);
  return { cnt, sit: cnt.situations[0], entity };
}

async function loadPlaceRow(id) {
  const { rows: [row] } = await pool.query(
    'SELECT id, kind, name, type, presence, intensity, tags, situations, brief FROM places_narration WHERE id = $1', [id]);
  return row;
}

async function loadRegionRow(name) {
  const { rows: [row] } = await pool.query(
    `SELECT r.id, r.name, rd.intensity, rd.brief, rd.variants
     FROM regions r
     LEFT JOIN places_narration rd ON rd.id = r.depiction_id
     WHERE r.name = $1`, [name]);
  return row;
}

// A biome depiction row (`dep:biome:*`) — the raw variants the lane-aware
// selector resolves, loaded live so the golden day runs whatever the seeds
// currently say, like the happenings above.
async function loadDepictionRow(id) {
  const { rows: [row] } = await pool.query(
    'SELECT id, variants FROM places_narration WHERE id = $1', [id]);
  return row;
}

async function loadAmbient() {
  const { rows: amb } = await pool.query(`
    SELECT pn.id AS record_id, pn.name, s AS sit
    FROM places_narration pn, jsonb_array_elements(pn.situations) s
    WHERE EXISTS (SELECT 1 FROM interactions i
                  WHERE i.places_narration_id = pn.id
                    AND i.payload->>'situation' = s->>'id')
      AND pn.id NOT LIKE 'ovn:%'
    LIMIT 3`);
  return amb[0] ?? null;
}

function contactEncounter({ cnt, sit, entity }, { hour, phase, place, form }) {
  return {
    entity, form: cnt.form ?? form ?? 'confronts',
    hour_float: hour, phase,
    location: { name: place },
    interaction: {
      form: cnt.form ?? form ?? 'confronts',
      dialogue_content: {
        id: cnt.id,
        situation_id: sit.id,
        tension: sit.situation?.en ?? null,
        traveller_stance: null,
        narration: cnt,
      },
    },
  };
}

function baseDay(n, date, extras = {}) {
  return {
    day_number: n,
    date,
    regions: [{ name: 'Eriador' }],
    climate: [],
    locations: [],
    biomes: [],
    altitude: [],
    road_types: {},
    start: [0, 0],
    end: [0, 0],
    distance_km: 20,
    walking_hours: 7,
    encounters: [],
    ambient_situations: [],
    overnight_interaction: { id: OVERNIGHT_OPEN },
    overnight_location: { name: 'a camp in the open', indoor: false },
    ambient: [],
    commands: [],
    variant_order: [],
    ...extras,
  };
}

// --- mind state snapshot ---------------------------------------------------

async function mindState(characterId) {
  try {
    const res = await fetch(`${MIND}/mind/state/${characterId}?game_id=middle_earth`, {
      signal: AbortSignal.timeout(5000),
    });
    if (!res.ok) return { error: `${res.status}` };
    const body = await res.json();
    return {
      mood: body.mind?.mood ?? null,
      needs: (body.needs ?? []).slice(0, 8).map((n) => ({
        key: n.key, type: n.type, urgency: n.urgency, status: n.status,
      })),
      top_memories: (body.memories ?? []).slice(0, 8).map((m) => ({
        kind: m.kind, desc: (m.desc ?? '').slice(0, 160), valence: m.valence,
        importance: m.importance, strength: m.strength, feeling: m.feeling,
      })),
      beliefs: (body.beliefs ?? []).slice(0, 6).map((b) => ({
        desc: (b.desc ?? b.proposition ?? '').slice(0, 160), conviction: b.conviction,
      })),
    };
  } catch (err) {
    return { error: String(err).slice(0, 200) };
  }
}

// --- one day through the machine -------------------------------------------

async function runDay({ day, character, startState, label }) {
  const transcript = {
    label,
    day_number: day.day_number,
    date: day.date,
    startState,
    encounters: day.encounters.map((e) => ({
      entity: e.entity?.name, form: e.form, hour: e.hour_float,
      contact: e.interaction?.dialogue_content?.id,
    })),
    locations: day.locations.map((l) => ({ name: l.name, entered: l.entered })),
    overnight: day.overnight_location,
    mind_before: await mindState(character.id),
  };

  const state = await startDay({
    day,
    trip: { id: TRIP_UUID, name: 'golden journey' },
    character,
    language: 'english',
    startState,
    rng: Math.random,
    characterId: character.id,
    onBeforeFinalScene: async (s) => { bucketEpilogue(s); },
  });

  // Fork policy: deterministic — the first offered option — and recorded.
  let guard = 0;
  while (state.status === 'awaiting_choice' && guard++ < 6) {
    const fork = state.pendingFork;
    const pick = fork.options[0];
    transcript.decisions = transcript.decisions ?? [];
    transcript.decisions.push({
      situation: fork.situationId ?? null,
      offered: fork.options.map((o) => o.label ?? o.interactionId),
      picked: pick.label ?? pick.interactionId,
      policy: 'first',
    });
    await chooseAtFork(state, pick.interactionId, {
      language: 'english',
      rng: Math.random,
      onBeforeFinalScene: async (s) => { bucketEpilogue(s); },
    });
  }
  if (state.status === 'awaiting_choice') {
    await cedeDay(state, { language: 'english', rng: Math.random });
  }

  const closed = await closeDay(state, {});
  // The close call times out client-side long before encoding finishes
  // server-side — give the Mind a moment before the snapshot.
  await new Promise((r) => setTimeout(r, 9000));

  // The selection trace is part of the evidence (ADR-0024 amendment): which
  // face won in each lane, with the tags it matched — this is how a human
  // can see WHY the slopes read fearful here and not there.
  const laneSummary = (materials) => {
    if (!materials) return undefined;
    const out = {};
    for (const lane of ['world', 'passage', 'inner']) {
      const m = materials[lane];
      if (m) out[lane] = { id: m.id, matchedTags: m.matchedTags ?? [] };
    }
    return Object.keys(out).length ? out : undefined;
  };

  transcript.engine = {
    status: state.status,
    decisions: state.decisions?.map((d) => ({
      situation: d.situationId, pick: d.interactionId, by: d.by,
      outcome: d.outcome?.text ?? d.outcome ?? null,
    })) ?? [],
    events: (state.eventLog ?? []).map((e) => ({
      scene: e.sceneIndex, type: e.event?.type, act: e.event?.act,
      subtype: e.event?.data?.subtype,
      reading: (e.event?.reading ?? '').slice(0, 240),
      intensity: e.event?.intensity, tags: e.event?.tags,
      variant_materials: laneSummary(e.event?.data?.variant_materials),
    })),
  };
  transcript.close = closed
    ? { encoded: closed.response?.encoded, consolidated: closed.response?.consolidated }
    : null;
  transcript.scenes = (state.scenes ?? []).map((s) => ({
    index: s.index, register: s.timeRegister, prose: s.prose ?? '',
  }));
  transcript.chapter = (state.scenes ?? []).map((s) => s.prose).filter(Boolean).join('\n\n');
  transcript.mind_after = await mindState(character.id);
  return transcript;
}

// --- the scripts -----------------------------------------------------------

async function main() {
  const stamp = new Date().toISOString();
  console.log(`run: ${RUN}  out: ${OUT_DIR}`);

  const wolf = await loadContact(WOLF_CNT);
  const singing = await loadContact(SINGING_CNT);
  const ambient = await loadAmbient();
  const hollow = await loadPlaceRow('E-04');
  if (!hollow) throw new Error('E-04 places_narration row missing — seeds loaded?');
  const belt = await loadPlaceRow('E-01');
  if (!belt) throw new Error('E-01 places_narration row missing — seeds loaded?');
  const eregion = await loadRegionRow('Eregion');
  if (!eregion) throw new Error('Eregion region row missing — seeds loaded?');
  const hillsDepiction = await loadDepictionRow('dep:biome:70:hills');
  if (!hillsDepiction) throw new Error('dep:biome:70:hills row missing — seeds loaded?');

  const suffix = `${RUN}-${Math.random().toString(36).slice(2, 6)}`;
  const archetypes = {
    frightened: {
      character: { id: `golden-frightened-${suffix}`, name: 'Marbeth', preset: 'celebrian', slug: 'golden' },
      startState: {
        energy: 35, shadow: 30, coins: 4,
        skills: { skill_endurance: 9, skill_stealth: 9, skill_melee: 2, skill_intimidation: 2 },
      },
      // Two ordeal days: hunted by wolves, sleeping rough, little rest.
      pre: [
        (n) => baseDay(n, '1950-11-24', {
          encounters: [contactEncounter(wolf, { hour: 15, phase: 'afternoon', place: 'open country' })],
        }),
        (n) => baseDay(n, '1950-11-25', {
          encounters: [contactEncounter(wolf, { hour: 11, phase: 'morning', place: 'a stony upland' })],
        }),
      ],
    },
    serene: {
      character: { id: `golden-serene-${suffix}`, name: 'Marbeth', preset: 'celebrian', slug: 'golden' },
      startState: {
        energy: 85, shadow: 5, coins: 10,
        skills: { skill_endurance: 9, skill_stealth: 9, skill_melee: 2, skill_intimidation: 2 },
      },
      // Two calm days: quiet road, an ambient voice, passable nights.
      pre: [
        (n) => baseDay(n, '1950-11-24', {}),
        (n) => baseDay(n, '1950-11-25', {}),
      ],
    },
  };

  // The golden day — identical for both: a stretch of Eregion, the
  // half-heard singing mid-morning, arrival at the hollow by afternoon,
  // the night inside it. A cold late-autumn day (sharp, dry, some wind):
  // the World lane should speak with the cold face, Passage with the
  // first crossing, and the Inner lane is where the archetypes diverge —
  // the frightened traveller reads the slopes one way, the serene one
  // another. All variant rows load live from the seeds; the synthetic
  // day only supplies the moment (hour, cold, first entry) they resolve
  // against, exactly as generation would.
  const coldSample = (date, hour) => ({
    time: `${date} ${String(hour).padStart(2, '0')}:00:00`,
    phase: hour < 12 ? 'morning' : hour < 18 ? 'afternoon' : 'night',
    climate: {
      temperature_2m: 3.5 + (hour >= 12 && hour < 16 ? 1.5 : 0),
      precipitation: 0,
      wind_speed_10m: 14,
      cloud_cover: 55,
    },
  });
  const DAY = process.argv.find((a) => a.startsWith('--day='))?.slice(6) ?? 'eregion';

  // One location entry shaped as the machine expects it — the ficha's
  // rows load live, the synthetic day only supplies the moment.
  const placeEntry = (row, fallbackName, { hour, phase, regionName, regionBrief }) => ({
    id: row.id,
    name: row.name?.en ?? fallbackName,
    type: row.type?.en ?? 'wilderness',
    entered: true, visited: true,
    hour_float: hour, phase,
    intensity: row.intensity ?? 2,
    record_tags: row.tags ?? [],
    region: regionName,
    presence: row.presence?.en ?? null,
    narration_id: row.id,
    happening_situations: row.situations ?? [],
    brief: row.brief ?? null,
    region_brief: regionBrief ?? null,
  });

  let goldenDay;
  if (DAY === 'shire') {
    // The Shire golden day: a stretch of the East Road crossing the
    // defended orchard mid-morning, the mushroom field after lunch,
    // arrival at the road inn by evening. Mild autumn weather. The
    // forks are the evidence: permission or theft at the orchard,
    // picking or walking on at the field, how much to answer at the inn.
    const shire = await loadRegionRow('The Shire');
    if (!shire) throw new Error('The Shire region row missing — seeds loaded?');
    const orchard = await loadPlaceRow('SH-01');
    const mushroom = await loadPlaceRow('SH-06');
    const inn = await loadPlaceRow('SH-02');
    if (!orchard || !mushroom || !inn) throw new Error('SH fichas missing — seeds loaded?');
    const roadDepiction = await loadDepictionRow('dep:biome:85:road');
    const mildSample = (date, hour) => ({
      time: `${date} ${String(hour).padStart(2, '0')}:00:00`,
      phase: hour < 12 ? 'morning' : hour < 18 ? 'afternoon' : 'night',
      climate: {
        temperature_2m: 11 + (hour >= 12 && hour < 16 ? 2 : 0),
        precipitation: 0,
        wind_speed_10m: 6,
        cloud_cover: 45,
      },
    });
    goldenDay = (n) => baseDay(n, '1950-11-26', {
      regions: [{
        name: 'The Shire',
        intensity: shire.intensity ?? 3,
        brief: shire.brief ?? null,
        variants: shire.variants ?? [],
        passage_tags: ['entry:first', 'entry_count:1', 'region_day:1'],
        first_seen_hour_float: 8.5,
      }],
      climate: [7, 10, 13, 16, 19].map((h) => mildSample('1950-11-26', h)),
      biomes: [
        { type: 'road', area_km2: 8, total_area_km2: 10, fraction: 0.5, hour_float: 9.2, hour: '09:12' },
        { type: 'road', area_km2: 7, total_area_km2: 10, fraction: 0.5, hour_float: 14.5, hour: '14:30' },
      ],
      terrain_variant_rows: [
        { region_name: 'The Shire', category: 'road', variants: roadDepiction?.variants ?? [] },
      ],
      encounters: [],
      locations: [
        placeEntry(orchard, 'The orchard', { hour: 9.5, phase: 'morning', regionName: 'The Shire', regionBrief: shire.brief }),
        placeEntry(mushroom, 'The mushroom field', { hour: 13.5, phase: 'afternoon', regionName: 'The Shire', regionBrief: shire.brief }),
        placeEntry(inn, 'The road inn', { hour: 17, phase: 'afternoon', regionName: 'The Shire', regionBrief: shire.brief }),
      ],
      ambient_situations: ambient ? [{
        record_id: ambient.record_id,
        situation_id: ambient.sit.id,
        name: ambient.name,
        when: ambient.sit.when ?? null,
        phase: 'afternoon',
        tagSet: new Set(),
      }] : [],
      overnight_interaction: {
        id: OVERNIGHT_OPEN,
        region: { id: shire.id, name: shire.name, brief: shire.brief ?? null },
      },
      overnight_location: {
        // Mechanically the generic open night row resolves the rest; the
        // location honours whatever the inn fork resolved. The overnight
        // prose is not the evidence of this run — the three forks are.
        name: 'the road inn', indoor: true,
        brief: inn.brief ?? null,
        region_brief: shire.brief ?? null,
      },
    });
  } else {
  goldenDay = (n) => baseDay(n, '1950-11-26', {
    regions: [{
      name: 'Eregion',
      intensity: eregion.intensity ?? 3,
      brief: eregion.brief ?? null,
      variants: eregion.variants ?? [],
      // First crossing of the trip, first day inside — the cumulative
      // passage vocabulary as the region-history scan would emit it.
      passage_tags: ['entry:first', 'entry_count:1', 'region_day:1'],
      first_seen_hour_float: 8.5,
    }],
    climate: [7, 10, 13, 16, 19].map((h) => coldSample('1950-11-26', h)),
    biomes: [
      { type: 'hills', area_km2: 8, total_area_km2: 10, fraction: 0.3, hour_float: 9.2, hour: '09:12' },
      { type: 'hills', area_km2: 7, total_area_km2: 10, fraction: 0.7, hour_float: 14.5, hour: '14:30' },
    ],
    terrain_variant_rows: [
      { region_name: 'Eregion', category: 'hills', variants: hillsDepiction.variants ?? [] },
    ],
    encounters: [contactEncounter(singing, { hour: 10, phase: 'morning', place: 'a hollow way' })],
    locations: [{
      id: 'E-01',
      name: belt.name?.en ?? 'The holly belt',
      type: belt.type?.en ?? 'wilderness',
      entered: true, visited: true,
      hour_float: 9, phase: 'morning',
      intensity: belt.intensity ?? 2,
      record_tags: belt.tags ?? [],
      region: 'Eregion',
      presence: belt.presence?.en ?? null,
      // The belt is crossed mid-morning: its follow-the-line offer is the
      // first secret fork of the day — explore-first ordering means the
      // deterministic first-option policy takes it.
      narration_id: 'E-01',
      happening_situations: belt.situations ?? [],
      brief: belt.brief ?? null,
      region_brief: eregion.brief ?? null,
    }, {
      id: 'E-04',
      name: hollow.name?.en ?? 'The hollow',
      type: hollow.type?.en ?? 'wilderness',
      entered: true, visited: true,
      hour_float: 15.5, phase: 'afternoon',
      intensity: hollow.intensity ?? 2,
      record_tags: hollow.tags ?? [],
      region: 'Eregion',
      presence: hollow.presence?.en ?? null,
      // The ficha's id and its authored happenings: the pool the moment
      // fires against (ADR-0024). Loaded live from the seeds, so the
      // golden day runs whatever Eregion currently says.
      narration_id: 'E-04',
      happening_situations: hollow.situations ?? [],
      brief: hollow.brief ?? null,
      region_brief: eregion.brief ?? null,
    }],
    ambient_situations: ambient ? [{
      record_id: ambient.record_id,
      situation_id: ambient.sit.id,
      name: ambient.name,
      when: ambient.sit.when ?? null,
      phase: 'afternoon',
      tagSet: new Set(),
    }] : [],
    overnight_interaction: {
      id: OVERNIGHT_OPEN,
      region: { id: eregion.id, name: eregion.name, brief: eregion.brief ?? null },
    },
    overnight_location: {
      name: 'the hollow', indoor: false,
      brief: hollow.brief ?? null,
      region_brief: eregion.brief ?? null,
    },
  });
  }

  const index = { run: RUN, started: stamp, archetypes: {} };

  for (const [name, arch] of Object.entries(archetypes)) {
    console.log(`\n=== ${name} (${arch.character.id}) ===`);
    const days = [];
    let n = 1;
    for (const pre of arch.pre) {
      const t = await runDay({
        day: pre(n), character: arch.character,
        startState: arch.startState, label: `precondition-${n}`,
      });
      console.log(`  day ${n}: scenes=${t.scenes.length} mood=${JSON.stringify(t.mind_after?.mood)?.slice(0, 120)}`);
      days.push(t);
      n += 1;
    }
    const golden = await runDay({
      day: goldenDay(n), character: arch.character,
      startState: arch.startState, label: 'golden',
    });
    console.log(`  golden day: scenes=${golden.scenes.length} mood=${JSON.stringify(golden.mind_after?.mood)?.slice(0, 120)}`);
    days.push(golden);

    writeFileSync(join(OUT_DIR, `${name}.json`), JSON.stringify({
      archetype: name, character: arch.character, startState: arch.startState, days,
    }, null, 2));

    // A readable compilation: mood trajectory then each day's chapter.
    const md = [
      `# Golden journey — ${name} (run ${RUN})`,
      '',
      `Character: \`${arch.character.id}\` — preconditioned startState: \`${JSON.stringify(arch.startState)}\``,
      '',
      '## Mood trajectory',
      ...days.map((t) => `- day ${t.day_number} (${t.label}): before \`${JSON.stringify(t.mind_before?.mood ?? null)}\` → after \`${JSON.stringify(t.mind_after?.mood ?? null)}\``),
      '',
      ...days.flatMap((t) => [
        `## Day ${t.day_number} — ${t.label} (${t.date})`,
        '',
        '### What the engine resolved',
        '```json', JSON.stringify(t.engine, null, 2), '```',
        '',
        '### What the narrator wrote',
        t.chapter || '_(no prose captured)_',
        '',
      ]),
    ].join('\n');
    writeFileSync(join(OUT_DIR, `${name}.md`), md);
    index.archetypes[name] = { character_id: arch.character.id, files: [`${name}.json`, `${name}.md`] };
  }

  writeFileSync(join(OUT_DIR, 'index.json'), JSON.stringify(index, null, 2));
  console.log(`\ntranscripts in ${OUT_DIR}`);
  await pool.end();
}

main().catch(async (err) => {
  console.error(err);
  await pool.end();
  process.exit(1);
});
