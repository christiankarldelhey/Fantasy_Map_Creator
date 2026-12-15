# ============================================================================
# C35 — the Lens is an Episode brief with a Focus
# ----------------------------------------------------------------------------
# build_brief narrows the Mind to what touches this Episode: a Focus,
# a few lines that connect to it — split into what the Character carries
# in and what the day does to it, by phase — and every silenced candidate
# with its reason (CONTEXT.md · Lens, Focus, Belief, Memory, Need).
# ============================================================================
from types import SimpleNamespace

import pytest

from app.mind.focus import build_brief
from conftest import open_state


def _event(reading, salience, phase=None, tags=(), type_='encounter'):
    return {
        'type': type_, 'reading': reading, 'salience': salience,
        'when': {'phase': phase} if phase else {}, 'tags': list(tags),
        'perception': 'noticed',
    }


ORCS = _event(
    'orc boots, wide-spaced, a pursuit gait', 0.7, 'afternoon',
    ['type:encounter', 'entity:orc_trackers', 'tag:entity_type:orcs'],
)
SHEEP = _event(
    'a herd on the hillside', 0.35, 'morning',
    ['type:encounter', 'entity:sheep', 'tag:entity_type:herbivores'],
)
DRIZZLE = _event('a faint drizzle', 0.1, 'morning', type_='climate')


def _belief(statement, tags=(), strength=4, id_='b1'):
    return SimpleNamespace(id=id_, statement=statement, tags=list(tags),
                           strength=strength)


def test_loudest_event_is_the_focus_and_lives_in_its_phase():
    brief = build_brief([DRIZZLE, SHEEP, ORCS], [], [], [], {})
    assert brief['focus']['text'].startswith('orc boots')
    assert brief['focus']['phase'] == 'afternoon'
    assert brief['chosen_by'] == 'rules'


def test_quiet_episode_has_no_focus():
    brief = build_brief([DRIZZLE, SHEEP], [], [], [], {})
    assert brief['focus'] is None


def test_beliefs_speak_only_when_the_day_puts_them_at_stake():
    gratitude = _belief(
        'After danger passes, gratitude is the sharpest feeling.',
        tags=['tag:entity_type:orcs'], id_='g',
    )
    arnor = _belief(
        'He has spent years walking the borders of fallen Arnor.', id_='a',
    )
    brief = build_brief([ORCS], [], [gratitude, arnor], [], {})
    day_texts = [l['text'] for l in brief['day']]
    assert gratitude.statement in day_texts
    # Anchored to the moment the danger happens, never before it.
    assert next(l for l in brief['day'] if l['text'] == gratitude.statement)['phase'] == 'afternoon'
    silenced = {s['text']: s['reason'] for s in brief['silenced']}
    assert silenced[arnor.statement] == 'nothing in the Episode puts it at stake'


def test_a_belief_touched_by_words_alone_still_counts():
    meal = _belief('A warm meal and ale renew my spirit for the road ahead.', id_='m')
    inn = _event('a hot meal bought at the inn, ale and clean water', 0.5,
                 'night', ['type:rest', 'tag:lodging:paid'], type_='rest')
    brief = build_brief([inn], [], [meal], [], {})
    assert meal.statement in [l['text'] for l in brief['day']]


def test_needs_speak_when_new_worsening_or_urgent_and_carry_their_origin():
    # Past the urgency line: always speaks, with where it comes from.
    hunger = {'key': 'hunger', 'description': 'the hunger has gone from ache to companion',
              'urgency': 0.65, 'source': {'days': 3}}
    # Worsening but unconnected to the Focus: a candidate the rules let
    # go quiet (the director may still pick it).
    tired = {'key': 'exhaustion', 'description': 'the legs ask for the end',
             'urgency': 0.4, 'worsening': True}
    stable = {'key': 'thirst', 'description': 'the mouth asks',
              'urgency': 0.4}
    brief = build_brief(
        [ORCS], [], [], [hunger, tired, stable], {},
        need_origins={'hunger': '3 days without a proper meal'},
    )
    carried = [l['text'] for l in brief['carried']]
    assert 'the hunger has gone from ache to companion — 3 days without a proper meal' in carried
    silenced = {s['text']: s['reason'] for s in brief['silenced']}
    assert silenced['the mouth asks'] == 'stable and untouched by the Episode'
    assert silenced['the legs ask for the end'] == 'does not connect to the Focus'


def test_an_urgent_need_can_take_the_focus():
    starving = {'key': 'hunger', 'description': 'food crowds every thought',
                'urgency': 0.95}
    brief = build_brief([SHEEP], [], [], [starving], {})
    assert brief['focus']['kind'] == 'need'


def test_a_need_born_today_speaks_at_night_never_before():
    wound = {'key': 'wound', 'description': 'a wound still unhealed',
             'urgency': 0.35, 'is_new': True}
    brief = build_brief([ORCS], [], [], [wound], {})
    line = next(l for l in brief['day'] if l['kind'] == 'need')
    assert line['phase'] == 'night'


def test_entering_mood_connects_to_a_matching_focus():
    entering = {'valence': -0.5, 'cause': {
        'reading': 'orc tracks a day old', 'valence': -0.8,
        'tags': ['tag:entity_type:orcs'],
    }}
    brief = build_brief([ORCS], [], [], [], entering)
    assert 'orc tracks a day old' in [l['text'] for l in brief['carried']]


def test_anchored_memory_waits_for_its_phase():
    wolves = SimpleNamespace(id='m1', desc='wolves at dusk on the south road',
                             importance=0.7)
    brief = build_brief([SHEEP, ORCS], [wolves], [], [], {}, anchors={'m1': 1})
    line = next(l for l in brief['day'] if l['kind'] == 'memory')
    assert line['phase'] == 'afternoon'
    assert line['anchor'] == 1
    assert line['connects_to'] == brief['focus']['id']


def test_an_anchored_memory_names_why_it_woke():
    """The via is the rhyme: the contact tag the memory shares with the
    item that stirred it — a subject tag first, then the kind of moment."""
    wolves = SimpleNamespace(
        id='m1', desc='wolves at dusk on the south road', importance=0.7,
        tags=['entity:wolves', 'tag:region_entered'])
    # Shared subject tag wins over a shared flag.
    line = next(
        l for l in build_brief(
            [SHEEP, _event('a wolf crossed the road', 0.6, 'afternoon',
                           ['entity:wolves', 'tag:region_entered'],
                           type_='ambience')],
            [wolves], [], [], {}, anchors={'m1': 1})['day']
        if l['kind'] == 'memory')
    assert line['via'] == 'entity:wolves'
    # A shared flag names the shape of the moment ('another land
    # crossed into') when no subject is shared.
    crossing = _event('crossed into Numeriador', 0.6, 'morning',
                      ['place:numeriador', 'tag:region_entered'],
                      type_='land')
    memory = SimpleNamespace(
        id='m2', desc='crossed into Talath Muil', importance=0.7,
        tags=['place:talath_muil', 'tag:region_entered'])
    line = next(
        l for l in build_brief(
            [SHEEP, crossing], [memory], [], [], {},
            anchors={'m2': 1})['day']
        if l['kind'] == 'memory')
    assert line['via'] == 'tag:region_entered'


def test_an_anchored_memory_speaks_even_when_the_focus_is_elsewhere():
    """The day itself stirred the memory — evocation already was the
    relevance vote, so a Focus on something else (an urgent need) does
    not get to silence what the road brought back to mind."""
    cold = {'key': 'exposure', 'description': 'shelter is needed',
            'urgency': 0.95}
    troll = SimpleNamespace(
        id='m1', desc='the cave-troll that claimed the road at night',
        importance=0.8)
    brief = build_brief([SHEEP], [troll], [], [cold], {},
                        anchors={'m1': 0})
    assert brief['focus']['kind'] == 'need'
    line = next(l for l in brief['day'] if l['kind'] == 'memory')
    assert line['text'] == 'the cave-troll that claimed the road at night'
    assert line['phase'] == 'morning'


def test_the_people_ladder_meets_across_family_and_type():
    """#86: 'dunlendings' is the same folk whether the day's tag says
    family: and the attitude's subject says tag:entity_type: — the
    thought connects on the terminal slug."""
    dun = _belief('They never forgave us for kings we no longer are.',
                  id_='d')
    dun.subject = ['tag:entity_type:dunlendings']
    dun.stance = -0.6
    hall = _event('a Dunlending hall-town on the ridge', 0.6, 'afternoon',
                  ['type:encounter', 'family:dunlendings'])
    brief = build_brief([hall], [], [dun], [], {})
    assert dun.statement in [l['text'] for l in brief['day']]


def test_a_musing_that_spoke_lately_stays_quiet():
    """#86: the refractory window silences a line that answered within
    'musing_refractory_episodes' — the thought needs time to gather;
    past the window it speaks again."""
    def musing(text, last_spoke, id_):
        return SimpleNamespace(
            id=id_, statement=text, tags=['tag:entity_type:orcs'],
            last_spoke_episode=last_spoke)
    recent = musing('I know what those boots mean.', 2, 'mu1')
    settled = musing('The road keeps its own count.', 1, 'mu2')

    brief = build_brief(
        [ORCS], [], [], [], {}, episode_idx=4,
        wiring={'musing_refractory_episodes': 2},
        musings=[recent, settled],
    )
    day_texts = [l['text'] for l in brief['day']]
    assert settled.statement in day_texts      # 4-1 = 3 > 2: speaks
    silenced = {s['text']: s['reason'] for s in brief['silenced']}
    assert silenced[recent.statement] == (
        'it spoke lately; the thought is still settling')
    # The line that spoke got stamped with this episode.
    assert settled.last_spoke_episode == 4


def test_lines_are_capped():
    beliefs = [
        _belief(f'orcs belief {i}', tags=['tag:entity_type:orcs'], id_=f'b{i}')
        for i in range(6)
    ]
    brief = build_brief([ORCS], [], beliefs, [], {})
    assert len(brief['carried']) + len(brief['day']) == 3
    assert sum(s['reason'] == 'past the line cap' for s in brief['silenced']) == 3


def test_the_focus_and_day_lines_appear_only_in_their_phase():
    """The orcs of the afternoon are named inside the day's afternoon —
    nowhere before it: not in the Lens, not ahead of the morning's own
    beats (ADR-0019: the timeline keeps the phase boundary without the
    banner)."""
    from app.mind.lens import brief_beats, render_lens
    from app.prompt.builder import build_day_beats
    from app.prompt.scenes import build_scene_prompt

    gratitude = _belief(
        'After danger passes, gratitude is the sharpest feeling.',
        tags=['tag:entity_type:orcs'], id_='g',
    )
    brief = build_brief([SHEEP, ORCS], [], [gratitude], [], {})
    day = {
        'day_number': 4, 'date': '1950-10-08',
        'climate': [], 'encounters': [], 'meals': [], 'locations': [],
        'biomes': [], 'regions': [],
    }
    skeleton = build_day_beats(
        day, memory_beats=brief_beats(brief),
        events=[{'type': 'ambience', 'when': {'phase': 'morning', 'hour': 9},
                 'data': {'reading': 'a lark over the stubble'}}],
    )
    user = build_scene_prompt(
        beats=skeleton['beats'], trip={'name': 'Bree to Dale'},
        character={'name': 'Aranath'},
        mind_block=render_lens('Aranath', brief),
        day_number=day['day_number'], is_first=True, is_last=True,
    )['user']
    lark = user.index('A lark over the stubble')
    first_orc = user.index('orc boots')
    assert lark < first_orc
    # The centre marks its own line — attached under the day's last beat,
    # ahead of the orc memory it names.
    centre = user.index("(the day's centre)")
    assert centre < first_orc
    assert 'orc boots' in user[centre:]
    assert user.index('gratitude is the sharpest') > lark


def test_the_focus_encodes_a_little_stronger():
    """Being the Focus marks how the Episode is remembered: the centre's
    memory carries focus_memory_boost over its salience; the rest don't."""
    import uuid

    from fastapi.testclient import TestClient

    import app.main as main_module
    from app.db import SessionLocal
    from app.mind.tables import Memory

    client = TestClient(main_module.app)
    char = f'focusmem-{uuid.uuid4().hex[:8]}'
    r = client.post('/episodes', json={
        'game_id': 'middle_earth', 'character': {'id': char},
        'episode_ref': 'd1',
        'events': [{
            'type': 'encounter',
            'when': {'phase': 'afternoon'},
            'data': {'entity': 'orc_trackers', 'entity_name': 'Orc Trackers',
                     'entity_type': 'orcs', 'form': 'attacks', 'danger': 4,
                     'prose_hint': 'orc boots, a pursuit gait'},
        }],
    })
    assert r.status_code == 200, r.text
    packet = open_state(client, r.json())
    focus = packet['brief']['focus']
    assert focus and focus['kind'] == 'event'
    salience = packet['perceived_day'][int(focus['id'].split(':')[1])]['salience']
    client.post(f"/episodes/{r.json()['episode_id']}/close", json={})

    session = SessionLocal()
    mem = session.query(Memory).filter_by(character_id=char, entity_id='orc_trackers').one()
    session.close()
    assert mem.importance == pytest.approx(min(1.0, salience + 0.15))


def test_a_memory_with_no_tag_rhyme_names_its_felt_rhyme():
    """When no tag can say why the day woke it but the pull landed on the
    same wheel spot, the via admits it: '— the same feeling' — and the
    line carries the felt word so the narrator gets the charge."""
    day = _event('a strange bird crossed the sky', 0.7, 'morning',
                 ['entity:strange_bird'])
    day['mood_pull'] = [{'word': 'afraid', 'gain': 0.5,
                         'target': {'valence': -0.18, 'arousal': 0.62,
                                    'dominance': -0.3}}]
    mem = SimpleNamespace(
        id='m1', desc='the warg pack at dusk',
        tags=['entity:wargs'], importance=0.8,
        felt=[{'word': 'afraid', 'gain': 0.5,
               'target': {'valence': -0.18, 'arousal': 0.62,
                          'dominance': -0.3}}])
    brief = build_brief([day], [mem], [], [], {}, anchors={'m1': 0})
    line = next(l for l in brief['day'] if l['kind'] == 'memory')
    assert line['via'] == 'felt:rhyme'
    assert line['felt'] == 'afraid'
    assert line['anchor'] == 0
