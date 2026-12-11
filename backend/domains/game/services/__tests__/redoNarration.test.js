import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renarrateDayScenes } from '../world/redoNarration.js';

// ---------------------------------------------------------------------------
// #224 — the redo re-TELLS the day scene by scene: same event buckets, fresh
// prose, nothing re-perceived, nothing re-resolved. `narrate` is stubbed —
// the pin is the shape of the calls, not the mind.
// ---------------------------------------------------------------------------

const liveState = () => ({
  episodeId: 'ep-1',
  fate: 'living',
  scenes: [
    { eventIds: ['ev-1', 'ev-2'], prose: 'old prose one', timeRegister: 'morning' },
    { eventIds: ['ev-3'], prose: 'old prose two', endsAtFork: true, opensWithEventId: 'ev-2' },
    { eventIds: ['ev-4', 'ev-5'], prose: 'old prose three' },
  ],
});

const stubNarrate = (log) => async (episodeId, body) => {
  log.push({ episodeId, body });
  return {
    scene_text: `fresh prose ${log.length}`,
    time_register: `register ${log.length}`,
    prompt: { system: 's', user: 'u' },
    narrative_so_far: `chapter through scene ${log.length}`,
  };
};

test('every recorded scene is narrated again over its own event ids', async () => {
  const log = [];
  const state = await renarrateDayScenes(liveState(), {
    language: 'english', narrate: stubNarrate(log),
  });
  assert.equal(log.length, 3);
  assert.deepEqual(log[0].body.event_ids, ['ev-1', 'ev-2']);
  assert.deepEqual(log[1].body.event_ids, ['ev-3']);
  assert.deepEqual(log[2].body.event_ids, ['ev-4', 'ev-5']);
  // The prose is replaced, not duplicated.
  assert.equal(state.scenes[0].prose, 'fresh prose 1');
  assert.equal(state.scenes[2].prose, 'fresh prose 3');
});

test('the first scene carries retell so the chapter replaces the telling', async () => {
  const log = [];
  await renarrateDayScenes(liveState(), {
    language: 'english', narrate: stubNarrate(log),
  });
  assert.equal(log[0].body.retell, true);
  assert.equal(log[1].body.retell, undefined);
  assert.equal(log[2].body.retell, undefined);
  assert.equal(log[0].body.is_first, true);
  assert.equal(log[2].body.is_last, true);
  assert.equal(log[1].body.is_first, false);
});

test('the continuation chains forward as the scenes are told', async () => {
  const log = [];
  const state = await renarrateDayScenes(liveState(), {
    language: 'english', narrate: stubNarrate(log),
  });
  assert.equal(log[0].body.continuation, undefined);
  assert.equal(log[1].body.continuation, 'chapter through scene 1');
  assert.equal(log[2].body.continuation, 'chapter through scene 2');
  assert.equal(state.continuation, 'chapter through scene 3');
});

test('the fate rides only the last scene — the night decides it', async () => {
  const log = [];
  const state = liveState();
  state.fate = 'dead_exhaustion';
  await renarrateDayScenes(state, {
    language: 'english', narrate: stubNarrate(log),
  });
  assert.equal(log[0].body.fate, undefined);
  assert.equal(log[1].body.fate, undefined);
  assert.equal(log[2].body.fate, 'dead_exhaustion');
});

test('fork shape survives: ends_at_fork and the opener ride their scenes', async () => {
  const log = [];
  await renarrateDayScenes(liveState(), {
    language: 'english', narrate: stubNarrate(log),
  });
  assert.equal(log[1].body.ends_at_fork, true);
  assert.equal(log[1].body.opens_with_event_id, 'ev-2');
  assert.equal(log[0].body.ends_at_fork, false);
});
