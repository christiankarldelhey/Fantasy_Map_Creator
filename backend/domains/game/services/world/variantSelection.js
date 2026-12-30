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

export function resolvePlaceVariantMaterials(loc, {
  day,
  state = null,
  moodWord = null,
  lang = 'en',
} = {}) {
  if (!Array.isArray(loc?.presence_variants)) return null;
  const tagSet = momentTagsAtHour({
    day,
    hourFloat: loc.hour_float,
    state,
    moodWord,
    passageTags: loc.passage_tags || [],
  });
  const selection = selectVariants(loc.presence_variants, tagSet, { moodWord });
  const materials = materialiseVariantSelection(selection, { lang });
  const hasWinner = !!(materials.world || materials.passage || materials.inner);
  return {
    materials: hasWinner ? materials : null,
    selection,
    momentTags: [...tagSet],
  };
}
