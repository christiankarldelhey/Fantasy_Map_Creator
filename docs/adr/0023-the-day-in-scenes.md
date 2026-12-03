# The day is played in scenes, and the player chooses

The day was a batch: one click resolved it whole — every Situation chosen
by the Mind, every outcome fixed before a word was written — and the
chapter was narrated dawn to night as one uniform stretch. Two pains
followed. The play was watching: the player never decided anything, so
nothing that happened was theirs. And the telling was flat: an orc attack
and an hour of walking received the same air, because one prompt covering
a whole day has no room for proportion. This ADR re-cuts the day into
scenes narrated live, and puts the forks in the player's hands.

**A Scene is the host's narration unit; the Episode stays the day.** The
Mind continues to live the day as its Episode: memory encodes once, the
mood arc spans morning to night, the Reflection stays nocturnal. What
changes is the telling. The host cuts the day into Scenes — the stretches
between daybreak, each fork, and nightfall — and narrates them one prompt
each, in order, as the day is played. Perception sediments incrementally
through the day via the interim perceive wire (built for sequential
choosing), so the Mind evolves as events happen instead of waking to a
finished day. Scene is a host concept: the Mind Engine never knows the
word.

**Reading is interleaved, and the cut is the cliffhanger.** A Scene's
narration runs until the moment of decision and stops there — the
situation narrated, the prose suspended. The player chooses informed:
they have already read what emerges from the treeline. The next Scene
opens on the consequences. A day with no forks is one Scene and reads as
the chapters always did.

**Interactive is a structural property: more than one option.** Any
Situation whose contact offers the player two or more interactions is a
fork — not a list of forms. Threats (ADR-0022) were written for exactly
this; the authored talk/avoid forks of `confronts` and `talks` join too,
and anything that gains options later becomes interactive on its own.
Passive forms — a distant sound, a track, a far glimpse — carry no
decision and are narrated inside their Scene. If the rhythm proves too
interrupted, the scope is a dial, not a door.

**Proportion is time, not words.** Scenes carry a register derived from
their highest authored intensity: where the day turns intense, *time
thickens* — the telling stays close and the seconds widen; where the road
is quiet, *time compresses* — the hours collapse into a line. The
narrator is never given a word budget; compression of time is what
traditional narration does and what the model knows how to do.

**The player sees every option, the skill, and no numbers.** All authored
options are always visible — filtering them would be covert railroading,
and a disaster chosen is a better story than a disaster random. Each
option shows its label and the skill it tests, because the character
knows what they are; never the difficulty or the odds, because nobody
knows those — the narrated situation carries the signals, and reading
closely is a real advantage. After the choice, prose is the only
feedback: no dice, no banner, no numbers ever. The game's language is the
telling.

**Night is the final Scene.** The shelter window, the camp, the close of
the Episode all stay as they were — no new interactivity. Choosing when
or where to make camp is the obvious first candidate of a second wave of
forks and is deliberately out of scope.

**The surface is one chapter written live.** Scenes append into a single
flowing text with invisible seams; the options dissolve into the flow
once chosen. Re-reading a finished day keeps a faint trace of where the
decisions were — what was chosen is part of what makes the day the
player's own.

**The day persists mid-play, and can be ceded.** Closing the app mid-day
loses nothing: play resumes exactly where it stopped, scenes narrated and
choices taken intact. A "let the day run" surrender cedes the rest of the
day to the Mind — the pre-ADR-0023 choosing path, kept as the escape
valve for days that run long.

**Facts are facts.** A choice is permanent the moment it is made; there
is no re-choosing, ever. Redo-narration survives with its exact current
semantics — the same truth told in new words — because a failed telling
is our fault, not the player's, while a failed choice is the story.

**Narration is validated before machinery is built.** The whole design
rests on one bet — that scene-cut telling with time registers reads
clearly better — and the bet is cheap to test: cut real days into scenes
by hand, narrate them with the prototype harness, iterate the registers
until the prose sings. Only then the resumable day state machine, the
choice endpoints and the live-chapter UI get built.

## Considered options

- **Scene-sized Episodes for the Mind**: rejected. Conceptually clean —
  the glossary allows an Episode to be any stretch — but it re-tunes the
  whole engine: memory encoding per two-hour stretch, Reflection cadence,
  the phase-shaped mood arc. The player-visible result is identical and
  the inner life stays coherent at day scale.
- **Word budgets per scene**: rejected. Numbers inflate prose; time
  compression is the native instrument.
- **Threats-only interactivity**: rejected as the end state. The talk and
  confront forks are the richest content in the game; scope is everything
  with more than one option, tuned down only if pacing suffers.
- **Visible dice, difficulties or odds**: rejected. If numbers never
  appear before the choice they cannot appear after it; the uncertainty
  of the world is part of the fear.
- **Batch-then-read with mid-resolution pauses**: rejected. Choosing
  blind from a mechanical prompt is weaker drama than choosing at the
  edge of narrated danger, and only the interleaved model gives each
  moment its air.
- **Rewind / re-choosing**: rejected. A game where every decision is
  reversible has no decisions; and the aftermath machinery makes
  consequences good narration, so undoing them impoverishes the story.
- **Camp as a player decision now**: deferred. It is a new kind of fork —
  not encounter-born — and mixing "change how the day is told" with "add
  new decisions to the world" blurs the validation.

## Consequences

- The host's day-advance becomes a resumable state machine: resolve until
  the next fork, persist, wait for the player, continue. Days exist in a
  half-played state that must be stored and resumed.
- The narrator prompt is re-founded: no longer "tell the day dawn to
  night" but "tell this stretch", with continuity carried across scene
  boundaries and the closing instruction only in the day's final Scene.
- The Mind's interim perception becomes a load-bearing wire, exercised
  far beyond its original choosing use; whether mood pulls sediment
  incrementally or are read per-Scene is to be verified during the
  prototype.
- Naming: **Scene** (the narrable stretch), **fork** (the interactive
  moment — invisible to the player, who sees prose and options), **let
  the day run** (the surrender).
