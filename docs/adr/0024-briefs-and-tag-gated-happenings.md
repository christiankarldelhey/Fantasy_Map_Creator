# Briefs, and tag-gated happenings at places

Status: accepted (stage one implemented)

The narrator was being handed long literary prose that decided how the traveller felt, while much of what we author (place `lore`, `secret`, region rotation, every place option) never reached it. The narrator now gets a **Brief** plus an optional **Signature** (see `backend/CONTEXT.md`), and what may happen at a place is a short text gated by tags, with no choice.

## Decisions

- **Deterministic.** A happening fires whenever its tags hold; there is no dice roll. At most one per place, once per trip: the most specific one wins. **Any firing consumes the place — the default included.** A second night in the same hollow is mechanically silent: the place already gave its moment, and a place that has given it is a known place. If a revisit deserves words of its own, that is authored — a happening gated `entry:return` — never an accidental repeat of the default, which is how the distinctive turns back into furniture.
- **No choice.** It is a Situation with a single `:sole` Interaction, resolved by the existing engine (ADR-0019). This needs a place pool, which does not exist today.
- **World and applied consequences only.** The text may state what the traveller perceives and what the game actually did to the Condition. It never declares a feeling: the Mind computes that, pulled by the Interaction's `felt:*` tag (ADR-0019, "Never a declared feeling").
- **Memory is the Mind's.** A happening reaches the Mind as an Event. Whether it becomes a Memory depends on salience and distinctiveness, never on the author. What must persist mechanically goes through Condition effects.

- **A finite set with a default.** A place authors one default text and a few tag-gated ones; the default speaks when none of them match.
- **The Mood always shows as tags, as it is at that moment.** Gating reads the character's Mood when the happening resolves, not at the start of the day. This needs the Mind to hand the host its running Mood: today it is settled when the Episode opens and when it closes.
- **Exact tag, grouped late.** The tag keeps the exact Mood word; grouping happens only when a text is chosen: a text for that word wins, then one for its group, then the default. The groups are fear (uneasy, afraid, worried, distressed, watchful, alert), anger (irritated, angry), melancholy (melancholy, sad, depressed, listless, bored, despairing), peace (settled, calm, mellow, relaxed, pleased, content) and cheer (heartened, happy, eager, excited, exultant). `steady` takes the default.

- **Variants displace their own base, never the fork.** A tag-gated encounter variant names the row it stands for (`payload.variant_of`); when its gate holds it takes that row's exact place inside the fork. The fork's shape is structural — no tag may collapse it.
- **`risk:` and `need:` never gate.** Those namespaces are soft disposition labels the Mind's chooser weighs (ADR-0019), authored years before the gates. A wolf's fork must stand for the timid and the bold alike. Only the moment vocabulary — `mood:`, `mind:`, `stay:`, `entry:`, and other later namespaces — hard-gates.

## The fields of a Brief

- `es` — what it is, invariant facts (terrain, structures, inhabitants).
- `se percibe` — what a traveller senses there, without deciding what they feel.
- `puede pasar` — the happenings, each a deterministic tag-gated Situation with its default.
- `nunca` — the limits: what this place never does, so the narrator cannot contradict the region.
- `firma` — at most one authored sentence carrying the voice; the narrator may use it or not.
- `voz` — the region layer's declared voice: a short instruction for how the region speaks, distinct from `firma` (which is a quotable line). It belongs to the region brief and is inherited downward; places do not repeat it.

Facts and limits are distinguishable on purpose: with H3 they will have to compose and inherit.

## Voice

The region's voice is a short hand-written instruction (what its authors' vein means in practice), declared once in the region's brief and inherited downward — never left for the model to infer from the signatures alone. The narrator's standing demand that every encounter cost or mark yields to the region's limits: in Eregion the mark is precisely that nothing is confirmed.

## Layering

Briefs layer as region → place → (later) hexagon, by inheritance with summary: the region contributes its voice, its limits and two or three dominant facts once per context; the more specific layer contributes its full brief and may specialise facts. **Limits are cumulative**: what the region forbids, no place or hexagon inside it may allow.

## Contrast

A place may soothe or deepen what the character already carries. The happening does not say which: its `felt:*` tag pulls the Mood a fraction of the way toward a fixed target, so the same calm place moves a frightened character further than a serene one, and nothing amplifies without a ceiling. Text that only exists for a frightened traveller is gated on the Mood tag.

**The mixed doctrine.** A place has an emotional quality of its own: the Mood picks *which scene* is lived, not *where it leads* — the hollow pulls `felt:settled` for the frightened and the serene alike, and the frightened one, living the night of listening, is the one it heals. The exception is declared, never accidental: a phenomenon the region holds genuinely ambiguous — the half-heard singing is the canon case — may pull by the reading the traveller makes of it, and only then may a variant carry a different `felt:*` than its base. The authoring rule: the default pull lives in the ficha; a variant may bend it only where the profile declares the ambiguity.

## Stage one

In scope: the place pool (deterministic tag-gated happenings, at most one per place, once per trip); the running Mood handed from the Mind and read at the moment of resolution, exact mood tags with late grouping and a default; briefs in seeds with layering, declared voice and the narrator-prompt correction; and tag-gated Interaction variants in encounters. Out of scope: distance silhouettes leaving the code, the legacy choice-bearing interactions (GitHub issue #258), hexagons. Eregion is the pilot, written by hand.

## Acceptance

Golden journeys are the standing testing method, here and always: controlled runs of contrasted characters (a frightened, exhausted one; a serene one) through the pilot ground, transcripts kept — what the engine chose, what the narrator received, what it wrote, what memory remained — read and judged by a human. A baseline run against today's system is captured before the work starts, so before and after can be compared. Mechanical tests of the gating still verify the code; they do not judge the art.

## Migration

Formats coexist by priority: where a brief exists the narrator receives it; elsewhere the existing prose serves as before. Eregion migrates first, by hand. Authored prose is not discarded — it stays as authorial lore, never sent to the narrator.

## Considered options

- Finished prose per place: rejected, it repeats and overrides the character.
- The narrator picks from a list of possibilities: rejected, a model tends to use everything it is given.
- A random chance per happening: rejected for now, tags should be enough to explain why something happened.

## Known gaps

- Rest quality is applied only by the overnight rail, so sleeping at a place works when the day ends there.
- The region-level brief is wired as the brief of the region depiction (`dep:reg:*`) and is inherited by place, region-entry and overnight narration inputs. The remaining gap is authoring: no region brief has been written yet, so inheritance stays silent until the regional pass writes one.

Player choices at places are deferred (#258).

---

# Amendment: lane-aware conditional Variants (stage two)

Status: accepted, Eregion pilot implemented

Stage one gated *happenings* — what may occur at a place. The depictions themselves carried an older, weaker mechanism: variants keyed by `id` (`winter`, `snow`, `cold`…) whose meaning lived in the key string and in a hardcoded daily `variantOrder`. Inner variation — how fear or peace re-reads the same ground — had no mechanical home at all. This amendment replaces key-meaning with explicit tag gates and defines how the faces of the same content compose.

## Decisions

- **A Variant is a conditional alternative face of the same content, gated by explicit `tags`.** The `id` carries no mechanical meaning. `tags` is a conjunction: every tag must be present. `not_tags` vetoes by absence. There is no OR inside a gate — equivalent conditions are authored as duplicate variants. This is deliberate: duplication in seeds is cheaper than a boolean language in JSON.
- **The variation never changes what is real.** It changes what that reality offers to an altered attention. A Variant is not a Happening: it never narrates an event, never pre-tells one, and never carries `felt:*`. Happenings decide *which scene is lived*; Variants decide *how the ground already being crossed reads*.
- **Three lanes, one winner each, composed by the narrator.** Every conditional variant belongs to exactly one lane, derived from the closed tag families — never declared by hand:
  - **World** (`season:`, `weather:`, `phase:`, `ground:`) — the face the world actually wears.
  - **Passage** (`entry:`, `entry_count:`, `region_day:`, `days_since_exit:`, `context:`) — what the traveller's history with this ground makes of it: first crossing, return, third day inside.
  - **Inner** (`mood:`, `mind:`, `energy:`, `shadow:`) — the attention the traveller brings.
  A variant mixing families from two lanes is invalid, and `not_tags` count toward lane inference — otherwise a World face could be silently vetoed by an Inner condition, breaking the lanes' independence.
- **World and Passage may displace the outer face; Inner never does.** The base text is the unconditional ground-truth of what the place is. A winning World or Passage variant is an alternative telling of that same outer face and may take its place. An Inner variant modulates how that face is perceived — it never replaces it, or the hollow would vanish behind the fear.
- **Winners reach the narrator as separate materials, never concatenated.** The machine hands the narrator `base` / `world` / `passage` / `inner` as distinct lines; the instruction is to weave the compatible faces into one perception. Concatenation by the machine is forbidden for the same reason the narrator picking from a list was forbidden in stage one: a model fed everything uses everything, checklist-style.
- **Precedence inside a lane.** Among eligible variants: higher cumulative value first (`region_day:3` beats `region_day:1` — cumulative tags mean "this much or more", so the more specific duration wins), then more conjunctive tags over fewer, then an exact mood word over its group (`mood:uneasy` beats `mood:fear` for the uneasy traveller), then authored order in the array. There is no manual `priority` field: precedence that matters editorially is expressed by ordering the array, which the author already controls.
- **The base is explicit and never competes.** A variant with `id`/`key` `base` is the unconditional face; it may not carry tags. Conditional selection falling empty is not a failure — the base remains, which is the point of it existing.
- **The moment is read at the scale of what is narrated.** A scene reads the exact hour; a lands-crossed summary reads the dominant condition of the stretch; a night reads the night. Rain at four in the afternoon does not colour an entry at nine, but may dominate the day summary if most of the walking happened under it. Generation-time resolution uses the projected body; the mood-gated faces are re-resolved at the scene moment, because the wheel turns during the day and a fixed-at-dawn Inner face would be dead content.
- **Domain boundary.** The pure selector lives in Story's natural-language layer (`variantSelection.js`); Game owns the moment — hour, weather, body, mood, passage — and resolves through the adapter. Story never imports Game services.
- **The trace is part of the contract.** Selection returns winners plus eligibility and discard reasons (`missing_tags`, `cross_lane`, `unknown_lane`, `gate_missed`, `outranked`, `base_with_tags`) with matched tags. Golden journeys judge the art; the trace is how a human can see *why* a face spoke or stayed silent.
- **Legacy fallback only for unmigrated content.** Keyed selection (`variantOrder`, id-meaning) still serves seeds that predate the gates, so migration can proceed region by region. A depiction whose variants carry explicit tags never also runs the keyed path — the same face must not be selected twice by two doctrines.

## The mood vocabulary

`mood:*` is registered as a closed family in the tag registry: the exact wheel words plus the groups (`fear`, `anger`, `melancholy`, `peace`, `cheer`). `steady` emits nothing, as in stage one — the absence of a mood tag means only that no pull is present, never that the traveller is serene. `weather:cold` and the other condition words the old keys knew (`windy`, `scorching`) are canonical weather tags, closing the gap where legacy content keyed on conditions the tag vocabulary could not express.

## Acceptance for the pilot

Eregion is exemplary when all of these hold: mechanical tests of lanes, gates, precedence and fallback pass; seed validation rejects conditional variants without tags, unknown tags and cross-lane mixes in the pilot corpus; the editorial matrix records which surfaces carry which lanes and which gaps are deliberate; and golden journeys show the same day read differently by the frightened and the serene traveller — with the selection trace showing why. Coverage is never a mechanical quota: a lane left empty because the place honestly does not change under it is a correct matrix, not an incomplete one.

## Out of scope

H3/hexagon composition, Brief conditionality (briefs stay invariant in this pass), cross-lane combination variants, and any boolean gate algebra beyond AND/NOT.
