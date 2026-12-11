# Backend scripts

Local harnesses and verification tools. These are not part of the deployed
app — they run against a local database and (some of them) a running local
mind-engine at `http://localhost:8001`.

## Route lab (`route-lab/`)

Replays a frozen route through the real `generateDay`/day-player pipeline —
the only harness that exercises the scene-played day end to end without the
UI. Forks are ceded to the mind, artifacts (per-day events, beats, chapter)
are written under `data/route-lab/runs/<run>/`.

Fixtures are frozen route shells captured from real trips. They live in
`data/route-lab/fixtures/` — **local only** (the whole `data/` tree is
gitignored): regenerate them with `capture-route.mjs` on any machine that
has the trips in its database.

```bash
# capture a fixture from a trip in the local DB
node backend/scripts/route-lab/capture-route.mjs data/route-lab/fixtures <tripIdOrPrefix>

# play a frozen route for real
node backend/scripts/route-lab/run-route.mjs \
  --fixture data/route-lab/fixtures/aranath-to-talath-uichel-d63e7c97.json \
  --days 3 --seed-base 42100 --language spanish

# inspect a run's artifacts
node backend/scripts/route-lab/inspect-run.mjs <runDir>
```

## Other harnesses

- `smoke_day_player.js` — a synthetic day through the day player: fork
  pausing, choosing, epilogue assembly. Fast choreography check.
- `demo_interaction_day.js` — the seeded interaction demo.
- `verify_wolf_pilot.js` — the ADR-0022 wolf pilot verification.
