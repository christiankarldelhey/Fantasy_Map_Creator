// ---------------------------------------------------------------------------
// The mind-engine's base URL, in one place. Used by the narrator seam
// (mindClient, narrateDay), the system-prompt proxy in trips.js and the
// Mind Studio proxy in server.js — it was previously repeated in five spots.
// ---------------------------------------------------------------------------

export const MIND_ENGINE_URL = process.env.MIND_ENGINE_URL || 'http://localhost:8001';
