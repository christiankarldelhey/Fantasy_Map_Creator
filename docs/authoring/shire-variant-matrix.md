# The Shire (85) — migration matrix

The second region migrated, after Eregion. Read `eregion-variant-matrix.md`
first: the lanes, the doctrine and the vocabulary live there. This document
records what the Shire pass actually found and decided — the differences
from Eregion are the point.

## What was different here

Eregion's migration was mostly *variants* — faces of an empty land. The
Shire's migration is mostly *decisions* — a full land, densely peopled,
where the content is social. The inventory revealed the region was in far
better shape than feared: the offer-shaped situations were already authored
with complete bilingual outcomes; what was missing was the mechanism to
fire them (now in master) and the curation to mark them.

## The editorial keystone: the regional brief

`dep:reg:85` now carries its brief, written as the exact mirror of
Eregion's. Eregion: *todo parece a punto de suceder, y no sucede nada*.
The Shire: **no parece pasar nada, y pasa todo**. Every constraint the
fichas inherit:

- *nunca* — no violence inside the bounds, no real authority, the uncanny
  never confirmed, hostility expressed by closing doors, the only possible
  loss being time lost in conversation.
- *voz* — the comedy is of scale, never of mockery; menace is
  administrative; hospitality is total and unavoidable; precision about
  the local, deliberate vagueness about the outside.

## Variants — the small mechanical pass

| surface | what existed | what was done |
|---|---|---|
| `dep:reg:85` | summer/winter/rain, already tagged | nothing — already migrated |
| `dep:biome:85:*` | mostly tagged; `trail` had a dead keyed `cold` face | tagged `weather:cold` |
| SH-17 (the Brandywine) | two keyed `night` faces | tagged `phase:night` |
| SH-06 (the mushroom field) | keyed `si_estaba_robando` / `si_el_viajero_no_estaba_robando` | **not variants — converted to outcomes** |

### The act-keys doctrine (decided in this pass)

Keys like `si_estaba_robando` and (in Lone-lands) `despues_de_carnear`
condition on **past acts of the player**, which no moment tag can express.
Decision: they are not faces of the place — they are consequences of a
decision, and belong in the offer/outcome channel. SH-06 is the exemplar:
the traveller's choice (pick or walk on) resolves into the farmer's two
arcs — the long conversation and the years of gossip, or the cleared-up
invitation and two hours of mushroom talk.

## Offers — the curation pass

27 situations marked `offer: true`. The full list with the shape of each
decision is in `docs/authoring/migration-inventory-85-81.md`. Three
classes emerged:

- **Social forks** (SH-01/02/03/05/10/11/12/14, SH-33/35) — the richest
  content: how much to answer, which mill, whether to praise a flowerbed.
- **Stay offers** (`shNN_stay_offer`) — where to stop for the night, often
  with a local-colour second option (the reading society, the mushrooms,
  the Neblin-nuggets). These are the Shire's daily rhythm: crossing it is
  choosing where to be absorbed.
- **Not marked**: `sh39_look` — a single option is not a decision. Its
  ficha stands as a sighting; whether it grows a real offer is editorial
  work not yet done.

`seguir camino` rows are intentionally hollow — walking on has no outcome
text because nothing happens. That is correct, not a gap.

### Calibration note (open)

Fork density is uncalibrated: a day crossing several villages will offer
several forks. Whether that is the game we want — in the Shire, arguably
yes: being absorbed is the texture — is for the golden evidence and the
human's read. Also: offer gating uses day-wide tags, so a `phase:`
condition on an offer cannot fire yet; if timing gates are wanted (stay
offers only toward evening), the pool construction needs moment tags at
the location hour. Noted, not built.

## Secrets — five authored offers

The five fichas with real secret specs got their delivery, each a fork
costing time or attention, never a skill check — Shire doctrine consistent
with Eregion's:

| ficha | the fork | the secret |
|---|---|---|
| SH-01 | mirar las defensas con atención | two hands, two epochs of knots — generations |
| SH-04 | mirar bien en la sala del fondo | the weapons nobody can name, among the thimbles |
| SH-13 | hojear el libro de actas | the line from 140 years ago: they voted not to cut there |
| SH-16 | quedarse hasta tarde | "acá se come muy bien", said without drama |
| SH-18 | preguntar por qué está solo | even the trees are on record |

The seven empty `secret: null` stubs (SH-25/26/27/28/30/32/35…) are not
orphans — their hooks (elf artefacts, the haunted galleries, the bones,
the marsh creatures) are already delivered through existing outcomes or
guarded by the region's *nunca*: the uncanny is never confirmed. The
briefs carry this explicitly.

## Briefs — all 36 fichas

Every ficha now carries its brief (`es` / `se_percibe` / `nunca` /
`firma`, bilingual). The discipline held: the brief carries the place's
truth but never its secret's revelation — SH-16's brief knows he came
back without the language for what he saw; it does not know what he says
at the window. Each ficha also carries a `nunca` of its own, inside the
region's.

## What remains open

- The perfil (`docs/perfiles-regiones/shire.md` does not exist — there is
  no generator for the region yet; writing it is follow-up work).
- `weather:fog` and `phase:evening` canonisation — needed by Lone-lands,
  not by the Shire.
- The golden evidence for the Shire itself: this pass verified offline
  (all 32 marked offers resolve with 2+ rows; backend 434/434) but no
  golden journey crosses the region yet. The harness is Eregion-shaped;
  a Shire golden day is its own work.
