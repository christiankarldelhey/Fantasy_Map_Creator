# Interim perceive (Wave C) — outcome events sediment mid-day so the next
# choose reads the evolved Mind; ids make every blow count once.
import random
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

import app.main as main_module
from app.db import SessionLocal
from app.mind.choosing import choose
from app.mind.perceive import perceive_events
from app.mind.tables import Detector, Mind, Need, Relation


GAME = 'interim_test'


def _uid():
    return f'c-{uuid.uuid4().hex[:8]}'


@pytest.fixture()
def client():
    return TestClient(main_module.app)


@pytest.fixture()
def mind():
    char = _uid()
    s = SessionLocal()
    s.add(Mind(game_id=GAME, character_id=char,
               preset_slug='test', personality={}))
    s.commit()
    s.close()
    yield char
    s = SessionLocal()
    s.execute(delete(Mind).where(
        Mind.game_id == GAME, Mind.character_id == char))
    s.execute(delete(Relation).where(
        Relation.game_id == GAME, Relation.character_id == char))
    s.execute(delete(Need).where(
        Need.game_id == GAME, Need.character_id == char))
    s.commit()
    s.close()


def _ev(eid, form='attacks', npc='hal', name='Hal'):
    return {
        'id': eid, 'type': 'interaction',
        'when': {'hour': 20.5, 'phase': 'night'},
        'data': {'form': form, 'npc': npc, 'npc_name': name},
    }


def _post_perceive(client, char, events, character=None):
    return client.post(
        f'/mind/minds/{char}/perceive',
        json={'game_id': GAME, 'events': events, 'character': character},
    )


def _relation_fear(char, subject):
    s = SessionLocal()
    row = s.query(Relation).filter_by(
        game_id=GAME, character_id=char, subject=subject).one_or_none()
    s.close()
    return row.fear if row else 0.0


def test_interim_event_sediments_relation(client, mind):
    res = _post_perceive(client, mind, [_ev('d1:sit:x:stay')])
    assert res.status_code == 200
    assert res.json()['perceived'] == 1
    assert _relation_fear(mind, 'entity:hal') > 0


def test_same_event_id_never_double_feeds(client, mind):
    _post_perceive(client, mind, [_ev('d1:sit:x:stay')])
    fear_once = _relation_fear(mind, 'entity:hal')
    res = _post_perceive(client, mind, [_ev('d1:sit:x:stay')])
    assert res.json()['skipped'] == 1
    assert _relation_fear(mind, 'entity:hal') == fear_once


def test_perceived_then_choose_reads_evolved_state(client, mind):
    # The orc attacked at dusk; the shelter offer after should lean away.
    _post_perceive(client, mind, [_ev('d1:sit:orc:defy', npc='orc', name='Orc')])
    s = SessionLocal()
    out = choose(
        s,
        s.query(Mind).filter_by(game_id=GAME, character_id=mind).one(),
        GAME, mind,
        [{'situation_id': 's:2', 'subject': 'entity:orc', 'options': [
            {'interaction_id': 'i:talk', 'act': 'talk'},
            {'interaction_id': 'i:walk', 'act': 'avoid'},
        ]}],
        rng=random.Random(1),
    )
    # fear sedimented on 'entity:orc' — away-acts gain weight
    pick = out['choices'][0]
    rel = next(w for w in pick['weights'] if w['interaction_id'] == 'i:walk')
    talk = next(w for w in pick['weights'] if w['interaction_id'] == 'i:talk')
    assert rel['weight'] > talk['weight']


def test_felt_ids_skip_sediment_but_still_annotate(client, mind):
    _post_perceive(client, mind, [_ev('d1:sit:x:stay')])
    fear_once = _relation_fear(mind, 'entity:hal')
    s = SessionLocal()
    m = s.query(Mind).filter_by(
        game_id=GAME, character_id=mind).one()
    felt = set((m.counters or {}).get('felt_event_ids') or [])
    items = perceive_events(
        s, GAME, m, [_ev('d1:sit:x:stay')], felt_ids=felt,
    )
    s.commit()
    assert _relation_fear(mind, 'entity:hal') == fear_once
    assert items[0]['salience'] >= 0  # annotated, not re-fed


def test_no_id_events_sediment_unconditionally(client, mind):
    res = _post_perceive(client, mind, [
        {'type': 'interaction', 'when': {},
         'data': {'form': 'attacks', 'npc': 'hal', 'npc_name': 'Hal'}},
    ])
    assert res.status_code == 200
    assert _relation_fear(mind, 'entity:hal') > 0


def test_missing_mind_is_noop(client):
    res = _post_perceive(client, 'no-such', [_ev('e:1')])
    assert res.status_code == 200
    assert res.json()['perceived'] == 0


# ---------------------------------------------------------------------------
# ADR-0023 — mid-episode perception: with the episode open, events are lived
# now. They join the episode's events doc and annotate into perceived_day,
# so the close consolidates the day whole.
# ---------------------------------------------------------------------------

def _open_episode(client, char, events):
    r = client.post('/episodes', json={
        'game_id': GAME,
        'character': {'id': char, 'name': 'Celebrian'},
        'episode_ref': f'day-{uuid.uuid4().hex[:6]}',
        'episode': {'index': 4, 'at': '1950-10-08'},
        'events': events,
    })
    assert r.status_code == 200, r.text
    return r.json()


def _episode_row(ep_id):
    s = SessionLocal()
    from app.mind.tables import Episode
    ep = s.get(Episode, ep_id)
    out = (list(ep.events or []), list(ep.perceived_day or []), ep.status)
    s.close()
    return out


def _encounter_event(eid, outcome=None):
    data = {
        'form': 'attacks', 'entity': 'jackals', 'entity_name': 'Jackals',
        'entity_type': 'carnivores',
        'substance': {'attitude': 'It comes low and fast.'},
    }
    if outcome:
        data['outcome'] = outcome
    return {
        'id': eid, 'type': 'encounter',
        'when': {'hour': 15.0, 'phase': 'afternoon'},
        'data': data,
    }


def test_perceive_with_open_episode_appends_events_and_perceived_day(
        client, mind):
    opened = _open_episode(client, mind, [
        {'type': 'land', 'when': {'phase': 'morning'},
         'data': {'subtype': 'region', 'name': 'the heath'}},
    ])
    ep_id = opened['episode_id']
    before_events, before_perceived, _ = _episode_row(ep_id)
    res = _post_perceive(client, mind, [_encounter_event('d4:enc:jackals')])
    assert res.status_code == 200, res.text
    assert res.json()['perceived'] == 1
    events, perceived, status = _episode_row(ep_id)
    assert len(events) == len(before_events) + 1
    assert events[-1]['data']['entity'] == 'jackals'
    assert len(perceived) > len(before_perceived)
    assert perceived[-1]['type'] == 'encounter'


def test_mid_episode_perception_feeds_the_relation_once(client, mind):
    opened = _open_episode(client, mind, [
        {'type': 'land', 'when': {'phase': 'morning'},
         'data': {'subtype': 'region', 'name': 'the heath'}},
    ])
    _post_perceive(client, mind, [_encounter_event('d4:enc:jackals')])
    fear_once = _relation_fear(mind, 'entity:jackals')
    assert fear_once > 0
    # The resolved re-send supersedes the events doc but never re-feeds.
    res = _post_perceive(
        client, mind, [_encounter_event('d4:enc:jackals', outcome='wounded')])
    assert res.json()['perceived'] == 0
    assert _relation_fear(mind, 'entity:jackals') == fear_once


def test_resolved_resend_supersedes_the_events_doc_without_duplicating(
        client, mind):
    opened = _open_episode(client, mind, [
        {'type': 'land', 'when': {'phase': 'morning'},
         'data': {'subtype': 'region', 'name': 'the heath'}},
    ])
    ep_id = opened['episode_id']
    _post_perceive(client, mind, [_encounter_event('d4:enc:jackals')])
    _post_perceive(
        client, mind, [_encounter_event('d4:enc:jackals', outcome='wounded')])
    events, perceived, _ = _episode_row(ep_id)
    encounters = [e for e in events if e.get('type') == 'encounter']
    assert len(encounters) == 1
    assert encounters[0]['data']['outcome'] == 'wounded'
    # The perceived day holds the one annotation — memory never doubles.
    annotated = [i for i in perceived
                 if (i or {}).get('id') == 'd4:enc:jackals']
    assert len(annotated) == 1


def test_mid_episode_events_consolidate_into_memory_at_close(client, mind):
    opened = _open_episode(client, mind, [
        {'type': 'land', 'when': {'phase': 'morning'},
         'data': {'subtype': 'region', 'name': 'the heath'}},
    ])
    ep_id = opened['episode_id']
    _post_perceive(client, mind, [_encounter_event('d4:enc:jackals')])
    c = client.post(f'/episodes/{ep_id}/close', json={})
    assert c.status_code == 200, c.text
    s = SessionLocal()
    from app.mind.tables import Memory
    rows = s.query(Memory).filter_by(
        game_id=GAME, character_id=mind).all()
    s.close()
    text = ' '.join((r.desc or '') + ' ' + ' '.join(r.tags or [])
                    for r in rows).lower()
    assert 'jackal' in text


# -- incremental evocation (ADR-0023) --------------------------------------
# Memory stirs as the day lives: an event perceived mid-episode links what
# it calls up, monotonically — later passes never unlink earlier stirrings.

from app.mind.tables import Episode, Memory


def _wolf_memory(char):
    s = SessionLocal()
    mem = Memory(
        game_id=GAME, character_id=char,
        kind='event', depth='episodic', consolidated=True,
        desc='the wolf at the ford, teeth in the torchlight',
        tags=['entity:wolf'], subjects=['entity:wolf'],
        importance=0.9, origin='lived',
    )
    s.add(mem)
    s.commit()
    mem_id = mem.id
    s.close()
    return mem_id


def _wolf_event(eid):
    return {
        'id': eid, 'type': 'encounter', 'intensity': 4,
        'when': {'hour': 12.0, 'phase': 'midday'},
        'data': {
            'entity': 'wolf', 'entity_name': 'a wolf',
            'form': 'threatens', 'intensity': 4,
            'substance': {'content': 'it blocks the road'},
        },
    }


def _episode_doc(char):
    s = SessionLocal()
    ep = s.query(Episode).filter_by(
        game_id=GAME, character_id=char, status='open').one_or_none()
    events = list(ep.events or []) if ep else []
    perceived = list(ep.perceived_day or []) if ep else []
    s.close()
    return events, perceived


def _cleanup_episode(char):
    s = SessionLocal()
    s.execute(delete(Episode).where(
        Episode.game_id == GAME, Episode.character_id == char))
    s.execute(delete(Memory).where(
        Memory.game_id == GAME, Memory.character_id == char))
    s.commit()
    s.close()


def test_incremental_perceive_evokes_memory(client, mind):
    mem_id = _wolf_memory(mind)
    try:
        opened = _open_episode(client, mind, [])
        assert opened.get('episode_id')
        res = _post_perceive(client, mind, [_wolf_event('d1:enc:wolf')])
        assert res.status_code == 200
        _, perceived = _episode_doc(mind)
        wolf_items = [
            it for it in perceived
            if (it.get('data') or {}).get('entity') == 'wolf'
        ]
        assert wolf_items, 'the wolf event never joined the perceived day'
        assert any(
            mem_id in (it.get('evoked') or []) for it in wolf_items
        ), 'the wolf memory never linked to the event that stirred it'
    finally:
        _cleanup_episode(mind)


def test_evocation_is_monotonic_across_batches(client, mind):
    mem_id = _wolf_memory(mind)
    try:
        _open_episode(client, mind, [])
        _post_perceive(client, mind, [_wolf_event('d1:enc:wolf')])
        # A second, unrelated batch: the wolf link must survive it.
        _post_perceive(client, mind, [{
            'id': 'd1:meal:1', 'type': 'meal',
            'when': {'hour': 13.0, 'phase': 'midday'},
            'data': {'food': 'bread'},
        }])
        _, perceived = _episode_doc(mind)
        wolf_items = [
            it for it in perceived
            if (it.get('data') or {}).get('entity') == 'wolf'
        ]
        assert wolf_items and any(
            mem_id in (it.get('evoked') or []) for it in wolf_items
        ), 'a later batch unlinked a memory already stirred'
    finally:
        _cleanup_episode(mind)


# -- the live brief (ADR-0023) ----------------------------------------------
# The open-time brief is built before the day arrives; the beats the
# narrator rides must key on the day as lived so far. What was silenced at
# dawn speaks once the world puts it at stake.

def test_live_brief_keys_on_the_lived_day_not_the_empty_morning(client, mind):
    mem_id = _wolf_memory(mind)
    try:
        opened = _open_episode(client, mind, [])
        ep_id = opened['episode_id']
        # At open the day is empty: the frozen brief holds no wolf line.
        s = SessionLocal()
        ep = s.get(Episode, ep_id)
        frozen_texts = [
            (l.get('text') or '')
            for part in ('day', 'carried')
            for l in ((ep.brief or {}).get(part) or [])
        ]
        s.close()
        assert not any('wolf' in t for t in frozen_texts)
        # The wolf arrives mid-day and sedimentation links the memory.
        _post_perceive(client, mind, [_wolf_event('d1:enc:wolf')])
        # The live brief rebuilds on the day as lived: the wolf is in it.
        from app.mind.routes import _live_brief
        s = SessionLocal()
        ep = s.get(Episode, ep_id)
        mind_row = s.query(Mind).filter_by(
            game_id=GAME, character_id=mind).one()
        live = _live_brief(s, ep, mind_row)
        s.close()
        live_texts = [
            (l.get('text') or '')
            for part in ('day', 'carried')
            for l in (live.get(part) or [])
        ]
        focus_text = (live.get('focus') or {}).get('text') or ''
        assert any('wolf' in t for t in live_texts) or 'wolf' in focus_text, (
            f'the live brief ignores what the day brought: {live_texts}'
        )
    finally:
        _cleanup_episode(mind)


def _outcome_ev(eid, intensity=4):
    """A wound taken defying wolves: the body's maximum hit, feared."""
    return {
        'id': eid, 'type': 'outcome',
        'when': {'hour': 15.0, 'phase': 'afternoon'},
        'where': {'region': 'Eriador'},
        'act': 'defy', 'intensity': intensity,
        'tags': ['tag:felt:afraid', 'tag:outcome:failure'],
        'data': {'form': 'attacks', 'npc': 'wolves', 'npc_name': 'Wolves'},
    }


def test_perceive_reports_the_running_mood(client, mind):
    """Mood at the moment is derived, never stored: after a frightening
    wound lands mid-day, the perceive response carries where the mood
    NOW stands — off the morning's entering position, through the pulls
    the day has accumulated so far."""
    r = client.post('/episodes', json={
        'game_id': GAME,
        'character': {'id': mind},
        'episode_ref': 'd1',
        'events': [],
    })
    assert r.status_code == 200, r.text
    res = _post_perceive(client, mind, [_outcome_ev('d1:sit:wolves:defy')])
    assert res.status_code == 200
    body = res.json()
    assert 'mood' in body, body
    mood = body['mood']
    assert mood is not None
    assert mood['valence'] < 0.0
    assert mood['arousal'] > 0.0
    assert mood['dominant']


def test_open_episode_reports_the_entering_mood(client, mind):
    """The episode open tells the host where the mood stands at dawn —
    the entering position the day's first resolutions read, before any
    perceive has landed. Yesterday's fear carries into today's first
    encounter: the word must be there from the first moment."""
    r = client.post('/episodes', json={
        'game_id': GAME,
        'character': {'id': mind},
        'episode_ref': 'd1',
        'events': [],
    })
    assert r.status_code == 200, r.text
    body = r.json()
    assert 'mood' in body, body
    mood = body['mood']
    assert mood is not None
    assert 'valence' in mood and 'arousal' in mood
    assert mood['dominant']


def test_the_days_landing_survives_the_close(client, mind):
    """ADR-0024 golden-journey bug: a terrified afternoon must still be
    in the body the next morning — the spring walks a SHARE home
    overnight, not all of it. Before the fix the day's landing was
    never written: close only regressed whatever the dawn skeleton had
    left, so cross-day mood continuity was the body's alone and every
    traveller woke identical."""
    op = client.post('/episodes', json={
        'game_id': GAME,
        'character': {'id': mind},
        'episode_ref': 'd1',
        'episode': {'index': 1, 'at': '1950-11-24'},
        'condition': {'energy': 90, 'shadow': 10},
        'events': [],
    })
    assert op.status_code == 200, op.text
    ep = op.json()['episode_id']
    res = _post_perceive(client, mind, [{
        'id': 'd1:sit:wolf:face_them_down', 'type': 'outcome', 'act': 'defy',
        'when': {'phase': 'afternoon', 'hour': 15},
        'where': {'region': 'Eriador'},
        'reading': 'They come in low from two sides, and it is a shuffling, snapping retreat.',
        'tags': ['risk:bold', 'felt:afraid'], 'intensity': 3,
        'data': {'entity': 'wolves', 'entity_name': 'Wolves', 'outcome': 'failure'},
    }], character={'energy': 85, 'shadow': 15})
    assert res.json()['perceived'] == 1
    cl = client.post(f'/episodes/{ep}/close', json={
        'game_id': GAME, 'outcome': {},
    })
    assert cl.status_code == 200, cl.text
    s = SessionLocal()
    row = s.query(Mind).filter_by(game_id=GAME, character_id=mind).one()
    mood = row.mood or {}
    s.close()
    # The fear signature: negative valence AND lifted arousal — a share
    # of the afternoon's displacement, not the dawn's flat zero.
    assert mood.get('valence', 0.0) < -0.05, f'valence did not carry: {mood}'
    assert mood.get('arousal', 0.0) > 0.1, f'arousal did not carry: {mood}'
