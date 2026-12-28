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
