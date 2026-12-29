import { test } from 'node:test';
import assert from 'node:assert/strict';
import { momentTags } from '../world/momentTags.js';

test('momentTags: exact phase, season, and mood exact + group', () => {
  const tags = momentTags({
    dateISO: '3019-03-15',
    phase: 'morning',
    moodWord: 'uneasy',
  });

  assert.equal(tags.has('season:spring'), true);
  assert.equal(tags.has('phase:morning'), true);
  assert.equal(tags.has('phase:afternoon'), false);
  assert.equal(tags.has('mood:uneasy'), true);
  assert.equal(tags.has('mood:fear'), true);
});

test('momentTags: active rain is a present weather fact of the exact moment', () => {
  const tags = momentTags({
    climate: {
      temperature_2m: 4,
      precipitation: 0.5,
      wind_speed_10m: 20,
      cloud_cover: 85,
    },
  });

  assert.equal(tags.has('weather:rain'), true);
  assert.equal(tags.has('weather:wet'), true);
  assert.equal(tags.has('weather:windy'), true);
  assert.equal(tags.has('weather:overcast'), true);
  assert.equal(tags.has('weather:snow'), false);
});

test('momentTags: the body and shadow are inner facts at resolution time', () => {
  const tags = momentTags({
    state: {
      energy: 20,
      days_without_food: 1,
      days_without_water: 2,
      shadow: 60,
    },
  });

  assert.equal(tags.has('energy:spent'), true);
  assert.equal(tags.has('shadow:shadowed'), true);
  assert.equal(tags.has('mind:fatigue'), true);
  assert.equal(tags.has('mind:hunger'), true);
  assert.equal(tags.has('mind:thirst'), true);
  assert.equal(tags.has('mind:melancholy'), true);
});

test('momentTags: crossed terrain declares the underfoot condition', () => {
  const soft = momentTags({ crossedTypes: ['grassland'] });
  const hard = momentTags({ crossedTypes: ['mountain'] });

  assert.equal(soft.has('ground:soft'), true);
  assert.equal(soft.has('ground:hard'), false);
  assert.equal(hard.has('ground:hard'), true);
  assert.equal(hard.has('ground:soft'), false);
});

test('momentTags: passage and context tags join the moment unchanged', () => {
  const tags = momentTags({
    passageTags: ['region_day:2', 'entry:first'],
    contextTags: ['context:overnight', 'context:in_wild'],
  });

  assert.equal(tags.has('region_day:2'), true);
  assert.equal(tags.has('entry:first'), true);
  assert.equal(tags.has('context:overnight'), true);
  assert.equal(tags.has('context:in_wild'), true);
});
