-- Counts, missing values and split distribution by series.
SELECT series_id, region, feature_set, split, COUNT(*) AS rows_count,
       COUNT(*) FILTER (WHERE features = '{}'::jsonb) AS empty_features,
       COUNT(*) FILTER (WHERE target_value IS NULL) AS null_targets,
       MIN(period_start) AS first_period, MAX(period_start) AS last_period
FROM public.model_observations WHERE feature_set = 'google_wordstat'
GROUP BY series_id, region, feature_set, split ORDER BY region,
 CASE split WHEN 'train' THEN 1 WHEN 'validation' THEN 2 WHEN 'test' THEN 3 END;
-- Duplicate natural keys should return no rows.
SELECT series_id, region, frequency, indicator, unit, age, period_start, period_end, cutoff, horizon, feature_set, COUNT(*) AS n
FROM public.model_observations WHERE feature_set = 'google_wordstat'
GROUP BY series_id, region, frequency, indicator, unit, age, period_start, period_end, cutoff, horizon, feature_set
HAVING COUNT(*) > 1;
-- Expected: 253 total rows; train 175 / validation 39 / test 39.
SELECT COUNT(*) AS total_rows, COUNT(*) FILTER (WHERE split = 'train') AS train_rows,
 COUNT(*) FILTER (WHERE split = 'validation') AS validation_rows, COUNT(*) FILTER (WHERE split = 'test') AS test_rows,
 COUNT(*) FILTER (WHERE target_value IS NULL) AS null_targets
FROM public.model_observations WHERE feature_set = 'google_wordstat';
