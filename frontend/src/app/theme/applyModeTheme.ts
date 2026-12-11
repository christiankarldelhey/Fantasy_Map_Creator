export type MapMode = 'explore' | 'wander'

/**
 * The palettes live in app/styles/index.css — :root / [data-mode="wander"]
 * hold the medieval values, [data-mode="explore"] overrides them. Applying a
 * theme is just flipping the attribute; the cascade does the rest.
 */
export function applyModeTheme(element: HTMLElement | null, mode: MapMode): void {
  if (!element) return
  element.dataset.mode = mode
}

/**
 * Remove the attribute, falling back to the wander palette from :root.
 */
export function clearModeTheme(element: HTMLElement | null): void {
  if (!element) return
  delete element.dataset.mode
}
