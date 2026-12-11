# ============================================================================
# Scenes (ADR-0023) — the day told in stretches
# ----------------------------------------------------------------------------
# The batch prompt tells the day dawn to night in one uniform pass; the
# scene-cut telling renders one stretch at a time, and proportion comes
# from time, not words: where the day turns intense time thickens, where
# the road is quiet it compresses. A scene that ends at a fork closes
# suspended at the moment of decision; the next opens on the resolution
# with the full binding encounter block. The chapter-so-far rides every
# prompt after the first — voice, position and already-told facts.
#
# The instruction texts were validated in the step-0 prototype
# (scripts/scene_prototype.py): compression is obeyed, the cliffhanger
# lands, continuity is seamless when the whole chapter rides forward.
# ============================================================================
from app.prompt.builder import standing_system
from app.prompt.sections.character import (
    character_name, mind_today_section)
from app.prompt.sections.encounters import (
    STAYS_MIN_INTENSITY, _describe_encounter)
from app.prompt.sections.instructions import chapter_rules_section
from app.prompt.sections.journey import (
    destination_name, journey_context_section,
    special_instructions_section)
from app.prompt.sections.terminal_day import (
    end_state_section, terminal_closing_instruction,
    terminal_notice_section)
from app.prompt.sections.timeline import timeline_section

REGISTER_TEXT = {
    'thickens': (
        'This stretch is the day\'s heart — time thickens here. Stay '
        'close: the seconds have room, the body is felt, small motions '
        'carry weight. Do not compress what happens into summary; let '
        'the moment take the time it actually takes.'
    ),
    'carries': (
        'This stretch opens in the resolution of what happened — give '
        'that its time: close, thick, second by second. Once it is told, '
        'time compresses: the quiet road after is rendered spare — yet '
        'mind and body keep returning to what happened, in the silence, '
        'at the rests, once more before lying down.'
    ),
    'compresses': (
        'This stretch is quiet road — time compresses here. Hours may '
        'pass in a line: render it spare, the way a walked morning is '
        'lived and barely remembered. Do not inflate it; the day\'s '
        'weight is elsewhere.'
    ),
}

CONTINUATION = (
    '=== THE CHAPTER SO FAR ===\n'
    'This is one chapter being told in stretches. Everything already '
    'written follows — do not retell it, do not re-open the day, do not '
    'repeat a motion or a beat already lived. Continue exactly where it '
    'stopped, in the same voice.\n\n{tail}\n\n'
)

OPENING_FIRST = (
    'Narrate the first stretch of this day\'s journey, in the order it '
    'happened.'
)
OPENING_MID = 'Narrate the next stretch of the day, in the order it happened.'

CUT_SUSPENDED = (
    'End this stretch where the situation demands an answer — the moment '
    'fully present, nothing yet decided. Do not resolve what happens '
    'next, and do not lay out the paths open or weigh them in the '
    'telling — the prose simply breaks there, suspended.'
)
CUT_OPEN = (
    'End this stretch where the timeline ends — the day is not done; do '
    'not close it, do not lie down, do not summarise.'
)
OUTCOME_OPENER = (
    'The danger below was already narrated — the last stretch ended '
    'suspended at the moment of decision. This stretch opens as it '
    'resolves: narrate the resolution happening, second by second.\n'
    '{block}'
)


def _intensity(beat):
    enc = (((beat.get('encounter') or {}).get('interaction') or {})
           .get('intensity') or 0)
    # The fork's own beat — the situation arising — carries the intensity
    # that thickens the scene building to it.
    return max(enc, beat.get('intensity') or 0)


def scene_register(beats, opens_with_intensity=0, carries_stays=False):
    """The time-feel of one stretch. Intense beats thicken; a stretch
    that opens on a resolution or walks in a wake carries it (thick at
    the open, compressed after); the rest is quiet road."""
    peak = max([_intensity(b) for b in beats or []] or [0])
    if peak >= STAYS_MIN_INTENSITY:
        return 'thickens'
    if opens_with_intensity >= STAYS_MIN_INTENSITY or carries_stays:
        return 'carries'
    return 'compresses'


def build_scene_prompt(
    *,
    beats,
    character=None,
    trip=None,
    mind_block='',
    daylight=None,
    day_number=None,
    is_first=True,
    is_last=True,
    ends_at_fork=False,
    opens_with=None,
    continuation=None,
    closing=None,
    language='english',
    fate=None,
    closes_arc=False,
):
    """One scene's narrator prompt. The system is the same standing
    material as the batch chapter; the user carries only this stretch —
    its beats, its time register, the chapter-so-far, and the opening or
    closing variant the cut asks for."""
    character = character or {}
    trip = trip or {}
    destination = destination_name(trip.get('name'))

    intro = OPENING_FIRST if is_first else OPENING_MID
    timeline = timeline_section(intro=intro, beats=beats, daylight=daylight)
    timeline = timeline.replace('=== TODAY ===', '=== THIS STRETCH ===', 1)

    if opens_with is not None:
        opener = OUTCOME_OPENER.format(
            block=_describe_encounter(opens_with))
        # The resolution opener leads the stretch, before every beat.
        head, _, rest = timeline.partition('\n')
        intro_line, _, body = rest.partition('\n')
        timeline = (
            head + '\n' + intro_line + '\n\n' + opener + '\n' + body)

    terminal = bool(is_last and fate and fate != 'living')
    char_name = character_name(character)
    if is_last:
        # A terminal close is the fate's own last word — the rotating
        # instruction would ask for a night the story never reaches.
        scene_closing = (
            terminal_closing_instruction(char_name) if terminal
            else closing or '')
    elif ends_at_fork:
        scene_closing = CUT_SUSPENDED
    else:
        scene_closing = CUT_OPEN

    names = [
        (b.get('encounter') or {}).get('entity', {}).get('name')
        for b in beats or [] if b.get('kind') == 'encounter'
    ]
    if opens_with is not None:
        names.insert(
            0, ((opens_with.get('entity') or {}).get('name')))
    has_stays = any(
        _intensity(b) >= STAYS_MIN_INTENSITY for b in beats or []
    ) or bool(opens_with and (
        ((opens_with.get('interaction') or {}).get('intensity') or 0)
        >= STAYS_MIN_INTENSITY))
    rules = chapter_rules_section(
        names, scene_closing,
        any('(a memory' in ev for b in beats or []
            for ev in b.get('evoked') or []),
        has_stays=has_stays,
    )

    register = scene_register(
        beats,
        opens_with_intensity=(
            ((opens_with or {}).get('interaction') or {})
            .get('intensity') or 0),
        carries_stays=has_stays and opens_with is not None,
    )

    # Day 1 opens the whole journey: the first stretch carries the same
    # departure framing the batch chapter injects (SPECIAL INSTRUCTIONS).
    # The arrival is the mirror: it happens in the day's last stretch,
    # so that scene — not the dawn — carries the closing-of-the-journey
    # framing when the episode's frame says the arc closes here.
    special = ''
    if is_first:
        special = special_instructions_section(
            day_number, bool(closes_arc and is_last), char_name,
            destination, character.get('introduction_instructions'))
    elif is_last and closes_arc:
        special = special_instructions_section(
            day_number, True, char_name, destination,
            character.get('introduction_instructions'))

    user = (
        f"{mind_today_section(mind_block, character)}"
        # The end is the fate's own last word ('' for the living).
        f"{end_state_section(fate if terminal else None, char_name)}"
        f"{journey_context_section(destination)}"
        f"{special}"
        f"{terminal_notice_section(char_name) if terminal else ''}"
        f"{CONTINUATION.format(tail=continuation) if continuation else ''}"
        f"=== THE TIME OF THIS STRETCH ===\n"
        f"{REGISTER_TEXT[register]}\n\n"
        f"{timeline}\n\n"
        f"{rules}"
    )
    return {'system': standing_system(character, language), 'user': user}
