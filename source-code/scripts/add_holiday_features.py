#!/usr/bin/env python3
"""Add reproducible Russian federal public-holiday calendar features to feature/split CSVs."""
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
CAL=ROOT/"metadata"/"ru_federal_holidays_2022_2025.csv"
STATUTORY_MM_DD=[(1,1,"Новогодние каникулы"),(1,2,"Новогодние каникулы"),(1,3,"Новогодние каникулы"),(1,4,"Новогодние каникулы"),(1,5,"Новогодние каникулы"),(1,6,"Новогодние каникулы"),(1,7,"Рождество Христово"),(1,8,"Новогодние каникулы"),(2,23,"День защитника Отечества"),(3,8,"Международный женский день"),(5,1,"Праздник Весны и Труда"),(5,9,"День Победы"),(6,12,"День России"),(11,4,"День народного единства")]
TRANSFERRED={2022:[(3,7),(5,3),(5,10)],2023:[(2,24),(5,8),(11,6)],2024:[(4,29),(4,30),(5,10),(12,30),(12,31)],2025:[(5,2),(5,8),(6,13),(11,3),(12,31)]}
def build_calendar():
 rows=[]
 for year in range(2022,2026):
  for month,day,name in STATUTORY_MM_DD: rows.append({"date":f"{year:04d}-{month:02d}-{day:02d}","calendar_type":"statutory_public_holiday","holiday_name":name})
  for month,day in TRANSFERRED[year]: rows.append({"date":f"{year:04d}-{month:02d}-{day:02d}","calendar_type":"transferred_nonworking_day","holiday_name":"Перенесённый нерабочий день"})
 cal=pd.DataFrame(rows).drop_duplicates("date").sort_values("date")
 CAL.parent.mkdir(parents=True,exist_ok=True);cal.to_csv(CAL,index=False,encoding="utf-8-sig")
 return pd.to_datetime(cal.date).dt.normalize().sort_values().tolist()
def add_features(path,holiday_dates):
 d=pd.read_csv(path,encoding="utf-8-sig")
 if not {"period_start","period_end"}.issubset(d.columns):return None
 start=pd.to_datetime(d.period_start,errors="coerce").dt.normalize();end=pd.to_datetime(d.period_end,errors="coerce").dt.normalize()
 counts=[];pre_counts=[];post_counts=[]
 for s,e in zip(start,end):
  if pd.isna(s) or pd.isna(e) or e<s: counts.append(pd.NA);pre_counts.append(pd.NA);post_counts.append(pd.NA);continue
  counts.append(sum(s<=x<=e for x in holiday_dates))
  pre_counts.append(sum(s<=x-pd.Timedelta(days=k)<=e for x in holiday_dates for k in (1,2,3)))
  post_counts.append(sum(s<=x+pd.Timedelta(days=k)<=e for x in holiday_dates for k in (1,2,3)))
 d["federal_holiday_days"]=pd.array(counts,dtype="Int64");d["federal_holiday_share"]=d.federal_holiday_days/(end-start).dt.days.add(1)
 d["has_federal_holiday"]=(d.federal_holiday_days>0).astype("Int64")
 d["days_1_3_before_holiday"]=pd.array(pre_counts,dtype="Int64");d["days_1_3_after_holiday"]=pd.array(post_counts,dtype="Int64")
 d["holiday_calendar_scope"]="RU federal holidays + official transfers; no regional holidays"
 d.to_csv(path,index=False,encoding="utf-8-sig");return len(d)
def main():
 holidays=build_calendar();paths=list((ROOT/"data"/"features").glob("*.csv"))+list((ROOT/"data"/"splits").glob("*.csv"));report=[]
 for path in sorted(paths):
  n=add_features(path,holidays)
  if n is not None:report.append({"file":str(path.relative_to(ROOT)),"rows":n,"holiday_dates_in_calendar":len(holidays)})
 pd.DataFrame(report).to_csv(ROOT/"reports"/"holiday_feature_audit.csv",index=False)
 print(f"Calendar dates: {len(holidays)}")
 for x in report:print(f"{x['file']}: {x['rows']} rows updated")
if __name__=="__main__":main()
