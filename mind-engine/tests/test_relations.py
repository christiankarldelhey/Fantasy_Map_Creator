# ============================================================================
# Relations — the subject-level sediment (ADR 0017)
# ----------------------------------------------------------------------------
# Seeded at provisioning from preset leans and stanced starter beliefs;
# moved ONLY by perceived events (sediment) — the narrowest subject takes
# the whole delta, broader ones a splash. The felt reading bends through
# the standing relation; quiet episodes cool every relation toward
# indifference.
# ============================================================================
import uuid

import pytest
from fastapi.testclient import TestClient

import app.main as main_module
from app.db import SessionLocal
from app.mind.tables import (
    Memory, Mind, MindPreset, Episode, PresetLean, PresetStarterBelief,
    Relation,
)
from conftest import open_state


@pytest.fixture()
def client():
    return TestClient(main_module.app)


def _uid(prefix):
    return f'{prefix}-{uuid.uuid4().hex[:8]}'


def _open(client, char, events, ref='d1', preset=None):
    character = {'id': char}
    if preset:
        character['preset'] = preset
    r = client.post('/episodes', json={
        'game_id': 'middle_earth', 'character': character,
        'episode_ref': ref, 'events': events,
    })
    assert r.status_code == 200, r.text
    return r.json()


def _open_and_close(client, char, ref, events, preset=None):
    opened = _open(client, char, events, ref, preset)
    c = client.post(f"/episodes/{opened['episode_id']}/close", json={})
    assert c.status_code == 200, c.text
    return opened, c.json()


def _encounter(ep, entity='red_foxes', family='foxes', etype='carnivores',
               form='aid_or_trade', outcome=None, danger=None,
               intensity=None):
    data = {'entity': entity, 'entity_type': etype, 'form': form}
    if family:
        data['family'] = family
    if outcome:
        data['outcome'] = outcome
    if danger is not None:
        data['danger'] = danger
    if intensity is not None:
        data['intensity'] = intensity
    return {
        'type': 'encounter',
        'when': {},
        'data': data,
    }


def _preset_with(**children):
    """A preset carrying whatever rows the caller declares."""
    session = SessionLocal()
    slug = _uid('preset')
    preset = MindPreset(game_id='middle_earth', slug=slug, name=slug)
    session.add(preset)
    session.flush()
    for row in children.get('leans', []):
        session.add(PresetLean(preset_id=preset.id, **row))
    for row in children.get('beliefs', []):
        session.add(PresetStarterBelief(preset_id=preset.id, **row))
    session.commit()
    session.close()
    return slug


def _relation(char, subject):
    session = SessionLocal()
    row = (
        session.query(Relation)
        .filter_by(character_id=char, subject=subject)
        .one_or_none()
    )
    out = None
    if row is not None:
        out = {d: getattr(row, d) for d in
               ('affection', 'trust', 'fear', 'familiarity')}
        out.update(origin=row.origin, feeling=row.feeling,
                   last_fed=row.last_fed_episode)
    session.close()
    return out


def _episode_mood(char, episode_index=0):
    session = SessionLocal()
    moods = (
        session.query(Episode.mood)
        .filter_by(character_id=char)
        .order_by(Episode.created_at)
        .all()
    )
    session.close()
    return moods[episode_index][0]


def _relations(char):
    session = SessionLocal()
    rows = session.query(Relation).filter_by(character_id=char).all()
    out = {
        r.subject: {d: getattr(r, d) for d in
                    ('affection', 'trust', 'fear', 'familiarity')}
        for r in rows
    }
    session.close()
    return out


def _perceived(char, item_index=0):
    session = SessionLocal()
    days = (
        session.query(Episode.perceived_day)
        .filter_by(character_id=char)
        .order_by(Episode.created_at)
        .all()
    )
    session.close()
    return days[0][0][item_index]


def test_lean_seeds_the_relation(client):
    """'orcs' feared AND hated — the preset's authored lean lands as the
    mind's seed Relation before any lived contact."""
    slug = _preset_with(leans=[
        {'subject': 'tag:entity_type:orcs', 'fear': 0.5,
         'affection': -0.4},
    ])
    char = _uid('seeded')
    _open(client, char, [{'type': 'travel', 'when': {},
                          'data': {}}], preset=slug)
    rel = _relation(char, 'tag:entity_type:orcs')
    assert rel['fear'] == pytest.approx(0.5)
    assert rel['affection'] == pytest.approx(-0.4)
    assert rel['origin'] == 'seed'


def test_stanced_belief_seeds_affection(client):
    """The numeric shadow of an authored prejudice: a starter belief's
    stance seeds the same subject's Relation as affection."""
    slug = _preset_with(beliefs=[
        {'kind': 'other', 'statement': 'I do not trust dwarves',
         'strength': 3, 'tags': [], 'boosts': {},
         'subject': ['tag:entity_type:dwarves'], 'stance': -0.6,
         'source': 'heard'},
    ])
    char = _uid('dwarfseed')
    _open(client, char, [{'type': 'travel', 'when': {},
                          'data': {}}], preset=slug)
    rel = _relation(char, 'tag:entity_type:dwarves')
    assert rel['affection'] == pytest.approx(-0.6)
    assert rel['origin'] == 'heard'


def test_event_sediments_entity_and_splashes_the_kind(client):
    """Meeting THIS fox feeds her row whole; 'carnivores' accrete the
    splash share."""
    char = _uid('sediment')
    _open_and_close(client, char, 'd1', [_encounter(1)])
    rels = _relations(char)
    entity = rels['entity:red_foxes']
    kind = rels['tag:entity_type:carnivores']
    # aid_or_trade {affection .15, trust .3} x .5 + entity:* fam .1 x .3,
    # then the close tick cools the whole sediment a share.
    assert entity['trust'] == pytest.approx(0.15, abs=0.01)
    assert entity['affection'] == pytest.approx(0.075, abs=0.01)
    assert entity['familiarity'] == pytest.approx(0.03, abs=0.01)
    assert kind['trust'] == pytest.approx(0.15 * 0.3, abs=0.01)
    assert kind['affection'] == pytest.approx(0.075 * 0.3, abs=0.01)


def test_the_standing_relation_bends_the_landing(client):
    """A favour over a hated subject lands damped — the world gave aid;
    the prejudice made it smaller (1 + k·affection, same dim)."""
    slug = _preset_with(leans=[
        {'subject': 'family:wargs', 'affection': -0.6},
    ])
    char = _uid('hated')
    _open_and_close(client, char, 'd1', [
        _encounter(1, entity='wargs', family='wargs', etype='carnivores',
                   form='aid_or_trade'),
    ], preset=slug)
    item = _perceived(char)
    # aid_or_trade is objectively good; over the hated wargs it lands
    # smaller — affection delta x (1 + .5 x -.6) = x .7.
    assert 0 < item['valence'] < item['world_valence']


def test_unnoticed_means_never_happened(client):
    """A contact slept through sediments nothing — no relation grows.
    Observed activity is not intrusive: at night the check never runs,
    the mind is asleep — deterministic 'unnoticed', no roll needed."""
    char = _uid('asleep')
    night = _encounter(1, form='observed_activity')
    night['when']['phase'] = 'night'
    night['data']['check'] = {'skill': 'perception'}
    _open(client, char, [night])
    item = _perceived(char)
    assert item['perception'] == 'unnoticed'
    assert _relations(char) == {}


def test_contradicting_evidence_pays_resistance(client):
    """A stubborn mind (resistance .9): what confirms the hatred enters
    whole; what contradicts it is damped to a trickle."""
    slug = _preset_with(leans=[
        {'subject': 'tag:entity_type:dwarves', 'affection': -0.6},
    ])
    char = _uid('stubborn')
    _open(client, char, [{'type': 'travel', 'when': {},
                          'data': {}}], preset=slug)
    session = SessionLocal()
    mind = session.query(Mind).filter_by(character_id=char).one()
    mind.personality = {'resistance': 0.9}
    session.commit()
    session.close()

    _open_and_close(client, char, 'd2', [
        _encounter(2, entity='dwarves_of_erebor', family=None,
                   etype='dwarves', form='aid_or_trade'),
    ])
    rels = _relations(char)
    # The primary (THAT company, fresh row, standing 0) takes the whole
    # delta — nothing to contradict yet.
    assert rels['entity:dwarves_of_erebor']['trust'] == pytest.approx(
        0.15, abs=0.01)
    # The category pays splash AND resistance: the +aff splash (.0225)
    # contradicts the standing -.6 — only a tenth of it lands; +trust
    # splash meets standing 0 and lands whole.
    cat = rels['tag:entity_type:dwarves']
    assert cat['affection'] == pytest.approx(
        (-0.6 + 0.075 * 0.3 * 0.1) * 0.98, abs=0.01)
    assert cat['trust'] == pytest.approx(0.15 * 0.3, abs=0.01)


def test_relations_cool_toward_indifference(client):
    """The close tick: unfed sediment shrinks — fear lets go, love stays
    love, and neither crosses its sign."""
    char = _uid('cooling')
    _open_and_close(client, char, 'd1', [_encounter(1)])
    before = _relations(char)['entity:red_foxes']['trust']
    # A quiet day feeds nothing: the close decays the sediment a share.
    _open_and_close(client, char, 'd2', [
        {'type': 'travel', 'when': {},
         'data': {}},
    ])
    after = _relations(char)['entity:red_foxes']['trust']
    assert 0 < after < before


def test_the_sediment_watches_its_subject(client):
    """A relation loved or feared keeps its subject noticed — the
    sediment IS attention."""
    char = _uid('watcher')
    _open_and_close(client, char, 'd1', [_encounter(1)])

    session = SessionLocal()
    mind = session.query(Mind).filter_by(character_id=char).one()
    from app.mind.relations import watch_weights
    weights = watch_weights(session, mind)
    session.close()
    # trust .15 -> the foxes' tags gain attention from the relation.
    assert weights.get('entity:red_foxes', 0) > 0


def test_stanced_belief_leaves_a_conviction_memory(client):
    """The seed lands three ways (ADR 0017 · B): the written conviction
    (Belief), its numeric shadow (Relation), and the impression of
    having always held it — a conviction Memory that never rots and
    echoes its imprint back when evoked."""
    slug = _preset_with(beliefs=[
        {'kind': 'other', 'statement': 'I do not trust dwarves',
         'strength': 3, 'tags': [], 'boosts': {},
         'subject': ['tag:entity_type:dwarves'], 'stance': -0.6,
         'source': 'heard'},
    ])
    char = _uid('convict')
    _open(client, char, [{'type': 'travel', 'when': {},
                          'data': {}}], preset=slug)

    session = SessionLocal()
    mem = (
        session.query(Memory)
        .filter_by(character_id=char, kind='conviction')
        .one()
    )
    assert mem.desc == 'I do not trust dwarves'
    assert mem.depth == 'conviction'
    assert mem.mutable is True
    assert mem.consolidated is True
    assert mem.imprint == {'affection': -0.6}
    assert mem.subjects == ['tag:entity_type:dwarves']
    assert mem.feeling
    session.close()

    # Quiet episodes pass: the conviction is not a volatile impression —
    # forgetting never eats it.
    for ep in (2, 3, 4, 5):
        _open_and_close(client, char, f'd{ep}', [
            {'type': 'travel',
             'when': {},
             'data': {}},
        ])
    session = SessionLocal()
    still = (
        session.query(Memory)
        .filter_by(character_id=char, kind='conviction')
        .one()
    )
    assert still.strength == 1.0
    session.close()


def test_candidate_memory_stays_inert(client):
    """A memory stirred but not voiced is observable bookkeeping only:
    evocations and last_evoked recorded, but no strength, no re-feed —
    the Relation hears only the day's own sediment."""
    char = _uid('inert')
    _open_and_close(client, char, 'd1', [_encounter(1)])
    day1 = _relations(char)['entity:red_foxes']['trust']
    _open_and_close(client, char, 'd2', [_encounter(2)])

    session = SessionLocal()
    ep = (
        session.query(Episode)
        .filter_by(character_id=char, episode_idx=2)
        .one()
    )
    mem = (
        session.query(Memory)
        .filter_by(character_id=char, kind='episodic')
        .first()
    )
    session.close()
    lens_eval = ep.lens_eval or {}
    assert mem.id in lens_eval['evoked']
    assert mem.id not in lens_eval['voiced']
    assert mem.evocations == 1 and mem.voiced == 0
    day2 = _relations(char)['entity:red_foxes']['trust']
    # Only the day's own feed (.15) and the overnight decay — no echo.
    assert day2 == pytest.approx((day1 / 0.98 + 0.15) * 0.98, abs=0.02)


def test_voiced_memory_refeeds_the_relation(client):
    """Only a voiced memory bleeds back: the day carries it into the
    brief, and its imprint lands on the Relation a second time —
    smaller (EVOKE_SHARE), through the same sediment rule."""
    char = _uid('echo')
    control = _uid('noecho')
    # Both walk the same two days; the control's day-2 foxes are ones
    # the day-1 memory never met — same sediment, no echo.
    _open_and_close(client, char, 'd1', [_encounter(1)])
    day1 = _relations(char)['entity:red_foxes']['trust']
    _open_and_close(client, char, 'd2', [
        _encounter(2, form='attacks', intensity=4),
    ])
    _open_and_close(client, control, 'd1', [_encounter(1)])
    _open_and_close(client, control, 'd2', [
        _encounter(2, entity='grey_foxes', form='attacks', intensity=4),
    ])

    session = SessionLocal()
    ep = (
        session.query(Episode)
        .filter_by(character_id=char, episode_idx=2)
        .one()
    )
    mem = (
        session.query(Memory)
        .filter_by(character_id=char, kind='episodic')
        .first()
    )
    session.close()
    assert mem.id in (ep.lens_eval or {})['voiced']
    assert mem.voiced == 1

    a = _relations(char)['entity:red_foxes']['trust']
    b = _relations(control)['entity:grey_foxes']['trust']
    # A ≈ day-1 trust + echo + the attack's feed; B ≈ the attack's feed
    # only — the margin over B is day-1 PLUS the voiced echo.
    assert a - b > day1


def test_a_meal_feeds_the_food_itself(client):
    """The mushrooms are a subject: the day's comfort lands on THEM
    (primary), the land only hears the splash — 'she came to love the
    mushrooms', not 'she came to love Rhovanion's mushrooms'."""
    char = _uid('mushroom')
    _open_and_close(client, char, 'd1', [{
        'type': 'meal',
        'when': {},
        'where': {'region': 'Rhovanion'},
        'data': {'food': 'mushrooms', 'drink': 'ale',
                 'reading': 'mushrooms fried in butter'},
    }])
    rels = _relations(char)
    assert 'tag:food:mushrooms' in rels
    # type:meal {aff .15} x .4 + tag:food:* {aff .1} x .3 = .09 on the
    # food (primary); the drink hears the splash. The land hears
    # nothing — a meal is not about Rhovanion: context subjects (the
    # land, the kind of place) feed only when the event is about them.
    food = rels['tag:food:mushrooms']['affection']
    assert food > rels['tag:drink:ale']['affection']
    assert 'region:Rhovanion' not in rels


def test_monotony_sours_the_daily_bread(client):
    """The same bread every day wears on the bread itself: the streak's
    pressure sediments negative affection on the food's Relation. A
    bread that comforted early on resists (the standing Relation dams
    the wear through the same contradiction mechanism as any evidence),
    but the curve turns — 'the fruit-bread again' starts becoming
    'the fruit-bread, ugh'."""
    char = _uid('soured')
    curve = []
    for ep in range(1, 7):
        _open_and_close(client, char, f'd{ep}', [{
            'type': 'meal',
            'when': {},
            'data': {'food': 'fruit-bread',
                     'reading': 'fruit-bread again'},
        }])
        curve.append(
            _relation(char, 'tag:food:fruit-bread')['affection'])
    # Growth while the bread is still a comfort (days 1-3), then the
    # streak's sediment eats the climb back — the wear wins the trend.
    assert curve[2] > curve[0]
    assert curve[5] < curve[3]


def test_the_place_accretes_its_own_relation(client):
    """Esgaroth is a subject apart from Rhovanion: seeing it and
    sleeping there feed 'place:esgaroth' — the town, not the land."""
    char = _uid('esgaroth')
    _open_and_close(client, char, 'd1', [{
        'type': 'land',
        'when': {'phase': 'morning'},
        'where': {'region': 'Rhovanion'},
        'data': {'subtype': 'place', 'place': 'esgaroth', 'kind': 'town',
                 'tags': ['settlement', 'sighted'],
                 'reading': 'Esgaroth on the lake'},
    }])
    rel = _relation(char, 'place:esgaroth')
    assert rel is not None
    assert rel['familiarity'] > 0
    # The kind accretes too — 'towns' as a category (a lower shelf).
    kind = _relation(char, 'tag:kind:town')
    assert kind is not None
    assert kind['familiarity'] < rel['familiarity']


def test_the_standing_self_speaks_in_scene(client, monkeypatch):
    """A mind that has met orcs carries them — and the fear SPEAKS where
    the world touches it: the narrated prompt's afternoon block carries
    the disposition, the lens header does not. Nothing floats."""
    import app.mind.routes as routes_module
    monkeypatch.setattr(
        routes_module, 'generate_narrative',
        lambda *a, **k: {
            'text': 'narrated', 'ia_provider': 'test',
            'temperature': 0.7, 'frequency_penalty': 0.0,
            'presence_penalty': 0.0, 'top_p': 1.0,
        },
    )
    char = _uid('inscene')
    _open_and_close(client, char, 'd1', [{
        'type': 'encounter',
        'when': {'phase': 'afternoon'},
        'data': {'entity': 'orcs', 'entity_type': 'orcs',
                 'form': 'attacks', 'danger': 3,
                 'reading': 'orcs — attacked without warning'},
    }])
    r = client.post('/episodes', json={
        'game_id': 'middle_earth', 'character': {'id': char},
        'episode_ref': 'd2',
        'episode': {'index': 2, 'at': '1950-01-21'},
        'events': [{
            'type': 'encounter',
            'when': {'phase': 'afternoon'},
            'data': {'entity': 'orcs', 'entity_type': 'orcs',
                     'form': 'drifts_closer',
                     'reading': 'orc-sign in the mud by the water'},
        }],
    })
    assert r.status_code == 200, r.text
    ep_id = r.json()['episode_id']
    n_events = len(client.get(f'/episodes/{ep_id}').json().get('events') or [])
    r = client.post(f"/episodes/{ep_id}/narrate-scene", json={
        'event_indices': list(range(n_events)),
        'is_first': True, 'is_last': True,
    })
    assert r.status_code == 200, r.text
    user = r.json()['prompt']['user']
    assert 'What the world has made of them' not in user
    assert user.index('feared, and hated for it') > user.index('drifts_closer'), user


def test_an_untouched_disposition_waits_for_the_quietest_hour(client):
    """The fear no event touches is not dropped: it speaks in the day's
    emptiest hour — the camp night, where reflection lives."""
    from app.mind.lens import disposition_beats
    disps = [{'subject': 'entity:orcs',
              'line': 'orcs tighten their chest before they mean to'}]
    items = [
        {'when': {'phase': 'morning'}, 'subjects': ['tag:food:bread']},
        {'when': {'phase': 'afternoon'},
         'subjects': ['place:old_ford', 'region:rhovanion']},
    ]
    beats = disposition_beats(disps, items)
    assert list(beats) == ['night']


def test_the_day_turns_at_the_ford(client):
    """A kind morning and a grim afternoon: the arc carries both — the
    day is not one number — and the turn names the afternoon and what
    darkened it."""
    char = _uid('turn')
    opened, _ = _open_and_close(client, char, 'd1', [
        {
            'type': 'meal',
            'when': {'phase': 'morning'},
            'data': {'food': 'mushrooms',
                     'reading': 'mushrooms fried in butter'},
        },
        {
            'type': 'encounter',
            'when': {'phase': 'afternoon'},
            'where': {'region': 'Rhovanion', 'place': 'old_ford'},
            'data': {'entity': 'orcs', 'entity_type': 'orcs',
                     'form': 'attacks', 'danger': 3,
                     'reading': 'orcs — attacked without warning'},
        },
    ])
    mood = _episode_mood(char)
    arc = mood.get('arc') or []
    assert [p['phase'] for p in arc] == ['morning', 'afternoon']
    assert arc[0]['valence'] > 0 > arc[1]['valence']
    turn = mood.get('turn')
    assert turn is not None
    assert turn['phase'] == 'afternoon'
    assert turn['cause'] == 'orcs — attacked without warning'
    # And it ships: the episode's mood carries the plot to the
    # narrator ('mood' stays the running mood — how she stands now).
    day_mood = open_state(client, opened)['mood']
    assert day_mood['turn']['phase'] == 'afternoon'
    assert len(day_mood['arc']) == 2


def test_a_shade_names_the_counter_current():
    """A good day dimmed by a melancholy tower — the pull that did not
    turn the mood still whispers: a shade, not a turn."""
    from types import SimpleNamespace
    from app.mind.lens import episode_mood
    items = [
        {'type': 'land', 'when': {'phase': 'morning'}, 'source': 'world',
         'reading': 'the downs ran gold with buttercups',
         'valence': 0.4, 'salience': 0.5, 'imprint': {},
         'mood_pull': [{'word': 'settled',
                        'target': {'valence': 0.5, 'arousal': 0.0},
                        'gain': 0.1}]},
        {'type': 'land', 'when': {'phase': 'afternoon'}, 'source': 'world',
         'subject': 'place:old_tower',
         'reading': 'a roofless watch-tower on the hill',
         'valence': -0.2, 'salience': 0.5, 'imprint': {},
         'mood_pull': [{'word': 'melancholy',
                        'target': {'valence': -0.6, 'arousal': -0.2},
                        'gain': 0.2}]},
    ]
    mind = SimpleNamespace(mood={'valence': 0.5, 'arousal': 0.0})
    mood = episode_mood(None, None, items, mind=mind)
    shades = mood.get('shades') or []
    assert [s['word'] for s in shades] == ['melancholy']
    assert shades[0]['phase'] == 'afternoon'
    assert shades[0]['swing'] < 0
    assert shades[0]['subject'] == 'place:old_tower'
    # The good day stands: the pull moved it without turning it.
    assert mood.get('turn') is None
    assert mood['valence'] > 0


def test_what_happened_at_a_place_marks_the_place(client):
    """The orcs attacked AT the ford: 'where.place' makes the ford a
    secondary subject — it hears a splash of the meeting's fear, not
    the full share the orcs get. You do not hate the ford like the
    orcs, but you cross it warier."""
    char = _uid('fordmark')
    _open_and_close(client, char, 'd1', [{
        'type': 'encounter',
        'when': {'phase': 'afternoon'},
        'where': {'region': 'Rhovanion', 'place': 'old_ford'},
        'data': {'entity': 'orcs', 'entity_type': 'orcs',
                 'form': 'attacks', 'danger': 3,
                 'reading': 'orcs — attacked without warning'},
    }])
    orcs = _relation(char, 'entity:orcs')
    ford = _relation(char, 'place:old_ford')
    assert orcs['fear'] > 0.3
    assert 0 < ford['fear'] < orcs['fear']
    # The splash is a share, not a copy — the place is marked, not blamed.
    assert ford['fear'] == pytest.approx(orcs['fear'] * 0.3, abs=0.05)


def test_sighted_far_barely_touches(client):
    """A city glimpsed from afar is a sighting, not contact — its
    Relation accretes a sighting's share, not a visit's."""
    char = _uid('far')
    _open_and_close(client, char, 'd1', [{
        'type': 'land',
        'when': {'phase': 'morning'},
        'where': {'region': 'Rhovanion'},
        'data': {'subtype': 'place', 'place': 'esgaroth', 'kind': 'town',
                 'sighted_far': True, 'intensity': 0,
                 'tags': ['settlement']},
    }])
    rel = _relation(char, 'place:esgaroth')
    assert rel is not None
    assert rel['familiarity'] < 0.05  # a glimpse, not an entry


def _session_with_relations(char, *rels):
    session = SessionLocal()
    for r in rels:
        session.add(Relation(
            game_id='middle_earth', character_id=char, **r))
    session.flush()
    return session


def test_the_fresh_fear_outranks_the_saturated_gear():
    """The weight of the experience: a fear the road fed yesterday
    speaks ahead of a fondness that sedimented long ago — the daily
    waterskin should not outrank the troll."""
    from types import SimpleNamespace

    from app.mind.lens import inner_lines
    char = _uid('weight')
    session = _session_with_relations(
        char,
        {'subject': 'tag:drink:waterskin', 'feeling': 'fondness',
         'affection': 0.98, 'last_fed_episode': 3},
        {'subject': 'entity:cave_trolls', 'feeling': 'fear',
         'fear': 0.53, 'last_fed_episode': 9},
    )
    lines = inner_lines(
        session, SimpleNamespace(character_id=char), as_of_episode=10)
    assert lines[0]['subject'] == 'entity:cave_trolls'
    session.rollback()
    session.close()


def test_what_already_spoke_rests_a_few_days():
    """A disposition the prompt already voiced is damped — the same
    warmth does not narrate every chapter."""
    from types import SimpleNamespace

    from app.mind.lens import inner_lines
    char = _uid('said')
    session = _session_with_relations(
        char,
        {'subject': 'tag:food:road_bread', 'feeling': 'fondness',
         'affection': 0.9, 'last_surfaced_episode': 9},
        {'subject': 'tag:drink:good_ale', 'feeling': 'fondness',
         'affection': 0.6},
    )
    lines = inner_lines(
        session, SimpleNamespace(character_id=char), as_of_episode=10)
    assert lines[0]['subject'] == 'tag:drink:good_ale'
    session.rollback()
    session.close()


def test_a_tag_is_never_a_display_name():
    """A display_name carrying the tag separator is the tag itself, not a
    name — feed() drops it so the Lens humanizes the slug instead of
    reading 'entity:orc-scout' aloud."""
    from app.mind.relations import feed
    char = _uid('display')
    session = SessionLocal()
    row = feed(
        session, 'middle_earth', char, 'entity:orc-scout',
        {'fear': 0.5}, display_name='entity:orc-scout')
    assert row.display_name is None
    row2 = feed(
        session, 'middle_earth', char, 'entity:cave_trolls',
        {'fear': 0.5}, display_name='Cave-trolls')
    assert row2.display_name == 'Cave-trolls'
    session.rollback()
    session.close()


def test_the_prompt_marks_what_it_voiced():
    """_merged_beats records last_surfaced_episode on every disposition
    it handed the narrator — feeding the rest above. Idempotent under
    re-narration of the same episode."""
    from types import SimpleNamespace

    from app.mind.routes import _merged_beats
    char = _uid('surfaced')
    session = _session_with_relations(
        char,
        {'subject': 'tag:drink:waterskin', 'feeling': 'fondness',
         'affection': 0.9},
    )
    episode = SimpleNamespace(
        brief=None, perceived_day=[], episode_idx=10,
        game_id='middle_earth', needs_active=[])
    _merged_beats(session, episode,
                  SimpleNamespace(character_id=char, wiring=None))
    rel = session.query(Relation).filter_by(
        character_id=char, subject='tag:drink:waterskin').one()
    assert rel.last_surfaced_episode == 10
    session.rollback()
    session.close()


def test_the_land_never_takes_a_strangers_splash(client):
    """Wolves hunted in Ered Luin are the wolves' guilt — the land hears
    nothing. Only an event the land IS about (its own weather, the
    crossing itself) sediments on it."""
    char = _uid('context')
    _open_and_close(client, char, 'd1', [{
        'type': 'encounter',
        'when': {'phase': 'afternoon'},
        'where': {'region': 'ered_luin'},
        'data': {'reading': 'wolves circled the camp'},
        'tags': ['entity:wolves', 'tag:form:stalks'],
    }])
    assert _relation(char, 'region:ered_luin') is None


def test_the_land_owns_the_event_that_is_about_it(client):
    """A hard crossing IS about the land — no narrower actor exists, so
    the delta lands on it whole (not a splash): the land earns the
    feeling its own day produced."""
    char = _uid('owns')
    _open_and_close(client, char, 'd1', [{
        'type': 'land',
        'when': {'phase': 'morning'},
        'where': {'region': 'talath_muil'},
        'data': {'subtype': 'region', 'name': 'Talath Muil',
                 'tags': ['hostile'],
                 'reading': 'the fens of Talath Muil closed in'},
    }])
    rel = _relation(char, 'region:talath_muil')
    assert rel is not None
    assert rel['fear'] > 0


def test_a_standing_feeling_names_its_biggest_cause():
    """'Ered Luin — feared, and hated for it' narrates as noise without
    the why — the disposition cites the most important memory that
    agrees with where the feeling points."""
    from types import SimpleNamespace

    from app.mind.lens import inner_lines
    char = _uid('cause')
    session = SessionLocal()
    session.add(Relation(
        game_id='middle_earth', character_id=char,
        subject='region:ered_luin', feeling='feared and hated',
        fear=0.7, affection=-0.5, familiarity=0.4))
    session.add(Memory(
        id=f'mem-{char}-w', game_id='middle_earth', character_id=char,
        tags=['region:ered_luin'], desc='the warg pack came at dusk',
        valence=-0.7, importance=0.8, kind='episodic', episode_ids=[1]))
    session.add(Memory(
        id=f'mem-{char}-s', game_id='middle_earth', character_id=char,
        tags=['region:ered_luin'], desc='a kind sunrise over the peaks',
        valence=0.6, importance=0.9, kind='episodic', episode_ids=[2]))
    session.flush()
    lines = inner_lines(
        session, SimpleNamespace(
            character_id=char, game_id='middle_earth'),
        as_of_episode=10)
    line = next(l for l in lines if l['subject'] == 'region:ered_luin')
    # The warm sunrise outranks the wargs in importance, but it does
    # not explain a fear — the dark day does.
    assert 'the warg pack came at dusk' in line['line']
    session.rollback()
    session.close()
