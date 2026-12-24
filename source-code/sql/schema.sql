CREATE TABLE IF NOT EXISTS medical_observations (
 id BIGSERIAL PRIMARY KEY, region TEXT NOT NULL, frequency TEXT NOT NULL CHECK(frequency IN ('week','month')),
 indicator TEXT NOT NULL, unit TEXT NOT NULL CHECK(unit IN ('cases','per_10000','per_100000')),
 age TEXT NOT NULL DEFAULT 'всего', period_start DATE NOT NULL, period_end DATE NOT NULL,
 value DOUBLE PRECISION, precision TEXT, method TEXT, published_on DATE, source_id TEXT, source_kind TEXT,
 source_url TEXT, source_file TEXT, locator TEXT, retrieved_at TIMESTAMPTZ, batch TEXT, source_note TEXT,
 UNIQUE(region,frequency,indicator,unit,age,period_start,period_end)
);
CREATE INDEX IF NOT EXISTS ix_med_region_period ON medical_observations(region,period_start);
CREATE INDEX IF NOT EXISTS ix_med_indicator_period ON medical_observations(indicator,period_start);
CREATE TABLE IF NOT EXISTS search_activity (
 id BIGSERIAL PRIMARY KEY, region TEXT NOT NULL, source_kind TEXT NOT NULL CHECK(source_kind IN ('Google Trends','Яндекс Wordstat')),
 indicator TEXT NOT NULL, period_start DATE NOT NULL, period_end DATE NOT NULL, value DOUBLE PRECISION,
 unit TEXT NOT NULL, method TEXT, source_id TEXT, source_url TEXT, source_file TEXT, locator TEXT,
 retrieved_at TIMESTAMPTZ, ratio_to_export_mean DOUBLE PRECISION,
 UNIQUE(region,source_kind,indicator,period_start,period_end)
);
CREATE INDEX IF NOT EXISTS ix_search_region_period ON search_activity(region,period_start);
CREATE TABLE IF NOT EXISTS model_observations (
 id BIGSERIAL PRIMARY KEY, series_id TEXT NOT NULL, region TEXT NOT NULL, frequency TEXT NOT NULL,
 indicator TEXT NOT NULL, unit TEXT NOT NULL, age TEXT NOT NULL, period_start DATE NOT NULL,
 period_end DATE NOT NULL, cutoff DATE NOT NULL, horizon SMALLINT NOT NULL CHECK(horizon BETWEEN 1 AND 4),
 target_value DOUBLE PRECISION NOT NULL, split TEXT CHECK(split IN ('train','validation','test')),
 feature_set TEXT NOT NULL CHECK(feature_set IN ('google_only','google_wordstat','series_features')),
 federal_holiday_days SMALLINT CHECK (federal_holiday_days >= 0),
 federal_holiday_share NUMERIC(8,6) CHECK (federal_holiday_share BETWEEN 0 AND 1),
 has_federal_holiday BOOLEAN, days_1_3_before_holiday SMALLINT CHECK (days_1_3_before_holiday >= 0),
 days_1_3_after_holiday SMALLINT CHECK (days_1_3_after_holiday >= 0), holiday_calendar_scope TEXT,
 features JSONB NOT NULL DEFAULT '{}'::jsonb,
 UNIQUE(series_id,region,period_start,period_end,horizon,feature_set)
);
CREATE INDEX IF NOT EXISTS ix_model_series_cutoff ON model_observations(series_id,cutoff);
CREATE INDEX IF NOT EXISTS ix_model_split ON model_observations(split);
CREATE TABLE IF NOT EXISTS metadata_runs (
 id BIGSERIAL PRIMARY KEY, run_at TIMESTAMPTZ NOT NULL DEFAULT now(), file_name TEXT,
 rows_before INTEGER, rows_after INTEGER, removed INTEGER, note TEXT
);
CREATE TABLE IF NOT EXISTS holiday_calendar (
 date DATE PRIMARY KEY,
 calendar_type TEXT NOT NULL CHECK (calendar_type IN ('statutory_public_holiday','transferred_nonworking_day')),
 holiday_name TEXT NOT NULL, calendar_scope TEXT NOT NULL DEFAULT 'RU federal; no regional holidays'
);
CREATE INDEX IF NOT EXISTS ix_holiday_calendar_type ON holiday_calendar(calendar_type);
