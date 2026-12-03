# ============================================================================
# Scenes (ADR-0023) — the day told in stretches
# ----------------------------------------------------------------------------
# The batch prompt tells the day dawn to night in one pass; the scene-cut
# telling renders one stretch at a time. Each scene carries a time register
# (thickens/compresses by intensity), the fork ends suspended, the
# resolution opens the next stretch with the full binding encounter block,
# and the chapter-so-far rides as continuity context.
# ============================================================================
from app.prompt.scenes import (
    build_scene_prompt, scene_register)


def _encounter_beat(intensity=None, outcome='it bites — and comes away wounded'):
    interaction = {'form': 'attacks', 'outcome': outcome}
    if intensity is not None:
        interaction['intensity'] = intensity
    return {
        'phase': 'afternoon', 'hour': 15, 'kind': 'encounter',
        'encounter': {
            'entity': {'name': 'Jackals'},
            'interaction': interaction,
            'phase': 'afternoon', 'hour': 15,
        },
    }


def _note(text='The road runs north.'):
    return {'phase': 'morning', 'hour': 8, 'kind': 'note', 'text': text}


def test_register_thickens_on_intense_beats():
    assert scene_register([_encounter_beat(intensity=4)]) == 'thickens'


def test_register_carries_when_the_stretch_walks_in_a_wake():
    assert scene_register(
        [_note()], carries_stays=True) == 'carries'


def test_register_compresses_on_quiet_road():
    assert scene_register([_note(), _note()]) == 'compresses'


def test_register_counts_the_resolving_fork():
    """The post-fork scene carries the wake even when its own beats are
    quiet — the resolution opens thick, then the road compresses."""
    assert scene_register(
        [_note()], opens_with_intensity=4) == 'carries'


def test_first_scene_has_no_continuation_block():
    prompt = build_scene_prompt(
        beats=[_note()], character={'name': 'Celebrian'},
        is_first=True, is_last=True, closing='End well.')
    assert 'THE CHAPTER SO FAR' not in prompt['user']


def test_continuation_rides_the_prompt_when_given():
    prompt = build_scene_prompt(
        beats=[_note()], character={'name': 'Celebrian'},
        is_first=False, is_last=True, closing='End well.',
        continuation='The morning was long and grey.')
    user = prompt['user']
    assert '=== THE CHAPTER SO FAR ===' in user
    assert 'The morning was long and grey.' in user
    assert 'do not retell' in user


def test_fork_ending_scene_closes_suspended():
    prompt = build_scene_prompt(
        beats=[_note()], character={'name': 'Celebrian'},
        is_first=True, is_last=False, ends_at_fork=True)
    user = prompt['user']
    assert 'suspended' in user
    assert 'demands an answer' in user
    # A suspended scene must not close the day.
    assert 'before lying down' not in user or 'End well' not in user


def test_final_scene_gets_the_day_closing():
    prompt = build_scene_prompt(
        beats=[_note()], character={'name': 'Celebrian'},
        is_first=False, is_last=True, closing='End where the day leaves them.')
    assert 'End where the day leaves them.' in prompt['user']


def test_post_fork_scene_opens_with_the_binding_resolution():
    """The resolution opener carries the full encounter block — the same
    binding OUTCOME contract the batch prompt uses — prefaced by the note
    that the danger was already narrated."""
    fork = _encounter_beat(intensity=4)
    prompt = build_scene_prompt(
        beats=[_note()], character={'name': 'Celebrian'},
        is_first=False, is_last=True, closing='End well.',
        opens_with=fork['encounter'])
    user = prompt['user']
    assert 'OUTCOME (narrate this, do not change it)' in user
    assert 'it bites' in user
    assert 'already narrated' in user
    assert 'Jackals' in user


def test_stripped_fork_hides_the_resolution():
    """The pre-fork scene renders the situation fully but never the
    outcome, the stance or the wake mark — the choice is not yet made."""
    fork = _encounter_beat(intensity=4)
    beat = dict(fork)
    beat['encounter'] = {
        **fork['encounter'],
        'interaction': {
            k: v for k, v in fork['encounter']['interaction'].items()
            if k not in ('outcome', 'intensity')
        },
    }
    prompt = build_scene_prompt(
        beats=[beat], character={'name': 'Celebrian'},
        is_first=True, is_last=False, ends_at_fork=True)
    assert 'OUTCOME' not in prompt['user']
    assert '(stays with them)' not in prompt['user']


def test_scene_timeline_is_titled_a_stretch():
    prompt = build_scene_prompt(
        beats=[_note()], character={'name': 'Celebrian'},
        is_first=True, is_last=True, closing='End well.')
    assert '=== THIS STRETCH ===' in prompt['user']
    assert '=== TODAY ===' not in prompt['user']


def test_time_register_rides_the_prompt():
    prompt = build_scene_prompt(
        beats=[_encounter_beat(intensity=4)], character={'name': 'Celebrian'},
        is_first=True, is_last=False, ends_at_fork=True)
    assert 'time thickens' in prompt['user']
    prompt = build_scene_prompt(
        beats=[_note()], character={'name': 'Celebrian'},
        is_first=True, is_last=True, closing='End well.')
    assert 'time compresses' in prompt['user']

def test_register_thickens_on_situation_beat_intensity():
    """The fork arising carries the intensity: a quiet road that ends at
    a jackal's standoff thickens even without an encounter beat."""
    from app.prompt.scenes import scene_register
    beats = [
        {'kind': 'note', 'text': 'the road north', 'intensity': None},
        {'kind': 'note', 'text': 'They fan out across the ford.',
         'intensity': 4, 'event_type': 'situation'},
    ]
    assert scene_register(beats) == 'thickens'


def test_register_compresses_on_gentle_situation():
    """A gentle shelter offer is no reason to thicken — the quiet road
    stays quiet."""
    from app.prompt.scenes import scene_register
    beats = [
        {'kind': 'note', 'text': 'the inn at dusk',
         'intensity': 1, 'event_type': 'situation'},
    ]
    assert scene_register(beats) == 'compresses'

