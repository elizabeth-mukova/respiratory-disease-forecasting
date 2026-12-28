#!/usr/bin/env python3
"""Rebuild clean copies, core feature tables, chronological splits and audit reports."""
from pathlib import Path
import pandas as pd, numpy as np
ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/"input"; CLEAN=ROOT/"data/clean"; FEAT=ROOT/"data/features"; SPLIT=ROOT/"data/splits"; REP=ROOT/"reports"
for p in (CLEAN,FEAT,SPLIT,REP): p.mkdir(parents=True,exist_ok=True)
FILES=["medical_weekly.csv","medical_monthly.csv","google_trends.csv","wordstat.csv","targets_h1.csv","targets_h1_to_h4.csv"]
def load(name):
 d=pd.read_csv(IN/name,encoding="utf-8-sig")
 for c in ["period_start","period_end","cutoff","search_start","search_end","ws_search_start","ws_search_end","published_on","retrieved_at","original_end"]:
  if c in d: d[c]=pd.to_datetime(d[c],errors="coerce")
 if "value" in d: d["value"]=pd.to_numeric(d.value,errors="coerce")
 for c in ["region","indicator","frequency","unit","age","method"]:
  if c in d and d[c].dtype=="object": d[c]=d[c].astype("string").str.strip()
 return d
def adjacent(d,group,date,cols,step):
 d=d.sort_values(group+[date]).copy()
 for c in cols:
  prev=d.groupby(group,dropna=False)[c].shift(); pdv=d.groupby(group,dropna=False)[date].shift()
  ok=(d[date]-pdv).dt.days.eq(step)
  d[c+"_lag1"]=prev.where(ok); d[c+"_delta_prev"]=(d[c]-prev).where(ok)
  d[c+"_pct_change_prev"]=((d[c]-prev)/prev).where(ok&prev.ne(0))
  d[c+"_zero_base_prev"]=(ok&prev.eq(0)).astype("int8"); d[c+"_has_adjacent_prev"]=ok.astype("int8")
  d[c+"_roll3"]=d.groupby(group,dropna=False)[c].transform(lambda s:s.rolling(3,min_periods=3).mean())
 return d
def prior(src,region,cutoff,indicator=None):
 z=src[(src.region==region)&(src.period_end<cutoff)]
 if indicator is not None:z=z[z.indicator==indicator]
 if z.empty:return np.nan
 last=z.period_end.max();return float(z.loc[z.period_end==last,"value"].mean())
def main():
 data={f:load(f) for f in FILES}; audits=[]
 for f,d in data.items():
  key=(["region","frequency","indicator","unit","age","period_start","period_end"] if f.startswith("medical_") else
       ["region","indicator","period_start","period_end"] if f in ("google_trends.csv","wordstat.csv") else
       ["region","indicator","frequency","unit","age","period_start","period_end","horizon"])
  n=len(d); d=d.drop_duplicates(); d.to_csv(CLEAN/f.replace(".csv","_clean.csv"),index=False)
  audits.append({"file":f,"rows_before":n,"rows_after":len(d),"removed_exact_duplicates":n-len(d),
                 "missing_cells":int(d.isna().sum().sum()),"missing_value":int(d.value.isna().sum()) if "value" in d else None})
  data[f]=d
 pd.DataFrame(audits).to_csv(REP/"audit_summary.csv",index=False)
 gt=data["google_trends.csv"]; ws=data["wordstat.csv"]; mw=data["medical_weekly.csv"]; mm=data["medical_monthly.csv"]
 m=mm[(mm.region.isin(["Санкт-Петербург","Ленинградская область"]))&(mm.indicator=="Грипп")&(mm.age=="всего")].copy()
 m["medical_value"]=m.value; m["year"]=m.period_start.dt.year;m["month"]=m.period_start.dt.month;m["quarter"]=m.period_start.dt.quarter
 m["is_flu_season"]=m.month.isin([10,11,12,1,2,3]).astype(int)
 m["gt_mean"]=[prior(gt,r,c,"грипп") for r,c in zip(m.region,m.period_start)]
 m["ws_mean"]=[prior(ws,r,c,"грипп") for r,c in zip(m.region,m.period_start)]
 m=m.sort_values(["region","period_start"]); p=m.period_start.dt.to_period("M")
 for c in ["gt_mean","ws_mean","medical_value"]:
  prev=m.groupby("region")[c].shift(); pp=p.groupby(m.region).shift(); ok=(p.astype("int64")-pp.astype("int64")).eq(1)
  m[c+"_lag1"]=prev.where(ok);m[c+"_delta_prev"]=(m[c]-prev).where(ok);m[c+"_pct_change_prev"]=((m[c]-prev)/prev).where(ok&prev.ne(0))
  m[c+"_zero_base_prev"]=(ok&prev.eq(0)).astype("int8");m[c+"_has_adjacent_prev"]=ok.astype("int8")
  m[c+"_roll3"]=m.groupby("region")[c].transform(lambda s:s.rolling(3,min_periods=3).mean())
 m["series_id"]="flu_spb_lo_monthly";m["cutoff"]=m.period_start;m["horizon"]=1
 m.to_csv(FEAT/"flu_spb_lo_monthly_features.csv",index=False)
 u=mw[(mw.region=="Удмуртская Республика")&(mw.indicator=="ОРВИ")&(mw.unit=="cases")&(mw.age=="всего")].copy()
 u["medical_value"]=u.value;u["year"]=u.period_start.dt.year;u["month"]=u.period_start.dt.month
 u["iso_week"]=u.period_start.dt.isocalendar().week.astype(int);u["is_flu_season"]=u.month.isin([10,11,12,1,2,3]).astype(int)
 for ind in sorted(gt.indicator.dropna().unique()):u["gt_"+ind]=[prior(gt,"Удмуртская Республика",c,ind) for c in u.period_start]
 for ind in sorted(ws.indicator.dropna().unique()):u["ws_"+ind]=[prior(ws,"Удмуртская Республика",c,ind) for c in u.period_start]
 u=adjacent(u,["region"],"period_start",["medical_value","gt_ОРВИ","gt_грипп","ws_ОРВИ","ws_грипп","ws_кашель"],7)
 u["series_id"]="orvi_udmurtia_weekly";u["cutoff"]=u.period_start;u["horizon"]=1
 u.to_csv(FEAT/"orvi_udmurtia_weekly_features.csv",index=False)
 z=mw[(mw.region=="Москва")&(mw.indicator=="Грипп и ОРИ")&(mw.unit=="per_100000")&(mw.age=="всего")].copy()
 z["medical_value"]=z.value;z["year"]=z.period_start.dt.year;z["month"]=z.period_start.dt.month
 z["iso_week"]=z.period_start.dt.isocalendar().week.astype(int);z["is_flu_season"]=z.month.isin([10,11,12,1,2,3]).astype(int)
 for ind in sorted(gt.indicator.dropna().unique()):z["gt_"+ind]=[prior(gt,"Москва",c,ind) for c in z.period_start]
 for ind in sorted(ws.indicator.dropna().unique()):z["ws_"+ind]=[prior(ws,"Москва",c,ind) for c in z.period_start]
 z=adjacent(z,["region"],"period_start",["medical_value","gt_ОРВИ","gt_грипп","ws_ОРВИ","ws_грипп","ws_кашель"],7)
 z["series_id"]="moscow_flu_ori_weekly";z["cutoff"]=z.period_start;z["horizon"]=1
 z.to_csv(FEAT/"moscow_flu_ori_weekly_features.csv",index=False)
 t1=data["targets_h1.csv"]; t14=data["targets_h1_to_h4.csv"]
 t1.to_csv(FEAT/"targets_h1_preserved.csv",index=False)
 for h,g in t14.groupby("horizon"):g.to_csv(FEAT/f"targets_h{h}.csv",index=False)
 gcols=[c for c in t1 if c.startswith("gt_")]; wcols=[c for c in t1 if c.startswith("ws_")]
 t1[["region","period_start","period_end","frequency","indicator","unit","age","horizon","cutoff","value"]+gcols+["search_start","search_end"]].to_csv(FEAT/"targets_h1_google_only.csv",index=False)
 t1[["region","period_start","period_end","frequency","indicator","unit","age","horizon","cutoff","value"]+gcols+wcols+["search_start","search_end","ws_search_start","ws_search_end","ws_available","ws_method"]].to_csv(FEAT/"targets_h1_google_wordstat.csv",index=False)
 for path in FEAT.glob("*_features.csv"):
  d=pd.read_csv(path,parse_dates=["period_start"]); chunks=[]
  for _,q in d.groupby("region"):
   q=q.sort_values("period_start").copy();n=len(q);a=int(n*.7);b=int(n*.85)
   q["split"]="test";q.iloc[:a,q.columns.get_loc("split")]="train";q.iloc[a:b,q.columns.get_loc("split")]="validation"
   q["split_status"]="exploratory_only_gappy_series" if "udmurtia" in path.name else "chronological_candidate"
   chunks.append(q)
  pd.concat(chunks).to_csv(SPLIT/path.name.replace("_features","_splits"),index=False)
 for h,g in t14.groupby("horizon"):
  g=g.sort_values("cutoff");n=len(g);a=int(n*.6);b=int(n*.8);tr=g.iloc[:a].copy();va=g.iloc[a:b].copy();te=g.iloc[b:].copy()
  if len(va):tr=tr[tr.period_end<va.cutoff.min()]
  if len(te):
   va=va[va.period_end<te.cutoff.min()]
   tr=tr[tr.period_end<(va.cutoff.min() if len(va) else te.cutoff.min())]
  tr["split"]="train";va["split"]="validation";te["split"]="test"
  pd.concat([tr,va,te]).to_csv(SPLIT/f"targets_h{h}_splits.csv",index=False)
if __name__=="__main__":main()
