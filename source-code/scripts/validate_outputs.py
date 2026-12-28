#!/usr/bin/env python3
from pathlib import Path
import pandas as pd
R=Path(__file__).resolve().parents[1]
expected={"medical_weekly_clean.csv":(525,22),"medical_monthly_clean.csv":(112,22),"google_trends_clean.csv":(22880,22),"wordstat_clean.csv":(2496,17),"targets_h1_clean.csv":(223,47),"targets_h1_to_h4_clean.csv":(874,47)}
for f,shape in expected.items():
 d=pd.read_csv(R/"data/clean"/f);assert d.shape==shape,(f,d.shape,shape);print(f,d.shape,"OK")
for f in ["flu_spb_lo_monthly_features.csv","orvi_udmurtia_weekly_features.csv","moscow_flu_ori_weekly_features.csv"]:
 d=pd.read_csv(R/"data/features"/f);assert d["series_id"].nunique()==1
 print(f,len(d),"rows; split outputs:",(R/"data/splits"/f.replace("_features","_splits")).exists())
t=pd.read_csv(R/"data/clean/targets_h1_clean.csv")
assert t["ws_available"].value_counts().to_dict()=={1:171,0:52}
a=pd.read_csv(R/"data/clean/targets_h1_to_h4_clean.csv")
assert a.groupby("horizon").size().to_dict()=={1:223,2:220,3:217,4:214}
print("All structural checks passed.")
