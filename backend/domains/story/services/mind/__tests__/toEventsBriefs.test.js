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
