// ============================================================================
// Mood tags — exact word, grouped late (ADR-0024)
// ----------------------------------------------------------------------------
// The mind's running mood emits tags for situation gating: the exact wheel
// word (`mood:uneasy`) AND its group's (`mood:fear`), so a happening can be
// authored for one precise feeling or for the whole band with no new
// matching logic — plain tag presence, exactness winning by specificity.
// The tag keeps exactly how the moment felt; grouping happens only here,
// at the last step. `steady` emits nothing — the default text is for it.
// ============================================================================

// The five bands over the mood wheel (mind-engine voice.py): each word the
// wheel can name, mapped to the group a happening may gate on.
const MOOD_GROUPS = {
  fear: ['uneasy', 'afraid', 'worried', 'distressed', 'watchful', 'alert'],
  anger: ['irritated', 'angry'],
  melancholy: ['melancholy', 'sad', 'depressed', 'listless', 'bored', 'despairing'],
  peace: ['settled', 'calm', 'mellow', 'relaxed', 'pleased', 'content'],
  cheer: ['heartened', 'happy', 'eager', 'excited', 'exultant'],
};

const GROUP_OF = Object.fromEntries(
  Object.entries(MOOD_GROUPS).flatMap(
    ([group, words]) => words.map((w) => [w, group]),
  ),
);

/**
 * The tags a mood word emits: exact + group, or nothing for steady/unknown.
 * @param {string|null} word the wheel's dominant word (e.g. 'uneasy')
 * @returns {string[]} e.g. ['mood:uneasy', 'mood:fear']
 */
export function moodTags(word) {
  if (!word || word === 'steady' || word === 'neutral') return [];
  const tags = [`mood:${word}`];
  const group = GROUP_OF[word];
  if (group) tags.push(`mood:${group}`);
  return tags;
}

/** Which group a word belongs to — exposed for precedence scoring. */
export function moodGroup(word) {
  return GROUP_OF[word] ?? null;
}
