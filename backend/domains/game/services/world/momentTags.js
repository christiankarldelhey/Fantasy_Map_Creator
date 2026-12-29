// ============================================================================
// Moment tags — the canonical tag set of a narrated moment
// ----------------------------------------------------------------------------
// One moment emits the facts against which Variants, Happenings and other
// conditional alternatives are resolved. Unlike the day-wide ambient set, a
// moment carries only its own phase: a morning scene is not also afternoon.
// ============================================================================

import { seasonOfDate } from '../../adapters/storyClient.js';
import { weatherTags } from '../../../story/services/naturalLanguage/climateNotes.js';
import { innerClimate } from '../../../story/services/naturalLanguage/climateSamples.js';
import { energyBand, shadowBand } from '../character/characterState.js';
import { moodTags } from './moodTags.js';

const SNOW_TEMP_MAX = 1.0;
const WET_PRECIPITATION_MIN = 0.2;
const FATIGUE_ENERGY_MAX = 30;

const GROUND_HARD_TYPES = new Set([
  'mountain', 'mountains', 'rock', 'rocky', 'barren', 'scree', 'desert',
  'highland', 'highlands', 'tundra', 'cliff', 'cliffs',
]);
const GROUND_SOFT_TYPES = new Set([
  'forest', 'woodland', 'marsh', 'wetland', 'plain', 'plains', 'meadow',
  'grassland', 'steppe', 'heath', 'field',
]);

export function momentTags({
  dateISO = null,
  phase = null,
  climate = null,
  crossedTypes = [],
  state = null,
  moodWord = null,
  passageTags = [],
  contextTags = [],
} = {}) {
  const tags = new Set();

  const season = seasonOfDate(dateISO);
  if (season) tags.add(`season:${season}`);
  if (phase) tags.add(`phase:${phase}`);

  const weather = innerClimate(climate);
  if (weather) {
    for (const tag of weatherTags(weather)) tags.add(tag);
    if (
      typeof weather.temperature_2m === 'number'
      && weather.temperature_2m > SNOW_TEMP_MAX
      && typeof weather.precipitation === 'number'
      && weather.precipitation >= WET_PRECIPITATION_MIN
    ) tags.add('weather:rain');
  }

  for (const type of crossedTypes || []) {
    if (GROUND_HARD_TYPES.has(type)) tags.add('ground:hard');
    if (GROUND_SOFT_TYPES.has(type)) tags.add('ground:soft');
  }

  if (state) {
    if (typeof state.energy === 'number') {
      tags.add(`energy:${energyBand(state.energy)}`);
      if (state.energy < FATIGUE_ENERGY_MAX) tags.add('mind:fatigue');
    }
    if ((state.days_without_food ?? 0) > 0) tags.add('mind:hunger');
    if ((state.days_without_water ?? 0) > 0) tags.add('mind:thirst');
    if (typeof state.shadow === 'number') {
      const band = shadowBand(state.shadow);
      tags.add(`shadow:${band}`);
      if (band === 'shadowed' || band === 'burdened') tags.add('mind:melancholy');
    }
  }

  for (const tag of moodTags(moodWord)) tags.add(tag);
  for (const tag of passageTags || []) tags.add(tag);
  for (const tag of contextTags || []) tags.add(tag);

  return tags;
}
