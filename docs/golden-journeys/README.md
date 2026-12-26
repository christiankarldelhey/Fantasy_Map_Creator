# Golden journeys

The standing acceptance method for narration work (ADR-0024): controlled
runs of **contrasted characters** through the same ground, transcripts
kept, read and judged by a human. Mechanical tests verify the code; these
transcripts are how the art is judged.

## The method

`backend/scripts/golden_journey.js` runs two archetypes through synthetic
days, for real — the dayPlayer machine, the live seeds, the live Mind
Engine, real narrations:

- **frightened** — preconditioned with two ordeal days (wolf attacks,
  sleeping rough, low energy, high shadow), then the golden day.
- **serene** — preconditioned with two calm days, then the golden day.
- **The golden day is identical for both**: a stretch of Eregion, the
  half-heard singing mid-morning, arrival at the hollow (E-04) by late
  afternoon, the night inside it.

Each run writes `<run>/<archetype>.json` (everything: what the engine
chose, what the narrator received, what it wrote, what memory remained)
and `<run>/<archetype>.md` (readable: mood trajectory, engine
resolutions, chapters).

    cd backend && node scripts/golden_journey.js --run=<name>

Prerequisites: mind-engine on :8001, seeds loaded. Characters are
throwaway (`golden-<archetype>-<run>-<rand>`); re-runs never reuse a mind.

## The baseline

`baseline/` is today's system, captured before the stage-one work of
issue #259. `baseline-rough/` is the first exploratory capture, kept for
its evidence — the harness itself had bugs then (the hollow's presence
never reached the narrator; episodes closed after the snapshot).

### What the baseline already shows

Read across both runs, today's failure modes — the same ones the
region-narrative review diagnosed from the data side — are visible in
the prose:

1. **The narrator contradicts resolved outcomes.** The singing's
   resolution was "he does not wait for the melody to resolve"; the
   serene chapter narrates "he stood still for a long moment, waiting
   for it to return".
2. **The character is renamed and re-gendered.** Both characters are
   Marbeth, a Celebrian-preset mind; one chapter calls him "Aric", and
   both are narrated as "he" — the authored outcome texts are
   male-default and the narrator follows them.
3. **The preset dominates the person.** Both archetypes share the
   Celebrian starter grief, so the serene traveller also walks "the
   dark corners of the recent past" — calm preconditioning cannot
   surface against two centuries of baked-in mourning.
4. **The mood wheel barely moves.** After two days of wolf attacks
   resolved with `felt:afraid` intensity-4 outcomes, the frightened
   mind still reads `steady` (valence −0.099 against the serene
   −0.095). Whatever the events carry, the wheel does not turn within
   the span of a journey's worst days. Stage one depends on this
   pipeline — tag-gating on mood is meaningless if no mood ever
   reaches the tags — see issue #259.
5. **Timeouts are part of today's reality.** `close` regularly exceeds
   its 5 s client budget; one `narrate-scene` exceeded 90 s. The
   harness now waits out the close before snapshotting the mind.

## How to read a before/after

When stage one lands, re-run the same harness (`--run=after-stage-one`)
and read the golden day of both archetypes side by side against
`baseline/`:

- the frightened and the serene traveller must **live the same hollow
  differently** — not just in mood metadata, in the prose;
- the region's limits must hold: nothing speaks, nothing is confirmed;
- the resolved outcome is the floor of what happened — the prose may
  deepen it, never contradict it.
