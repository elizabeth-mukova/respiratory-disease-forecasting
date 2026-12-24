-- Add Russian federal holiday features to an existing Supabase schema.
ALTER TABLE public.model_observations
  ADD COLUMN IF NOT EXISTS federal_holiday_days SMALLINT,
  ADD COLUMN IF NOT EXISTS federal_holiday_share NUMERIC(8,6),
  ADD COLUMN IF NOT EXISTS has_federal_holiday BOOLEAN,
  ADD COLUMN IF NOT EXISTS days_1_3_before_holiday SMALLINT,
  ADD COLUMN IF NOT EXISTS days_1_3_after_holiday SMALLINT,
  ADD COLUMN IF NOT EXISTS holiday_calendar_scope TEXT;
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'model_obs_holiday_days_nonnegative') THEN
    ALTER TABLE public.model_observations ADD CONSTRAINT model_obs_holiday_days_nonnegative CHECK (federal_holiday_days IS NULL OR federal_holiday_days >= 0);
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'model_obs_holiday_share_range') THEN
    ALTER TABLE public.model_observations ADD CONSTRAINT model_obs_holiday_share_range CHECK (federal_holiday_share IS NULL OR federal_holiday_share BETWEEN 0 AND 1);
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'model_obs_holiday_lead_nonnegative') THEN
    ALTER TABLE public.model_observations ADD CONSTRAINT model_obs_holiday_lead_nonnegative CHECK (days_1_3_before_holiday IS NULL OR days_1_3_before_holiday >= 0);
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'model_obs_holiday_lag_nonnegative') THEN
    ALTER TABLE public.model_observations ADD CONSTRAINT model_obs_holiday_lag_nonnegative CHECK (days_1_3_after_holiday IS NULL OR days_1_3_after_holiday >= 0);
  END IF;
END $$;
CREATE TABLE IF NOT EXISTS public.holiday_calendar (
  date DATE PRIMARY KEY,
  calendar_type TEXT NOT NULL CHECK (calendar_type IN ('statutory_public_holiday','transferred_nonworking_day')),
  holiday_name TEXT NOT NULL,
  calendar_scope TEXT NOT NULL DEFAULT 'RU federal; no regional holidays'
);
CREATE INDEX IF NOT EXISTS ix_holiday_calendar_type ON public.holiday_calendar(calendar_type);
-- Import metadata/ru_federal_holidays_2022_2025.csv into public.holiday_calendar.
