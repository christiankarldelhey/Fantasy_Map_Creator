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
