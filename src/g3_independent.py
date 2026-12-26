"""Independent pandas calculation from untouched CSVs, never SQL-derived input."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

def paise(series):
    return np.rint(series*100).astype("int64")

def independent(raw: Path):
    o=pd.read_csv(raw/"orders.csv")
    a=pd.read_csv(raw/"experiment_assignment.csv")
    stores=pd.read_csv(raw/"stores.csv")
    rider=pd.read_csv(raw/"cost_rider_by_hour.csv").set_index("hour").rider_cost_per_order
    cost=json.loads((raw/"cost_sheet.json").read_text())
    rate=int(round(cost["gross_margin_on_goods"]*100))
    packaging=int(round(cost["packaging_cost_per_order"]*10000))
    fixed=int(round(cost["night_store_cost_per_store_per_night_inr"]*10000))
    utc=o.created_at.str.endswith("Z")
    parsed=pd.to_datetime(o.created_at,format="mixed",errors="raise",utc=True)
    # pandas utc=True treats naive IST strings as UTC; shift only explicit UTC.
    o["ts"]=parsed.dt.tz_localize(None)+pd.to_timedelta(utc.astype(int)*330,unit="m")
    o["city"]=o.city.str.strip().str.lower().map({"bengaluru":"Bengaluru","bangalore":"Bengaluru","blr":"Bengaluru","mumbai":"Mumbai","bombay":"Mumbai","gurugram":"Gurugram","gurgaon":"Gurugram","hyderabad":"Hyderabad","hyd":"Hyderabad"})
    canon=o.drop_duplicates("order_id",keep="first")
    refund=canon.loc[~canon.is_test & canon.status.eq("REFUNDED")].copy()
    r=refund.set_index(refund.order_id.str[:-2]).gmv
    d=canon.loc[~canon.is_test & canon.status.eq("DELIVERED")].copy()
    d["refund_paise"]=paise(-d.order_id.map(r).fillna(0))
    g=paise(d.gmv); disc=paise(d.discount); fee=paise(d.delivery_fee)
    # All monetary amounts held in 1/10000 INR until aggregate/presentation.
    d["gross_gmv"]=g*100; d["discount"]=disc*100; d["delivery_fee"]=fee*100
    d["refunded_gmv"]=d.refund_paise*100; d["net_gmv"]=d.gross_gmv-d.refunded_gmv
    d["goods_revenue"]=(g-disc)*rate
    d["net_revenue"]=d.goods_revenue+d.delivery_fee
    d["hour"]=d.ts.dt.hour
    d["hour_band"]=np.where(d.hour<4,"night","day")
    d["rider_cost"]=(d.hour.map(rider)*10000).round().astype("int64")
    d["packaging_cost"]=packaging
    d["variable_cm"]=d.net_revenue-d.rider_cost-d.packaging_cost
    d["refund_commission_sensitivity"]=d.refund_paise*rate
    d["on_time_orders"]=(d.delivered_minutes<=d.promised_minutes).astype(int)
    d["date"]=d.ts.dt.normalize()
    d["launch_week"]=(d.date-pd.Timestamp("2026-09-28")).dt.days//7+1
    post=d[d.launch_week>=1].copy()
    post["orders"]=1
    post["fixed_cost"]=0
    night=post[post.hour_band.eq("night")].copy()
    spine=pd.MultiIndex.from_product([stores.loc[stores.night_enabled,"store_id"],pd.date_range("2026-09-28","2026-11-22")],names=["store_id","date"]).to_frame(index=False)
    spine["city"]=spine.store_id.map(stores.set_index("store_id").city)
    spine["launch_week"]=(spine.date-pd.Timestamp("2026-09-28")).dt.days//7+1
    spine["hour_band"]="night"
    spine["fixed_cost"]=fixed
    cols=["orders","gross_gmv","discount","refunded_gmv","net_gmv","delivery_fee","goods_revenue","net_revenue","rider_cost","packaging_cost","variable_cm","fixed_cost","refund_commission_sensitivity","on_time_orders"]
    for col in cols:
        if col!="fixed_cost": spine[col]=0
    ledger=pd.concat([post[["city","hour_band","launch_week"]+cols],spine[["city","hour_band","launch_week"]+cols]],ignore_index=True)
    groups=[]
    for keys in [["hour_band"],["city","hour_band"],["hour_band","launch_week"],["city","hour_band","launch_week"]]:
        v=ledger.groupby(keys,as_index=False)[cols].sum()
        if "city" not in v: v["city"]="All"
        if "launch_week" not in v: v["launch_week"]=0
        groups.append(v)
    roll=pd.concat(groups)
    roll["full_cm"]=roll.variable_cm-roll.fixed_cost
    roll["refund_adjusted_cm"]=roll.full_cm-roll.refund_commission_sensitivity
    for name,num,den,factor in [("aov","gross_gmv","orders",1/10000),("variable_cm_per_order","variable_cm","orders",1/10000),("cm_per_order","full_cm","orders",1/10000),("refund_adjusted_cm_per_order","refund_adjusted_cm","orders",1/10000),("on_time_pct","on_time_orders","orders",100),("refund_rate_pct","refunded_gmv","gross_gmv",100)]:
        roll[name]=roll[num]/roll[den].replace(0,np.nan)*factor
    money=[x for x in cols if x not in {"orders","on_time_orders"}]+["full_cm","refund_adjusted_cm"]
    roll[money]=roll[money]/10000
    roll=roll.drop(columns="on_time_orders").sort_values(["city","launch_week","hour_band"])
    # Allocate each original night's full cost only over ALL its delivered night orders.
    n=night.groupby(["store_id","date"]).size().rename("night_orders")
    spine=spine.join(n,on=["store_id","date"]).fillna({"night_orders":0})
    post=post.join(n,on=["store_id","date"])
    post["allocated_fixed"]=np.where(post.hour_band.eq("night"),fixed/post.night_orders,0)
    hcols=["orders","gross_gmv","net_revenue","rider_cost","packaging_cost","variable_cm","allocated_fixed","refund_commission_sensitivity"]
    hs=[]
    for keys in [["hour","hour_band"],["city","hour","hour_band"]]:
        v=post.groupby(keys,as_index=False)[hcols].sum()
        if "city" not in v: v["city"]="All"
        hs.append(v)
    hourly=pd.concat(hs)
    hourly["allocated_full_cm"]=hourly.variable_cm-hourly.allocated_fixed
    hourly["allocated_cm_per_order"]=hourly.allocated_full_cm/hourly.orders/10000
    hourly["refund_adjusted_cm_per_order"]=(hourly.allocated_full_cm-hourly.refund_commission_sensitivity)/hourly.orders/10000
    hourly=hourly.drop(columns="refund_commission_sensitivity")
    for col in hcols[1:-1]+["allocated_full_cm"]: hourly[col]/=10000
    hourly=hourly.sort_values(["city","hour"])
    empty=spine[spine.night_orders.eq(0)].groupby(["city","launch_week"],as_index=False).agg(empty_nights=("store_id","size"),unallocated_fixed=("fixed_cost","sum"))
    empty.unallocated_fixed/=10000
    be=roll[(roll.launch_week==0)&(roll.hour_band=="night")][["city","orders","variable_cm","fixed_cost","full_cm","variable_cm_per_order"]].copy()
    be["required_total_orders"]=np.ceil(be.fixed_cost/be.variable_cm_per_order.where(be.variable_cm_per_order>0))
    be["additional_orders"]=(be.required_total_orders-be.orders).clip(lower=0)
    be["additional_orders_pct"]=100*be.additional_orders/be.orders
    be["required_variable_cm_per_order"]=be.fixed_cost/be.orders
    be["cm_improvement_per_order"]=(-be.full_cm/be.orders).clip(lower=0)
    adjusted=roll[(roll.launch_week==0)&(roll.hour_band=="night")].set_index("city").refund_commission_sensitivity
    netvc=be.variable_cm-be.city.map(adjusted)
    be["refund_adjusted_required_orders"]=np.ceil(be.fixed_cost/(netvc.where(netvc>0)/be.orders))
    be["refund_adjusted_additional_orders"]=(be.refund_adjusted_required_orders-be.orders).clip(lower=0)
    be=be.sort_values("city")
    coverage=pd.MultiIndex.from_product([sorted(spine.city.unique().tolist()+["All"]),range(24)],names=["city","hour"]).to_frame(index=False)
    coverage=coverage.merge(hourly[["city","hour","orders","allocated_cm_per_order"]],how="left",on=["city","hour"])
    coverage["orders"]=coverage.orders.fillna(0)
    coverage["hour_band"]=np.where(coverage.hour<4,"night","day")
    q={}
    q[1]=[{"delivered_orders":len(d)}]
    city=post.groupby("city").net_gmv.sum().sort_values(ascending=False)/10000
    q[2]=[{"city":i,"net_gmv_inr":v,"city_rank":int(rank)} for (i,v),rank in zip(city.items(),city.rank(method="dense",ascending=False))]
    q[3]=[{"night_orders":len(night),"total_orders":len(post),"night_share_pct":100*len(night)/len(post)}]
    bundles=post.groupby("hour_band")
    q[4]=[];q[5]=[];q[9]=[]
    for band,x in bundles:
        q[4].append(dict(hour_band=band,orders=len(x),gross_gmv_inr=x.gross_gmv.sum()/10000,aov_inr=x.gross_gmv.mean()/10000))
        q[5].append(dict(hour_band=band,orders=len(x),on_time_orders=int(x.on_time_orders.sum()),on_time_pct=100*x.on_time_orders.mean()))
        q[9].append(dict(hour_band=band,refunded_gmv_inr=x.refunded_gmv.sum()/10000,gross_gmv_inr=x.gross_gmv.sum()/10000,refund_rate_pct=100*x.refunded_gmv.sum()/x.gross_gmv.sum()))
    bands=roll[(roll.city=="All")&(roll.launch_week==0)]
    q[6]=bands[["hour_band","orders","net_revenue","rider_cost","packaging_cost","fixed_cost","full_cm","cm_per_order"]].to_dict("records")
    q[7]=roll[(roll.city!="All")&(roll.launch_week==0)&(roll.hour_band=="night")].sort_values(["cm_per_order","city"]).head(1)[["city","orders","full_cm","cm_per_order"]].to_dict("records")
    buyers=night.groupby("customer_id").size()
    q[8]=[dict(night_buyers=len(buyers),repeat_buyers=int(buyers.ge(2).sum()),repeat_pct=100*buyers.ge(2).mean())]
    q[10]=[dict(duplicate_rows_removed=len(o)-len(canon))]
    q[11]=[dict(raw_utc_rows=int(utc.sum()))]
    per=a.assign(n=a.customer_id.map(buyers).fillna(0)).groupby("experiment_group").n
    freq=per.mean();q[12]=[dict(experiment_group=i,assigned_users=int(per.size()[i]),night_orders=int(per.sum()[i]),orders_per_assigned_user=v,lift_vs_control_pct=100*(v/freq["control"]-1)) for i,v in freq.items()]
    return q,{"rollup":roll,"hourly":hourly,"empty_nights":empty,"break_even":be,"hourly_coverage":coverage},d
