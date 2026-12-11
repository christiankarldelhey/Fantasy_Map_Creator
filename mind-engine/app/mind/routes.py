# ============================================================================
# Mind Engine HTTP routes
# ----------------------------------------------------------------------------
# POST /episodes          — open: validate events[], persist episode + config
#                           snapshot, return the episode handle.
# GET  /episodes/{id}     — episode state (debug).
# GET  /mind/state/{cid}  — character mind profile (shell until A5).
#
# DB failures degrade to 503 — the stateless /narrate-day path keeps working
# and the host can always fall back to it.
# ============================================================================
import logging
import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import ValidationError
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from datetime import datetime, timedelta, timezone

from app.db import get_session
from app.evals.narrative_checks import memory_echoes_in_text
from app.mind.director import direct, director_enabled
from app.mind.engine import (
    acute_hit, derive_feeling, feeling_lexicon, project_body, regress,
)
from app.mind.focus import brief_lines, build_brief, need_origins
from app.mind.lens import (
    PROMPT_PHASES, _age_phrase, brief_beats, disposition_beats,
    episode_mood, inner_lines, line_text, mood_cause, render_lens,
    update_mind_mood,
)
from app.mind.memory import (
    _compact_duplicates,
    _release_resolved_needs,
    close_episode_memory,
    decay_pass,
    detect_patterns,
    episode_index,
)
from app.mind.choosing import choose
from app.mind.events import flat_data, wake_event
from app.mind.needs import (
    need_items,
    need_snapshot,
    needs_pass,
    refresh_state_needs,
    resolve_from_outcome,
    update_streak_counters,
)
from app.mind.models import (
    ChooseRequest,
    ChooseResponse,
    ClonePackRequest,
    CloseEpisodeRequest,
    CloseEpisodeResponse,
    ConsolidateRequest,
    ConsolidateResponse,
    EpisodeStateResponse,
    MindStateResponse,
    Mood,
    NarrateEpisodeRequest,
    NarrateEpisodeResponse,
    NarrateSceneRequest,
    NarrateSceneResponse,
    OpenEpisodeRequest,
    OpenEpisodeResponse,
    PackVersionOut,
    PackVersionsResponse,
    PerceivedEvent,
    PerceiveRequest,
    PerceiveResponse,
    PromotePackRequest,
    PromotePackResponse,
    ReassignPresetRequest,
    ResetMindRequest,
)
from app.models import (
    GenerationResponse, NarrateDayRequest, PromptResponse)
import copy

from app.ai import generate_narrative, translate_text
from app.narrate_day import INNER_LANGUAGE, _reader_language, narrate_day
from app.prompt.builder import build_day_beats
from app.prompt.scenes import build_scene_prompt
from app.mind.packs import (
    active_version,
    clone_pack,
    list_versions,
    promote_pack,
)
from app.mind.perceive import (
    derive_tags, perceive_events, resolve_break_items,
)
from app.mind.relations import decay_all, feed_event
from app.mind.detectors import body_projection
from app.mind.semantics import (
    load_semantics, meaning_of,
)
from app.mind.tags import subject_tags
from app.mind.checks import character_state
from app.mind.voice import humanize, mood_name, pack_value
from app.mind.provisioning import (
    DEFAULT_WIRING,
    NEUTRAL_MOOD,
    effective_character,
    get_or_create_mind,
    get_or_create_character,
    reassign_preset,
    seed_memories,
    seed_musings,
    seed_starter_beliefs,
)
from app.mind.reflection import maybe_reflect
from app.mind.memory import episode_date, episode_index
from app.mind.retrieval import (
    dialogue_recall, link_evoked, memory_age_days, retrieve, voice_memories,
)
from app.mind.attitudes import active_convictions
from app.mind.tables import (
    Mind, MindPreset, Episode, ForgottenMemory, Memory, Musing,
    Relation,
    Need, PackVersion,
)

log = logging.getLogger(__name__)

router = APIRouter(tags=['mind'])


def _encounter_prompt_shape(event):
    """A narrator-payload encounter rebuilt from its event (ADR-0016):
    the section needs the legacy entity/interaction shape; the event
    carries the same facts flat in data — the envelope's universal keys
    (intensity among them) folded in, as everywhere else they are read."""
    data = flat_data(event)
    substance = data.get('substance') or {}
    dialogue = {
        k: v for k, v in {
            'topic': data.get('topic'),
            'npc_attitude': substance.get('attitude'),
            'concrete_content': substance.get('content'),
            'tension': substance.get('tension'),
            'traveller_stance': substance.get('stance'),
        }.items() if v is not None
    }
    return {
        'phase': (event.get('when') or {}).get('phase'),
        # ADR-0019: the clock position survives to the timeline — the
        # narrator reads 'late in the afternoon', not '16:00'.
        'hour': (event.get('when') or {}).get('hour'),
        # The host's solar reading at the moment — a 17:42 in autumn
        # is 'night' however the static clock would phrase it.
        'light': (event.get('when') or {}).get('light'),
        'region': (event.get('where') or {}).get('region'),
        'entity': {
            # A resolved person names herself — 'Bungo', 'Pearl'; passive
            # encounters (signs, sightings) have no one to name.
            'name': (data.get('npc_name') or data.get('entity_name')
                     or data.get('entity')),
            'type': data.get('entity_type'),
        },
        'interaction': {
            'form': data.get('form'),
            'prose_hint': data.get('prose_hint'),
            'outcome': data.get('outcome'),
            'intensity': data.get('intensity'),
            'dialogue_content': dialogue or None,
        },
    }


def _previous_rest(db, episode):
    """Where last night was spent (ADR-0019): the previous episode's rest
    event becomes the dawn anchor of today's timeline — the place named
    so the traveller wakes THERE, and the rest tags so a remarkable
    night (rest:poor/rest:good mark the extremes only) can colour the
    waking. Only a literally consecutive night counts — a gap between
    journeys is not 'yesterday'."""
    today = episode_date(episode)
    idx = episode_index(episode)
    if today is None or idx is None:
        return None
    prev = (
        db.query(Episode)
        .filter(
            Episode.game_id == episode.game_id,
            Episode.character_id == episode.character_id,
            Episode.episode_idx == idx - 1,
        )
        .one_or_none()
    )
    if prev is None or episode_date(prev) != today - timedelta(days=1):
        return None
    rest = next(
        (e for e in (prev.events or []) if e.get('type') == 'rest'),
        None,
    )
    if rest is None:
        return None
    data = flat_data(rest)
    return {
        'place': data.get('entity_name'),
        'reading': data.get('reading'),
        'tags': data.get('tags') or [],
        'region': (rest.get('where') or {}).get('region'),
    }


def _check_results(episode: Episode) -> list:
    """The checks the mind threw at open, lifted out of perceived_day —
    they live on the items so no separate column is needed."""
    return [
        item['check']
        for item in (episode.perceived_day or [])
        if item.get('check')
    ]


def _episode_state(db, episode: Episode) -> EpisodeStateResponse:
    return EpisodeStateResponse(
        episode_id=episode.id,
        game_id=episode.game_id,
        character_id=episode.character_id,
        episode_ref=episode.episode_ref,
        episode_idx=episode.episode_idx,
        episode_date=(
            episode.episode_date.isoformat() if episode.episode_date else None
        ),
        status=episode.status,
        events=episode.events or [],
        perceived_day=episode.perceived_day or [],
        check_results=_check_results(episode),
        needs_active=episode.needs_active or [],
        lens_block=episode.lens_block,
        brief=episode.brief,
        lens_eval=episode.lens_eval,
        mood=episode.mood,
        outcome=episode.outcome,
        decisions=episode.decisions or {},
        created_at=episode.created_at.isoformat(),
        narrated_at=episode.narrated_at.isoformat() if episode.narrated_at else None,
        closed_at=episode.closed_at.isoformat() if episode.closed_at else None,
    )


@router.post('/episodes', response_model=OpenEpisodeResponse)
def open_episode(payload: OpenEpisodeRequest, db: Session = Depends(get_session)):
    try:
        episode = None
        if payload.episode_ref is not None:
            episode = (
                db.query(Episode)
                .filter_by(
                    game_id=payload.game_id,
                    character_id=payload.character.id,
                    episode_ref=payload.episode_ref,
                )
                .one_or_none()
            )
        if episode is None:
            # Lazy mind provisioning: first open clones the preset (the
            # character's preset hint applies only here).
            mind = get_or_create_mind(
                db, payload.game_id, payload.character.id,
                hint_slug=getattr(payload.character, 'preset', None),
            )
            # ADR 0001: the card belongs to the Mind. The first payload
            # adopts it; from then on the Mind's copy answers identity
            # and the wire only carries the live Condition.
            character = get_or_create_character(
                db, payload.game_id, payload.character.model_dump()
            )
            card = effective_character(
                character, payload.character.model_dump()
            )
            # ADR-0016: the wire `condition` is the live Condition report —
            # it overrides the card's stored scalars so detectors and
            # checks read the freshest body, never yesterday's snapshot.
            for k, v in (payload.condition or {}).items():
                if v is not None:
                    card[k] = v
            # C29: the mind keeps its own clock — episode_idx counts this
            # mind's lived episodes monotonically, so a new trip's day 1
            # never collides with an old journey's day 1 in memory ages.
            prev_idx = (
                db.query(func.max(Episode.episode_idx))
                .filter_by(
                    game_id=payload.game_id,
                    character_id=payload.character.id,
                )
                .scalar()
            )
            episode = Episode(
                game_id=payload.game_id,
                character_id=payload.character.id,
                episode_ref=payload.episode_ref,
                status='open',
                episode_idx=(prev_idx or 0) + 1,
                events=[e.model_dump() for e in payload.events],
                # The flat open body IS the narrator input — store the
                # canonical channels; narrate rebuilds the day's phase
                # material from episode.events themselves.
                narrator_payload={
                    'trip': {'name': payload.arc},
                    'character': {
                        k: v for k, v in card.items() if v is not None
                    },
                    'language': payload.language,
                    'fate': payload.fate,
                    'episode': (
                        payload.episode.model_dump(exclude_none=True)
                        if payload.episode else None
                    ),
                    'condition': payload.condition,
                },
                # Audit snapshot: the exact knobs this episode runs under.
                # Admin edits apply to future episodes, not in-flight ones.
                config_snapshot={
                    'pack_version': active_version(db, payload.game_id),
                    'preset': mind.preset_slug,
                    'wiring': mind.wiring,
                },
            )
            # C30: the calendar clock — narrative age is measured in
            # in-world days, so rest between journeys counts.
            episode.episode_date = episode_date(episode)
            db.add(episode)
            db.flush()  # fires the id default before we build the packet
            # The wake: the day's first event — real, perceived, the
            # fixed point overnight needs anchor to. Built from the
            # previous episode's rest; only a consecutive night counts.
            prev_rest = _previous_rest(db, episode)
            if prev_rest:
                episode.events = (
                    [wake_event(prev_rest)] + (episode.events or []))
            # Wave C: events already sedimented by interim /perceive are
            # annotated for narration but never re-fed — the counters the
            # interim pass left are consumed here, once.
            felt_ids = set(
                (mind.counters or {}).get('felt_event_ids') or []
            )
            perceived = perceive_events(
                db, payload.game_id, mind,
                episode.events,
                character=card,
                episode_idx=episode.episode_idx,
                felt_ids=felt_ids,
                episode_date=episode.episode_date,
            )
            if felt_ids:
                counters = dict(mind.counters or {})
                counters['felt_event_ids'] = []
                mind.counters = counters
            # The episode stirs memory: the top-K candidates, linked to
            # the items that stirred them — inert until the brief speaks.
            evoked = retrieve(db, mind, episode, perceived)
            episode.perceived_day = link_evoked(perceived, evoked)
            # C23: a spoken encounter queries memory on its own terms —
            # what was asked embeds against what the mind retained, so
            # the traveller may answer from their own past. The hit joins
            # the item's evoked list and rides the RECALLS channel.
            episode_idx = episode_index(episode)
            w_mind = {**DEFAULT_WIRING, **(mind.wiring or {})}
            evoked_ids = {m.id for m in evoked}
            recalled = []
            for item in episode.perceived_day:
                data = item.get('data') or {}
                if item.get('type') != 'encounter' or not data.get('substance'):
                    continue
                mem = dialogue_recall(
                    db, mind, item, episode_idx, exclude_ids=evoked_ids
                )
                if mem is None:
                    continue
                item['evoked'].append(mem.id)
                evoked_ids.add(mem.id)
                mem.evocations = (mem.evocations or 0) + 1
                if episode_idx is not None:
                    mem.last_evoked_episode = episode_idx
                # A recalled memory IS voiced — the mind answered from
                # it; it consolidates with the brief-voiced ones below.
                recalled.append(mem)
            # Needs: detectors fire from the snapshot/body state, threads
            # from what was just perceived. Snapshot lands on the episode.
            needs = needs_pass(
                db, payload.game_id, mind, episode, perceived,
                character=card,
            )
            episode.needs_active = need_snapshot(needs)
            # A streak that died while a watched need is open ended the
            # wrong way (C12) — 'no bread' while hungry is no relief.
            resolve_break_items(
                db, payload.game_id, mind, perceived, needs, w_mind,
            )
            # The felt body joins the perceived day (C11): 'need' items
            # encode as memory — the ache of these days, not just a fact.
            episode.perceived_day = (
                episode.perceived_day or []
            ) + need_items(needs)
            # Mood: this episode's feel — the perceived day INCLUDING the
            # body's own need items (the single need channel: their
            # valence weighs the day, their imprint the running mood) —
            # blended into the running mood. The lens speaks the ENTERING
            # mood — captured before the blend — so the day never colours
            # its own opening with what has not happened yet.
            entering_mood = dict(mind.mood or {})
            episode.mood = episode_mood(
                db, payload.game_id, episode.perceived_day,
                mind=mind, needs=needs,
            )
            update_mind_mood(
                db, payload.game_id, mind, episode.mood,
                cause=mood_cause(perceived, needs),
                when=episode.episode_date,
            )
            beliefs = active_convictions(db, mind.character_id)
            musings = (
                db.query(Musing)
                .filter_by(
                    game_id=payload.game_id,
                    character_id=mind.character_id,
                )
                .all()
            )
            # link_evoked already knows which perceived item stirred each
            # memory. A memory stirred by something that happens in a
            # phase waits for that phase (C21, C35) — it never speaks
            # before the moment that calls it back.
            anchor_index, anchor_sal = {}, {}
            for i, item in enumerate(episode.perceived_day or []):
                data = item.get('data') or {}
                subj = (
                    data.get('entity_name') or data.get('name')
                    or data.get('entity')
                )
                if not subj or not _beat_phase(item):
                    continue  # 'the rest calls it back' is no anchor
                sal = item.get('salience') or 0.0
                for mem_id in (item.get('evoked') or []):
                    if sal > anchor_sal.get(mem_id, -1.0):
                        anchor_sal[mem_id] = sal
                        anchor_index[mem_id] = i
            # The Episode brief (C35): candidates that touch this Episode,
            # a Focus, the lines that connect to it, and what stays silent.
            # Continuity is no longer a 'yesterday' recap: a memory reaches
            # the Lens because it connects, whatever its age (CONTEXT.md).
            brief = build_brief(
                episode.perceived_day, evoked, beliefs,
                episode.needs_active, entering_mood,
                wiring=mind.wiring, anchors=anchor_index,
                need_origins=need_origins(
                    db, payload.game_id, episode.needs_active,
                    entering_mood, mind=mind,
                ),
                session=db, game_id=payload.game_id,
                episode_idx=episode_index(episode), musings=musings,
            )
            candidates = brief.pop('candidates', [])
            # The director chooses what the Episode turns on (protagonists
            # only); any failure keeps the rules' pick, marked as such.
            if director_enabled(w_mind):
                brief = direct(
                    brief, candidates,
                    payload.character.name or payload.character.id,
                    (card or {}).get('system_prompt'),
                ) or brief
            # Words are fixed at open so a re-narration replays them:
            # memories carry their age, the mood its 'still weighing'.
            mem_by_id = {m.id: m for m in evoked}
            voiced_ids = []
            for line in brief_lines(brief):
                if line['kind'] == 'memory':
                    m = mem_by_id.get(line['id'].split(':', 1)[1])
                    if m is not None:
                        line['age'] = _age_phrase(
                            m, memory_age_days(episode, m),
                            line.get('via'))
                        voiced_ids.append(m.id)
                line['render'] = line_text(
                    line, entering_mood, episode.episode_date
                )
            # Candidate vs voiced: what the brief carries bleeds back —
            # strength, the imprint's share on Relations, the mood pull.
            # The rest were stirred, recorded, and stayed inert.
            voiced = (
                [m for m in evoked if m.id in set(voiced_ids)] + recalled
            )
            voice_memories(db, mind, voiced, episode.episode_idx)
            episode.lens_eval = {
                'evoked': [m.id for m in evoked] + [m.id for m in recalled],
                'voiced': voiced_ids + [m.id for m in recalled],
            }
            # The entering mood rides inside the brief doc: the live
            # rebuild at narration time (ADR-0023) keys needs and lines
            # on how the day found them, not on what the day then made.
            brief['entering_mood'] = entering_mood
            episode.brief = brief
            episode.lens_block = render_lens(
                payload.character.name or payload.character.id, brief,
                mood=entering_mood, today=episode.episode_date,
            )
            db.commit()
            db.refresh(episode)
        return OpenEpisodeResponse(episode_id=episode.id)
    except SQLAlchemyError as exc:
        db.rollback()
        log.warning('open_episode failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')


@router.get('/episodes/{episode_id}', response_model=EpisodeStateResponse)
def get_episode(episode_id: str, db: Session = Depends(get_session)):
    try:
        episode = db.get(Episode, episode_id)
    except SQLAlchemyError as exc:
        log.warning('get_episode failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')
    if episode is None:
        raise HTTPException(status_code=404, detail='episode not found')
    return _episode_state(db, episode)


@router.post('/episodes/{episode_id}/close', response_model=CloseEpisodeResponse)
def close_episode(
    episode_id: str,
    payload: CloseEpisodeRequest,
    db: Session = Depends(get_session),
):
    """The host reports what it persisted; Mind consolidates: encode the
    perceived day into memories, decay the volatiles, forget the faded.
    Idempotent — re-close updates the outcome but never re-encodes or
    re-decays."""
    try:
        episode = db.get(Episode, episode_id)
        if episode is None:
            raise HTTPException(status_code=404, detail='episode not found')
        if payload.outcome is not None:
            episode.outcome = payload.outcome
        if episode.status == 'closed':
            db.commit()
            return CloseEpisodeResponse(
                episode_id=episode.id, status='closed', already_closed=True
            )
        mind = (
            db.query(Mind)
            .filter_by(
                game_id=episode.game_id, character_id=episode.character_id
            )
            .one_or_none()
        )
        summary = {}
        if mind:
            # The host's outcome may settle open needs — resolved BEFORE
            # the memory pass so a closed chapter's memory is released in
            # the same sweep (C16); streak counters only count episodes
            # the host actually persisted.
            summary['needs_resolved'] = resolve_from_outcome(
                db, mind, episode, payload.outcome,
            )
            update_streak_counters(db, mind, episode)
            summary.update(close_episode_memory(db, mind, episode))
            # The quiet tick (ADR 0017): the mood drifts back toward its
            # Temperament by the Personality's moodiness, and every
            # Relation cools toward indifference — the sediment lives on
            # what was fed, never on what was merely not contradicted.
            mood = dict(mind.mood or {})
            regress(
                mood, mind.temperament or {},
                (mind.personality or {}).get('moodiness', 0.3),
            )
            mood['dominant'] = mood_name(
                mood, db, getattr(mind, 'game_id', None)) or 'neutral'
            mood['feeling'] = derive_feeling(
                mood, feeling_lexicon(db, getattr(mind, 'game_id', None)))
            mind.mood = mood
            decay_all(
                db, mind,
                {**DEFAULT_WIRING, **(mind.wiring or {})}.get(
                    'relation_decay', 0.98
                ),
            )
            # B4: the mind's only LLM call. Trigger-gated; a skipped or
            # failed reflection never breaks the close.
            summary['reflection'] = maybe_reflect(
                db, mind, episode,
                character_name=(
                    (episode.narrator_payload or {}).get('character') or {}
                ).get('name'),
            )
        episode.status = 'closed'
        episode.closed_at = datetime.now(timezone.utc)
        db.commit()
        return CloseEpisodeResponse(episode_id=episode.id, status='closed', **summary)
    except SQLAlchemyError as exc:
        db.rollback()
        log.warning('close_episode failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')


_PHASE_MAP = PROMPT_PHASES


def _beat_phase(item):
    """Which prompt phase a perceived item's memory beat belongs to —
    'all-day' or missing phases anchor nowhere and the memory stays an
    unanchored lens line (the exception, not the rule)."""
    return _PHASE_MAP.get(((item.get('when') or {}).get('phase') or ''))


# How the day's felt arc speaks: the turn announces itself where it
# happened, a shade whispers the counter-current that never won — a
# grief inside a good day, a warmth inside a grey one.
_MOOD_RENDER = {
    'turn': 'the day turns here: {cause}',
    'shade_lift': '{reading} lifted them for a while',
    'shade_dim': '{reading} dimmed them for a while',
}


def _subject_display(db, character_id, tag):
    """The name a subject tag wears for the narrator — the Relation's
    own display first, the humanized slug as fallback."""
    if not tag:
        return None
    rel = (
        db.query(Relation)
        .filter_by(character_id=character_id, subject=tag)
        .first()
    )
    return (rel.display_name if rel else None) or humanize(
        tag.rsplit(':', 1)[-1])


# A felt pull earns a line when it actually landed — the gain bar keeps
# the drizzle that barely registered silent. Mind-voiced items (needs,
# streaks) already speak in the lens; saying their pull again would
# voice the same moment twice.
_FELT_BEAT_MIN_GAIN = 0.08
_FELT_RENDER = {
    'felt': '{anchor} left them {word}',
}


def _first_clause(reading):
    """An event's short name for the felt line: its first clause — 'the
    churned mud', 'a night on the open plateau'."""
    for piece in re.split(r' — |(?<=\.)\s|,| and ', reading or ''):
        if piece.strip():
            return piece.strip()
    return ''


def _felt_beats(db, episode):
    """The world's immediate touch on the mood, said where it happened:
    each perceived item whose pull landed gets one line — 'Losrandír
    left them watchful'. Items the arc already spoke (its phase's shade,
    the turn's cause) don't speak twice; the same pull once."""
    items = episode.perceived_day or []
    render = pack_value(
        db, getattr(episode, 'game_id', None), 'mind.felt_render',
        _FELT_RENDER) or {}
    template = render.get('felt')
    if not template:
        return {}
    mood = getattr(episode, 'mood', None) or {}
    spoken = {
        (s.get('phase'), s.get('reading'))
        for s in mood.get('shades') or []
    }
    turn_cause = ((mood.get('turn') or {}).get('cause') or '')
    beats = {}
    said = set()
    for idx, i in enumerate(items):
        if i.get('source') == 'mind' or i.get('mood_cause') is False:
            continue
        pull = next(iter(i.get('mood_pull') or []), None)
        if (not pull or not pull.get('word')
                or (pull.get('gain') or 0.0) < _FELT_BEAT_MIN_GAIN):
            continue
        # The beat says what the pull actually became through this
        # personality — the landed target's word, not the world's
        # suggestion. A pull that landed at the core moved nothing:
        # 'left them steady' is not a feeling, it stays quiet.
        target = pull.get('target')
        landed = (
            mood_name(target, db, getattr(episode, 'game_id', None))
            if target else None)
        if landed == 'steady':
            continue
        word = landed or pull['word']
        phase = (
            _PHASE_MAP.get((i.get('when') or {}).get('phase'))
            or 'afternoon')
        reading = i.get('reading')
        if (phase, reading) in spoken or reading == turn_cause:
            continue
        display = _subject_display(
            db, episode.character_id, i.get('subject'))
        anchor_name = display or _first_clause(reading)
        if not anchor_name:
            continue
        # The same pull once: three grim moments in one land say 'Ered
        # Luin left them afraid' a single time — a repeated felt line
        # reads as noise, not as accumulation.
        if (anchor_name, word) in said:
            continue
        said.add((anchor_name, word))
        beats.setdefault(phase, []).append({
            'subject': display,
            # The pull is this item's own — the line lands under the
            # event that caused it, not floating in the phase.
            'anchor': idx,
            'kind': 'felt',
            'line': template.format(
                anchor=anchor_name, word=word),
        })
    return beats


def _mood_beats(db, episode):
    """Render the episode's mood output (turn, shades) as phase beats so
    they ride the same in-scene channel as memories and dispositions —
    a shade lands inside the beat of the item that cast it; the turn
    speaks for the whole phase."""
    mood = getattr(episode, 'mood', None) or {}
    render = pack_value(
        db, getattr(episode, 'game_id', None), 'mind.mood_render',
        _MOOD_RENDER) or {}
    beats = {}
    turn = mood.get('turn')
    if turn and turn.get('phase'):
        line = (render.get('turn') or '').format(
            cause=turn.get('cause') or '')
        beats.setdefault(turn['phase'], []).append(
            {'subject': None, 'kind': 'turn', 'line': line})
    items = episode.perceived_day or []
    for shade in mood.get('shades') or []:
        phase = shade.get('phase')
        if phase not in ('morning', 'afternoon', 'night'):
            continue
        key = (
            'shade_lift' if (shade.get('swing') or 0) > 0 else 'shade_dim'
        )
        line = (render.get(key) or '').format(
            word=shade.get('word') or '',
            reading=shade.get('reading') or '')
        # The Relation's own name when the shade carries a subject — the
        # encounter-matching in the prompt needs the entity's real name.
        subject = _subject_display(
            db, episode.character_id, shade.get('subject'))
        anchor = next(
            (idx for idx, it in enumerate(items)
             if it.get('reading') == shade.get('reading')
             and _PHASE_MAP.get((it.get('when') or {}).get('phase'))
             == phase),
            None)
        beats.setdefault(phase, []).append(
            {'subject': subject, 'kind': 'shade',
             'anchor': anchor, 'line': line})
    return beats


def _live_brief(db, episode, mind):
    """The brief rebuilt from the day as lived so far (ADR-0023). The
    open-time brief was built before the day arrived — the episode opens
    at dawn nearly empty and the events sediment as they are lived — so
    what matters must key on the perceived day at THIS moment: the warg
    signs at noon wake the warg thought for the scene that tells them,
    never for a morning that could not know them. The lens block stays
    fixed — it renders the entering mood alone — but the beats ride this
    live brief."""
    perceived = episode.perceived_day or []
    evoked_ids = []
    seen = set()
    for item in perceived:
        for mid in (item.get('evoked') or []):
            if mid not in seen:
                seen.add(mid)
                evoked_ids.append(mid)
    evoked = []
    if evoked_ids:
        evoked = list(
            db.query(Memory).filter(Memory.id.in_(evoked_ids)).all())
    beliefs = active_convictions(db, mind.character_id)
    musings = list(
        db.query(Musing)
        .filter_by(
            game_id=episode.game_id, character_id=mind.character_id)
        .all()
    )
    entering = (episode.brief or {}).get('entering_mood') or {}
    # Memory anchors: the strongest perceived item that stirred each
    # memory, so the beat lands where the world calls it back — the same
    # rule the open applies, recomputed over the day so far.
    anchor_index, anchor_sal = {}, {}
    for i, item in enumerate(perceived):
        data = item.get('data') or {}
        subj = (
            data.get('entity_name') or data.get('name')
            or data.get('entity')
        )
        if not subj or not _beat_phase(item):
            continue
        sal = item.get('salience') or 0.0
        for mem_id in (item.get('evoked') or []):
            if sal > anchor_sal.get(mem_id, -1.0):
                anchor_sal[mem_id] = sal
                anchor_index[mem_id] = i
    return build_brief(
        perceived, evoked, beliefs,
        episode.needs_active, entering,
        wiring=mind.wiring, anchors=anchor_index,
        need_origins=need_origins(
            db, episode.game_id, episode.needs_active, entering,
            mind=mind,
        ),
        session=db, game_id=episode.game_id,
        episode_idx=episode.episode_idx, musings=musings,
    )


def _merged_beats(db, episode, mind):
    """The phase beats the narrator gets: the brief's day lines, the
    day's felt arc (turn, shades), each event's own felt, and the
    standing self — each routed to where the world touches it, so
    nothing floats unattached for the narrator to skip."""
    beats = brief_beats(_live_brief(db, episode, mind)) if mind \
        else brief_beats(episode.brief)
    for phase, bs in _mood_beats(db, episode).items():
        beats.setdefault(phase, []).extend(bs)
    for phase, bs in _felt_beats(db, episode).items():
        beats.setdefault(phase, []).extend(bs)
    if mind is None:
        return beats
    dispositions = inner_lines(
        db, mind, as_of_episode=episode.episode_idx)
    for phase, ds in disposition_beats(
        dispositions, episode.perceived_day or []
    ).items():
        beats.setdefault(phase, []).extend(ds)
    # What spoke is recorded: the same disposition rests a few episodes
    # (the daily waterskin stops narrating every day), mirroring
    # Memory.last_voiced_episode. Idempotent under re-narration.
    if episode.episode_idx is not None:
        for d in dispositions:
            if d.get('id'):
                rel = db.get(Relation, d['id'])
                if rel is not None:
                    rel.last_surfaced_episode = episode.episode_idx
    return beats


@router.post('/episodes/{episode_id}/narrate', response_model=NarrateEpisodeResponse)
def narrate_episode(
    episode_id: str,
    payload: NarrateEpisodeRequest,
    db: Session = Depends(get_session),
):
    """Narrate through the mind: wraps the existing narrate_day pipeline
    (NOT a rewrite) with the episode's narrator_payload, injecting the
    rendered lens + salient readings as a new prompt section. Regenerates
    on each call — narrative is not persisted mind state."""
    try:
        episode = db.get(Episode, episode_id)
        if episode is None:
            raise HTTPException(status_code=404, detail='episode not found')
        stored = episode.narrator_payload or {}
        frame = stored.get('episode') or {}
        if not frame.get('at'):
            raise HTTPException(
                status_code=422,
                detail='episode has no narratable day',
            )
        try:
            req = NarrateDayRequest.model_validate(episode.narrator_payload)
            # ADR-0016: episodes carry episode/arc and no `day`; the
            # prompt's frame is back-filled and the per-phase world
            # material is rebuilt from episode.events themselves.
            day = {'date': frame['at']}
            if frame.get('index') is not None:
                day['day_number'] = frame['index']
            if req.fate and req.fate != 'living':
                day['is_last_day'] = True
            # Encounters reach the narrator through events now (ADR-0016):
            # rebuild the legacy per-phase shape from episode.events.
            if not day.get('encounters'):
                day['encounters'] = [
                    _encounter_prompt_shape(e)
                    for e in (episode.events or [])
                    if e.get('type') == 'encounter'
                ]
        except ValidationError as exc:
            raise HTTPException(
                status_code=422,
                detail=f'invalid narrator_payload: {exc.errors()[:3]}',
            )
        mind = (
            db.query(Mind)
            .filter_by(
                game_id=episode.game_id, character_id=episode.character_id
            )
            .one_or_none()
        )
        result = narrate_day(
            day=day,
            trip=req.trip,
            character=req.character,
            language=payload.language or req.language,
            fate=req.fate,
            # The episode's own events carry the per-phase world prose
            # (weather/meal/terrain/place/water readings).
            events=episode.events or [],
            # The spine's first fixed point: today's dawn opens where
            # last night was spent.
            previous_rest=_previous_rest(db, episode),
            mind_block=episode.lens_block or '',
            # C35: the brief's day lines ride inside their phase. And
            # the standing self speaks in scene, not in preamble — each
            # disposition lands where the world touches it, or waits
            # for the quietest hour (ADR 0017).
            memory_beats=_merged_beats(db, episode, mind),
        )
        generation = result['generation'] or {}
        # ADR 0003: the Mind keeps and measures the inner-language text;
        # the reader's language is a translation stored beside it.
        inner = generation.get('inner_text') or generation.get('text')
        if inner:
            episode.narrative = inner
            episode.narrative_language = INNER_LANGUAGE
            episode.narrative_translation = (
                {'language': generation['language'], 'text': generation['text']}
                if generation.get('language') != INNER_LANGUAGE
                and generation.get('text')
                else None
            )
        episode.narrated_at = datetime.now(timezone.utc)
        if episode.status == 'open':
            episode.status = 'narrated'
        db.commit()
        return NarrateEpisodeResponse(
            episode_id=episode.id,
            prompt=result['prompt'],
            generation=generation,
            perceived_day=[
                PerceivedEvent(**e) for e in (episode.perceived_day or [])
            ],
            mood=Mood(**(mind.mood or {})) if mind else Mood(),
            lens_block=episode.lens_block or '',
            check_results=_check_results(episode),
            needs_active=episode.needs_active or [],
            generation_meta={
                k: v for k, v in generation.items()
                if k not in ('text', 'inner_text')
            },
        )
    except SQLAlchemyError as exc:
        db.rollback()
        log.warning('narrate_episode failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')


@router.post('/episodes/{episode_id}/narrate-scene',
             response_model=NarrateSceneResponse)
def narrate_scene(
    episode_id: str,
    payload: NarrateSceneRequest,
    db: Session = Depends(get_session),
):
    """ADR-0023: narrate one stretch of the day. The host owns the cutting
    — it says which events belong to this scene and how it opens and
    ends; the mind renders the scene prompt (time register, suspended or
    resolving edges, the chapter-so-far) and generates. The scene's prose
    appends to the episode's narrative, so the assembled chapter reads
    whole at close — for memory, resonance and the reader alike."""
    try:
        episode = db.get(Episode, episode_id)
        if episode is None:
            raise HTTPException(status_code=404, detail='episode not found')
        stored = episode.narrator_payload or {}
        frame = stored.get('episode') or {}
        if not frame.get('at'):
            raise HTTPException(
                status_code=422, detail='episode has no narratable day')
        mind = (
            db.query(Mind)
            .filter_by(
                game_id=episode.game_id, character_id=episode.character_id)
            .one_or_none()
        )
        events = episode.events or []
        day = {'date': frame['at']}
        if frame.get('index') is not None:
            day['day_number'] = frame['index']
        day['encounters'] = [
            _encounter_prompt_shape(e)
            for e in events if e.get('type') == 'encounter'
        ]
        # The day's Fate reaches only the final stretch (#223): resolved
        # by the host at nightfall, it rides this scene's request. A
        # non-living fate renders terminal — the night's beats stay out
        # of the skeleton, the story stops at the death.
        terminal = bool(
            payload.is_last and payload.fate and payload.fate != 'living')
        skeleton = build_day_beats(
            day, events=events, is_terminal=terminal,
            previous_rest=_previous_rest(db, episode),
            memory_beats=_merged_beats(db, episode, mind),
            world_notes={},
        )
        all_beats = skeleton['beats']

        # The scene's slice: beats anchored to this scene's events. The
        # wake and other unanchored opening material belong to the first
        # scene; everything else waits for its event's scene. Ids are
        # the robust wire across a lived day — they resolve to positions
        # in the episode's events doc here, once.
        indices = set(payload.event_indices or [])
        if payload.event_ids:
            want = set(payload.event_ids)
            indices |= {
                i for i, e in enumerate(events)
                if (e or {}).get('id') in want
            }
        # The host believes these events happened — it minted and
        # numbered them. When NONE resolve to the episode, the mind
        # never perceived them (a batch that errored and rolled back):
        # narrating anyway would write the chapter from an empty
        # skeleton, prose inventing the world whole. Fail loud instead —
        # a missing day is debuggable, a hallucinated one is silent
        # corruption. Positions past the events doc miss the same way.
        asked = bool(payload.event_ids) or bool(payload.event_indices)
        resolved = {
            i for i in indices
            if i is not None and 0 <= i < len(events)
        }
        if asked and not resolved:
            raise HTTPException(
                status_code=422,
                detail='scene events never perceived — the episode does '
                       'not carry them; re-perceive before narrating')
        if payload.opens_with_event_index is None \
                and payload.opens_with_event_id:
            for i, e in enumerate(events):
                if (e or {}).get('id') == payload.opens_with_event_id:
                    payload = payload.model_copy(
                        update={'opens_with_event_index': i})
                    break
        scene_beats = [
            b for b in all_beats
            if b.get('event_index') in indices
            or (payload.is_first and (
                b.get('event_index') is None
                # The wake IS an event of the day, so its beat carries
                # an event_index and the unanchored clause alone never
                # caught it — scenes opened mid-air, nowhere. The day's
                # opening belongs to the first scene whoever minted it.
                or b.get('event_type') == 'wake'))
        ]

        # The register reads the unstripped beats: the fork's intensity
        # is what thickens the approach even when its resolution stays
        # hidden — stripping is for the outcome, not for the weight.
        pristine_beats = scene_beats

        # A scene that ends suspended at a fork renders the danger in
        # full but never its resolution — even if the outcome already
        # stands in the data (a regenerated day, a test fixture).
        if payload.ends_at_fork:
            stripped = []
            for b in scene_beats:
                if b.get('kind') == 'encounter':
                    b = copy.deepcopy(b)
                    interaction = (
                        b['encounter'].get('interaction') or {})
                    interaction.pop('outcome', None)
                    interaction.pop('intensity', None)
                    dialogue = interaction.get('dialogue_content') or {}
                    dialogue.pop('traveller_stance', None)
                    b['encounter'].pop('echo', None)
                stripped.append(b)
            scene_beats = stripped

        opens_with = None
        if payload.opens_with_event_index is not None:
            fork_event = next(
                (e for i, e in enumerate(events)
                 if i == payload.opens_with_event_index), None)
            if fork_event is not None:
                opens_with = _encounter_prompt_shape(fork_event)

        from app.prompt.scenes import scene_register
        register = scene_register(
            pristine_beats,
            opens_with_intensity=(
                ((opens_with or {}).get('interaction') or {})
                .get('intensity') or 0),
        )

        req = stored
        trip = req.get('trip') or {}
        character = req.get('character') or {}
        language = payload.language or req.get('language') or 'english'

        from app.prompt.sections.anti_repetition import closing_instruction
        closing = closing_instruction(
            day.get('day_number') or 0,
            has_stays=skeleton['has_stays']) if payload.is_last else None

        prompt = build_scene_prompt(
            beats=scene_beats,
            character=character,
            trip=trip,
            mind_block=episode.lens_block or '',
            daylight=day.get('daylight'),
            day_number=day.get('day_number'),
            is_first=payload.is_first,
            is_last=payload.is_last,
            ends_at_fork=payload.ends_at_fork,
            opens_with=opens_with,
            continuation=payload.continuation,
            closing=closing,
            language=language,
            fate=payload.fate,
            closes_arc=bool(frame.get('closes_arc')),
        )
        generation = generate_narrative(prompt, day.get('day_number'))
        inner_text = generation.get('text') or ''

        # The chapter assembles in order: each scene's prose appends, so
        # the close reads the day whole — memory, resonance, the reader.
        prior = (episode.narrative or '').strip()
        assembled = (prior + '\n\n' + inner_text).strip() if prior \
            else inner_text
        episode.narrative = assembled
        episode.narrative_language = INNER_LANGUAGE
        # The last stretch closes the day's telling: flip the episode to
        # 'narrated' as the batch narrate does. An episode left open is
        # where the next day's interim /perceive pools its events — it
        # binds the open episode by status alone — fusing two days into
        # one skeleton (two camps, scrambled chronology).
        if payload.is_last:
            episode.narrated_at = datetime.now(timezone.utc)
            if episode.status == 'open':
                episode.status = 'narrated'
        db.commit()

        # The reader's language is a translation of the inner text,
        # never a second way of narrating (ADR 0003).
        reader_language = _reader_language(language)
        scene_text = inner_text
        if inner_text and reader_language != INNER_LANGUAGE:
            translated = translate_text(inner_text, reader_language)
            if translated:
                scene_text = translated

        generation_out = {
            **generation, 'inner_text': inner_text,
            'language': INNER_LANGUAGE, 'text': scene_text,
        }
        return NarrateSceneResponse(
            episode_id=episode.id,
            prompt=PromptResponse(**prompt)
            if isinstance(prompt, dict) else prompt,
            generation=GenerationResponse(**{
                k: v for k, v in generation_out.items()
                if k in GenerationResponse.model_fields
            }),
            time_register=register,
            scene_text=scene_text,
            narrative_so_far=assembled,
        )
    except SQLAlchemyError as exc:
        db.rollback()
        log.warning('narrate_scene failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')


@router.get('/mind/state/{character_id}', response_model=MindStateResponse)
def mind_state(character_id: str, db: Session = Depends(get_session)):
    try:
        mind = db.query(Mind).filter_by(character_id=character_id).one_or_none()
        beliefs = (
            db.query(Memory)
            .filter_by(character_id=character_id, kind='conviction')
            .all()
            if mind else []
        )
        memories = (
            db.query(Memory)
            .filter_by(character_id=character_id)
            .order_by(Memory.importance.desc())
            .all()
            if mind else []
        )
        needs = (
            db.query(Need)
            .filter_by(character_id=character_id)
            .order_by(Need.urgency.desc())
            .all()
            if mind else []
        )
        musings = (
            db.query(Musing).filter_by(character_id=character_id).all()
            if mind else []
        )
        count = db.query(Episode).filter_by(character_id=character_id).count()
    except SQLAlchemyError as exc:
        log.warning('mind_state failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')
    return MindStateResponse(
        character_id=character_id,
        mind=(
            {
                'id': mind.id,
                'preset_slug': mind.preset_slug,
                'wiring': mind.wiring,
                'mood': mind.mood,
                'counters': mind.counters,
            }
            if mind else None
        ),
        beliefs=[
            {
                'id': b.id,
                'kind': (b.conviction or {}).get('kind'),
                'horizon': (b.conviction or {}).get('horizon'),
                'statement': b.desc,
                'strength': (b.conviction or {}).get('strength'),
                'origin': b.origin,
                'status': (b.conviction or {}).get('status'),
                'subject': b.subjects,
                'stance': (b.imprint or {}).get('affection'),
                'source': (b.conviction or {}).get('source'),
            }
            for b in beliefs
        ],
        memories=[
            {
                'id': m.id, 'kind': m.kind, 'desc': m.desc, 'tags': m.tags,
                'importance': m.importance, 'strength': m.strength,
                'evocations': m.evocations, 'voiced': m.voiced,
                'consolidated': m.consolidated,
            }
            for m in memories
        ],
        needs=[
            {
                'id': n.id, 'key': n.key, 'type': n.type,
                'description': n.description, 'urgency': n.urgency,
                'status': n.status, 'entity': n.linked_entity,
            }
            for n in needs
        ],
        musings=[
            {
                'id': m.id, 'statement': m.statement, 'tags': m.tags,
                'origin': m.origin,
            }
            for m in musings
        ],
        episodes=count,
    )


@router.post('/mind/minds/{character_id}/preset')
def reassign_mind_preset(
    character_id: str,
    payload: ReassignPresetRequest,
    db: Session = Depends(get_session),
):
    """Admin reassignment: point the mind at another preset. reclone=True also
    resets config (theme_weights + wiring) to the preset's — memories and
    beliefs are content and are never touched."""
    try:
        mind = reassign_preset(
            db, payload.game_id or 'middle_earth', character_id,
            payload.slug, reclone=payload.reclone,
        )
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        log.warning('reassign_preset failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')
    if mind is None:
        raise HTTPException(status_code=404, detail='mind not found')
    return {
        'character_id': character_id,
        'preset_slug': mind.preset_slug,
        'recloned': payload.reclone,
    }


@router.post('/mind/minds/{character_id}/choose', response_model=ChooseResponse)
def choose_interactions(
    character_id: str,
    payload: ChooseRequest,
    db: Session = Depends(get_session),
):
    """The host hands over each resolved Situation's feasible Interactions
    (ADR-0019); the Mind returns one interaction_id per situation, drawn by
    softmax over its own preference — Needs, the Relation with the concrete
    subject, theme affinity — tempered by `personality.choice_variability`.
    Runs before the episode opens: effects are applied by the host and the
    Events arrive saying what happened. Mind missing → neutral draw; the
    choice never blocks the game."""
    try:
        mind = (
            db.query(Mind)
            .filter_by(
                game_id=payload.game_id, character_id=character_id
            )
            .one_or_none()
        )
        return ChooseResponse(
            **choose(
                db, mind, payload.game_id, character_id,
                [c.model_dump() for c in payload.choices],
            )
        )
    except SQLAlchemyError as exc:
        db.rollback()
        log.warning('choose_interactions failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')


@router.post('/mind/minds/{character_id}/perceive',
             response_model=PerceiveResponse)
def perceive_interim(
    character_id: str,
    payload: PerceiveRequest,
    db: Session = Depends(get_session),
):
    """Mid-day digestion for sequential choosing (Wave C): the host hands
    over each Situation's outcome event as it resolves — the sediment
    (Relations via feed_event, body via acute_hit) lands NOW so the next
    /choose reads the evolved state, not the morning's.

    Each event carries the host's stable id; `mind.counters.felt_event_ids`
    remembers what already sedimented — a regenerated day with the same
    picks skips rather than double-feeds, and episode open annotates the
    same ids for narration without re-feeding them either. Events with no
    id sediment unconditionally (pre-Wave-C wire).

    Outcome events are the traveller's own acts: always 'noticed', no
    perception roll. Needs refresh off the reported Condition so a meal
    closes 'hunger' before the afternoon's pool is chosen.
    """
    try:
        mind = (
            db.query(Mind)
            .filter_by(
                game_id=payload.game_id, character_id=character_id
            )
            .one_or_none()
        )
        if mind is None:
            return PerceiveResponse(perceived=0, skipped=len(payload.events))

        counters = dict(mind.counters or {})
        felt = set(counters.get('felt_event_ids') or [])
        semantics = load_semantics(db, payload.game_id)

        # The reported Condition re-anchors the body projection; this
        # batch's hits land on top (same contract as open's perceive).
        if payload.character is not None:
            state = character_state(payload.character)
            mind.body = project_body(
                state, body_projection(db, payload.game_id))

        # ADR-0023: when the episode is open the events are lived NOW —
        # they join the episode's events doc (a re-sent id supersedes its
        # unresolved version, so the narrator reads the outcome) and
        # annotate into perceived_day through the same pipeline the open
        # runs, so the close consolidates the day whole. Without an open
        # episode the light feed stands (pre-open Wave C choosing).
        open_ep = (
            db.query(Episode)
            .filter_by(
                game_id=payload.game_id,
                character_id=character_id,
                status='open',
            )
            .one_or_none()
        )

        perceived_n = skipped_n = 0
        events_payload = [e.model_dump() for e in payload.events]
        if open_ep is not None:
            doc = list(open_ep.events or [])
            annotated_ids = {
                (item or {}).get('id')
                for item in (open_ep.perceived_day or [])
            }
            appended = []
            for event in events_payload:
                eid = event.get('id')
                if eid and eid in annotated_ids:
                    # The resolved re-send: the events doc supersedes —
                    # the narration opener reads the outcome — while the
                    # perceived item stands: the sediment counted once.
                    for i, existing in enumerate(doc):
                        if (existing or {}).get('id') == eid:
                            doc[i] = event
                            break
                    else:
                        doc.append(event)
                    skipped_n += 1
                    continue
                if eid and eid in felt:
                    skipped_n += 1
                    continue
                doc.append(event)
                appended.append(event)
            if appended:
                items = perceive_events(
                    db, payload.game_id, mind, appended,
                    character=payload.character,
                    episode_idx=open_ep.episode_idx,
                    felt_ids=felt,
                    episode_date=open_ep.episode_date,
                )
                open_ep.perceived_day = (
                    open_ep.perceived_day or []) + items
                # Memory stirs as the day lives (ADR-0023): what the new
                # events call up must surface now — the warg signs at
                # noon cannot wait for a morning that never knew them.
                # The link is monotonic: once a memory is stirred it
                # stays linked, whatever later passes score.
                evoked = list(retrieve(
                    db, mind, open_ep, open_ep.perceived_day))
                have = {m.id for m in evoked}
                keep = set()
                for it in open_ep.perceived_day:
                    keep.update(it.get('evoked') or [])
                missing = keep - have
                if missing:
                    evoked += list(
                        db.query(Memory)
                        .filter(Memory.id.in_(missing))
                        .all()
                    )
                open_ep.perceived_day = link_evoked(
                    open_ep.perceived_day, evoked)
                for event in appended:
                    if event.get('id'):
                        felt.add(event['id'])
                perceived_n += len(appended)
            open_ep.events = doc
        else:
            for event in events_payload:
                eid = event.get('id')
                if eid and eid in felt:
                    skipped_n += 1
                    continue
                tags = derive_tags(event)
                data = flat_data(event)
                meaning, _contact_w, body_hit = meaning_of(
                    tags, data, semantics
                )
                subjects = sorted(subject_tags(tags))
                if subjects:
                    feed_event(
                        db, mind, subjects, meaning,
                        displays={
                            s: (data.get('entity_name')
                                or data.get('name') or s)
                            for s in subjects
                        },
                    )
                if body_hit:
                    acute_hit(mind.body, body_hit)
                if eid:
                    felt.add(eid)
                perceived_n += 1

        counters['felt_event_ids'] = sorted(felt)
        mind.counters = counters

        needs = []
        if payload.character is not None:
            needs = refresh_state_needs(
                db, payload.game_id, mind,
                character_state(payload.character),
                idx=(open_ep.episode_idx
                     if open_ep is not None else None),
            )
        db.commit()
        return PerceiveResponse(
            perceived=perceived_n,
            skipped=skipped_n,
            needs=need_snapshot(needs),
        )
    except SQLAlchemyError as exc:
        db.rollback()
        log.warning('perceive_interim failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')


@router.post('/mind/minds/{character_id}/reset')
def reset_mind(
    character_id: str,
    payload: ResetMindRequest,
    db: Session = Depends(get_session),
):
    """Full mind wipe (C19): everything the character LIVED dies — every
    memory (volatile, consolidated, patterns), every learned belief, every
    open need, every episode, every musing. The nature survives: preset,
    theme_weights, wiring. Its preset's starter beliefs and musings are
    re-seeded — a person with no past, not a different person. Idempotent."""
    try:
        game_id = payload.game_id or 'middle_earth'
        mind = (
            db.query(Mind)
            .filter_by(game_id=game_id, character_id=character_id)
            .one_or_none()
        )
        if mind is None:
            return {
                'character_id': character_id, 'mind': None,
                'deleted': {'memories': 0, 'forgotten': 0, 'beliefs': 0,
                            'needs': 0, 'episodes': 0, 'musings': 0},
                'seeds': 0,
            }
        deleted = {
            # Beliefs are conviction-tier memories (#168): they die inside
            # the memories count; 'beliefs' reports the conviction share.
            'beliefs': db.query(Memory).filter_by(
                game_id=game_id, character_id=character_id,
                kind='conviction').count(),
            'memories': db.query(Memory).filter_by(
                game_id=game_id, character_id=character_id).delete(),
            'forgotten': db.query(ForgottenMemory).filter_by(
                game_id=game_id, character_id=character_id).delete(),
            'needs': db.query(Need).filter_by(
                game_id=game_id, character_id=character_id).delete(),
            'episodes': db.query(Episode).filter_by(
                game_id=game_id, character_id=character_id).delete(),
            'musings': db.query(Musing).filter_by(
                game_id=game_id, character_id=character_id).delete(),
        }
        mind.mood = dict(NEUTRAL_MOOD)
        mind.counters = {}
        preset = (
            db.query(MindPreset)
            .filter_by(game_id=game_id, slug=mind.preset_slug)
            .one_or_none()
        )
        seeds = seed_starter_beliefs(db, game_id, character_id, preset)
        musings = seed_musings(db, game_id, character_id, preset)
        mems = seed_memories(db, game_id, character_id, preset)
        db.commit()
        return {
            'character_id': character_id,
            'mind': {'id': mind.id, 'preset_slug': mind.preset_slug},
            'deleted': deleted,
            'seeds': len(seeds) + len(musings) + len(mems),
        }
    except SQLAlchemyError as exc:
        db.rollback()
        log.warning('reset_mind failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')


@router.post('/maintenance/consolidate', response_model=ConsolidateResponse)
def consolidate_degraded(
    payload: ConsolidateRequest,
    db: Session = Depends(get_session),
):
    """B10: batch consolidation for degraded minds (NPCs). Their closes
    only encode — this pass runs the deferred decay + pattern detection.
    `mind_ids` pins specific minds (degraded or not — an explicit pin is
    operator intent); otherwise every mind wired 'degraded', scoped by
    `game_id` when given."""
    try:
        query = db.query(Mind)
        if payload.mind_ids:
            query = query.filter(Mind.id.in_(payload.mind_ids))
        else:
            if payload.game_id:
                query = query.filter_by(game_id=payload.game_id)
        minds = query.all()
        results = []
        for mind in minds:
            w = {**DEFAULT_WIRING, **(mind.wiring or {})}
            if not payload.mind_ids and not w.get('degraded'):
                continue
            latest = (
                db.query(Episode)
                .filter_by(character_id=mind.character_id)
                .order_by(Episode.created_at.desc())
                .first()
            )
            idx = episode_index(latest) if latest else None
            if idx is None:
                continue
            # Degraded minds clean in batch too (C16): resolved needs
            # release their memory and duplicate rows fold in here.
            released = _release_resolved_needs(db, mind)
            merged = _compact_duplicates(db, mind)
            patterns = detect_patterns(db, mind, latest, idx, w)
            results.append({
                'mind_id': mind.id,
                'character_id': mind.character_id,
                'patterns': patterns['formed'],
                'patterns_faded': patterns['faded'],
                'needs_released': released,
                'memories_merged': merged,
                **decay_pass(db, mind, idx),
            })
        db.commit()
        return ConsolidateResponse(minds=len(results), results=results)
    except SQLAlchemyError as exc:
        db.rollback()
        log.warning('consolidate failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')


@router.get('/packs/{game_id}/versions', response_model=PackVersionsResponse)
def pack_versions(game_id: str, db: Session = Depends(get_session)):
    """B10 (PRD §9.2): the version ledger of a game's world pack."""
    try:
        versions = [
            PackVersionOut(
                game_id=v.game_id, version=v.version, status=v.status,
                namespace=v.namespace, note=v.note,
                created_at=(
                    v.created_at.isoformat() if v.created_at else None
                ),
            )
            for v in list_versions(db, game_id)
        ]
        return PackVersionsResponse(
            game_id=game_id,
            active_version=active_version(db, game_id),
            versions=versions,
        )
    except SQLAlchemyError as exc:
        log.warning('pack_versions failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')


@router.post('/packs/{game_id}/clone', response_model=PackVersionOut)
def pack_clone(
    game_id: str,
    payload: ClonePackRequest,
    db: Session = Depends(get_session),
):
    """Copy the live pack into a draft namespace — edit it in the admin or
    test it via game_id '<game>@draft-N' without touching production."""
    try:
        row = clone_pack(db, game_id, note=payload.note)
        db.commit()
        return PackVersionOut(
            game_id=row.game_id, version=row.version, status=row.status,
            namespace=row.namespace, note=row.note,
            created_at=row.created_at.isoformat() if row.created_at else None,
        )
    except SQLAlchemyError as exc:
        db.rollback()
        log.warning('pack_clone failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')


@router.post('/packs/{game_id}/promote', response_model=PromotePackResponse)
def pack_promote(
    game_id: str,
    payload: PromotePackRequest,
    db: Session = Depends(get_session),
):
    """Publish a draft: the live pack is archived as a frozen snapshot and
    the draft's rows replace it in one transaction. Readers keep using
    `game_id`; the resolver cache is dropped so the new pack is live."""
    try:
        prev_active = active_version(db, game_id)
        row = promote_pack(db, game_id, payload.version)
        if row is None:
            raise HTTPException(status_code=404, detail='draft not found')
        db.commit()
        return PromotePackResponse(
            game_id=game_id, version=row.version, status=row.status,
            archived_version=prev_active or 1,
        )
    except SQLAlchemyError as exc:
        db.rollback()
        log.warning('pack_promote failed: %s', exc)
        raise HTTPException(status_code=503, detail='mind persistence unavailable')
