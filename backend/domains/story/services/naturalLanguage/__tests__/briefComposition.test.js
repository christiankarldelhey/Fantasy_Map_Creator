import { test } from 'node:test';
import assert from 'node:assert/strict';
import { composeBriefNote } from '../briefComposition.js';

const REGION = {
  en: {
    es: 'Empty grassland, broken ridges and dark hollies west of the mountains.',
    se_percibe: 'This regional perception belongs to the region layer itself, not to every place inside it.',
    nunca: 'No presence speaks, leaves a message, or can be found.',
    firma: 'Nothing is confirmed, but nothing returns to indifference.',
    voz: 'Write beauty with one order of life missing; let absence pressure perception without confirming the haunting.',
  },
};

const PLACE = {
  en: {
    es: 'A round hollow sunk below the plain, with short grass and a thread of cold water.',
    se_percibe: 'The wind passes overhead and the water tastes clean.',
    nunca: 'Nobody is found here; there are never footprints.',
    firma: 'The wind goes over, and the night stays in order.',
  },
};

test('a place brief composes the region voice, dominant facts and cumulative limits', () => {
  const note = composeBriefNote(PLACE, REGION);

  assert.match(note, /What it is: A round hollow sunk below the plain/);
  assert.match(note, /What a traveller perceives here: The wind passes overhead/);
  assert.match(note, /What the region is: Empty grassland, broken ridges/);
  assert.match(note, /The region's declared voice: Write beauty with one order of life missing/);
  assert.match(note, /What must never happen in this region: No presence speaks/);
  assert.match(note, /What must never happen at this place: Nobody is found here/);
  assert.match(note, /The region's signature line, if a line of it is wanted: Nothing is confirmed/);
  assert.match(note, /The place's own voice, if a line of it is wanted: The wind goes over/);
  assert.doesNotMatch(note, /regional perception belongs/);
});

test('a place without its own brief still inherits the regional layer', () => {
  const note = composeBriefNote(null, REGION);

  assert.match(note, /What the region is: Empty grassland/);
  assert.match(note, /The region's declared voice:/);
  assert.match(note, /What must never happen in this region:/);
  assert.doesNotMatch(note, /What a traveller perceives here:/);
});

test('without a region brief the existing place-only rendering stays stable', () => {
  const note = composeBriefNote(PLACE, null);

  assert.equal(
    note,
    'What it is: A round hollow sunk below the plain, with short grass and a thread of cold water. '
    + 'What a traveller perceives here: The wind passes overhead and the water tastes clean. '
    + 'What must never happen here: Nobody is found here; there are never footprints. '
    + "The place's own voice, if a line of it is wanted: The wind goes over, and the night stays in order."
  );
});

test('empty layers stay silent', () => {
  assert.equal(composeBriefNote(null, null), null);
  assert.equal(composeBriefNote({}, {}), null);
});
