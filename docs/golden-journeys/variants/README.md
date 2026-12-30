# Golden journey — `variants` run

The acceptance evidence for the lane-aware conditional Variants (ADR-0024
amendment). Same golden day for both archetypes: a cold late-autumn
crossing into Eregion (first entry), hills morning and afternoon, the
half-heard singing mid-morning, the hollow (E-04) by nightfall.

## The selection trace — what the machine chose

Golden day, events carrying variant materials:

| archetype | event | world | passage | inner |
|---|---|---|---|---|
| frightened (`worried`) | terrain (hills, morning + afternoon) | `cold` | — | `fearful-slopes` (`mood:fear`) |
| frightened (`worried`) | region entry (Eregion) | `cold` | `first-crossing` (`entry:first`) | `fearful-attention` (`mood:fear`) |
| serene (`steady`) | terrain (hills, morning + afternoon) | `cold` | — | — |
| serene (`steady`) | region entry (Eregion) | `cold` | `first-crossing` (`entry:first`) | — |

The exact shape the doctrine predicts: the World face (`cold` — outranking
`autumn` by authored order) and the Passage face (`first-crossing`) are
identical for both, because reality and history are the same. Only the
Inner lane diverges, because the attention does. `steady` emits no mood
tag, so no Inner face speaks for the serene traveller — the plain face is
the correct telling, not a missing one.

## What to judge as a human

- Whether the frightened chapter reads the same ground as more watched,
  more edged, than the serene one — **without the facts changing**: same
  cold, same hollies, same missing birds in both.
- Whether the Inner faces were woven into the perception rather than
  concatenated (no "and also he felt afraid" checklist seams).
- Whether the hollow's happenings still own what happens there — the
  variants should never have pre-told them.
- Known artifacts unrelated to the variant machinery: the narrator still
  wobbles on the character's name (`Eldridge—no, Eldrin—`), and the
  watching quality of Eregion appears in both chapters — that is the
  region's invariant brief doing its work, not the Inner lane leaking.

## Reproduce

    cd backend && node scripts/golden_journey.js --run=<name>

The golden day carries the variant rows live from the seeds (region
depiction, hills depiction), a cold dry climate, and first-entry passage
tags — the moment the selector resolves against, exactly as generation
would build it.
