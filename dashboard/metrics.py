"""Shared aggregate-only metric API for all Streamlit surfaces."""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
CITIES=("Bengaluru","Gurugram","Hyderabad","Mumbai")
ARMS=("control","free_delivery")
BANDS=("all","day","night")
ADDITIVE=["orders","on_time_orders","gross_gmv","discount","refunded_gmv","net_gmv","delivery_fee","goods_revenue","net_revenue","rider_cost","packaging_cost","variable_cm","fixed_cost","refund_commission_sensitivity"]

@dataclass(frozen=True)
class Scope:
    cities:tuple=CITIES
    band:str="all"
    start:int=9
    end:int=16
    arm:str="all"
    def __post_init__(self):
        if not self.cities or not set(self.cities)<=set(CITIES) or len(set(self.cities))!=len(self.cities):raise ValueError("Select valid cities")
        if self.band not in BANDS or self.arm not in (*ARMS,"all"):raise ValueError("Invalid band or arm")
        if not 1<=self.start<=self.end<=16:raise ValueError("Invalid week range")
    @property
    def label(self):
        return f"{'All cities' if set(self.cities)==set(CITIES) else ', '.join(self.cities)} · {self.band.title()} hours · W{self.start}–{self.end} · {self.arm.replace('_',' ').title()}"
    @property
    def arm_label(self):
        return "Both groups" if self.arm=="all" else self.arm.replace("_"," ").title()

def load_data(path=None,verify=True):
    path=Path(path or ROOT/"dashboard/snapshot.json")
    obj=json.loads(path.read_text())
    if obj["schema"]!="g5-1" or obj["validation"]["status"]!="PASS":raise ValueError("Unverified dashboard snapshot")
    if verify:
        for p,digest in obj["evidence_hashes"].items():
            f=ROOT/"evidence"/p
            if hashlib.sha256(f.read_bytes()).hexdigest()!=digest:raise ValueError(f"Evidence mismatch: {p}")
    return obj,pd.DataFrame(obj["cells"]),pd.DataFrame(obj["repeat"],columns=obj["repeat_columns"])

def slice_cells(cells,s):
    x=cells[cells.city.isin(s.cities)&cells.week.between(s.start,s.end)]
    if s.band!="all":x=x[x.band==s.band]
    if s.arm!="all":x=x[x.arm==s.arm]
    return x

def ratios(v):
    n=float(v["orders"]);gross=float(v["gross_gmv"])
    v=dict(v)
    v["full_cm"]=v["variable_cm"]-v["fixed_cost"]
    v["cm_per_order"]=v["full_cm"]/n if n else None
    v["aov"]=gross/n if n else None
    v["on_time_pct"]=100*v["on_time_orders"]/n if n else None
    v["refund_pct"]=100*v["refunded_gmv"]/gross if gross else None
    v["refund_adjusted_cm"]=v["full_cm"]-v["refund_commission_sensitivity"]
    return v

def summarize(cells,repeat,s):
    x=slice_cells(cells,s)
    a=ratios(x[ADDITIVE].sum().to_dict())
    r=repeat[(repeat.city.isin(s.cities))&(repeat.band==s.band)&(repeat.start==s.start)&(repeat.end==s.end)]
    if s.arm!="all":r=r[r.arm==s.arm]
    buyers=int(r.buyers.sum());rep=int(r.repeat_buyers.sum())
    a.update(buyers=buyers,repeat_buyers=rep,repeat_pct=100*rep/buyers if buyers else None)
    return a

def grouped(cells,s,keys):
    x=slice_cells(cells,s)
    a=x.groupby(keys,as_index=False)[ADDITIVE].sum()
    for c in ["cm_per_order","aov","on_time_pct","refund_pct"]:
        a[c]=np.nan
    a["full_cm"]=a.variable_cm-a.fixed_cost
    a["cm_per_order"]=a.full_cm/a.orders.replace(0,np.nan)
    a["aov"]=a.gross_gmv/a.orders.replace(0,np.nan)
    a["on_time_pct"]=100*a.on_time_orders/a.orders.replace(0,np.nan)
    a["refund_pct"]=100*a.refunded_gmv/a.gross_gmv.replace(0,np.nan)
    return a

def hour_grid(cells,s):
    g=grouped(cells,s,["city","hour"])
    ix=pd.MultiIndex.from_product([s.cities,range(24)],names=["city","hour"])
    return g.set_index(["city","hour"]).reindex(ix).reset_index()
