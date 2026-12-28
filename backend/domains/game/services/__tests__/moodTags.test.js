import { test } from 'node:test';
import assert from 'node:assert/strict';
import { moodTags, moodGroup } from '../world/moodTags.js';

test('exact word plus its group', () => {
  assert.deepEqual(moodTags('uneasy'), ['mood:uneasy', 'mood:fear']);
  assert.deepEqual(moodTags('relaxed'), ['mood:relaxed', 'mood:peace']);
  assert.deepEqual(moodTags('happy'), ['mood:happy', 'mood:cheer']);
});

test('every wheel word lands in its ADR group', () => {
  assert.equal(moodGroup('distressed'), 'fear');
  assert.equal(moodGroup('irritated'), 'anger');
  assert.equal(moodGroup('despairing'), 'melancholy');
  assert.equal(moodGroup('content'), 'peace');
  assert.equal(moodGroup('exultant'), 'cheer');
});

test('steady and neutral are the default case: no tags', () => {
  assert.deepEqual(moodTags('steady'), []);
  assert.deepEqual(moodTags('neutral'), []);
  assert.deepEqual(moodTags(null), []);
  assert.deepEqual(moodTags(undefined), []);
});

test('unknown words still emit their exact tag, no group', () => {
  assert.deepEqual(moodTags('bittersweet'), ['mood:bittersweet']);
});
