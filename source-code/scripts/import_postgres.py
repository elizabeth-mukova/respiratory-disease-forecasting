#!/usr/bin/env python3
"""Idempotent source-table import to PostgreSQL. Requires DATABASE_URL and schema.sql applied."""
import os
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine,text
ROOT=Path(__file__).resolve().parents[1]
url=os.environ.get("DATABASE_URL")
if not url:raise SystemExit("Set DATABASE_URL in environment; never put credentials in this script.")
engine=create_engine(url)
def load_stage(df,table,columns,key_columns):
 df=df[columns].copy();stage=f"stg_{table}"
 with engine.begin() as con:con.execute(text(f"DROP TABLE IF EXISTS {stage}"))
 df.to_sql(stage,engine,if_exists="replace",index=False,chunksize=1000,method="multi")
 cols=", ".join(columns);keys=", ".join(key_columns)
 with engine.begin() as con:
  con.execute(text(f"INSERT INTO {table} ({cols}) SELECT {cols} FROM {stage} ON CONFLICT ({keys}) DO NOTHING"))
  count=con.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one();staged=con.execute(text(f"SELECT COUNT(*) FROM {stage}")).scalar_one()
  con.execute(text(f"DROP TABLE {stage}"))
 print(f"{table}: staged={staged}; total_rows_after_import={count}")
med=pd.concat([pd.read_csv(ROOT/"data/clean"/f) for f in ["medical_weekly_clean.csv","medical_monthly_clean.csv"]],ignore_index=True)
med_cols=["region","frequency","indicator","unit","age","period_start","period_end","value","precision","method","published_on","source_id","source_kind","source_url","source_file","locator","retrieved_at","batch","source_note"]
med=med[[c for c in med_cols if c in med]].drop_duplicates(subset=["region","frequency","indicator","unit","age","period_start","period_end"])
load_stage(med,"medical_observations",list(med.columns),["region","frequency","indicator","unit","age","period_start","period_end"])
parts=[pd.read_csv(ROOT/"data/clean"/f) for f in ["google_trends_clean.csv","wordstat_clean.csv"]]
search=pd.concat(parts,ignore_index=True)
search_cols=["region","source_kind","indicator","period_start","period_end","value","unit","method","source_id","source_url","source_file","locator","retrieved_at","ratio_to_export_mean"]
search=search[[c for c in search_cols if c in search]].drop_duplicates(subset=["region","source_kind","indicator","period_start","period_end"])
load_stage(search,"search_activity",list(search.columns),["region","source_kind","indicator","period_start","period_end"])
print(f"Expected source rows: medical={len(med)}, search={len(search)}. Re-run is safe (ON CONFLICT DO NOTHING).")
