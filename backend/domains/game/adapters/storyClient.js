// ============================================================================
// Mind Engine adapter
// ----------------------------------------------------------------------------
// Game's only door into the Story domain. Nothing outside this file should
// import from `domains/story/services/*` directly. Today these are plain
// function re-exports (same process, still Node); once Mind Engine is
// extracted (its own service, or the future Python rewrite per
// docs/mind-engine-prd.md), only this file needs to change to an HTTP call
// following the same request/response shape (narrative + proposed_commands).
// ============================================================================

export {
  collectTravellerState,
  notableItemsOf,
} from '../../story/services/narrator/travellerBlocks.js';
export {
  loadRecentEncounterForms,
  loadPreviousDay,
  loadRecentDayClimates,
} from '../../story/services/narrator/tripHistory.js';
export {
  closeEpisode,
  resetMind,
  openEpisode,
  narrateScene,
  perceive,
  choose,
} from '../../story/services/mind/mindClient.js';
export {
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
} from '../../story/services/mind/toEvents.js';
export { toOpenPayload } from '../../story/services/mind/toOpenPayload.js';
export { slugify } from '../../story/services/naturalLanguage/text.js';
export {
  loadTerrainPhrases,
  loadTerrainPhrasesDetailed,
} from '../../story/services/naturalLanguage/terrainPhrases.js';
export {
  seasonOfDate,
  variantOrderForDay,
  pickSeasonalSummary,
  loadSeasonalSummaries,
} from '../../story/services/naturalLanguage/seasonalVariants.js';
export { weatherTags } from '../../story/services/naturalLanguage/climateNotes.js';
export { innerClimate } from '../../story/services/naturalLanguage/climateSamples.js';
export {
  selectVariants,
  materialiseVariantSelection,
  LANES,
  LANE_BY_FAMILY,
} from '../../story/services/naturalLanguage/variantSelection.js';
export {
  daylightFor,
  solarKey,
} from '../../story/services/naturalLanguage/daylight.js';
