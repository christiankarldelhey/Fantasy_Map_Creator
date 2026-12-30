// ============================================================================
// Game-side Variant resolution
// ----------------------------------------------------------------------------
// The pure lane-aware selector lives in Story's natural-language layer. Game
// owns the moment — hour, weather, body, mood, passage — and uses the adapter
// to resolve authored variants against it.
// ============================================================================

import { momentTagsAtHour } from './momentTags.js';
import {
  selectVariants,
  materialiseVariantSelection,
  LANES,
  LANE_BY_FAMILY,
} from '../../adapters/storyClient.js';

export {
  selectVariants,
  materialiseVariantSelection,
  LANES,
  LANE_BY_FAMILY,
};

export function resolveVariantMaterials({
  variants,
  hourFloat = null,
  passageTags = [],
  day,
  state = null,
  moodWord = null,
  lang = 'en',
}) {
  if (!Array.isArray(variants)) return null;
  const tagSet = momentTagsAtHour({
    day,
    hourFloat,
    state,
    moodWord,
    passageTags,
  });
  const selection = selectVariants(variants, tagSet, { moodWord });
  const materials = materialiseVariantSelection(selection, { lang });
  const hasWinner = !!(materials.world || materials.passage || materials.inner);
  return {
    materials: hasWinner ? materials : null,
    selection,
    momentTags: [...tagSet],
  };
}

export function resolvePlaceVariantMaterials(loc, opts = {}) {
  return resolveVariantMaterials({
    variants: loc?.presence_variants,
    hourFloat: loc?.hour_float,
    passageTags: loc?.passage_tags || [],
    ...opts,
  });
}

export function resolveRegionVariantMaterials(region, opts = {}) {
  return resolveVariantMaterials({
    variants: region?.variants,
    hourFloat: region?.first_seen_hour_float,
    passageTags: region?.passage_tags || [],
    ...opts,
  });
}
