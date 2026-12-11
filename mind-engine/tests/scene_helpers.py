# ============================================================================
# Scene test helpers (#224)
# ----------------------------------------------------------------------------
# Scenes are the only narration flow. Tests that need a TOLD episode —
# memory consolidation, encoding, resonance — narrate the whole day as a
# single stretch: one scene, every event, first and last. The cutting is
# the host's business and these tests are not about it.
# ============================================================================


def narrate_whole_day(client, episode_id, n_events, language='english',
                      fate=None):
    """Tell the episode's day in one scene. Returns the response json."""
    r = client.post(f'/episodes/{episode_id}/narrate-scene', json={
        'event_indices': list(range(n_events)),
        'is_first': True,
        'is_last': True,
        'language': language,
        **({'fate': fate} if fate else {}),
    })
    assert r.status_code == 200, r.text
    return r.json()
