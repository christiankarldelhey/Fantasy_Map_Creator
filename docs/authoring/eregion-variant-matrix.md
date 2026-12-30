# Eregion — the Variant matrix

The record the ADR-0024 amendment asks for: which surfaces of the pilot
region carry which lanes, which gaps are deliberate, and which await an
editorial decision. This is the canonical worked example referenced by
`docs/authoring/variant-migration-playbook.md`. Update it when faces are
authored, retired or re-judged — it is a living editorial document, not a
generated snapshot.

Legend: **—** = deliberately empty (judged, with reason); **?** = never
judged, awaiting the human.

## Surfaces

### `dep:reg:70` — the regional summary (lands crossed)

| lane | faces | notes |
|---|---|---|
| World | `snow` → `cold` → `winter` | authored order is the precedence: the specific condition outranks the season |
| Passage | `first-crossing`, `returning-crossing` | first crossing vs. measured return |
| Inner | `fearful-attention` (`mood:fear`), `peaceful-attention` (`mood:peace`) | same facts — missing birds, wind, hollies — offered to opposed attention |

### `dep:biome:70:hills` — the dominant terrain

| lane | faces | notes |
|---|---|---|
| World | `snow`, `cold` | |
| Passage | `returning-slopes` | no first-crossing face: the regional summary already carries the first entry into Hollin; duplicating it in the terrain would double-tell the same moment |
| Inner | `fearful-slopes`, `peaceful-slopes` | proven live in the `variants` golden run |

### `dep:biome:70:forest` / `:road` / `:trail` — lesser terrain faces

| lane | faces | notes |
|---|---|---|
| World | forest `winter` · road `winter` · trail `rain` | migrated legacy keys; single-face coverage |
| Passage | ? | never judged — do these lesser surfaces honestly change with the traveller's history? |
| Inner | ? | never judged — thin coverage may be honest here, but nobody has asked |

### `E-00` — the coming-in ambient

| lane | faces | notes |
|---|---|---|
| World | `spring` / `summer` (grass up) · `autumn` / `winter` (grass down), each gated on its season + ground | OR by duplication, the case that set the rule |
| Passage | **— happening-owned** | the arrival is narrated by the `e00_arrival_*` / `e00_reentry` happenings; a Passage variant would double-tell them |
| Inner | ? | never judged |

### `E-04` — the hollow

| lane | faces | notes |
|---|---|---|
| all | **— happening-owned** | the velada (`e04_velada_default/miedo/alborada`) and the second-night offer own what the hollow does; variants must never pre-tell them. The hollow's perception is carried by its brief and the happenings' own gating |

### `E-01` — the holly belt

| lane | faces | notes |
|---|---|---|
| World | `spring` / `summer` · `autumn` / `winter` | season + ground, duplicated per season — same repair as E-00 (the array-id seasons never fired) |
| Passage | `returning-road` (`entry:return`) | the second time the lines are already a road: the traveller walks the middle knowing the paving is underfoot |
| Inner | **—** | an orientation feature, not an atmosphere — no honest Inner face |

### `E-07` — the city (Ost-in-edhil)

| lane | faces | notes |
|---|---|---|
| World | `rain` (`weather:wet`), `cold` (`weather:cold`) | cold was gated `weather:frost` — registered but never emitted, a silent dead face, retagged |
| Passage | `first-sight` (`entry:first`, vetoed by `entry:return`), `the-return` (`entry:return`) | the first sight is only true when it is not a return; `entry:return` is place-scope — emitted when the place was already told this trip, so re-entering the *region* never lies about a city the traveller has not seen |
| Inner | `fearful-city`, `peaceful-city` | exposure vs. patience — the legible streets read either you or themselves open to reading |

### `E-02` mounds · `E-03` stair · `E-05` black pool · `E-06` thicket · `E-08` yew court · `E-10`/`E-11`

? — never judged. Candidates for the same treatment in a later pass;
the black pool and the yew court are the editorially strongest.

### The `dep:loc` red herring — corrected

An earlier version of this matrix listed `dep:loc:1098` Ost-in-edhil,
`dep:loc:1104` Dun Udrost and the two Fennas as Eregion places awaiting
judgement. Investigation corrected that:

- `dep:loc:1098` is unanchored legacy duplicating what `E-07` covers.
- `dep:loc:1104` Dun Udrost is scoped to **Dunland (72)**, not Eregion.
- `dep:loc:494` Fennas Drunnin is scoped to the **Lone-lands (81)** —
  the Fennas duplication question belongs to that region's work, not here.
- `dep:loc:1214` is unscoped entirely.

The real Eregion places are the anchored fichas `E-01`…`E-11` above.

### The singing / the watchers

Not variant surfaces at all: the singing is a contact encounter, the
watchfulness lives in the region's invariant brief. Both are declared
ambiguous by the profile — the doctrine's canon case of a phenomenon the
traveller reads rather than a face the world wears. Nothing to migrate;
do not duplicate as variants.

## What would make this matrix final

1. The human reading of the `variants` golden run — the art half of the
   acceptance, pending.
2. Editorial judgement on every **?** above, replacing each with either
   authored faces or a **—** with its reason.
3. Judgement on the remaining anchored fichas (`E-02`, `E-03`, `E-05`,
   `E-06`, `E-08`, `E-10`, `E-11`) — faces or a reasoned **—** each.
