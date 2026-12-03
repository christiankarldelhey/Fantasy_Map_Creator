# ============================================================================
# Scene narration prototype — ADR-0023 step 0
# ----------------------------------------------------------------------------
# Takes a real opened episode and narrates it SCENE BY SCENE instead of in
# one batch: the day is cut at its forks, each scene gets its own prompt
# with a time register (thickens/compresses), and continuity is threaded
# by feeding the tail of the previous scene forward. Prototype quality —
# the questions it answers: does proportionality land, does continuity
# hold, does the cliffhanger cut work. If it validates, phase 1 rebuilds
# this properly.
#
#   .venv/bin/python scripts/scene_prototype.py [episode_id] [--batch-too]
#
# Reads the batch narration already stored on the episode as the baseline.
# ============================================================================
import copy
import sys

sys.path.insert(0, '.')

from dotenv import load_dotenv
load_dotenv()

from app.ai import generate_narrative
from app.db import SessionLocal
from app.mind.routes import (
    _encounter_prompt_shape, _merged_beats, _previous_rest)
from app.mind.tables import Episode, Mind
from app.prompt.builder import build_day_beats
from app.prompt.sections.character import (
    character_header_section, mind_today_section, narrator_lens_section)
from app.prompt.sections.encounters import STAYS_MIN_INTENSITY
from app.prompt.sections.instructions import (
    ENCOUNTER_RULES, LAND_NOTES_RULES, chapter_rules_section)
from app.prompt.sections.journey import (
    destination_name, journey_context_section)
from app.prompt.sections.timeline import timeline_section, _sort_key
from app.prompt.system_prompt import SYSTEM_PROMPT

# ----------------------------------------------------------------------------
# Scene instruction drafts — the design exploration itself. Iterate here.
# ----------------------------------------------------------------------------

REGISTER_THICKENS = (
    'This stretch is the day\'s heart — time thickens here. Stay close: '
    'the seconds have room, the body is felt, small motions carry weight. '
    'Do not compress what happens into summary; let the moment take the '
    'time it actually takes.'
)
REGISTER_COMPRESSES = (
    'This stretch is quiet road — time compresses here. Hours may pass in '
    'a line: render it spare, the way a walked morning is lived and barely '
    'remembered. Do not inflate it; the day\'s weight is elsewhere.'
)
REGISTER_CARRIES = (
    'This stretch opens in the resolution of what happened — give that '
    'its time: close, thick, second by second. Once it is told, time '
    'compresses: the quiet road after is rendered spare — yet mind and '
    'body keep returning to what happened, in the silence, at the rests, '
    'once more before lying down.'
)

CONTINUATION = (
    '=== THE CHAPTER SO FAR ===\n'
    'This is one chapter being told in stretches. Everything already '
    'written follows — do not retell it, do not re-open the day, do not '
    'repeat a motion or a beat already lived. Continue exactly where it '
    'stopped, in the same voice.\n\n{tail}\n\n'
)

SCENE_OPENING_FIRST = (
    'Narrate the first stretch of this day\'s journey, in the order it '
    'happened.'
)
SCENE_OPENING_MID = (
    'Narrate the next stretch of the day, in the order it happened.'
)

CUT_SUSPENDED = (
    'End this stretch at the moment of decision — the danger fully '
    'present, the choice not yet made. Do not resolve what happens next; '
    'the telling breaks there, suspended.'
)
OUTCOME_OPENER = (
    'The danger below was already narrated — the last stretch ended '
    'suspended at the moment of decision. This stretch opens as it '
    'resolves: narrate the resolution happening, second by second.\n'
    '{block}'
)


def _sort(beats):
    return sorted(beats, key=_sort_key)


def _is_fork(beat):
    """Prototype rule: a resolved threat encounter is the fork — in the
    real system, any interaction with more than one option."""
    if beat.get('kind') != 'encounter':
        return False
    interaction = (beat.get('encounter') or {}).get('interaction') or {}
    return bool(interaction.get('outcome'))


def _intensity(beat):
    return (((beat.get('encounter') or {}).get('interaction') or {})
            .get('intensity') or 0)


def _strip_resolution(encounter):
    """The encounter as the pre-fork scene sees it: the situation fully
    present, the resolution unwritten — no outcome, no stance, no wake
    mark. What the player would read before choosing."""
    enc = copy.deepcopy(encounter)
    interaction = enc.get('interaction') or {}
    interaction.pop('outcome', None)
    interaction.pop('intensity', None)
    dialogue = interaction.get('dialogue_content') or {}
    dialogue.pop('traveller_stance', None)
    enc.pop('echo', None)
    return enc


def cut_scenes(beats):
    """Slice the ordered beats at each fork. Returns a list of scenes:
    {beats, fork_encounter, is_first, is_last, carries_stays}. The fork
    beat splits in two: its setup closes the pre-fork scene, its outcome
    opens the next."""
    ordered = _sort(beats)
    fork_idx = [i for i, b in enumerate(ordered) if _is_fork(b)]
    if not fork_idx:
        return [{
            'beats': ordered, 'fork': None,
            'is_first': True, 'is_last': True, 'carries_stays': False,
        }]

    scenes = []
    boundaries = [0] + fork_idx + [len(ordered)]
    # scene k: beats from after the previous fork up to and including
    # this fork's setup; the next scene opens on the outcome.
    for n, fidx in enumerate(fork_idx):
        start = 0 if n == 0 else fork_idx[n - 1] + 1
        scene_beats = []
        for b in ordered[start:fidx + 1]:
            if b is ordered[fidx]:
                b = dict(b)
                b['encounter'] = _strip_resolution(b['encounter'])
            scene_beats.append(b)
        scenes.append({
            'beats': scene_beats,
            'fork': ordered[fidx],
            'is_first': n == 0,
            'is_last': False,
            'carries_stays': False,
        })
    # The final scene: everything after the last fork, opening on its
    # outcome.
    tail = ordered[fork_idx[-1] + 1:]
    last_fork = ordered[fork_idx[-1]]
    stays = _intensity(last_fork) >= STAYS_MIN_INTENSITY
    scenes.append({
        'beats': tail,
        'fork': None,
        'opens_with': last_fork,
        'is_first': False,
        'is_last': True,
        'carries_stays': stays,
    })
    for s in scenes[:-1]:
        s['is_last'] = False
    return scenes


def scene_register(scene):
    intensities = [_intensity(b) for b in scene['beats']]
    if scene.get('fork'):
        intensities.append(_intensity(scene['fork']))
    peak = max(intensities or [0])
    if peak >= STAYS_MIN_INTENSITY:
        return REGISTER_THICKENS
    if scene.get('carries_stays'):
        return REGISTER_CARRIES
    return REGISTER_COMPRESSES


def build_scene_prompt(scene, shared, tail=None):
    """One scene's prompt: the shared standing material, the scene's own
    timeline, the time register, and the opening/closing variant the cut
    asks for."""
    beats = copy.deepcopy(scene['beats'])

    opener = ''
    if scene.get('opens_with') is not None:
        from app.prompt.sections.encounters import _describe_encounter
        enc = copy.deepcopy(
            scene['opens_with'].get('encounter') or {})
        opener = OUTCOME_OPENER.format(block=_describe_encounter(enc))

    intro = (
        SCENE_OPENING_FIRST if scene['is_first'] else SCENE_OPENING_MID)
    timeline = timeline_section(
        intro=intro, beats=beats, daylight=shared['daylight'])
    timeline = timeline.replace(
        '=== TODAY ===', '=== THIS STRETCH ===', 1)
    if opener:
        # The resolution opener leads the stretch, before every beat.
        head, _, rest = timeline.partition('\n')
        intro_line, _, body = rest.partition('\n')
        timeline = (
            head + '\n' + intro_line + '\n\n' + opener + '\n' + body)

    register = scene_register(scene)

    if scene['is_last']:
        closing = shared['closing']
    elif scene.get('fork') is not None:
        closing = CUT_SUSPENDED
    else:
        closing = (
            'End this stretch where the timeline ends — the day is not '
            'done; do not close it, do not lie down, do not summarise.')

    names = [
        (b.get('encounter') or {}).get('entity', {}).get('name')
        for b in scene['beats'] if b.get('kind') == 'encounter'
    ]
    if scene.get('opens_with') is not None:
        names.insert(0, ((scene['opens_with'].get('encounter') or {})
                         .get('entity') or {}).get('name'))
    has_stays = bool(scene.get('carries_stays')) or any(
        _intensity(b) >= STAYS_MIN_INTENSITY for b in scene['beats'])
    rules = chapter_rules_section(
        names, closing,
        any('(a memory' in ev for b in scene['beats']
            for ev in b.get('evoked') or []),
        has_stays=has_stays,
    )

    continuation = CONTINUATION.format(tail=tail) if tail else ''

    user = (
        f"{shared['mind_today']}"
        f"{shared['journey']}"
        f"{continuation}"
        f"=== THE TIME OF THIS STRETCH ===\n{register}\n\n"
        f"{timeline}\n\n"
        f"{rules}"
    )
    return {'system': shared['system'], 'user': user}


def main():
    positional = [a for a in sys.argv[1:] if not a.startswith('--')]
    episode_id = positional[0] if positional else \
        'ep_f80706a9810b4d0fbb509b67b491f967'
    db = SessionLocal()
    episode = db.get(Episode, episode_id)
    if episode is None:
        print('episode not found:', episode_id)
        sys.exit(1)
    mind = (
        db.query(Mind)
        .filter_by(
            game_id=episode.game_id, character_id=episode.character_id)
        .one_or_none()
    )

    stored = episode.narrator_payload or {}
    frame = stored.get('episode') or {}
    day = {'date': frame['at']}
    if frame.get('index') is not None:
        day['day_number'] = frame['index']
    day['encounters'] = [
        _encounter_prompt_shape(e)
        for e in (episode.events or [])
        if e.get('type') == 'encounter'
    ]
    events = episode.events or []
    req_character = stored.get('character') or {}
    req_trip = stored.get('trip') or {}

    memory_beats = _merged_beats(db, episode, mind)
    skeleton = build_day_beats(
        day, events=events, is_terminal=False,
        previous_rest=_previous_rest(db, episode),
        memory_beats=memory_beats, world_notes={},
    )
    beats = skeleton['beats']
    print(f'day {day.get("day_number")}: {len(beats)} beats, '
          f'{sum(1 for b in beats if b.get("kind") == "encounter")} '
          f'encounters')

    scenes = cut_scenes(beats)
    print(f'cut into {len(scenes)} scenes')
    for i, s in enumerate(scenes):
        reg = ('thickens' if scene_register(s) == REGISTER_THICKENS
               else 'carries' if scene_register(s) == REGISTER_CARRIES
               else 'compresses')
        print(f'  scene {i + 1}: {len(s["beats"])} beats, '
              f'fork={bool(s.get("fork"))}, register={reg}')

    # The shared standing material — identical across scenes.
    char_name = req_character.get('name') or 'the traveller'
    destination = destination_name(req_trip.get('name'))
    system = (
        f"{SYSTEM_PROMPT}\n\n"
        f"{character_header_section(req_character)}"
        f"{narrator_lens_section(req_character)}"
        f"{LAND_NOTES_RULES}\n\n"
        f"{ENCOUNTER_RULES}\n\n"
    )
    from app.prompt.sections.anti_repetition import closing_instruction
    shared = {
        'system': system,
        'mind_today': mind_today_section(
            episode.lens_block or '', req_character),
        'journey': journey_context_section(destination),
        'daylight': day.get('daylight'),
        'closing': closing_instruction(
            day.get('day_number') or 0, has_stays=skeleton['has_stays']),
    }

    import os
    outdir = next(
        (a.split('=', 1)[1] for a in sys.argv if a.startswith('--out=')),
        '/tmp/scene_proto')
    os.makedirs(outdir, exist_ok=True)

    pieces = []
    tail = None
    for i, scene in enumerate(scenes):
        prompt = build_scene_prompt(scene, shared, tail=tail)
        tag = f'{outdir}/scene{i + 1}_prompt.txt'
        with open(tag, 'w') as f:
            f.write(prompt['system'] + '\n\n=====USER=====\n\n'
                    + prompt['user'])
        print(f'\n--- narrating scene {i + 1} '
              f'(prompt in {tag}) ---')
        generation = generate_narrative(prompt, day.get('day_number'))
        text = generation.get('text') or ''
        with open(f'{outdir}/scene{i + 1}.txt', 'w') as f:
            f.write(text)
        pieces.append(text)
        # The continuity: the whole chapter written so far rides the next
        # prompt — voice, position and already-told facts all in view.
        tail = '\n\n'.join(pieces)
        print(f'    {len(text)} chars written')

    chapter = '\n\n'.join(pieces)
    with open(f'{outdir}/chapter_scenes.txt', 'w') as f:
        f.write(chapter)
    if episode.narrative:
        with open(f'{outdir}/chapter_batch.txt', 'w') as f:
            f.write(episode.narrative)
    print('\n=== done ===')
    print(f'scene chapter: {outdir}/chapter_scenes.txt')
    print(f'batch baseline: {outdir}/chapter_batch.txt')
    db.close()


if __name__ == '__main__':
    main()
