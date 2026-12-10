<script setup lang="ts">
// ---------------------------------------------------------------------------
// LiveChapter — the day being played in scenes (ADR-0023)
// ----------------------------------------------------------------------------
// The chapter grows stretch by stretch: each scene's prose appends as the
// machine returns it, and when the day pauses at a fork the options appear
// right below the last written line — numbered, transparent, brightening on
// hover. The choosing itself is never written into the prose; what happens
// next arrives as the following scene.
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { splitParagraphs } from '../model/splitParagraphs'
import { hasDropCap } from '../model/hasDropCap'
import { Loader } from '@/components/ui/loader'
import type { DayPublicState } from '../model/useTrips'

const { t } = useI18n()

const props = defineProps<{
  state: DayPublicState
  choosing?: boolean
}>()

const emit = defineEmits<{
  (e: 'choose', interactionId: string): void
  (e: 'cede'): void
}>()

const scenes = computed(() =>
  [...(props.state.scenes ?? [])].sort((a, b) => a.index - b.index)
)

function sceneParagraphs(prose: string) {
  return splitParagraphs(prose)
}

const awaiting = computed(() => props.state.status === 'awaiting_choice' && props.state.pendingFork)
const fork = computed(() => props.state.pendingFork)

function pick(interactionId: string) {
  if (props.choosing) return
  emit('choose', interactionId)
}

// The seeds carry labels either as plain text or as a localized object
// ({en, es}); the id suffix itself is the last readable fallback.
function optionLabel(option: { label?: unknown; interactionId: string }): string {
  const l = option.label as unknown
  if (l && typeof l === 'object') {
    const rec = l as Record<string, string>
    const lang = (localStorage.getItem('narrative_language') || 'en').slice(0, 2)
    return rec[lang] ?? rec.en ?? Object.values(rec)[0] ?? option.interactionId
  }
  return (l as string) ?? option.interactionId
}
</script>

<template>
  <div class="live-chapter font-reading">
    <template v-for="scene in scenes" :key="scene.index">
      <p
        v-for="(paragraph, i) in sceneParagraphs(scene.prose)"
        :key="`${scene.index}-${i}`"
        :class="scene.index === 0 && i === 0 && hasDropCap(paragraph) ? 'has-drop-cap' : ''"
      >{{ paragraph }}</p>
    </template>

    <!-- The fork: the prose has broken off, the answer is the player's.
         Numbered lines below the last written line — transparent, the
         text itself is the button. -->
    <div v-if="awaiting && fork" class="fork-options">
      <button
        v-for="(option, i) in fork.options"
        :key="option.interactionId"
        class="fork-option"
        :disabled="choosing"
        @click="pick(option.interactionId)"
      >
        <span class="fork-number">{{ i + 1 }}.</span>
        <span class="fork-label">{{ optionLabel(option) }}</span>
        <span v-if="option.skill" class="fork-skill">{{ option.skill }}</span>
      </button>

      <button class="cede-link" :disabled="choosing" @click="emit('cede')">
        {{ t('chapter.letTheDayRun') }}
      </button>
    </div>

    <div v-if="choosing" class="fork-waiting">
      <Loader size="sm" variant="inline" />
    </div>
  </div>
</template>

<style scoped>
.live-chapter {
  max-width: 42rem;
  margin-inline: auto;
  color: var(--text-ink-black);
  font-weight: 400;
  font-size: 1.3125rem;
  line-height: 1.6;
  text-align: left;
  hyphens: manual;
  text-wrap: pretty;
  font-feature-settings: 'kern' 1, 'liga' 1, 'onum' 1;
}
.live-chapter p {
  white-space: pre-line;
}
.live-chapter p + p {
  margin-top: 0.9em;
}
.live-chapter p.has-drop-cap::first-letter {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-weight: 600;
  float: left;
  font-size: 3.9em;
  line-height: 0.74;
  padding: 0.03em 0.07em 0 0;
  color: theme('colors.gold.base');
}

/* The fork — the answer lines up under the last written line, in the
   same ink as the prose but quieter; on hover the line brightens and
   gains weight, the way a thought sharpens when the eye lands on it. */
.fork-options {
  margin-top: 1.4em;
  display: flex;
  flex-direction: column;
  gap: 0.35em;
}
.fork-option {
  display: flex;
  align-items: baseline;
  gap: 0.5em;
  background: transparent;
  border: none;
  padding: 0.15em 0;
  text-align: left;
  font: inherit;
  font-size: 1.05rem;
  color: theme('colors.ink.brown');
  cursor: pointer;
  transition: color 160ms ease, font-weight 160ms ease, text-shadow 160ms ease;
}
.fork-number {
  color: theme('colors.gold.base');
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-weight: 600;
  opacity: 0.85;
}
.fork-option:hover:not(:disabled),
.fork-option:focus-visible:not(:disabled) {
  color: theme('colors.gold.base');
  font-weight: 600;
  text-shadow: 0 0 0.6em rgba(190, 148, 60, 0.45);
}
.fork-option:hover:not(:disabled) .fork-number,
.fork-option:focus-visible:not(:disabled) .fork-number {
  opacity: 1;
  text-shadow: 0 0 0.5em rgba(190, 148, 60, 0.6);
}
.fork-option:disabled {
  opacity: 0.5;
  cursor: default;
}
.fork-skill {
  font-size: 0.8em;
  font-style: italic;
  color: theme('colors.ink.faded');
}

/* Let the day run — the quiet exit underneath, smaller than the
   options: the choice to not choose. */
.cede-link {
  margin-top: 1.1em;
  align-self: flex-start;
  background: transparent;
  border: none;
  padding: 0;
  font: inherit;
  font-size: 0.85rem;
  font-style: italic;
  color: theme('colors.ink.faded');
  cursor: pointer;
  transition: color 160ms ease;
}
.cede-link:hover:not(:disabled) {
  color: theme('colors.gold.base');
}
.cede-link:disabled {
  opacity: 0.5;
  cursor: default;
}

.fork-waiting {
  margin-top: 1.2em;
  color: theme('colors.ink.faded');
}
</style>
