# Migrating a region to lane-aware Variants — the playbook

The operational sequence for taking a region from legacy keyed variants
to the exemplary state, distilled from the Eregion pilot. Read first:
ADR-0024 (amendment) for the *why*, `docs/authoring/conditional-variants.md`
for the *how to write*. This document is the *in what order*. The canonical
worked example: `docs/authoring/eregion-variant-matrix.md`.

## 0. Prerequisites

- The region's brief exists or is being written — variants never contradict
  its `nunca`, and the Inner lane is where the brief's ambiguity works.
- The region's perfil in `docs/perfiles-regiones/` is current enough to
  know what narrative material exists at all.

## 1. Inventory what exists

List every variant-bearing depiction of the region and classify each
variant: **tagged** (migrated), **keyed legacy** (depends on the meaning
of its `id`), or the surface has **no variants at all**.

```bash
cd backend && node -e "
const n=JSON.parse(require('fs').readFileSync('../database/seeds/data/json/narration.json','utf8')).records;
for (const r of n.filter(r=>r.id.startsWith('dep:biome:<ID>')||r.id==='dep:reg:<ID>')) {
  const vs=r.variants||[];
  console.log(r.id, '| variants:', vs.length,
    '| tagged:', vs.filter(v=>(v.tags||[]).length).length,
    '| ids:', vs.map(v=>v.id).join(','));
}"
```

Also inventory ambient/place records in `places.json` scoped to the region
— E-00's seasonal faces were found there, not in narration.json — and the
happenings in `interactions.json`, so you know what is already
happening-owned and must not be duplicated.

## 2. Canonize missing vocabulary first

If a legacy key names a condition the tag registry cannot express — the
`cold` lesson: seeds keyed on `cold` while `weather:cold` existed in no
registry and no emission — **the tag comes first**, with tests, before any
content migration. A gate on an unregistered tag is a silent dead face.
Check `database/seeds/data/json/tags.json` and the emission in
`momentTags.js` / `dayWideTags`.

## 3. Mechanical migration

For each keyed variant whose meaning is exactly its key, add the explicit
gate (`winter` → `tags: ["season:winter"]`). For array ids serving several
conditions (`["spring","summer"]`), **duplicate**: one copy per condition,
scalar id, same text — the keyOrder legacy still matches the scalar, the
new semantics become correct, and nothing depends on id-meaning anymore.
Never write the OR as `["season:spring","season:summer"]` — that is an AND
and can never hold.

## 4. Extend seed validation before authoring

Add the region's records to the corpus in `backend/tests/variantSeeds.test.js`
**before** writing new faces. Validation that arrives after the authoring
finds regressions; validation that arrives first prevents them. The test
rejects: conditional variants without tags, unregistered tags, cross-lane
mixes, bases carrying gates.

## 5. Write the editorial matrix

Copy `eregion-variant-matrix.md` as the template. Per surface decide which
lanes honestly carry variation — including the honest **—** with its
reason, and the **?** you cannot yet answer. Three disciplines:

- **Happening-owned surfaces say so explicitly.** If an arrival, a night
  or a velada is already a happening, the matrix marks the lane
  happening-owned instead of authoring a variant that double-tells it.
- **Do not double-tell across surfaces.** Eregion's first crossing lives
  in the regional summary; the hills carry only the return. The same
  moment told twice in overlapping surfaces is how the distinctive turns
  back into furniture.
- **Coverage is judgement, not quota.** A lane left empty because the
  place honestly does not change is a correct matrix.

## 6. Author the faces

Per the authoring guide: World/Passage may stand in for the base, Inner
modulates. Order the array in the precedence you mean — there is no
`priority`. Write few good faces, not the full combinatorial grid.

## 7. Verify mechanically

```bash
cd backend && npm test          # full suite — the selector and wire tests
npm test -- tests/variantSeeds.test.js   # the corpus validation
```

Plus an offline resolution check against the live seeds for the moments
you care about (the pattern is in the golden-harness verification step —
`resolveVariantMaterials` with opposed mood words should diverge only in
the Inner lane).

## 8. Capture the evidence

For a pilot-grade region: a golden journey with opposed archetypes, the
selection trace recorded, transcripts for human reading
(`backend/scripts/golden_journey.js` — the `variants` run shows how the
harness carries variant rows live). For lesser regions, the offline
resolution checks plus a matrix update may be enough — say so in the
matrix rather than silently skipping.

## 9. Close the loop

- Update the region's matrix: every **?** becomes faces or a reasoned **—**.
- Regenerate or update the region's perfil so the snapshot reflects the
  new faces.
- The human reads the golden transcripts. Tests verify the mechanism;
  they do not judge the art.
