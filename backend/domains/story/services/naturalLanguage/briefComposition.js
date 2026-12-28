// ============================================================================
// Brief composition (ADR-0024)
// ----------------------------------------------------------------------------
// Briefs layer region → place. The region contributes its dominant facts,
// declared voice, signature and limits; the place contributes its full brief.
// Regional `se_percibe` is not inherited: perception belongs to the layer the
// traveller is actually in. `puede pasar` never appears here — it lives in the
// happening situations. Limits are cumulative, never overridden downward.
// ============================================================================

export function localizedBrief(brief) {
  return brief?.en && typeof brief.en === 'object' ? brief.en : brief;
}

function text(value) {
  return typeof value === 'string' && value.trim() ? value.trim() : null;
}

function hasRegionalLayer(region) {
  return !!(region && (
    text(region.es) || text(region.nunca) || text(region.firma) || text(region.voz)
  ));
}

function hasPlaceLayer(place) {
  return !!(place && (
    text(place.es) || text(place.se_percibe) || text(place.nunca) || text(place.firma)
  ));
}

/**
 * Render the narrator-facing reference note for a place, with the inherited
 * regional layer when one exists. With no regional layer this intentionally
 * keeps the stage-one place-only wording stable.
 */
export function composeBriefNote(placeBrief, regionBrief = null) {
  const place = localizedBrief(placeBrief);
  const region = localizedBrief(regionBrief);
  const regional = hasRegionalLayer(region);
  if (!hasPlaceLayer(place) && !regional) return null;

  const parts = [];

  if (text(place?.es)) parts.push(`What it is: ${text(place.es)}`);
  if (text(place?.se_percibe)) {
    parts.push(`What a traveller perceives here: ${text(place.se_percibe)}`);
  }

  if (regional) {
    if (text(region.es)) parts.push(`What the region is: ${text(region.es)}`);
    if (text(region.voz)) {
      parts.push(`The region's declared voice: ${text(region.voz)}`);
    }
  }

  if (regional && text(region.nunca)) {
    parts.push(`What must never happen in this region: ${text(region.nunca)}`);
  }
  if (text(place?.nunca)) {
    const scope = regional ? 'at this place' : 'here';
    parts.push(`What must never happen ${scope}: ${text(place.nunca)}`);
  }

  if (regional && text(region.firma)) {
    parts.push(`The region's signature line, if a line of it is wanted: ${text(region.firma)}`);
  }
  if (text(place?.firma)) {
    parts.push(`The place's own voice, if a line of it is wanted: ${text(place.firma)}`);
  }

  return parts.length ? parts.join(' ') : null;
}
