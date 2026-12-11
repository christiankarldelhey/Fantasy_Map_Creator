import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'

// The CSS is the single source of truth for colors (#227). A variable that
// exists in the wander palette but not in the explore palette leaks parchment
// into explore mode — that bug is what this test exists to prevent.
// Pure text parsing: the cascade itself is the browser's job.

const css = readFileSync(
  join(dirname(fileURLToPath(import.meta.url)), '../styles/index.css'),
  'utf8'
)

function variablesInBlock(selector: string): string[] {
  const start = css.indexOf(selector)
  if (start === -1) return []
  const open = css.indexOf('{', start)
  const close = css.indexOf('}', open)
  return [...css.slice(open, close).matchAll(/(--[a-z0-9-]+)\s*:/gi)].map((m) => m[1])
}

describe('mode palettes', () => {
  it('explore overrides every themed variable wander declares', () => {
    // The wander block is the combined `:root, [data-mode="wander"]` rule.
    const wander = variablesInBlock('[data-mode="wander"]')
    const explore = new Set(variablesInBlock('[data-mode="explore"]'))

    expect(wander.length).toBeGreaterThan(0)
    const missing = wander.filter((v) => !explore.has(v))
    expect(missing).toEqual([])
  })

  it('wander and explore assign different values to the leaked variables', () => {
    // Regression for the original bug: aged/old/deep/muted used to keep
    // their parchment values in explore mode.
    const exploreBlock = css.slice(css.indexOf('[data-mode="explore"]'))
    expect(exploreBlock).toContain('--bg-parchment-aged: #f9fafb')
    expect(exploreBlock).toContain('--bg-earth-deep: #d1d5db')
    expect(exploreBlock).toContain('--accent-gold-muted: #6b8e6b')
  })
})
