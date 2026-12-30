// ============================================================================
// Lane-aware Variant selection
// ----------------------------------------------------------------------------
// A Variant is a conditional alternative face of the same content. Selection
// is declarative: every positive tag must be present, no veto may be present,
// and the lane is derived from the closed tag families. At most one Variant
// wins per lane; the caller receives the winners as separate narrator
// materials, never as concatenated prose.
// ============================================================================

const LANE_BY_FAMILY = {
  season: 'world',
  weather: 'world',
  phase: 'world',
  ground: 'world',
  entry: 'passage',
  region_day: 'passage',
  entry_count: 'passage',
  days_since_exit: 'passage',
  context: 'passage',
  mood: 'inner',
  mind: 'inner',
  energy: 'inner',
  shadow: 'inner',
};

const LANES = ['world', 'passage', 'inner'];
const CUMULATIVE_FAMILIES = new Set(['region_day', 'entry_count', 'days_since_exit']);

function familyOf(tag) {
  return String(tag || '').split(':')[0];
}

function variantLanes(variant) {
  const lanes = new Set();
  for (const tag of [...(variant?.tags || []), ...(variant?.not_tags || [])]) {
    const lane = LANE_BY_FAMILY[familyOf(tag)];
    if (lane) lanes.add(lane);
  }
  return lanes;
}

function isBase(variant) {
  const ids = [variant?.id, variant?.key].flatMap((x) => (Array.isArray(x) ? x : [x]));
  return ids.includes('base');
}

function eligible(variant, tagSet) {
  return (variant.tags || []).every((tag) => tagSet.has(tag))
    && !(variant.not_tags || []).some((tag) => tagSet.has(tag));
}

function emptyLane() {
  return { winner: null, winnerTrace: null, eligible: [], discarded: [] };
}

function cumulativeScore(variant) {
  let max = 0;
  for (const tag of variant?.tags || []) {
    const [family, value] = String(tag).split(':');
    if (!CUMULATIVE_FAMILIES.has(family)) continue;
    const n = Number(value);
    if (Number.isFinite(n) && n > max) max = n;
  }
  return max;
}

export function selectVariants(variants = [], tagSetInput = new Set(), opts = {}) {
  const tagSet = tagSetInput instanceof Set ? tagSetInput : new Set(tagSetInput || []);
  const exactMood = opts.moodWord ? `mood:${opts.moodWord}` : null;
  const result = {
    base: null,
    world: emptyLane(),
    passage: emptyLane(),
    inner: emptyLane(),
    invalid: [],
  };

  for (const [index, variant] of (variants || []).entries()) {
    if (isBase(variant)) {
      if ((variant.tags || []).length || (variant.not_tags || []).length) {
        result.invalid.push({ variant, index, reason: 'base_with_tags' });
      } else if (!result.base) {
        result.base = variant;
      }
      continue;
    }

    if (!(variant.tags || []).length) {
      result.invalid.push({ variant, index, reason: 'missing_tags' });
      continue;
    }

    const lanes = variantLanes(variant);
    if (lanes.size !== 1) {
      result.invalid.push({ variant, index, reason: lanes.size > 1 ? 'cross_lane' : 'unknown_lane' });
      continue;
    }

    const lane = [...lanes][0];
    if (!eligible(variant, tagSet)) {
      result[lane].discarded.push({
        variant,
        index,
        reason: 'gate_missed',
        missingTags: (variant.tags || []).filter((tag) => !tagSet.has(tag)),
        vetoTags: (variant.not_tags || []).filter((tag) => tagSet.has(tag)),
      });
      continue;
    }

    result[lane].eligible.push({
      variant,
      index,
      matchedTags: (variant.tags || []).filter((tag) => tagSet.has(tag)),
    });
  }

  for (const lane of LANES) {
    const ranked = [...result[lane].eligible].sort((a, b) => {
      const exactA = exactMood && (a.variant.tags || []).includes(exactMood) ? 1 : 0;
      const exactB = exactMood && (b.variant.tags || []).includes(exactMood) ? 1 : 0;
      return cumulativeScore(b.variant) - cumulativeScore(a.variant)
        || (b.variant.tags || []).length - (a.variant.tags || []).length
        || exactB - exactA
        || a.index - b.index;
    });
    const winner = ranked[0] ?? null;
    result[lane].winner = winner?.variant ?? null;
    result[lane].winnerTrace = winner ? {
      index: winner.index,
      matchedTags: winner.matchedTags,
    } : null;
    for (const loser of ranked.slice(1)) {
      result[lane].discarded.push({
        variant: loser.variant,
        index: loser.index,
        reason: 'outranked',
        matchedTags: loser.matchedTags,
      });
    }
  }

  return result;
}

function localized(value, lang) {
  if (value == null) return null;
  if (typeof value === 'string') return value;
  if (Array.isArray(value)) return value;
  if (typeof value === 'object') return value[lang] ?? value.en ?? Object.values(value)[0] ?? null;
  return null;
}

function materialFor(variant, winnerTrace, lang) {
  if (!variant) return null;
  const ids = [variant.id, variant.key].flatMap((value) => (Array.isArray(value) ? value : [value])).filter(Boolean);
  const material = { id: ids[0] ?? null };
  const text = localized(variant.text, lang);
  if (text != null) material.text = text;
  if (variant.phrases) material.phrases = Array.isArray(variant.phrases) ? [...variant.phrases] : variant.phrases;
  if (winnerTrace?.matchedTags?.length) material.matchedTags = [...winnerTrace.matchedTags];
  return material;
}

export function materialiseVariantSelection(selection, { lang = 'en' } = {}) {
  return {
    base: materialFor(selection?.base, null, lang),
    world: materialFor(selection?.world?.winner, selection?.world?.winnerTrace, lang),
    passage: materialFor(selection?.passage?.winner, selection?.passage?.winnerTrace, lang),
    inner: materialFor(selection?.inner?.winner, selection?.inner?.winnerTrace, lang),
  };
}

export { LANES, LANE_BY_FAMILY };
