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

### `dep:loc:*` — the named places

| record | place | state |
|---|---|---|
| `dep:loc:1098` | Ost-in-edhil | ? — no variants, never judged. The great ruined city is exactly where first sight vs. return, fear vs. peace, could carry faces of their own |
| `dep:loc:1104` | Dun Udrost | ? — never judged |
| `dep:loc:1214` | Fennas Drúnin | ? — never judged |
| `dep:loc:494` | Fennas Drunnin | ? — never judged; and see the data-quality note below |

### The singing / the watchers

Not variant surfaces at all: the singing is a contact encounter, the
watchfulness lives in the region's invariant brief. Both are declared
ambiguous by the profile — the doctrine's canon case of a phenomenon the
traveller reads rather than a face the world wears. Nothing to migrate;
do not duplicate as variants.

## Data-quality observations

- `dep:loc:1214` "Fennas Drúnin" and `dep:loc:494` "Fennas Drunnin" look
  like the same place twice (accent drift). Verify against the geography
  before authoring either — the perfiles workflow has hit this pattern
  before (DR-06 → WO-03).
- `dep:loc` records carry no rotation either: several named places may be
  thinner than their literary weight suggests, independent of variants.

## What would make this matrix final

1. The human reading of the `variants` golden run — the art half of the
   acceptance, pending.
2. Editorial judgement on every **?** above, replacing each with either
   authored faces or a **—** with its reason.
3. The Fennas Drúnin/Drunnin deduplication question answered.
