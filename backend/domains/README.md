# Domains

Internal boundaries for the eventual Map / Game / Mind Engine split (see
`/Users/christiankarldelhey/Documents/Middle Earth Map/.windsurf/plans/three-api-split-eecbbd.md`
and `docs/mind-engine-prd.md`). Still one deploy, one process, one database —
only the code is partitioned.

## Domains

- **map/** — geospatial and climate lookups. Routing, DEM, biomes, regions,
  roads, water, climate/moon data. No game rules, no per-user state.
- **game/** — rules, persistence, mechanics. Auth, users, characters, trips,
  inventory, encounters selection, day generation. Owns every table that
  changes per user/character/trip.
- **story/** — the Node-side half of Mind Engine: contract translators
  (mind/toEvents.js, toOpenPayload.js), the HTTP seam (mindClient.js,
  narrateDay.js), narrative continuity *shaping* (tripHistory.js — SQL
  itself lives in game/services/world/tripHistoryReads.js, reached through
  story/adapters/gameClient.js) and story-owned phrase banks
  (naturalLanguage/terrainPhrases.js, phraseVices.js). Prompt assembly and
  the LLM call itself live in the mind-engine Python service
  (../../mind-engine); narrateDay.js calls it over HTTP
  (`POST /episodes`, `/narrate-day` fallback). No direct reads of game or
  map tables — those cross adapters/*Client.js only.

## The adapter rule

A file inside one domain's `services/` must never `import` a file inside
another domain's `services/` directly. Cross-domain calls go through that
domain's `adapters/*Client.js` (e.g. `game/adapters/mapClient.js`,
`game/adapters/storyClient.js`, `story/adapters/gameClient.js`). Today an
adapter is just a re-export — a plain function call, same process. That's the
seam: if a domain is ever extracted into its own deployed service, only its
callers' adapter files need to change (e.g. to `fetch()` calls), not the call
sites themselves. `story/services/narrator/narrateDay.js` already does this
for the mind-engine (a real `fetch()`, since that domain is now a separate
Python service).

`db.js` and `middleware/auth.js` stay shared at the `backend/` root for this
phase (see plan's "Open questions" — flagged as duplication debt for when a
physical split happens).

## Routes validate and respond; SQL lives in services

A route file's job is the HTTP seam: read params, validate, authenticate,
call a service, shape the response. It does not write SQL. Queries live in
`services/` modules — often a dedicated `*Reads.js` (see
`game/services/world/tripHistoryReads.js` for the pattern) — with names that
say what they fetch, so the same question is asked in exactly one place and
can be tested without standing up Express.

This is enforced with a ratchet, not a big-bang refactor:
`backend/tests/route-sql-ratchet.test.js` counts direct
`pool.query`/`client.query` calls inside `*/routes/*.js` and fails if the
count goes **up**. Any PR that moves queries out of a route lowers the cap
in the same commit. When you touch a route, move its queries — `trips.js`
is the first customer, since the narration-flow work is already there.

## Known ownership debt (tracked, not blocking)

- `game/services/world/{encounters.js,interactionResolver.js,
  placesInteractions.js,tripDay.js}` still mix proximity/geometry selection
  (arguably Map), mechanical consequences (Game), and encounter-form/dialogue
  selection (arguably Story) in one flow. Flagged in the plan as needing a
  closer read before further splitting; left as Game for now since it's the
  layer that ultimately writes the resulting state.
- `character_thoughts` (table) is orphaned content: the thoughts feature was
  retired when the mind engine took over interiority. The authored rows may
  be worth re-homing into NL pack seeds before the table is dropped.
- `region_biome_descriptions` is read by `story/services/naturalLanguage/
  terrainPhrases.js` — treated as story-owned authored content (phrase banks
  for terrain), so the direct read is intentional, not a leak.
- Story has no DB tables of its own; `db.js` and `middleware/auth.js` stay
  shared at `backend/` root for this phase (flagged as duplication debt for
  when a physical split happens).
