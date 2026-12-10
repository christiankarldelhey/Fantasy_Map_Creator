# ============================================================================
# Mid-day needs (Wave C) — the perceive-time refresh carries no closed
# episode, so no episode index. The phrase rotation must not explode on
# it: a None % int inside _phrase 500ed the whole perceive, the batch
# rolled back, and the day was narrated from an empty skeleton.
# ============================================================================
from app.mind import needs as needs_mod


def test_phrase_rotation_tolerates_a_missing_episode_index(monkeypatch):
    monkeypatch.setattr(
        needs_mod, 'phrases', lambda *a, **k: ['one voice', 'another'])
    assert needs_mod._phrase('hunger', idx=None) in ('one voice', 'another')


def test_phrase_rotation_still_rotates_by_episode(monkeypatch):
    monkeypatch.setattr(
        needs_mod, 'phrases', lambda *a, **k: ['one voice', 'another'])
    assert needs_mod._phrase('hunger', idx=0) == 'one voice'
    assert needs_mod._phrase('hunger', idx=1) == 'another'
