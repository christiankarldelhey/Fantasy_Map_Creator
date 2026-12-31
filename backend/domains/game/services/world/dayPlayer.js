// ============================================================================
// The day player (ADR-0023) — the day lived scene by scene
// ----------------------------------------------------------------------------
// The day is generated whole — geography, weather, encounters are facts of
// the world no choice can change. What the player chooses is how the forks
// play. This module is the machine that walks a generated day in order:
//
//   · scenes narrate one at a time, each perceived to the mind as it is
//     lived (Wave C — the episode is open from dawn to night)
//   · a scene that ends at a fork suspends: the player reads the danger
//     and chooses; the choice resolves, sediments, and the next scene
//     opens on the resolution
//   · everything not worth a choice — sole stances, single-option pools,
//     the land's voices — resolves itself in narrative order exactly as
//     the batch flow did, the mind weighing what it can
//   · the night closes the day: the heavy state resolution runs once
//     before the final scene (the hook the caller injects), the episode
//     closes, memory consolidates
//
// Events land in scene buckets the moment they appear: upfront events by
// their hour (the fork's moment belongs to the scene that builds to it —
// right-closed), outcome events to the scene that opens after their fork,
// the epilogue (meals, the night itself) to the final scene. Narration
// reads the bucket; perception happens once per event, whenever it came.
//
// v1 simplifications (flagged, not hidden):
//   · the midday meal is not projected — meals sediment with the epilogue
//     so memory keeps them, but only the evening table reaches the prose
//   · feasibility can thin a fork at runtime (skill floors, coins); the
//     cut itself is structural and never moves
// ============================================================================

import {
  openEpisode,
  narrateScene,
  perceive as mindPerceive,
  choose as mindChoose,
  closeEpisode as mindCloseEpisode,
  climateEvents,
  climateStateEvents,
  terrainEvents,
  groundEvents,
  encounterEvents,
  placeEvents,
  regionEvents,
  waterEvents,
  mealEvents,
  restEvent,
  ambienceEvents,
  toOpenPayload,
} from '../../adapters/storyClient.js';
import { segmentDay } from './sceneSegments.js';
import {
  ambientPools,
  contactPools,
  overnightPool,
  placePools,
  placeOfferPools,
  fetchInteractions,
  isFeasible,
  successProbability,
  outcomeEvent,
  situationEvent,
  projectCondition,
  applyConditionDeltas,
  sharedEffects,
  tagVariantFilter,
} from './interactionEngine.js';
import {
  eligible as happeningEligible,
  selectHappening,
  happeningTagSet,
  stayTagsForRegion,
  loadFiredHappenings,
  loadFiredOffers,
  loadRegionHistory,
  happeningCandidates,
} from './placeHappenings.js';
import { resolvePlaceVariantMaterials, resolveRegionVariantMaterials, resolveVariantMaterials } from './variantSelection.js';
import { rollSkillCheck } from '../character/skillCheck.js';

const GAME_ID = process.env.GAME_ID || 'middle_earth';

// The same hour a phase means everywhere in the resolution machinery.
const PHASE_HOUR = { morning: 9, afternoon: 15, night: 21 };

function eventHour(event) {
  const hour = event?.when?.hour;
  if (Number.isFinite(hour)) return hour;
  return PHASE_HOUR[event?.when?.phase] ?? 12;
}

function poolKey(pool_) {
  if (pool_.kind === 'place') return `place:${pool_.location.id}`;
  return `${pool_.kind}:${pool_.situation_id}`;
}

function buildPools(day) {
  return [...ambientPools(day), ...contactPools(day), ...placePools(day), ...placeOfferPools(day), overnightPool(day)]
    .filter(Boolean)
    .sort((a, b) => a.hour - b.hour);
}

// ---------------------------------------------------------------------------
// The upfront events — the day's fabric, everything resolution-independent
// ----------------------------------------------------------------------------
// Climate, land, places, water and the encounter setups: the world as it
// is, no choice involved. Each carries a stable id so perception never
// double-sediments and the narrator's scene slicing never depends on
// positions. Encounter events key off their index — the re-send after a
// choice supersedes the same id with the outcome in it.
function upfrontEvents(day, { previousDay = null, recentDayClimates = [] } = {}) {
  const events = [
    ...climateEvents(day),
    ...climateStateEvents(day, recentDayClimates),
    ...terrainEvents(day),
    ...groundEvents(day),
    ...encounterEvents(day),
    ...placeEvents(day),
    ...regionEvents(day, previousDay),
    ...waterEvents(day),
    // The forks themselves are facts of the day: the world presents its
    // demands regardless of what the traveller answers. The situation
    // event ends the scene that builds to it; the outcome is another
    // event, after the break — the choosing itself is never narrated.
    // Happenings are no fork: nothing in them demands an answer, so no
    // arising event is minted at dawn — the place simply happens when
    // its moment comes, and the outcome is the only event it owns.
    ...buildPools(day).filter((p) => p.kind !== 'place').map((p) => situationEvent(day, p)),
  ];
  let n = 0;
  return events.map((e) => {
    let id = `d${day.day_number}:ev${n++}`;
    if (e.type === 'encounter') {
      const idx = (day.encounters || []).findIndex(
        (cand) => (cand.entity?.name ?? cand.entity) === (e.data?.entity_name ?? e.data?.entity)
          && cand.interaction?.form === e.data?.form
      );
      id = `d${day.day_number}:enc${idx >= 0 ? idx : n}`;
    }
    return { ...e, id };
  });
}

// The scene index an hour belongs to: the first scene whose endHour
// reaches it — the fork's moment closes the scene that builds to it.
// `notBefore` clamps forward: an event can never join a scene already
// narrated — what appears late is lived where the day stands now.
function sceneIndexForHour(scenes, hour, notBefore = 0) {
  for (const scene of scenes) {
    if (scene.endHour == null || hour <= scene.endHour) {
      return Math.max(scene.index, notBefore);
    }
  }
  return scenes[scenes.length - 1].index;
}

// ---------------------------------------------------------------------------
// Pool resolution — one situation at a time, in narrative order
// ----------------------------------------------------------------------------

// The world's part of a contact pool: sole stances apply outright, the
// shared gift lands whatever the fork becomes. Runs once per pool — the
// player keys it resolved before the fork itself pauses. The tagSet of
// the moment gates variants first (ADR-0024): how the meeting goes when
// the traveller is already afraid is a different row, not a choice.
async function applyWorldPart(day, pool_, projected, tagSet = null) {
  const events = [];
  let rows = await fetchInteractions(pool_.parent);
  if (pool_.rowFilter) rows = rows.filter(pool_.rowFilter);
  if (pool_.kind === 'contact') {
    rows = tagVariantFilter(rows, tagSet);
    const sole = rows.filter((r) => r.id.endsWith(':sole'));
    const optionRows = rows.filter((r) => !r.id.endsWith(':sole'));
    for (const r of sole) {
      const outcome = r.outcomes?.success ?? {};
      pool_.apply(day, outcome, r);
      applyConditionDeltas(projected, outcome.effects);
      if ((outcome.effects || []).length) pool_.encounter.interaction.given = true;
      const dc = pool_.encounter?.interaction?.dialogue_content;
      if (dc && outcome.text?.en) dc.traveller_stance = outcome.text.en;
      events.push(outcomeEvent(day, pool_, r, 'success', outcome, projected));
    }
    const shared = sharedEffects(optionRows);
    if (shared.length) {
      pool_.apply(day, { effects: shared }, optionRows[0]);
      applyConditionDeltas(projected, shared);
      pool_.encounter.interaction.given = true;
    }
    return { rows: optionRows, events };
  }
  return { rows, events };
}

// The roll and the landing: apply the chosen interaction's outcome to the
// day, stamp the pick for the narrator, mint the outcome event.
function resolveInteraction(day, pool_, interaction, projected, rng) {
  let outcomeKey = 'success';
  let check = null;
  const ctx = {
    skills: projected,
    energy: projected.energy ?? 100,
    shadow: projected.shadow ?? 0,
  };
  if (interaction.skill?.difficulty != null) {
    check = rollSkillCheck({
      skill: ctx.skills[`skill_${interaction.skill.name}`] ?? 0,
      difficulty: interaction.skill.difficulty,
      skillName: interaction.skill.name,
      energy: ctx.energy,
      shadow: ctx.shadow,
      rng,
    });
    outcomeKey = check.success && interaction.outcomes?.success
      ? 'success'
      : (interaction.outcomes?.failure ? 'failure' : 'success');
  }
  const outcome = interaction.outcomes?.[outcomeKey] ?? {};
  pool_.apply(day, outcome, interaction);

  if (pool_.encounter) {
    pool_.encounter.interaction.resolved_choice = {
      interaction_id: interaction.id, act: interaction.act,
      text: outcome.text?.en ?? null,
      changed: (outcome.effects || []).length > 0,
    };
    const dc = pool_.encounter.interaction.dialogue_content;
    if (dc && outcome.text?.en) dc.traveller_stance = outcome.text.en;
  }
  applyConditionDeltas(projected, outcome?.effects);
  // Ambient voices reach the episode as ambience events built off
  // day.ambient — minting a second interaction event would sediment
  // them twice.
  const events = pool_.kind !== 'ambient'
    ? [outcomeEvent(day, pool_, interaction, outcomeKey, outcome, projected)]
    : [];
  return { outcomeKey, outcome, events, check };
}

// The ambient texture that resolution just stamped into day.ambient,
// as events — the land's voice joins the scene that is being lived.
function newAmbienceEvents(state) {
  const count = state.ambientEventsCount ?? 0;
  const fresh = (state.day.ambient || []).slice(count);
  if (!fresh.length) return [];
  state.ambientEventsCount = (state.day.ambient || []).length;
  const events = ambienceEvents({ ...state.day, ambient: fresh });
  return events.map((e, i) => ({
    ...e,
    id: `d${state.day.day_number}:amb${count + i}`,
  }));
}

// ---------------------------------------------------------------------------
// The mind wire — every call guarded: the mind never blocks the game
// ----------------------------------------------------------------------------

// Returns whether the mind actually took the events, plus the running
// mood the response carries (ADR-0024): the wheel word as the episode
// stands after these events landed — the read the happening gate uses.
// A failure must never be silent about what landed: callers mark the
// log perceived only on ok, so what the mind missed is re-sent with
// the next batch — the alternative (lived once: a day whose events
// 500ed away marked 'perceived' anyway) narrates from an empty
// skeleton and the chapter hallucinates the world whole.
async function perceiveSafe(characterId, events, projected) {
  if (!characterId || !events.length) return { ok: true, mood: null };
  try {
    const res = await mindPerceive(characterId, { events, character: projected });
    return { ok: true, mood: res?.mood ?? null };
  } catch (err) {
    console.warn('[mind] perceive failed (will retry):', err.message);
    return { ok: false, mood: null };
  }
}

// ---------------------------------------------------------------------------
// The machine
// ----------------------------------------------------------------------------

function initialState({
  day, segmentation, episodeId, characterId, startState, tripId = null,
}) {
  return {
    version: 1,
    episodeId,
    day,
    segmentation,
    characterId,
    tripId,
    // The wheel word as the episode stands — refreshed on every
    // perceive; the read the happening gate uses (ADR-0024).
    moodWord: null,
    firedHappenings: null,
    stayTagCache: null,
    // Every event the day has produced so far, each in exactly one scene
    // bucket: { id, event, sceneIndex, perceived }.
    eventLog: [],
    resolvedPoolKeys: [],
    worldPartKeys: [],
    projected: projectCondition(startState),
    sceneCursor: 0,
    scenes: [],
    decisions: [],
    continuation: '',
    pendingFork: null,
    ambientEventsCount: 0,
    heavyReady: false,
    ceded: false,
    status: 'playing',
  };
}

function logEvent(state, event, sceneIndex) {
  state.eventLog.push({
    id: event.id, event, sceneIndex, perceived: false,
  });
}

// Bucket the upfront events by their hour — once, at dawn.
function bucketUpfrontEvents(state, events) {
  for (const event of events) {
    logEvent(state, event, sceneIndexForHour(state.segmentation.scenes, eventHour(event)));
  }
}

// Conditional faces are selected at the moment the scene is lived, not at
// dawn: the body projection and the running mood both count. The rebuilt
// event keeps the same id; only the narrator materials change.
function refreshVariantMaterials(state, events) {
  const day = state.day;
  for (const event of events || []) {
    if (event?.data?.subtype === 'terrain' && Array.isArray(event.data.biomes)) {
      const rows = day.terrain_variant_rows || [];
      const regionNames = (day.regions || []).map((r) => r?.name || r).filter(Boolean);
      const preferredRegion = event.where?.region || regionNames[0] || null;
      const row = event.data.biomes
        .flatMap((category) => rows.filter((r) => r.category === category))
        .find((r) => r.region_name === preferredRegion)
        || event.data.biomes
          .flatMap((category) => rows.filter((r) => r.category === category))
          .find((r) => regionNames.includes(r.region_name));
      if (row) {
        const region = (day.regions || []).find((r) => r?.name === row.region_name);
        const resolved = resolveVariantMaterials({
          variants: row.variants,
          hourFloat: event.when?.hour ?? null,
          passageTags: region?.passage_tags || [],
          day,
          state: state.projected,
          moodWord: state.moodWord,
        });
        if (resolved?.materials) {
          ((day.terrain_variant_materials ||= {})[row.region_name] ||= {})[row.category] = resolved.materials;
          event.data = {
            ...(event.data || {}),
            variant_materials: resolved.materials,
          };
        } else if (event.data) {
          delete event.data.variant_materials;
        }
      }
      continue;
    }

    if (event?.data?.subtype === 'region') {
      const region = (day.regions || []).find((r) => r?.name === event.data.name);
      if (!region || !Array.isArray(region.variants)) continue;
      const resolved = resolveRegionVariantMaterials(region, {
        day,
        state: state.projected,
        moodWord: state.moodWord,
      });
      region.moment_tags = resolved?.momentTags ?? region.moment_tags ?? [];
      region.mood_word = state.moodWord ?? null;
      region.variant_materials = resolved?.materials ?? null;
      event.data = {
        ...(event.data || {}),
        variant_materials: region.variant_materials,
      };
      if (!region.variant_materials) delete event.data.variant_materials;
      continue;
    }

    if (event?.data?.subtype !== 'place') continue;
    const loc = (day.locations || []).find((l) => (
      l.id != null && l.id === event.data.location_id
    ) || l.name === event.data.name);
    if (!loc || !Array.isArray(loc.presence_variants)) continue;
    if (loc.sighted && !loc.visited && !loc.entered) continue;

    const resolved = resolvePlaceVariantMaterials(loc, {
      day,
      state: state.projected,
      moodWord: state.moodWord,
    });
    loc.moment_tags = resolved?.momentTags ?? loc.moment_tags ?? [];
    loc.mood_word = state.moodWord ?? null;
    loc.variant_materials = resolved?.materials ?? null;
    const rebuilt = placeEvents({ ...day, locations: [loc] })[0];
    const materials = rebuilt?.data?.variant_materials ?? null;
    event.data = {
      ...(event.data || {}),
      variant_materials: materials,
    };
    if (!materials) delete event.data.variant_materials;
  }
}

// Resolve every pool due by the scene's end that is not a player fork,
// in hour order. A standing player fork pauses the machine mid-walk —
// the pools past it wait for the choice they depend on.
async function resolveDuePools(state, scene, { rng }) {
  const day = state.day;
  const pools = buildPools(day);
  for (const pool_ of pools) {
    const key = poolKey(pool_);
    if (state.resolvedPoolKeys.includes(key)) continue;
    if (scene.endHour != null && pool_.hour > scene.endHour) continue;

    // The place's happening chooses its own situation at the last
    // moment — the tag set of NOW, not of dawn — and never forks.
    if (pool_.kind === 'place') {
      await resolvePlacePool(state, pool_, scene, rng);
      continue;
    }

    // The tag set of the moment — recomputed per pool because the
    // body projection moves as outcomes land within the scene. Only
    // encounters gate rows on it today.
    const momentTags = pool_.kind === 'contact'
      ? happeningTagSet({
        day, projected: state.projected, moodWord: state.moodWord, regionStayTags: [],
      })
      : null;

    // The world's part lands first — even a player fork stands on what
    // the stance already gave. Once per pool.
    let rows;
    if (!state.worldPartKeys.includes(key)) {
      const world = await applyWorldPart(day, pool_, state.projected, momentTags);
      rows = world.rows;
      for (const e of world.events) {
        if (e?.id) logEvent(state, e, sceneIndexForHour(state.segmentation.scenes, eventHour(e)));
      }
      state.worldPartKeys.push(key);
    } else {
      rows = await fetchInteractions(pool_.parent);
      if (pool_.rowFilter) rows = rows.filter(pool_.rowFilter);
      if (pool_.kind === 'contact') {
        rows = tagVariantFilter(rows, momentTags).filter((r) => !r.id.endsWith(':sole'));
      }
    }

    const fork = state.segmentation.forks.find(
      (f) => f.situationId === pool_.situation_id
    );
    const ctx = {
      skills: state.projected,
      coins: state.projected.coins ?? 0,
      energy: state.projected.energy ?? 100,
      shadow: state.projected.shadow ?? 0,
    };
    const feasible = pool_.feasible
      ? pool_.feasible(rows, ctx)
      : rows.filter((r) => isFeasible(r, ctx));

    if (fork && feasible.length > 1) {
      // The fork stands: the machine pauses here, the pool unresolved.
      state.pendingFork = {
        forkIndex: fork.forkIndex,
        situationId: pool_.situation_id,
        encounterIndex: fork.encounterIndex,
        options: feasible.map((r) => ({
          interactionId: r.id,
          act: r.act ?? null,
          // Same fallback as the segmentation: the seeds carry the
          // readable text in the id suffix when the label column is null.
          label: r.label ?? r.id?.split(':').pop() ?? null,
          skill: r.skill?.name ?? r.skill ?? null,
        })),
      };
      return { paused: true };
    }

    // No fork worth the name: empty feasibility never happened, a single
    // option is inevitable, and the land draws at random what it must.
    if (!feasible.length) {
      state.resolvedPoolKeys.push(key);
      continue;
    }
    const interaction = await pickForMind(state, pool_, feasible, ctx, rng);
    const resolved = resolveInteraction(day, pool_, interaction, state.projected, rng);
    recordResolution(state, pool_, interaction, resolved, 'mind', scene);
    if (pool_.kind === 'place_offer') pool_.location.fired_offer = pool_.situation_id;
    state.resolvedPoolKeys.push(key);
  }
  return { paused: false };
}

// The happening's resolution (ADR-0024): the engine reads the moment —
// the body as the road has left it, the running mood at exact + group
// level, the stay in the place's region — picks the most specific
// eligible happening, and resolves its sole interaction. No list of
// possibilities ever leaves this function: the narrator is told what
// happened, never what could have. A place fires at most once per
// trip; the firing is marked on the location entry the session
// persists, so the scan of prior days enforces the rule across the
// whole journey.
async function resolvePlacePool(state, pool_, scene, rng) {
  const day = state.day;
  const key = poolKey(pool_);
  const silence = () => { state.resolvedPoolKeys.push(key); };

  if (!state.firedHappenings) {
    try {
      state.firedHappenings = await loadFiredHappenings(state.tripId, day.day_number);
    } catch (err) {
      console.warn('[happenings] fired-scan failed (fail-open, this day still applies):', err.message);
      state.firedHappenings = new Set();
    }
  }
  if (state.firedHappenings.has(pool_.location.id) || pool_.location.fired_happening) {
    silence();
    return;
  }

  if (!state.stayTagCache) state.stayTagCache = {};
  const rid = pool_.location.region_id ?? 'none';
  if (!(rid in state.stayTagCache)) {
    let tags = [];
    try {
      const history = await loadRegionHistory(state.tripId, day.day_number);
      tags = stayTagsForRegion(history, { id: pool_.location.region_id, name: pool_.location.region });
    } catch (err) {
      console.warn('[happenings] region history failed (stay tags empty):', err.message);
    }
    state.stayTagCache[rid] = tags;
  }

  const tagSet = happeningTagSet({
    day,
    projected: state.projected,
    moodWord: state.moodWord,
    regionStayTags: state.stayTagCache[rid],
  });
  const candidates = happeningCandidates(pool_.location, tagSet);
  const picked = selectHappening(candidates, { moodWord: state.moodWord, rng });
  if (!picked) { silence(); return; }

  let rows = await fetchInteractions(pool_.parent);
  rows = rows.filter((r) => r.payload?.situation === picked.id && r.id.endsWith(':sole'));
  if (!rows.length) {
    // A gate without its authored outcome is thin content, not an
    // error — the place stays silent rather than inventing.
    silence();
    return;
  }

  pool_.situation_id = picked.id;
  const resolved = resolveInteraction(day, pool_, rows[0], state.projected, rng);
  pool_.location.fired_happening = picked.id;
  state.firedHappenings.add(pool_.location.id);
  recordResolution(state, pool_, rows[0], resolved, 'engine', scene);
  state.resolvedPoolKeys.push(key);
}

async function pickForMind(state, pool_, feasible, ctx, rng) {
  let interaction = pool_.fallbackRng
    ? feasible[Math.floor(rng() * feasible.length)]
    : feasible[0];
  if (state.characterId && feasible.length > 1) {
    try {
      const res = await mindChoose(state.characterId, {
        choices: [{
          situation_id: pool_.situation_id,
          subject: pool_.subject,
          options: feasible.map((r) => ({
            interaction_id: r.id,
            act: r.act,
            need_tags: r.need_tags,
            p_success: successProbability(r, ctx),
          })),
        }],
      });
      const pickId = res?.choices?.[0]?.interaction_id;
      interaction = feasible.find((r) => r.id === pickId) ?? feasible[0];
    } catch (err) {
      console.warn('[mind] choose failed (non-fatal):', err.message);
    }
  }
  return interaction;
}

// A resolution landed: its outcome events and any ambient texture join
// their scene buckets. Outcome events belong to the scene being played
// (auto-resolution) or the one that opens next (a player's fork — the
// caller passes the post-fork scene).
function recordResolution(state, pool_, interaction, resolved, by, scene) {
  state.decisions.push({
    situationId: pool_.situation_id,
    interactionId: interaction.id,
    act: interaction.act,
    outcome: resolved.outcomeKey,
    by,
  });
  for (const e of resolved.events) {
    if (e?.id) logEvent(state, e, scene.index);
  }
  for (const e of newAmbienceEvents(state)) {
    logEvent(state, e, sceneIndexForHour(
      state.segmentation.scenes, eventHour(e), state.sceneCursor));
  }
}

// Narrate the scene at the cursor: resolve what's due, perceive what the
// scene lives, ask the mind for the prose. The hook before the final
// scene is the caller's heavy resolution — meals, the night, the body's
// accounting — so the close of the day narrates what actually happened.
async function playScene(state, { language, rng, onBeforeFinalScene }) {
  const scene = state.segmentation.scenes[state.sceneCursor];
  if (!scene) return state;

  if (scene.isLast && !state.heavyReady && onBeforeFinalScene) {
    await onBeforeFinalScene(state);
    state.heavyReady = true;
  }

  const due = await resolveDuePools(state, scene, { rng });

  // Everything due by this scene and not yet taken by the mind rides —
  // including what an earlier failed batch missed, so a transient 500
  // costs a scene, not the day. Ids make the re-send count once.
  const bucket = state.eventLog.filter((e) => e.sceneIndex === scene.index);
  const fresh = state.eventLog
    .filter((e) => e.sceneIndex <= scene.index && !e.perceived)
    .map((e) => e.event);
  refreshVariantMaterials(state, fresh);
  const perceived = await perceiveSafe(
    state.characterId, fresh, state.projected);
  if (perceived.ok) {
    for (const e of state.eventLog) {
      if (e.sceneIndex <= scene.index) e.perceived = true;
    }
  }
  // The mood of the moment, as the episode stands after this scene's
  // events — the gate the next happening fires against.
  if (perceived.mood?.dominant) state.moodWord = perceived.mood.dominant;

  const opensWithId = scene.index > 0 && state.lastForkEncounterEventId
    && state.lastForkSceneIndex === scene.index - 1
    ? state.lastForkEncounterEventId
    : undefined;

  let sceneText = '';
  let timeRegister = '';
  let scenePrompt = null;
  if (state.episodeId) {
    try {
      const narrated = await narrateScene(state.episodeId, {
        event_ids: bucket.map((e) => e.id),
        is_first: scene.isFirst,
        is_last: scene.isLast,
        ends_at_fork: scene.endsAtFork != null && due.paused,
        opens_with_event_id: opensWithId,
        continuation: state.continuation || undefined,
        language,
        // The Fate the heavy resolution settled at nightfall — only the
        // final scene knows it (#223).
        fate: scene.isLast ? state.fate : undefined,
      });
      sceneText = narrated.scene_text ?? '';
      timeRegister = narrated.time_register ?? '';
      scenePrompt = narrated.prompt ?? null;
      state.continuation = narrated.narrative_so_far ?? state.continuation;
    } catch (err) {
      // The scene either narrates or the day stops. Pushing an empty
      // scene and walking on wrote chapters with silent holes in them —
      // worse than no chapter, because nothing looked broken. The state
      // is persisted as it stands: the events minted, the cursor unmoved,
      // the error legible — a retry re-attempts this same scene.
      state.status = 'error';
      state.error = `narrate-scene failed: ${err.message}`;
      console.error('[mind] day halted — narrate-scene failed:', err.message);
      return state;
    }
  }

  state.scenes.push({
    index: scene.index,
    prose: sceneText,
    timeRegister,
    eventIds: bucket.map((e) => e.id),
    endsAtFork: scene.endsAtFork != null && due.paused,
    // The fork this scene opens on, when it does — the redo re-narrates
    // with the same resolution framing (#224).
    opensWithEventId: opensWithId ?? null,
    prompt: scenePrompt,
  });

  // The scene is narrated — suspended or whole, the cursor moves past it.
  // The pause only stops the machine before the next scene plays.
  state.sceneCursor += 1;
  if (due.paused) {
    state.status = 'awaiting_choice';
    return state;
  }
  if (state.sceneCursor >= state.segmentation.scenes.length) {
    state.status = 'narrated';
  }
  return state;
}

// Play forward until a fork pauses the machine or the day is narrated whole.
async function playForward(state, opts) {
  while (state.status === 'playing') {
    await playScene(state, opts);
    if (state.status !== 'playing') break;
  }
  return state;
}

// ---------------------------------------------------------------------------
// The public machine
// ----------------------------------------------------------------------------

/**
 * Open the day: segment it, open the episode, bucket the day's fabric,
 * and play forward to the first fork or the night's end.
 * `onBeforeFinalScene(state)` is the caller's heavy-resolution hook —
 * it runs once before the final scene narrates.
 */
export async function startDay({
  day, trip, character, language = 'english', startState = {}, rng = Math.random,
  characterId = null, previousDay = null, recentDayClimates = [],
  onBeforeFinalScene = null,
}) {
  // Offers already taken this trip stay taken: the scan annotates the
  // day's locations before the cut, so a resolved offer never forks again.
  if (trip?.id) {
    try {
      const firedOffers = await loadFiredOffers(trip.id, day.day_number);
      for (const l of day.locations || []) {
        if (firedOffers.has(l.id)) l.fired_offer = l.fired_offer || 'prior';
      }
    } catch (err) {
      console.warn('[offers] fired-scan failed (fail-open):', err.message);
    }
  }
  const segmentation = await segmentDay(day);

  // The episode opens at dawn with the frame alone — everything the day
  // holds arrives as it is lived, scene by scene (ADR-0023).
  let episodeId = null;
  const openBody = toOpenPayload({
    gameId: GAME_ID,
    day,
    trip,
    character,
    language,
    characterState: null,
    equipmentState: null,
    fate: null,
    previousDay,
    recentDayClimates,
  });
  openBody.events = [];
  let mindOpenWire = null;
  try {
    const wire = await openEpisode(openBody);
    episodeId = wire.response.episode_id;
    mindOpenWire = wire;
  } catch (err) {
    console.warn('[mind] episode open failed (non-fatal):', err.message);
    mindOpenWire = {
      status: 'failed', reason: 'open_failed', detail: err.message,
    };
  }

  const state = initialState({
    day, segmentation, episodeId, characterId, startState,
    tripId: trip?.id ?? null,
  });
  state.mindOpenWire = mindOpenWire;
  // The entering mood, reported by the open itself: the day's first
  // resolutions — a morning wolf, the first place — read the moment
  // before any perceive has landed. Yesterday's fear carries in.
  if (mindOpenWire?.response?.mood?.dominant) {
    state.moodWord = mindOpenWire.response.mood.dominant;
  }
  bucketUpfrontEvents(state, upfrontEvents(day, { previousDay, recentDayClimates }));

  await playForward(state, { language, rng, onBeforeFinalScene });
  return state;
}

/**
 * The player chose: resolve the fork with their pick, sediment the
 * outcome, and play forward to the next fork or the night's end.
 */
export async function chooseAtFork(state, interactionId, opts) {
  const { language = 'english', rng = Math.random, onBeforeFinalScene = null } = opts ?? {};
  if (state.status !== 'awaiting_choice' || !state.pendingFork) {
    throw new Error('day is not awaiting a choice');
  }
  const pending = state.pendingFork;
  if (!pending.options.some((o) => o.interactionId === interactionId)) {
    throw new Error('interaction is not an option of this fork');
  }
  const day = state.day;
  const pool_ = buildPools(day).find((p) => p.situation_id === pending.situationId);
  if (!pool_) throw new Error('fork pool not found');

  let rows = await fetchInteractions(pool_.parent);
  if (pool_.rowFilter) rows = rows.filter(pool_.rowFilter);
  const interaction = rows.find((r) => r.id === interactionId);
  if (!interaction) throw new Error('interaction row not found');

  const resolved = resolveInteraction(day, pool_, interaction, state.projected, rng);
  state.decisions.push({
    situationId: pool_.situation_id,
    interactionId: interaction.id,
    act: interaction.act,
    outcome: resolved.outcomeKey,
    by: 'player',
  });
  if (pool_.kind === 'place_offer') pool_.location.fired_offer = pool_.situation_id;
  state.resolvedPoolKeys.push(poolKey(pool_));
  state.pendingFork = null;
  state.status = 'playing';

  // The outcome belongs to the scene that opens next — the resolution is
  // what that scene opens on. The current scene already closed suspended.
  const nextScene = state.segmentation.scenes[state.sceneCursor];
  for (const e of resolved.events) {
    if (e?.id) logEvent(state, e, nextScene ? nextScene.index : state.sceneCursor);
  }
  for (const e of newAmbienceEvents(state)) {
    logEvent(state, e, nextScene ? nextScene.index : state.sceneCursor);
  }

  // The encounter event supersedes its unresolved self — same stable id,
  // the outcome in it now, so the next scene opens on the full contract.
  // The log entry takes the rebuilt shape too: if this send fails, the
  // next scene's batch re-sends the resolved contract, not the stale one.
  if (pool_.encounter) {
    const rebuilt = rebuildEncounterEvent(state, pool_.encounter);
    if (rebuilt) {
      state.lastForkEncounterEventId = rebuilt.id;
      state.lastForkSceneIndex = state.sceneCursor - 1;
      const entry = state.eventLog.find((e) => e.id === rebuilt.id);
      if (entry) {
        entry.event = rebuilt;
        // The unresolved self may already be sedimented — the supersede
        // has to land too, so the entry goes back to owing until it does.
        entry.perceived = false;
      }
      const rebuiltOk = await perceiveSafe(
        state.characterId, [rebuilt], state.projected);
      if (rebuiltOk && entry) entry.perceived = true;
    }
  }
  // The outcome events sediment now — the next scene's prose opens on
  // what the choice cost. What fails stays un-perceived and rides again
  // with the next scene's batch.
  const fresh = resolved.events.filter((e) => e?.id);
  const outcomesOk = await perceiveSafe(
    state.characterId, fresh, state.projected);
  if (outcomesOk) {
    for (const e of state.eventLog) {
      if (fresh.some((f) => f.id === e.id)) e.perceived = true;
    }
  }

  await playForward(state, { language, rng, onBeforeFinalScene });
  return state;
}

// The encounter event as it stands NOW — post-resolution, outcome and
// stance in it. Same stable id: the episode supersedes, never duplicates.
function rebuildEncounterEvent(state, encounter) {
  const idx = (state.day.encounters || []).indexOf(encounter);
  const built = encounterEvents({ ...state.day, encounters: [encounter] });
  const event = built[0];
  if (!event) return null;
  return { ...event, id: `d${state.day.day_number}:enc${idx >= 0 ? idx : 0}` };
}

/**
 * Let the day run: the mind retakes the wheel. Every fork still standing
 * is chosen the batch way — mind-weighted, first-feasible fallback.
 */
export async function cedeDay(state, opts) {
  state.ceded = true;
  let guard = 0;
  while (state.status === 'awaiting_choice' && state.pendingFork && guard++ < 20) {
    const pending = state.pendingFork;
    const pool_ = buildPools(state.day).find((p) => p.situation_id === pending.situationId);
    let rows = await fetchInteractions(pool_.parent);
    if (pool_.rowFilter) rows = rows.filter(pool_.rowFilter);
    const ctx = {
      skills: state.projected,
      coins: state.projected.coins ?? 0,
    };
    const feasible = rows.filter((r) => isFeasible(r, ctx));
    if (!feasible.length) {
      state.pendingFork = null;
      state.status = 'playing';
      await playForward(state, opts ?? {});
      continue;
    }
    const pick = await pickForMind(state, pool_, feasible, ctx, opts?.rng ?? Math.random);
    await chooseAtFork(state, pick.id, opts);
  }
  return state;
}

/**
 * The final events — meals, the night itself — bucketed into the last
 * scene after the heavy resolution. The caller runs this inside its
 * onBeforeFinalScene hook, once the day object carries what the night
 * actually was.
 */
export function bucketEpilogue(state) {
  const day = state.day;
  const lastScene = state.segmentation.scenes[state.segmentation.scenes.length - 1];
  const epilogue = [
    ...mealEvents(day),
    ...(restEvent(day) ? [restEvent(day)] : []),
  ];
  let n = 0;
  for (const e of epilogue) {
    if (!e || typeof e !== 'object') continue;
    logEvent(state, { ...e, id: `d${day.day_number}:epi${n++}` }, lastScene.index);
  }
  return state;
}

/**
 * Close the episode — memory consolidates from everything the day
 * sedimented, scene by scene.
 */
export async function closeDay(state, outcome = null) {
  if (!state.episodeId) return null;
  try {
    return await mindCloseEpisode(state.episodeId, { outcome: outcome ?? {} });
  } catch (err) {
    console.warn('[mind] close failed (non-fatal):', err.message);
    return null;
  }
}
