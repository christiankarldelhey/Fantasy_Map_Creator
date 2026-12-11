# ============================================================================
# ADR-0023 — POST /episodes/{id}/narrate-scene
# ----------------------------------------------------------------------------
# The host owns the cutting: it says which events belong to a scene, how
# the scene opens (post-fork resolution) and ends (suspended at the fork).
# The mind renders the scene prompt — time register, the chapter-so-far —
# and the scene's prose appends to the episode's narrative, so the close
# still reads the day whole.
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


def _uid(prefix):
    return f'{prefix}-{uuid.uuid4().hex[:8]}'


def _stub_llm(monkeypatch, text='The scene prose.'):
    """generate_narrative 'writes' a fixed scene; translate_text records."""
    translations = []
    monkeypatch.setattr(
        routes_module, 'generate_narrative',
        lambda *a, **k: {
            'text': text,
            'ia_provider': 'test', 'temperature': 0.7,
            'frequency_penalty': 0.0, 'presence_penalty': 0.0, 'top_p': 1.0,
        },
    )
    monkeypatch.setattr(
        routes_module, 'translate_text',
        lambda t, lang: translations.append((t, lang)) or f'[{lang}] {t}',
    )
    return translations


def _encounter(intensity=4.0, form='attacks'):
    return {
        'type': 'encounter',
        'when': {'phase': 'afternoon', 'hour': 15.0},
        'data': {
            'form': form,
            'entity': 'jackals',
            'entity_name': 'Jackals',
            'entity_type': 'carnivores',
            'outcome': 'wounded',
            'intensity': intensity,
            'thread': 'unfinished_encounter:jackals',
            'substance': {
                'attitude': 'It comes out of the scrub low and fast.',
                'content': 'A cornered or desperate animal.',
                'tension': 'It does not seem to know it should be afraid.',
                'stance': 'It does not break.',
            },
        },
    }


def _events():
    return [
        _encounter(),
        {'type': 'land',
         'when': {'phase': 'morning'},
         'data': {'name': 'region', 'reading': 'The heath rolled on.'}},
        {'type': 'interaction',
         'when': {'phase': 'afternoon', 'hour': 15.0},
         'data': {'entity_name': 'Jackals', 'outcome': 'failure'}},
        {'type': 'rest',
         'when': {'phase': 'night'},
         'data': {'name': 'a cold camp'}},
    ]


def _open(client, char, ref, events=None, index=4, character=None):
    card = {'id': char, 'name': 'Celebrian'}
    if character:
        card.update(character)
    r = client.post('/episodes', json={
        'game_id': 'middle_earth',
        'character': card,
        'episode_ref': ref,
        'episode': {'index': index, 'at': '1950-10-08'},
        'events': events if events is not None else _events(),
    })
    assert r.status_code == 200, r.text
    return r.json()


def test_unknown_episode_is_404(client, monkeypatch):
    _stub_llm(monkeypatch)
    r = client.post('/episodes/ep_missing/narrate-scene',
                    json={'event_indices': [0]})
    assert r.status_code == 404


def test_episode_without_day_frame_is_422(client, monkeypatch):
    _stub_llm(monkeypatch)
    char, ref = _uid('ns'), _uid('day')
    r = client.post('/episodes', json={
        'game_id': 'middle_earth',
        'character': {'id': char},
        'episode_ref': ref,
        'events': [],
    })
    assert r.status_code == 200, r.text
    ep = r.json()
    r = client.post(f"/episodes/{ep['episode_id']}/narrate-scene",
                    json={'event_indices': [0]})
    assert r.status_code == 422


def test_scene_narrates_and_appends_to_episode_narrative(client, monkeypatch):
    translations = _stub_llm(monkeypatch, text='Scene one prose.')
    opened = _open(client, _uid('ns'), _uid('day'))
    ep_id = opened['episode_id']
    r = client.post(f'/episodes/{ep_id}/narrate-scene', json={
        'event_indices': [1, 0],
        'is_first': True, 'is_last': False,
        'ends_at_fork': True,
        'language': 'english',
    })
    assert r.status_code == 200, r.text
    body = r.json()
    assert body['episode_id'] == ep_id
    assert body['scene_text'] == 'Scene one prose.'
    assert body['narrative_so_far'] == 'Scene one prose.'
    assert translations == []  # english never translates

    db = SessionLocal()
    episode = db.get(Episode, ep_id)
    assert episode.narrative == 'Scene one prose.'
    db.close()


def test_retell_replaces_the_original_telling(client, monkeypatch):
    """A re-narrated day must not double: the first scene of the retelling
    carries retell=True and the assembled narrative starts clean — the
    memory was consolidated at close and is not the prose's business."""
    _stub_llm(monkeypatch, text='First telling.')
    opened = _open(client, _uid('ns'), _uid('day'))
    ep_id = opened['episode_id']
    r = client.post(f'/episodes/{ep_id}/narrate-scene', json={
        'event_indices': [0, 1], 'is_first': True, 'is_last': True,
    })
    assert r.status_code == 200, r.text

    monkeypatch.setattr(
        routes_module, 'generate_narrative',
        lambda *a, **k: {
            'text': 'Second telling.',
            'ia_provider': 'test', 'temperature': 0.7,
            'frequency_penalty': 0.0, 'presence_penalty': 0.0, 'top_p': 1.0,
        },
    )
    r = client.post(f'/episodes/{ep_id}/narrate-scene', json={
        'event_indices': [0, 1], 'is_first': True, 'is_last': True,
        'retell': True,
    })
    assert r.status_code == 200, r.text
    assert r.json()['narrative_so_far'] == 'Second telling.'

    db = SessionLocal()
    episode = db.get(Episode, ep_id)
    assert episode.narrative == 'Second telling.'
    db.close()


def test_second_scene_assembles_the_chapter_in_order(client, monkeypatch):
    _stub_llm(monkeypatch, text='A stretch of road.')
    opened = _open(client, _uid('ns'), _uid('day'))
    ep_id = opened['episode_id']
    first = client.post(f'/episodes/{ep_id}/narrate-scene', json={
        'event_indices': [1, 0], 'is_first': True, 'ends_at_fork': True,
    })
    assert first.status_code == 200, first.text
    second = client.post(f'/episodes/{ep_id}/narrate-scene', json={
        'event_indices': [2, 3],
        'is_first': False, 'is_last': True,
        'opens_with_event_index': 0,
        'continuation': first.json()['scene_text'],
    })
    assert second.status_code == 200, second.text
    so_far = second.json()['narrative_so_far']
    assert so_far.count('A stretch of road.') == 2
    assert so_far.index('A stretch of road.') < so_far.rindex(
        'A stretch of road.')


def test_suspended_fork_strips_the_outcome_from_the_prompt(
        client, monkeypatch):
    """A scene ending at the fork must never leak the resolution: no
    outcome, no intensity, no traveller stance — even when the data
    already carries them."""
    prompts = []
    monkeypatch.setattr(
        routes_module, 'generate_narrative',
        lambda prompt, day_number=None, **k: prompts.append(prompt) or {
            'text': 'x', 'ia_provider': 'test', 'temperature': 0.7,
            'frequency_penalty': 0.0, 'presence_penalty': 0.0, 'top_p': 1.0,
        },
    )
    monkeypatch.setattr(
        routes_module, 'translate_text', lambda t, lang: t)
    opened = _open(client, _uid('ns'), _uid('day'))
    r = client.post(f"/episodes/{opened['episode_id']}/narrate-scene", json={
        'event_indices': [1, 0],
        'is_first': True, 'ends_at_fork': True,
    })
    assert r.status_code == 200, r.text
    prompt_text = str(prompts[0])
    assert 'wounded' not in prompt_text
    assert 'OUTCOME' not in prompt_text
    assert 'Jackals' in prompt_text  # the danger itself still narrates


def test_resolved_scene_renders_the_outcome_contract(client, monkeypatch):
    """The post-fork scene reopens with the full binding contract: the
    outcome narrated as fact the prose must not change."""
    prompts = []
    monkeypatch.setattr(
        routes_module, 'generate_narrative',
        lambda prompt, day_number=None, **k: prompts.append(prompt) or {
            'text': 'x', 'ia_provider': 'test', 'temperature': 0.7,
            'frequency_penalty': 0.0, 'presence_penalty': 0.0, 'top_p': 1.0,
        },
    )
    monkeypatch.setattr(
        routes_module, 'translate_text', lambda t, lang: t)
    opened = _open(client, _uid('ns'), _uid('day'))
    r = client.post(f"/episodes/{opened['episode_id']}/narrate-scene", json={
        'event_indices': [2, 3],
        'is_first': False, 'is_last': True,
        'opens_with_event_index': 0,
        'continuation': 'The chapter so far.',
    })
    assert r.status_code == 200, r.text
    prompt_text = str(prompts[0])
    assert 'wounded' in prompt_text
    assert 'OUTCOME' in prompt_text


def test_register_thickens_around_an_intense_fork(client, monkeypatch):
    _stub_llm(monkeypatch)
    opened = _open(client, _uid('ns'), _uid('day'))
    r = client.post(f"/episodes/{opened['episode_id']}/narrate-scene", json={
        'event_indices': [1, 0],
        'is_first': True, 'ends_at_fork': True,
    })
    assert r.json()['time_register'] == 'thickens'


def test_register_carries_the_resolution_aftermath(client, monkeypatch):
    """The post-fork scene opens with the resolution taking its time and
    then compresses — even when its own beats are quiet road."""
    _stub_llm(monkeypatch)
    opened = _open(client, _uid('ns'), _uid('day'))
    r = client.post(f"/episodes/{opened['episode_id']}/narrate-scene", json={
        'event_indices': [2, 3],
        'is_first': False, 'is_last': True,
        'opens_with_event_index': 0,
        'continuation': 'The chapter so far.',
    })
    assert r.json()['time_register'] == 'carries'


def test_spanish_reader_gets_translation_of_scene_only(client, monkeypatch):
    translations = _stub_llm(monkeypatch, text='Inner scene text.')
    opened = _open(client, _uid('ns'), _uid('day'))
    r = client.post(f"/episodes/{opened['episode_id']}/narrate-scene", json={
        'event_indices': [1, 0],
        'is_first': True, 'ends_at_fork': True,
        'language': 'spanish',
    })
    assert r.status_code == 200, r.text
    assert translations == [('Inner scene text.', 'spanish')]
    assert r.json()['scene_text'] == '[spanish] Inner scene text.'
    # The episode keeps the English inner text, never the translation.
    db = SessionLocal()
    episode = db.get(Episode, opened['episode_id'])
    assert episode.narrative == 'Inner scene text.'
    db.close()


def test_event_ids_resolve_to_indices_server_side(client, monkeypatch):
    """The host wires stable ids, never positions: the same scene cuts
    however the episode's events doc has grown."""
    _stub_llm(monkeypatch, text='Scene by ids.')
    events = _events()
    events[1]['id'] = 'd4:land:0'
    events[0]['id'] = 'd4:enc:0'
    opened = _open(client, _uid('ns'), _uid('day'), events=events)
    r = client.post(f"/episodes/{opened['episode_id']}/narrate-scene", json={
        'event_ids': ['d4:land:0', 'd4:enc:0'],
        'is_first': True, 'ends_at_fork': True,
    })
    assert r.status_code == 200, r.text
    assert r.json()['scene_text'] == 'Scene by ids.'


def test_scene_with_unresolvable_event_ids_refuses(client, monkeypatch):
    """The host believes these events happened — if NONE of them resolve
    to the episode, the mind never perceived them (a perceive batch that
    500ed and rolled back). Narrating anyway writes the chapter from an
    empty skeleton: the prose hallucinates the world whole. Better to
    fail loud than to invent the day."""
    _stub_llm(monkeypatch)
    char, ref = _uid('ns'), _uid('day')
    ep = _open(client, char, ref)
    r = client.post(
        f"/episodes/{ep['episode_id']}/narrate-scene",
        json={'event_ids': ['d10:ev0', 'd10:ev1'], 'is_first': True},
    )
    assert r.status_code == 422
    assert 'never perceived' in r.json()['detail']


def test_scene_with_no_event_ids_is_a_legitimately_quiet_scene(
        client, monkeypatch):
    """A scene the host sends no ids for is quiet road, not a failure —
    it narrates from whatever unanchored material the day has."""
    _stub_llm(monkeypatch)
    char, ref = _uid('ns'), _uid('day')
    ep = _open(client, char, ref)
    r = client.post(
        f"/episodes/{ep['episode_id']}/narrate-scene",
        json={'is_first': True},
    )
    assert r.status_code == 200, r.text


def test_the_wake_opens_the_first_scene(client, monkeypatch):
    """The comment says it — 'the wake and other unanchored opening
    material belong to the first scene' — but the wake is an event of
    the day, so its beat carries an event_index and the slice dropped
    it: scenes opened mid-air, nowhere. The batch telling always opened
    where last night ended; the scene telling must not lose the anchor."""
    captured = {}
    def capture_llm(*a, **k):
        captured['prompt'] = (a[0] if a else k.get('prompt')) or {}
        return {
            'text': 'The scene prose.',
            'ia_provider': 'test', 'temperature': 0.7,
            'frequency_penalty': 0.0, 'presence_penalty': 0.0, 'top_p': 1.0,
        }
    monkeypatch.setattr(routes_module, 'generate_narrative', capture_llm)
    monkeypatch.setattr(
        routes_module, 'translate_text', lambda t, lang: t)
    char, ref = _uid('ns'), _uid('day')
    events = [
        {'type': 'wake', 'when': {'phase': 'morning', 'hour': 5.0},
         'reading': 'The day begins where last night ended — a cold camp',
         'data': {}},
        {'type': 'climate', 'id': 'ev-c1',
         'when': {'phase': 'morning', 'hour': 8.0},
         'data': {'reading': 'a grey light arriving hours after the cold'}},
    ]
    ep = _open(client, char, ref, events=events)
    r = client.post(
        f"/episodes/{ep['episode_id']}/narrate-scene",
        json={'event_ids': ['ev-c1'], 'is_first': True},
    )
    assert r.status_code == 200, r.text
    user = (captured['prompt'].get('user')
            if isinstance(captured.get('prompt'), dict) else '') or ''
    assert 'last night ended' in user


def test_final_scene_marks_the_episode_narrated(client, monkeypatch):
    """A day told by scenes must close its own episode: the last stretch
    flips status 'open' -> 'narrated', like the batch narrate does. An
    episode left open is where the next day's interim /perceive pools its
    events (it binds the open episode by status alone), fusing two days
    into one skeleton."""
    _stub_llm(monkeypatch)
    opened = _open(client, _uid('ns'), _uid('day'))
    ep_id = opened['episode_id']
    assert client.get(f'/episodes/{ep_id}').json()['status'] == 'open'
    r = client.post(f'/episodes/{ep_id}/narrate-scene', json={
        'event_indices': [1, 0, 2, 3], 'is_first': True, 'is_last': True,
    })
    assert r.status_code == 200, r.text
    assert client.get(f'/episodes/{ep_id}').json()['status'] == 'narrated'


def test_mid_day_scene_leaves_the_episode_open(client, monkeypatch):
    """Only the last stretch closes the day — a scene that is not the last
    leaves the episode open for the stretches still to come."""
    _stub_llm(monkeypatch)
    opened = _open(client, _uid('ns'), _uid('day'))
    ep_id = opened['episode_id']
    r = client.post(f'/episodes/{ep_id}/narrate-scene', json={
        'event_indices': [1, 0], 'is_first': True, 'is_last': False,
        'ends_at_fork': True,
    })
    assert r.status_code == 200, r.text
    assert client.get(f'/episodes/{ep_id}').json()['status'] == 'open'


def _capture_prompt(monkeypatch):
    """Stub the LLM, but keep the exact prompt it was called with."""
    captured = {}
    def capture_llm(*a, **k):
        captured['prompt'] = (a[0] if a else k.get('prompt')) or {}
        return {
            'text': 'The scene prose.',
            'ia_provider': 'test', 'temperature': 0.7,
            'frequency_penalty': 0.0, 'presence_penalty': 0.0, 'top_p': 1.0,
        }
    monkeypatch.setattr(routes_module, 'generate_narrative', capture_llm)
    monkeypatch.setattr(
        routes_module, 'translate_text', lambda t, lang: t)
    return captured


def _captured_user(captured):
    prompt = captured.get('prompt') or {}
    return prompt.get('user', '') if isinstance(prompt, dict) else ''


def test_day_one_first_scene_carries_the_departure_intro(
        client, monkeypatch):
    """The batch telling opens day 1 with SPECIAL INSTRUCTIONS — the
    journey's introduction (departure, motivation, destination). A day
    told in scenes is the same chapter: the first stretch of a first day
    must carry that framing or every scene-narrated journey starts
    silent."""
    captured = _capture_prompt(monkeypatch)
    opened = _open(client, _uid('ns'), _uid('day'), index=1, character={
        'introduction_instructions':
            'Describe the departure, the motive, and the road ahead.'})
    r = client.post(f"/episodes/{opened['episode_id']}/narrate-scene",
                    json={'event_indices': [1, 0], 'is_first': True})
    assert r.status_code == 200, r.text
    user = _captured_user(captured)
    assert 'SPECIAL INSTRUCTIONS' in user
    assert 'Describe the departure' in user


def test_mid_journey_first_scene_has_no_intro_section(
        client, monkeypatch):
    """The departure framing belongs to day 1 only — a day-4 scene must
    not carry it even when the character card ships intro text."""
    captured = _capture_prompt(monkeypatch)
    opened = _open(client, _uid('ns'), _uid('day'), index=4, character={
        'introduction_instructions':
            'Describe the departure, the motive, and the road ahead.'})
    r = client.post(f"/episodes/{opened['episode_id']}/narrate-scene",
                    json={'event_indices': [1, 0], 'is_first': True})
    assert r.status_code == 200, r.text
    assert 'SPECIAL INSTRUCTIONS' not in _captured_user(captured)


def test_day_one_nonfirst_scene_has_no_intro_section(client, monkeypatch):
    """The intro frames the day's opening stretch, not every scene — a
    later scene of day 1 narrates without it."""
    captured = _capture_prompt(monkeypatch)
    opened = _open(client, _uid('ns'), _uid('day'), index=1)
    r = client.post(f"/episodes/{opened['episode_id']}/narrate-scene",
                    json={'event_indices': [2, 3], 'is_first': False})
    assert r.status_code == 200, r.text
    assert 'SPECIAL INSTRUCTIONS' not in _captured_user(captured)


def _events_with_night_reading():
    """The fixture day plus a night event that carries prose — the only
    kind of night material that can prove its own suppression (#223)."""
    return _events() + [
        {'type': 'rest',
         'when': {'phase': 'night'},
         'data': {'name': 'a cold camp',
                  'reading': 'They made camp as the light failed.'}},
    ]


def test_terminal_scene_renders_the_end_and_never_the_night(
        client, monkeypatch):
    """#223: a final scene with a non-living fate narrates the death —
    THE END and the FINAL DAY STRUCTURE warning ride the prompt, the
    closing is the terminal one, and the night's beats (the rest event
    is in this fixture) stay out of the timeline: the story stops at
    the death."""
    captured = _capture_prompt(monkeypatch)
    opened = _open(client, _uid('ns'), _uid('day'),
                   events=_events_with_night_reading())
    r = client.post(f"/episodes/{opened['episode_id']}/narrate-scene",
                    json={'event_indices': [1, 0, 2, 3, 4], 'is_last': True,
                          'fate': 'dead_exhaustion'})
    assert r.status_code == 200, r.text
    user = _captured_user(captured)
    assert '=== THE END ===' in user
    assert 'FINAL DAY STRUCTURE' in user
    assert 'exhaustion' in user.lower()
    assert 'final chapter' in user.lower()
    # The night's rest beat is suppressed: the timeline ends at the death.
    assert 'They made camp' not in user


def test_living_final_scene_has_no_terminal_sections(client, monkeypatch):
    """The same final scene with fate 'living' (or none) renders an
    ordinary close: no THE END, no terminal notice, and the night's
    rest beat narrates as always."""
    captured = _capture_prompt(monkeypatch)
    opened = _open(client, _uid('ns'), _uid('day'),
                   events=_events_with_night_reading())
    r = client.post(f"/episodes/{opened['episode_id']}/narrate-scene",
                    json={'event_indices': [1, 0, 2, 3, 4], 'is_last': True,
                          'fate': 'living'})
    assert r.status_code == 200, r.text
    user = _captured_user(captured)
    assert '=== THE END ===' not in user
    assert 'FINAL DAY STRUCTURE' not in user
    assert 'They made camp' in user


def test_terminal_fate_only_applies_to_the_final_scene(client, monkeypatch):
    """A mid-day scene never renders terminal, even if a fate rides the
    request — the death belongs to the day's close."""
    captured = _capture_prompt(monkeypatch)
    opened = _open(client, _uid('ns'), _uid('day'))
    r = client.post(f"/episodes/{opened['episode_id']}/narrate-scene",
                    json={'event_indices': [1, 0], 'is_first': True,
                          'is_last': False, 'fate': 'dead_exhaustion'})
    assert r.status_code == 200, r.text
    user = _captured_user(captured)
    assert '=== THE END ===' not in user
    assert 'FINAL DAY STRUCTURE' not in user


def test_arrival_day_final_scene_carries_the_arrival_instructions(
        client, monkeypatch):
    """#223: when the episode's frame says the arc closes here, the final
    scene carries SPECIAL INSTRUCTIONS — the arrival at the destination
    and the reflection on the journey — as the batch telling did."""
    captured = _capture_prompt(monkeypatch)
    char, ref = _uid('ns'), _uid('day')
    r = client.post('/episodes', json={
        'game_id': 'middle_earth',
        'character': {'id': char, 'name': 'Celebrian'},
        'episode_ref': ref,
        'episode': {'index': 4, 'at': '1950-10-08', 'closes_arc': True},
        'arc': 'the road to Rivendell',
        'events': _events(),
    })
    assert r.status_code == 200, r.text
    ep = r.json()
    r = client.post(f"/episodes/{ep['episode_id']}/narrate-scene",
                    json={'event_indices': [1, 0, 2, 3], 'is_last': True})
    assert r.status_code == 200, r.text
    user = _captured_user(captured)
    assert 'SPECIAL INSTRUCTIONS' in user
    assert 'conclusion of the entire journey' in user


def test_arrival_instructions_wait_for_the_final_scene(client, monkeypatch):
    """The arrival is narrated where it happens — a mid-day scene of the
    closing day does not jump the story to the destination."""
    captured = _capture_prompt(monkeypatch)
    char, ref = _uid('ns'), _uid('day')
    r = client.post('/episodes', json={
        'game_id': 'middle_earth',
        'character': {'id': char, 'name': 'Celebrian'},
        'episode_ref': ref,
        'episode': {'index': 4, 'at': '1950-10-08', 'closes_arc': True},
        'arc': 'the road to Rivendell',
        'events': _events(),
    })
    assert r.status_code == 200, r.text
    ep = r.json()
    r = client.post(f"/episodes/{ep['episode_id']}/narrate-scene",
                    json={'event_indices': [1, 0], 'is_first': True,
                          'is_last': False})
    assert r.status_code == 200, r.text
    assert 'conclusion of the entire journey' not in _captured_user(captured)
