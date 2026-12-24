-- Dedicated table for holiday features for the selected working series.
CREATE TABLE IF NOT EXISTS public.holiday_feature_values (
  id BIGSERIAL PRIMARY KEY,
  series_id TEXT NOT NULL, region TEXT NOT NULL,
  frequency TEXT NOT NULL CHECK (frequency IN ('week','month')),
  indicator TEXT NOT NULL, unit TEXT NOT NULL, age TEXT NOT NULL,
  period_start DATE NOT NULL, period_end DATE NOT NULL, cutoff DATE NOT NULL,
  horizon SMALLINT NOT NULL CHECK (horizon BETWEEN 1 AND 4),
  federal_holiday_days SMALLINT NOT NULL CHECK (federal_holiday_days >= 0),
  federal_holiday_share NUMERIC(8,6) NOT NULL CHECK (federal_holiday_share BETWEEN 0 AND 1),
  has_federal_holiday BOOLEAN NOT NULL,
  days_1_3_before_holiday SMALLINT NOT NULL CHECK (days_1_3_before_holiday >= 0),
  days_1_3_after_holiday SMALLINT NOT NULL CHECK (days_1_3_after_holiday >= 0),
  holiday_calendar_scope TEXT NOT NULL,
  CONSTRAINT holiday_feature_values_unique UNIQUE (series_id, region, period_start, period_end, horizon)
);
CREATE INDEX IF NOT EXISTS ix_holiday_feature_series_cutoff ON public.holiday_feature_values (series_id, cutoff);
