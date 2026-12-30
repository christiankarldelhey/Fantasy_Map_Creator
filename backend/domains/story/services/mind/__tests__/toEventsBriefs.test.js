import { test } from 'node:test';
import assert from 'node:assert/strict';
import { toEvents } from '../toEvents.js';

const REGION_BRIEF = {
  en: {
    es: 'Empty grassland, broken ridges and dark hollies west of the mountains.',
    se_percibe: 'A region-scale perception that must not be copied into every place.',
    nunca: 'No presence speaks, leaves a message, or can be found.',
    firma: 'Nothing is confirmed, but nothing returns to indifference.',
    voz: 'Write beauty with one order of life missing; let absence pressure perception without confirming the haunting.',
  },
};

const PLACE_BRIEF = {
  en: {
    es: 'A round hollow sunk below the plain, with short grass and a thread of cold water.',
    se_percibe: 'The wind passes overhead and the water tastes clean.',
    nunca: 'Nobody is found here; there are never footprints.',
    firma: 'The wind goes over, and the night stays in order.',
  },
};

function day(overrides = {}) {
  return {
    day_number: 4,
    date: '1950-11-26',
    rng: () => 0,
    regions: [],
    climate: [],
    terrain_phrases: null,
    biomes: [],
    road_types: {},
    locations: [],
    meals: [],
    encounters: [],
    water_crossings: [],
    water_sources: [],
    ambient: [],
    ...overrides,
  };
}

function eventsFor(d) {
  return toEvents({
    day: d,
    trip: { id: 't1' },
    character: { name: 'Tester' },
    previousDay: null,
  });
}

test('region entry carries the declared regional brief layer', () => {
  const events = eventsFor(day({
    regions: [{ name: 'Eregion', brief: REGION_BRIEF, first_seen_hour_float: 8 }],
  }));

  const region = events.find((e) => e.data?.subtype === 'region');
  assert.match(region.reading, /crossed into Eregion/);
  assert.match(region.reading, /What the region is: Empty grassland/);
  assert.match(region.reading, /The region's declared voice: Write beauty/);
  assert.match(region.reading, /What must never happen in this region: No presence speaks/);
  assert.doesNotMatch(region.reading, /region-scale perception/);
});

test('a visited place composes its own brief with the inherited region layer', () => {
  const events = eventsFor(day({
    regions: [{ name: 'Eregion', brief: REGION_BRIEF }],
    locations: [{
      name: 'The hollow',
      type: 'refuge',
      region: 'Eregion',
      region_id: 70,
      visited: true,
      distance_km: 0,
      hour_float: 16,
      brief: PLACE_BRIEF,
      region_brief: REGION_BRIEF,
    }],
  }));

  const place = events.find((e) => e.data?.subtype === 'place' && e.data.name === 'The hollow');
  assert.match(place.reading, /What it is: A round hollow/);
  assert.match(place.reading, /What a traveller perceives here: The wind passes overhead/);
  assert.match(place.reading, /What the region is: Empty grassland/);
  assert.match(place.reading, /The region's declared voice: Write beauty/);
  assert.match(place.reading, /What must never happen in this region: No presence speaks/);
  assert.match(place.reading, /What must never happen at this place: Nobody is found here/);
  assert.match(place.reading, /The place's own voice, if a line of it is wanted: The wind goes over/);
});

test('a place without its own brief keeps its legacy prose under the regional layer', () => {
  const events = eventsFor(day({
    regions: [{ name: 'Eregion', brief: REGION_BRIEF }],
    locations: [{
      name: 'The green mounds',
      type: 'ruin',
      region: 'Eregion',
      region_id: 70,
      visited: true,
      distance_km: 0,
      hour_float: 15,
      presence: 'Grass-covered mounds with corners underneath.',
      region_brief: REGION_BRIEF,
    }],
  }));

  const place = events.find((e) => e.data?.subtype === 'place' && e.data.name === 'The green mounds');
  assert.match(place.reading, /The region's declared voice: Write beauty/);
  assert.match(place.reading, /What must never happen in this region: No presence speaks/);
  assert.match(place.reading, /Grass-covered mounds with corners underneath/);
});

test('the overnight rest event carries the composed brief layer into the night scene', () => {
  const events = eventsFor(day({
    regions: [{ name: 'Eregion', brief: REGION_BRIEF }],
    overnight_location: {
      name: 'The hollow',
      type: 'refuge',
      indoor: false,
      brief: PLACE_BRIEF,
      region_brief: REGION_BRIEF,
    },
    overnight_interaction: {
      rest_quality: 3,
      description: 'A sheltered night below the rim.',
      region: { id: 70, name: 'Eregion', brief: REGION_BRIEF },
    },
  }));

  const rest = events.find((e) => e.type === 'rest');
  assert.match(rest.reading, /A sheltered night below the rim/);
  assert.match(rest.reading, /What it is: A round hollow/);
  assert.match(rest.reading, /The region's declared voice: Write beauty/);
  assert.match(rest.reading, /What must never happen in this region: No presence speaks/);
  assert.match(rest.reading, /What must never happen at this place: Nobody is found here/);
});

test('an open-sky overnight inherits the regional layer from the interaction region', () => {
  const events = eventsFor(day({
    regions: [{ name: 'Eregion', brief: REGION_BRIEF }],
    overnight_location: null,
    overnight_interaction: {
      rest_quality: 1,
      description: 'A night in the open country.',
      region: { id: 70, name: 'Eregion', brief: REGION_BRIEF },
    },
  }));

  const rest = events.find((e) => e.type === 'rest');
  assert.match(rest.reading, /A night in the open country/);
  assert.match(rest.reading, /The region's declared voice: Write beauty/);
  assert.match(rest.reading, /What must never happen in this region: No presence speaks/);
});

test('a visited place carries lane-winning variant faces as separate narrator materials', () => {
  const events = eventsFor(day({
    regions: [{ name: 'Eregion', brief: REGION_BRIEF }],
    locations: [{
      name: 'The hollow',
      type: 'refuge',
      region: 'Eregion',
      region_id: 70,
      visited: true,
      distance_km: 0,
      hour_float: 16,
      presence: 'A round hollow below the plain.',
      variant_materials: {
        world: {
          id: 'snow-face',
          text: 'Snow lies along the rim and the water threads black through it.',
          matchedTags: ['weather:snow'],
        },
        inner: {
          id: 'uneasy-face',
          text: 'The hollows at the rim hold the eye longer than the water does.',
          matchedTags: ['mood:uneasy'],
        },
      },
    }],
  }));

  const place = events.find((e) => e.data?.subtype === 'place' && e.data.name === 'The hollow');
  assert.equal(place.data.variant_materials.world.text, 'Snow lies along the rim and the water threads black through it.');
  assert.equal(place.data.variant_materials.inner.text, 'The hollows at the rim hold the eye longer than the water does.');
  assert.deepEqual(place.data.variant_materials.inner.matchedTags, ['mood:uneasy']);
  assert.doesNotMatch(place.reading, /Snow lies along the rim/);
  assert.doesNotMatch(place.reading, /hold the eye longer/);
});

test('a visited place carries the host-selected faces without re-selecting them', () => {
  const events = eventsFor(day({
    regions: [{ name: 'Eregion', brief: REGION_BRIEF }],
    locations: [{
      name: 'The hollow',
      type: 'refuge',
      region: 'Eregion',
      region_id: 70,
      visited: true,
      distance_km: 0,
      hour_float: 16,
      presence: 'A round hollow below the plain.',
      moment_tags: ['weather:snow', 'mood:uneasy', 'mood:fear'],
      mood_word: 'uneasy',
      variant_materials: {
        base: { id: 'base', text: 'A round hollow below the plain.' },
        world: { id: 'host-selected-face', text: 'The host chose this face.', matchedTags: ['weather:snow'] },
        passage: null,
        inner: { id: 'host-inner-face', text: 'The host chose this attention.', matchedTags: ['mood:uneasy'] },
      },
      presence_variants: [
        { id: 'base', text: { en: 'A round hollow below the plain.' } },
        { id: 'rain-face', tags: ['weather:rain'], text: { en: 'Rain threads the hollow.' } },
        { id: 'snow-face', tags: ['weather:snow'], text: { en: 'Snow lies along the rim.' } },
        { id: 'fear-face', tags: ['mood:fear'], text: { en: 'The rim seems to watch.' } },
        { id: 'uneasy-face', tags: ['mood:uneasy'], text: { en: 'The hollows hold the eye.' } },
      ],
    }],
  }));

  const place = events.find((e) => e.data?.subtype === 'place' && e.data.name === 'The hollow');
  assert.equal(place.data.variant_materials.world.id, 'host-selected-face');
  assert.equal(place.data.variant_materials.world.text, 'The host chose this face.');
  assert.equal(place.data.variant_materials.inner.id, 'host-inner-face');
  assert.equal(place.data.variant_materials.inner.text, 'The host chose this attention.');
  assert.equal(place.data.variant_materials.passage, null);
});

test('a region entry carries host-selected faces without re-selecting them', () => {
  const events = eventsFor(day({
    regions: [{
      name: 'Eregion',
      first_seen_hour_float: 8,
      variant_materials: {
        base: null,
        world: { id: 'snow-face', text: 'Snow fills the hollows of the old road.' },
        passage: { id: 'return-face', text: 'The land is not as it was when last crossed.' },
        inner: null,
      },
    }],
  }));

  const region = events.find((e) => e.data?.subtype === 'region');
  assert.equal(region.data.variant_materials.world.id, 'snow-face');
  assert.equal(region.data.variant_materials.passage.id, 'return-face');
  assert.doesNotMatch(region.reading, /Snow fills the hollows/);
});

test('a terrain event carries the matching cell faces without flattening them', () => {
  const events = eventsFor(day({
    regions: [{ name: 'Eregion' }],
    biomes: [{ type: 'hills', hour_float: 9.5, total_area_km2: 30 }],
    terrain_variant_materials: {
      Eregion: {
        hills: {
          base: null,
          world: { id: 'cold', phrases: ['The cold is sharp and clear.'] },
          passage: null,
          inner: null,
        },
      },
    },
  }));

  const terrain = events.find((e) => e.data?.subtype === 'terrain' && e.data?.biomes?.includes('hills'));
  assert.equal(terrain.data.variant_materials.world.id, 'cold');
  assert.doesNotMatch(terrain.reading, /The cold is sharp and clear/);
});
