# Conditional Variants — authoring guide

How to write the conditional faces of a depiction so the same ground reads
differently under different weather, history and attention — without ever
changing what is real. The doctrine is ADR-0024 (amendment: lane-aware
conditional Variants); this guide is the working reference. Companion
documents: `variant-migration-playbook.md` — the operational sequence for
migrating a region — and `eregion-variant-matrix.md` — the canonical worked
example.

## What a Variant is — and is not

A **Variant** is a conditional alternative *face* of content that already
exists. It answers: how does this same ground read when the snow is on it,
when the traveller returns to it, when fear is doing the looking?

A Variant is **not**:

- a **Happening** — it never narrates an event, never pre-tells one. If
  something *occurs* (the velada in the hollow, the voice in the night),
  that is a happening with its own machinery. The variant may only change
  how the hollow's edges, water and silence are *perceived*.
- a change in reality — the snow variant does not make it snow; it speaks
  only when the world already snows.
- an emotional verdict — it never declares what the traveller feels, and
  never carries `felt:*`. It offers material; the Mind owns the feeling.

## The three lanes

Every conditional variant belongs to exactly one lane, derived from the
families of its tags:

| Lane | Families | Question it answers |
|---|---|---|
| **World** | `season:` `weather:` `phase:` `ground:` | What face does the world actually wear? |
| **Passage** | `entry:` `entry_count:` `region_day:` `days_since_exit:` `context:` | What does the traveller's history with this ground make of it? |
| **Inner** | `mood:` `mind:` `energy:` `shadow:` | What attention does the traveller bring? |

At most one variant wins per lane. The narrator receives the winners as
separate materials and weaves them into one perception — so the same
morning can be snowy (World), a first crossing (Passage) and read with
fear (Inner) without any of those faces competing.

## The gates

```json
{
  "id": "fearful-slopes",
  "tags": ["mood:fear"],
  "not_tags": ["weather:storm"],
  "phrases": ["To a fearful eye the broken slopes are full of edges; ..."]
}
```

- `tags` is a **conjunction**: every tag must be present. There is no OR —
  for "spring or summer" write two variants with the same text. Duplication
  in seeds is cheaper than a boolean language.
- `not_tags` vetoes by **absence**. It means "this tag is not present",
  never "the opposite is true". `not_tags: ["mood:fear"]` holds for the
  cheerful traveller and the melancholy one alike.
- The **lane is inferred from the tag families** — `not_tags` included.
  Never mix families of two lanes in one variant: the combination of snow
  *and* fear is produced by composing the two lanes, not by authoring a
  third structural form.
- The **`id` is a label only**. Nothing mechanical reads it. Name it for
  the human who will read the seed and the selection trace.

## The base

Every depiction has an unconditional face — either the depiction's own
text or an explicit variant with `"id": "base"` and no tags. The base is
what the place *is*; it never competes. A winning **World** or **Passage**
variant is an alternative telling of that outer face and may take its
place. An **Inner** variant never displaces it: fear does not erase the
hollow, it changes how the hollow is seen. Write accordingly:

- World/Passage variants may carry the full description — they can stand
  in for the base.
- Inner variants should be *modulations*: they assume the outer face is
  still there. "To a fearful eye the broken slopes are full of edges"
  works because the slopes were already described. An Inner variant that
  re-describes the place from scratch is a smell.

## Precedence — what wins inside a lane

When several variants of one lane are eligible:

1. **Higher cumulative value** — `region_day:3` beats `region_day:1`.
   Cumulative tags mean "this much or more", so the more specific duration
   is the more specific face. You do not need `not_tags` to exclude later
   days.
2. **More conjunctive tags** — `["weather:snow", "phase:night"]` beats
   `["weather:snow"]`.
3. **Exact mood over group** — `mood:uneasy` beats `mood:fear` for the
   uneasy traveller. Write the group face first, then the exact-word
   exception where the profile warrants it.
4. **Authored order** — the earlier array entry wins. This is your
   editorial instrument: order the array in the precedence you mean. In
   `dep:reg:70` the order `snow → cold → winter` is a deliberate authored
   decision that the specific condition outranks the season.

There is no `priority` field. If you find yourself wanting one, reorder
the array.

## Place-scope passage: `entry:return`

Regional passage tags (`entry:first`, `entry_count:N`, `region_day:N`)
describe the stay in the *region*. A place adds one tag of its own:
`entry:return` is emitted when the place was already told this trip —
the road crossing ground the traveller has met. Gate revisit faces on it,
never on `entry_count:2`: re-entering the region says nothing about whether
this city, this hollow, this pool has been seen, and a return face that
fires for a never-seen place is a lie the machine told. The first-sight
face is its mirror: `entry:first` vetoed by `entry:return`, because within
the first regional stay both can hold at once.

## The moment, at the scale of the telling

Faces are selected against the moment *at the scale of what is narrated*:

- a scene (arrival, entry) reads the exact hour — afternoon rain does not
  colour a morning entry;
- a lands-crossed summary reads the dominant condition of the stretch;
- a night reads the night.

Mood-gated faces are resolved again at the scene moment with the running
mood, so an Inner face written for fear will genuinely speak when the
wheel has turned to fear during the day — not only when the dawn mood
already was.

## The mood vocabulary

`mood:` is a closed family: the exact wheel words, plus the groups
`fear`, `anger`, `melancholy`, `peace`, `cheer`. The exact word and its
group are both present when the wheel sits there. `steady` emits nothing:
the absence of a mood tag means only that no pull is present — never that
the traveller is serene. Do not write `not_tags: ["mood:fear"]` when what
you mean is "at peace"; write `tags: ["mood:peace"]`.

## Authoring a region — the matrix

For each surface (regional summary, biome depictions, key places), decide
which lanes honestly carry variation:

| Surface | World | Passage | Inner |
|---|---|---|---|
| `dep:reg:70` | snow, cold, winter | first crossing, return | fear, peace |
| `dep:biome:70:hills` | snow, cold | return | fear, peace |

A lane left empty because the place honestly does not change under it is a
correct matrix, not an incomplete one. Coverage quotas produce artificial
variants; the matrix is a record of editorial judgement, including its
deliberate gaps.

Before writing Inner faces, read the region's brief: the Inner lane is
where the region's ambiguity (Eregion's missing birds, its watching
silence) does its work. The fearful and peaceful faces of the same ground
should be the *same facts* offered to different attention — never two
different worlds.

## Common mistakes

- **A variant that narrates an event.** "That night the traveller hears
  singing" is a happening. The variant may only make the silence deeper or
  the wind more audible.
- **A variant that duplicates a happening's text.** If E-04's velada says
  it, no variant of E-04 should.
- **Cross-lane gates.** `["weather:snow", "mood:fear"]` is invalid. The
  fearful-snowy reading emerges from the composition.
- **OR written as AND.** `["season:spring", "season:summer"]` never holds.
  Duplicate the variant.
- **`not_tags` used as antonym.** Absence is not opposition.
- **Inner variants that re-describe the place.** They modulate; the outer
  face is still there.
- **Mechanical coverage.** Three thin variants written because the matrix
  had empty cells are worse than an honestly empty lane.

## Validating

`backend/tests/variantSeeds.test.js` validates the pilot corpus: every
conditional variant has registered single-lane tags, the base carries no
tags, no family crosses lanes. The selection trace (what won, what was
discarded and why) is available from the selector for debugging and for
the golden-journey evidence. When authoring beyond the pilot, extend the
validation corpus rather than weakening it.
