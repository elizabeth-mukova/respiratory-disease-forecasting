-- Chronological split for the current 253-row h1 google_wordstat dataset.
-- Run after assemble_model_observations.sql. Safe to rerun: recomputes labels.
WITH ranked AS (
    SELECT id,
        ROW_NUMBER() OVER (PARTITION BY series_id, region, frequency, indicator, unit, age, feature_set ORDER BY cutoff, period_start, period_end) AS rn,
        COUNT(*) OVER (PARTITION BY series_id, region, frequency, indicator, unit, age, feature_set) AS total_rows
    FROM public.model_observations WHERE feature_set = 'google_wordstat'
), assigned AS (
    SELECT id, CASE
        WHEN rn <= FLOOR(total_rows * 0.70) THEN 'train'
        WHEN rn <= FLOOR(total_rows * 0.85) THEN 'validation'
        ELSE 'test' END AS new_split
    FROM ranked
)
UPDATE public.model_observations m SET split = a.new_split FROM assigned a WHERE m.id = a.id;
