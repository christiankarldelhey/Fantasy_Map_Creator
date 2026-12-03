-- ADR-0023: the day is played in scenes. A trip day is born when its first
-- scene narrates and completes at night — status tracks the machine, and
-- live_state carries everything a resumed day needs: the generated day,
-- the segmentation, the scene cursor, the decisions taken, the prose so far.
-- Historical days were played whole in one click: they migrate as completed.
ALTER TABLE trip_days ADD COLUMN IF NOT EXISTS status TEXT NOT NULL DEFAULT 'completed';
ALTER TABLE trip_days ADD COLUMN IF NOT EXISTS live_state JSONB;
