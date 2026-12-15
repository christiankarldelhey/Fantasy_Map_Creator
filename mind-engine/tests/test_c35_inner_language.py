# ============================================================================
# C35 / ADR 0003 — English inner language, translation last
# ----------------------------------------------------------------------------
# The narration is always generated in English. Another reader language is
# a translation of the finished text, applied afterwards — never a second
# way of narrating. The Mind keeps and measures (Resonated) the English
# original. Scenes are the only narration flow (#224); the contract lives
# in narrate-scene now.
# ============================================================================
import uuid

import pytest
from fastapi.testclient import TestClient

import app.main as main_module
import app.mind.routes as routes_module
from app.db import SessionLocal
from app.mind.tables import Episode


@pytest.fixture()
def client():
    return TestClient(main_module.app)


def _scene_day(client, monkeypatch, language, translation='texto narrado'):
    """One day told in one scene, LLM stubbed: generation 'writes' a fixed
    English stretch; translate_text records what it was asked to render."""
    calls = []
    monkeypatch.setattr(
        routes_module, 'generate_narrative',
        lambda *a, **k: {
            'text': 'The orc boots pressed into the wet road.',
            'ia_provider': 'test', 'temperature': 0.7,
            'frequency_penalty': 0.0, 'presence_penalty': 0.0, 'top_p': 1.0,
        },
    )
    monkeypatch.setattr(
        routes_module, 'translate_text',
        lambda text, lang: calls.append((text, lang)) or translation,
    )
    char = f'inner-{uuid.uuid4().hex[:8]}'
    ep = client.post('/episodes', json={
        'game_id': 'middle_earth', 'character': {'id': char},
        'episode_ref': 'd1', 'episode': {'index': 1, 'at': '1950-06-01'},
        'events': [{
            'type': 'encounter',
            'when': {},
            'data': {'entity': 'dnedain', 'entity_name': 'Dúnedain',
                     'entity_type': 'humans', 'form': 'brief_exchange',
                     'substance': {'content': 'He asks about the north road.'}},
        }],
    }).json()
    r = client.post(f"/episodes/{ep['episode_id']}/narrate-scene", json={
        'event_indices': [0], 'is_first': True, 'is_last': True,
        'language': language,
    })
    assert r.status_code == 200, r.text
    return r.json(), calls, ep['episode_id']


def test_english_request_never_translates(client, monkeypatch):
    body, calls, _ = _scene_day(client, monkeypatch, 'english')
    assert calls == []
    assert body['generation']['text'] == body['generation']['inner_text']
    assert body['generation']['language'] == 'english'


def test_spanish_request_narrates_english_then_translates(client, monkeypatch):
    body, calls, _ = _scene_day(client, monkeypatch, 'spanish')
    # One translation call, on the finished English text.
    assert calls == [('The orc boots pressed into the wet road.', 'spanish')]
    assert body['generation']['inner_text'] == \
        'The orc boots pressed into the wet road.'
    assert body['generation']['text'] == 'texto narrado'
    assert body['generation']['language'] == 'english'
    # The prompt itself carried no Spanish instruction (ADR 0003).
    assert 'in Spanish' not in body['prompt']['user']


def test_iso_code_resolves_to_a_language_name(client, monkeypatch):
    """A host sending 'es' must not reach the translator as 'Es' — bare
    codes read as Estonian to the model; it needs the language name."""
    _, calls, _ = _scene_day(client, monkeypatch, 'es')
    assert calls[0][1] == 'spanish'


def test_failed_translation_keeps_the_english_chapter(client, monkeypatch):
    body, _, _ = _scene_day(client, monkeypatch, 'spanish', translation=None)
    assert body['generation']['text'] == \
        'The orc boots pressed into the wet road.'


def test_episode_narrative_keeps_the_english_text(client, monkeypatch):
    """A spanish request stores the English original — the reader's
    language is each scene's returned text, never what the Mind keeps."""
    body, _, ep_id = _scene_day(client, monkeypatch, 'spanish')
    assert body['scene_text'] == 'texto narrado'

    session = SessionLocal()
    row = session.get(Episode, ep_id)
    assert row.narrative == 'The orc boots pressed into the wet road.'
    assert row.narrative_language == 'english'
    session.close()
