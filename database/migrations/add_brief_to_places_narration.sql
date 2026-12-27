-- Migration: brief on places_narration
-- Date: 2026-05-06
-- Description: ADR-0024 — the ficha of five fields. `es` (what the place
--              invariantly is), `se_percibe` (what a traveller perceives,
--              never what they feel), `nunca` (the limits — what may never
--              happen here), `firma` (the one-line voice signature). The
--              fifth field, `puede pasar`, lives structurally in the
--              happening situations rather than in prose. {en, es} each.

ALTER TABLE places_narration ADD COLUMN IF NOT EXISTS brief JSONB;
COMMENT ON COLUMN places_narration.brief IS 'ADR-0024 ficha: es / se_percibe / nunca / firma per language; puede pasar lives in the happening situations';
