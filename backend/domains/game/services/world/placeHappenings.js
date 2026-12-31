// ============================================================================
// Place happenings (ADR-0024) — the tag-gated, once-per-trip event of a place
// ----------------------------------------------------------------------------
// A place carries a finite set of authored happenings (situations on its
// ficha). When the traveller is IN the place — entered or visited, never
// merely sighted — the engine evaluates the gates against the tag set of
// the moment: season, weather, ground, the body as it stands NOW (not at
// dawn), and the running mood at exact + group level. The most specific
// eligible happening fires; exactness outranks grouping; the mandatory
// default (no mood gate) is the floor the set never drops below.
//
// A place fires at most once per trip: the happening is the distinctive
// thing, and a distinctive thing repeated becomes a fixture — the exact
// failure the design exists to prevent. The firing is marked on the day's
// location entry, which the session persists, so the scan of prior days
// enforces the rule across the whole journey.
// ============================================================================

import pool from '../../../../db.js';
import { dayWideTags, regionStay, stayTags } from './ambientVoice.js';
import { moodTags } from './moodTags.js';

// The two kinds of situation a place carries, explicitly declared.
// A happening (`happening: true`) happens TO the traveller and resolves
// its `:sole` interaction without a choice; an offer (`offer: true`) is
// a decision the day cuts at — the player chooses at the fork. Legacy
// offer-shaped situations carry neither flag and stay inert: a region
// opts its offers in one curation pass at a time, the same migration
// doctrine as the conditional variants.
export function happeningSituations(situations) {
  return (situations || []).filter((s) => s.happening === true);
}

export function offerSituations(situations) {
  return (situations || []).filter((s) => s.offer === true);
}

/**
 * The happenings a location can fire against this tag set: only genuine
 * happenings compete — an offer in the list is a decision, not a thing
 * that happens, and letting it contest the slot would silence the place
 * the one time in two the rotation picks it.
 */
export function happeningCandidates(location, tagSet) {
  return happeningSituations(location?.happening_situations)
    .filter((s) => eligible(s, tagSet));
}

/** A happening is eligible when every gate is present and no veto is. */
export function eligible(situation, tagSet) {
  const tags = situation.tags || [];
  const notTags = situation.not_tags || [];
  return tags.every((t) => tagSet.has(t)) && !notTags.some((t) => tagSet.has(t));
}

/**
 * Choose the happening the moment produces, or null when nothing is
 * eligible (a set without a default can legitimately come up empty —
 * the silence is also the place's). Precedence: a gate on the exact
 * mood word outranks everything less precise; then the more gated
 * situation wins over the thinner; ties rotate by rng so two equal
 * readings of the same place do not always speak in the same order.
 */
export function selectHappening(situations, { moodWord = null, rng = Math.random } = {}) {
  if (!situations.length) return null;
  const exactTag = moodWord ? `mood:${moodWord}` : null;
  const ranked = situations.map((s) => ({
    situation: s,
    exact: exactTag && (s.tags || []).includes(exactTag) ? 1 : 0,
    gated: (s.tags || []).length,
  }));
  ranked.sort((a, b) => b.exact - a.exact || b.gated - a.gated);
  const top = ranked.filter(
    (r) => r.exact === ranked[0].exact && r.gated === ranked[0].gated,
  );
  return top[Math.floor(rng() * top.length)].situation;
}

/**
 * The tag set a happening fires against: the day-wide set recomputed
 * with the body as it stands at resolution (fatigue gathered on the
 * road counts), plus the place-region's stay tags, plus the running
 * mood at exact + group level. The mood is the only channel that did
 * not exist at dawn — everything else the day could have known then.
 */
export function happeningTagSet({
  day, projected = null, moodWord = null, regionStayTags = [],
}) {
  const crossedTypes = [
    ...(day.biomes || []).map((b) => b.type),
    ...(day.altitude || []),
  ];
  const wide = dayWideTags({
    dateISO: day.date,
    variantOrder: day.variant_order,
    crossedTypes,
    startState: projected,
  });
  const tags = new Set([...wide, ...regionStayTags]);
  for (const t of moodTags(moodWord)) tags.add(t);
  return tags;
}

/**
 * The stay tags of one region, from the trip's region history — the
 * same derivation the ambient voice uses, here for a single region.
 */
export function stayTagsForRegion(history, region) {
  if (!region?.id) return [];
  const stay = regionStay(history, (dayRegions) =>
    dayRegions.includes(region.id) || dayRegions.includes(region.name));
  return [...stayTags(stay)];
}

/**
 * The places this trip already fired, scanned from prior days'
 * persisted location entries: a Set of location ids. Today is
 * excluded — the caller passes the day being played.
 */
export async function loadFiredHappenings(tripId, beforeDayNumber) {
  if (!tripId) return new Set();
  const { rows } = await pool.query(
    `SELECT locations FROM trip_days
      WHERE trip_id = $1 AND day_number < $2
      ORDER BY day_number`,
    [tripId, beforeDayNumber],
  );
  const fired = new Set();
  for (const row of rows) {
    for (const loc of row.locations || []) {
      if (loc?.fired_happening) fired.add(loc.id);
    }
  }
  return fired;
}

/**
 * The offers this trip already resolved, scanned from prior days'
 * persisted location entries: a Set of location ids. An offer, like a
 * happening, is a once-per-trip thing — a decision remade at every
 * pass-through stops being a decision.
 */
export async function loadFiredOffers(tripId, beforeDayNumber) {
  if (!tripId) return new Set();
  const { rows } = await pool.query(
    `SELECT locations FROM trip_days
      WHERE trip_id = $1 AND day_number < $2
      ORDER BY day_number`,
    [tripId, beforeDayNumber],
  );
  const fired = new Set();
  for (const row of rows) {
    for (const loc of row.locations || []) {
      if (loc?.fired_offer) fired.add(loc.id);
    }
  }
  return fired;
}

/** The trip's prior days' region lists — same scan the ambient voice does. */
export async function loadRegionHistory(tripId, beforeDayNumber) {
  if (!tripId) return [];
  const { rows } = await pool.query(
    `SELECT regions FROM trip_days
      WHERE trip_id = $1 AND day_number < $2
      ORDER BY day_number`,
    [tripId, beforeDayNumber],
  );
  return rows.map((r) => (r.regions || []).map((x) => x?.id ?? x?.name).filter(Boolean));
}
