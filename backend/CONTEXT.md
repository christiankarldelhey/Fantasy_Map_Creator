# Game World

> *El mundo decide qué pasa: un mapa, un calendario, y los que lo cruzan.*

The host world the traveller journeys through: geography, the in-world calendar (TA 3017–3018), encounters, and the Movers whose presence is a function of the date. Owned entirely by the host; the Mind Engine only ever sees it as Condition and Events.

## Language

### Beings

**Entity**:
A kind of thing that can be met on the road — orcs, a bear, elves — and also the uncategorizable the world puts in your path: hazards (severe weather), sites, resources. An archetype with probabilities per region, never someone in particular; `is_npc` marks which kinds can talk. The `entities` table is the catalogue of what exists and houses three families: Entities (encounter draws), Movers (`tier='mover'`), and Place-hosts (`tier='resident'`).
_Avoid_: creature, NPC, monster

**Place-host**:
The person a kept place keeps — a real `entities` row (`is_npc`, `tier='resident'`, `location_id` → her home) minted once at seed from the place's own words: the keeper's people and gender pick the pool, the record's id draws the name, so the same smial keeps the same Mimosa on every trip. Never in encounter draws (no presence fields); met only by arriving at her door. Not a Mover — no Legs, no campaign, no calendar; she is simply *there*. A group-archetype is never named as data — a band's chief may be named in its aspect's prose; only individuals carry a person-name.
_Avoid_: NPC blob, keeper field, generated name

**Mover**:
An authored being whose reach is a function of the in-world date: a named person, a company, or a faceless host. Appears, moves and vanishes by the calendar on tracks the traveller cannot change. Owns a motivation and a story told Leg by Leg; not an Entity and never in the encounter pools' data.
_Avoid_: NPC, moving entity, actor, unit

### Legs — a Mover's story

**Leg**:
One stretch of a Mover's story: where it is, what it is doing, over a window of dates. Carries its own Beat and visibility. Movers appear, disappear and change what they are doing Leg by Leg.
_Avoid_: phase, stage, segment

**March**:
A Leg with a day-by-day Trail — for those whose movement is visibly geographic (armies, caravans, a rider on the roads).
_Avoid_: route leg, trip leg

**Presence**:
A Leg of region + date window + level — for those who roam an area and are met by chance (a ranger in Ithilien, an orc patrol).
_Avoid_: spawn zone, territory

**Resident**:
A Leg anchored to a location — for those who are simply there, always or in season (an innkeeper, a spy at his table, the watcher at a gate).
_Avoid_: static, garrison

**Trail**:
The baked day-by-day positions of a March; immutable seed data, read-only at runtime.
_Avoid_: path, track record

### Meeting them

**Crossing**:
The traveller coming inside a Mover's reach — inside a March's contact radius, a Presence hit, or stopping at a Resident's place. Fires that Leg's Beat. A Crossing is an event of the day, never a roll of the entity pools.
_Avoid_: collision, contact, meeting

**Trace**:
A Mover's sign felt from afar — inside a March's notice radius or through a signs-visibility Leg: tracks, smoke, rumours at an inn. Life at a distance, never an encounter.
_Avoid_: clue, hint, foreshadowing

**Beat**:
The authored content of a Crossing — who is met, what they are doing on that Leg, what the encounter leaves. Static in v1; the shape leaves room for interactive encounters later.
_Avoid_: script, cutscene, dialogue

**Unease**:
The tint a region carries while a hostile Leg is active in it — tension visible at a glance without revealing any position.
_Avoid_: heat, danger overlay, alert level

**One-shot**:
A Crossing is lived once per Leg: lingering where a host passes narrates further Traces, not repeated Beats.
_Avoid_: cooldown, dedup

### Places — where things happen

**Location**:
A named point of the gazetteer — geometry plus world facts (name, type, population, inhabitants), mostly sourced from TA ~1640 material. Answers "what exists and where"; carries no game logic. Its `description` migrates to a `depiction` record under the narrative consolidation — geometry tables keep no prose.
_Avoid_: POI, waypoint, marker

**Place**:
An authored narrative record — what the traveller finds at a spot, its variants, its secret, what he can do there, what the day remembers. Written for TA 3018; when a Place and its Location disagree, the Place is canonical. A narrative record never owns geometry: its position is always borrowed — a point from its anchor Location, a feature's geometry via `depiction_id`, or a region by scope (ambients, arrivals, regional depictions). Shared fields are real columns (`description`, `variants`, `mechanics`, `refs`, `region_ids`); `payload` keeps only the kind-unique spec (ficha base/sections/beats/options/secret, region rotation/facts, provenance) — never scalar copies of columns, though an `{en,es}` `name`/`type` object stays (it carries more than the flat TEXT columns).
A `place` record is always one specific spot where the traveller feels something, something happens, or he must decide — a tower, a wood, a castle, a hill, a hollow; at most a small group of hills. A road is not a place (a crossroads or a fork is); a river is not a place (a ford, a bridge or a boat crossing is). A person met there is named inside the Place only if fixed there; people who move are encounters, region-wide traits are ambients. Small landform Places are always welcome — a lone copse, a named hill — however small the story: the tree species, what is heard there, the hill's shape, the wind on top, how it looks from outside. Anchor them to real biome polygons or elevation features when available (the `refs` column records the source feature ids).
_Avoid_: site, encounter card, quest

**Narration**:
The whole quiet narrative layer — every record the world tells about a place, feature or scope, in one table (`places_narration`, ADR-0015). Two kinds only: `place` (anchored ficha with radii) and `ambient` (every other scope-bound voice — region/biome/water depictions, atmosphere, arrivals, lore). All records share one shape: prose lives in universal columns (`aspect` for the face seen from outside up close, `sighted_far` for the silhouette read from beyond reach before the place is known, `presence` for being there, plus `lore`/`secret`/`sections`/`facts`/`notes`/`channel`/`traveller_use`/`variants`/`rotation`); `payload` keeps provenance only. The moments a record can speak live in `situations` — authored descriptors (gating + prose) only; the options inside them are rows of the `interactions` table. Beings are never Narration: entities and movers are encounters, a separate family.
_Avoid_: places table, interactions table, description column, mechanics column

**Brief**:
What the narrator is told about a record: the facts of what is there, what a traveller perceives, and the limits of what never happens, short enough to leave the telling to the narrator. It states the world, never what the traveller feels or does. Briefs layer downward: a region contributes its dominant facts, limits and Declared voice; the more specific layer contributes its own full Brief. Limits are cumulative — what a wider layer forbids, a narrower layer may not allow.
_Avoid_: description, ficha, narrator prose

**Declared voice**:
The short hand-written instruction (`voz`) for how a region speaks — what its authors' vein means in practice. It is declared once on the region Brief and inherited downward; it is not a line of narration.
_Avoid_: tone, style, mood

**Signature**:
The single sentence (`firma`) carrying a record's own voice that may travel with a Brief. An offering the narrator is free to use or leave. It is not the Declared voice instruction.
_Avoid_: quote, flavour text, tagline

**Authored prose**:
The long literary writing behind a record. It is source material for authors and is not what the narrator is told.
_Avoid_: brief, presence

**Tag set**:
The closed vocabulary that gates conditional narrative (registry `tags.json` → `narration_tags`). The world emits it per day — `region_day:N`/`entry:first`/`entry_count:N`/`days_since_exit:N` (stay arithmetic from `trip_days.regions`), `season:*`, `weather:*`, `ground:*`, `phase:*`, plus state tags from the character (`mind:fatigue`, `mind:hunger`, `mind:thirst`, `mind:melancholy`). A situation is a candidate when all its `tags` are present and no `not_tags` are; the host resolves which situations the day holds, and the interaction engine + Mind choose among their `interactions` rows — the higher self will expose the same pool to the player later.
_Avoid_: conditions DSL, triggers

**Depiction**:
An `ambient` record that says what a gazetteer feature *is like* — this lake, any river in Dunland, or a whole region/kingdom. Bound 1:1 to its feature by `depiction_id` (its prose lives in `aspect`/`rotation`), or scope-bound by `payload.region_name`/`payload.category` when generic. Not a Place: it describes what exists, it does not add a spot.
_Avoid_: description, feature text

**Situation**:
One entry of a record's `situations[]` — the authored moment, pure descriptor: `id`, gating (`tags`, `not_tags`, narrative `when`, `once`), `mind` notes, and the world's prose (`situation`). What the traveller can *do* inside it lives wholly in the `interactions` table (`<situation>:<option>` / `<situation>:sole` rows: `act`, `need_tags`, `skill`, `outcomes.{success,failure}.{text,effects}`) — traveller-action prose (the old `stance`) is outcome text, stamped onto `dialogue_content.traveller_stance` when the engine applies it. The engine resolves each Situation through one chooser. `context:overnight` marks the rest rail.
_Avoid_: interaction record, mechanic card

**Conditional alternative**:
Any authored content whose selection depends on the tag set of the moment. This is an umbrella for reasoning, not a concrete kind of record: the concrete forms are Variant, Happening and Outcome, and they must not be collapsed into one another.
_Avoid_: variant as a catch-all, conditional content

**Variant**:
A conditional alternative face of the same narrative content. In the World or Passage dimension it may displace its base while its moment holds; in the Inner dimension it does not replace that face but modulates how it is perceived. When the moment passes, the unconditioned face returns. A Variant describes the same reality under another hour, season, weather, bodily state or quality of attention. It may repeat, carries no consequences and is never an event.
_Avoid_: outcome, happening, rewrite

**Variant lane**:
One of the three independent dimensions along which Variants may be chosen: **World** (what the moment is like), **Passage** (the traveller's history of entering, returning or staying) and **Inner** (the traveller's momentary humour, body and shadow). At most one Variant wins in each lane; a winning World or Passage face may take the exterior base's place, while a winning Inner face accompanies it as a modulation of attention. The winning materials are handed to the narrator separately to be woven, never concatenated mechanically.
_Avoid_: channel, layer, priority bucket

**Happening**:
The distinctive scene a place can give when the traveller is in it: deterministic, tag-gated, at most one per place per trip. A Happening is an event of the day and may become memory; it is not a repeatable face of the place and not merely another description of it.
_Avoid_: variant, triggered description, random event

**Outcome**:
What an Interaction did when it resolved — the lived result of an act, including any consequences the world applies. An Outcome may be conditional, but it is never merely a different wording of unchanged prose.
_Avoid_: variant, flavor text, narration-only result

**depiction_id**:
The FK a geometry row (`water`, `biomes`, `roads`, `regions`, `locations`) carries to its narrative record — the *described-as* link. One feature has at most one Depiction; many features may share a record (every segment of a named road). Materialized by the seed from `refs`; `ON DELETE SET NULL` drops the link, never the feature.
_Avoid_: narrative_fk, place pointer

**hosted at**:
The link from a narrative record to the Location whose point it occupies — `location_id`, 1:N: one Location hosts many records (a town holds an inn ficha, a market ficha). The opposite binding of `depiction_id`: hosted-at answers *where is this spot*, described-as answers *what is this feature*.
_Avoid_: FK, parent

**location_ref**:
The authoring-side name of the hosted-at anchor, as written in the JSON record (`location_ref: {id, name}`); the seed resolves it to `location_id`.
_Avoid_: FK, parent

**feature refs**:
Authored links from a record to the gazetteer features it speaks about — the `refs` column such as `{"water": [42], "road": [12, 13], "biome": [7]}`. The durable truth for described-as bindings: the seed materializes `depiction_id` on the geometry rows from them, so a gazetteer re-import re-attaches every link.
_Avoid_: FK to roads/water/biomes, live reference

**scope**:
How a generic record is found when no feature points at it — the resolver ladder `type` + `region_id` + `cultural_family`, tie-broken by `priority`. A depiction scoped `type='river', region_id=Dunland` describes every river there that has no ficha of its own.
_Avoid_: fallback rules, defaults

**size radius**:
The distance from a record's anchor geometry within which the traveller is *at* it — its variants, secret and options apply.
_Avoid_: trigger zone, bounding box

**influence radius**:
The distance from a record's anchor geometry within which it already exists narratively — locals know it by name and can be asked about it, and its signs are felt before arrival.
_Avoid_: aggro range, visibility radius

**origin**:
A Place's real-world inspiration — the folk motif, tale or building the record is modelled on (e.g. a Scottish peel tower, a folklore motif). Authoring metadata, `{es, en}`; it is never sent to the narrator and never informs prose.
_Avoid_: source, reference, citation

**in-world rule**:
Every narratable field — `name`, `lore`, `base`, `base_lore`, `variants`, `sections`, `secret`, `beats`, `options`, `traveller_use` — is written entirely inside Middle-earth. Real-world sources (countries, authors, works, folklore traditions, historical analogues) never appear in them: name the model and the record loses its lore. Real-world material lives only in `origin` (per-record inspiration) or in `design-context.json` (region design packages — the un-seeded authoring notebooks that once were `ctx_*` lore records).
_Avoid_: breaking the fourth wall, meta references

### Land — what the traveller is inside of

**Region**:
The narrative, cultural and political unit of the map — what answers "where am I" in story terms (Harlindon, Rohan, the Lone-lands). A region is the scope of encounters, depictions, ambients and regional arrivals, and the unit a traveller remembers having crossed. A region deliberately ignores environmental variation inside itself: contrasts of weather and vegetation within one region are internal texture, not a reason to split it. Underground realms have no region of their own — the map knows only the surface (Moria is part of the Central Misty Mountains, not a region).
_Avoid_: province, zone, biome, climate region

**Climate Zone**:
The environmental layer of the map, independent of regions — a latitudinal, altitudinal or maritime pattern of cold, wet and season, originally modelled on a real-world analogue (Köppen class, analogue location). One region may hold several Climate Zones (Ithilien's warm south and shadowed north, the Coldfells' high rock and plague-empty moors); one Climate Zone may span several regions. A point of the map resolves both answers separately: what land you are in (Region) and what the sky is doing to you (Climate Zone).
_Avoid_: region climate, weather type

**Editorial mood**:
A region's canonical one-line editorial identity — "the garden at war" for Ithilien, "the deep dark" for the Central Misty Mountains — written in the region's narrative profile (`docs/perfiles-regiones/`). Not data: no field, no table. It is the rubric editorial curation is checked against — whether an encounter, a rotation or a place belongs is judged by asking if it serves the region's Editorial mood. The curation rule of thumb: cut what is evidently absurd, reduce what is improbable-but-explicable, keep what has a plausible story.
_Avoid_: Mood, theme, vibe, tone setting
