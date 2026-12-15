// ============================================================================
// Redo narration — the day re-told scene by scene (#224)
// ----------------------------------------------------------------------------
// Scenes are the only way a day is narrated. The redo does not re-live
// the day — the events are facts, the choices stand — it re-TELLS it:
// every scene narrates again over the same event buckets, the prose
// chaining fresh continuation as it goes. Nothing re-perceives (the mind
// already holds the events) and nothing re-resolves (the body was
// accounted at nightfall). The first scene carries retell so the
// episode's assembled chapter replaces the telling instead of doubling.
// ============================================================================

import { narrateScene } from '../../adapters/storyClient.js';

// Re-narrate every recorded scene in order, refreshing prose/register/
// prompt in the live state itself. Returns the mutated state — the
// caller persists it alongside the assembled chapter.
export async function renarrateDayScenes(state, { language, narrate = narrateScene }) {
  const scenes = state.scenes;
  const last = scenes.length - 1;
  let continuation = '';
  for (let i = 0; i < scenes.length; i++) {
    const s = scenes[i];
    const narrated = await narrate(state.episodeId, {
      event_ids: s.eventIds,
      is_first: i === 0,
      is_last: i === last,
      ends_at_fork: s.endsAtFork ?? false,
      // Days played before the redo existed never recorded the fork
      // their scenes opened on — the retelling simply starts cold.
      opens_with_event_id: s.opensWithEventId ?? undefined,
      continuation: continuation || undefined,
      language,
      fate: i === last ? state.fate : undefined,
      retell: i === 0 ? true : undefined,
    });
    s.prose = narrated.scene_text ?? '';
    s.timeRegister = narrated.time_register ?? s.timeRegister;
    s.prompt = narrated.prompt ?? null;
    continuation = narrated.narrative_so_far ?? continuation;
  }
  state.continuation = continuation;
  return state;
}
