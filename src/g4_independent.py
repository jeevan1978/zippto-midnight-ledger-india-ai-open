"""Independent private raw-to-user reconciliation (pandas). No user-level exports."""
import pandas as pd
from src.g3_independent import independent

def check_users(raw,u,w,daily):
    _,_,d=independent(raw)
    a=pd.read_csv(raw/"experiment_assignment.csv").set_index("customer_id")
    customers=pd.read_csv(raw/"customers.csv").set_index("customer_id")
    p=a[["experiment_group"]].join(customers[["city","signup_date"]])
    p["tenure_days"]=(pd.Timestamp("2026-09-28")-pd.to_datetime(p.signup_date)).dt.days
    pre=d[d.launch_week<1];night=d[(d.launch_week>=1)&d.hour_band.eq("night")];day=d[(d.launch_week>=1)&d.hour_band.eq("day")]
    for frame,prefix in [(pre,"pre"),(night,"night"),(day,"day")]:
        p[prefix+"_orders"]=frame.groupby("customer_id").size()
    for frame,col,name in [(pre,"gross_gmv","pre_gmv"),(night,"gross_gmv","night_gmv"),(night,"variable_cm","night_cm"),(day,"variable_cm","day_cm")]:
        p[name]=frame.groupby("customer_id")[col].sum()/10000
    p["night_cm_refund"]=(night.variable_cm-night.refund_commission_sensitivity).groupby(night.customer_id).sum()/10000
    p["pre_day_orders"]=pre[pre.hour_band.eq("day")].groupby("customer_id").size()
    p=p.drop(columns="signup_date").fillna(0).reset_index().sort_values("customer_id").reset_index(drop=True)
    actual=u.sort_values("customer_id").reset_index(drop=True)[p.columns]
    pd.testing.assert_frame_equal(p,actual,check_dtype=False,check_exact=False,atol=1e-8,rtol=1e-12)
    x=pd.MultiIndex.from_product([a.index,range(1,9)],names=["customer_id","week"]).to_frame(index=False)
    x=x.join(night.groupby(["customer_id","launch_week"]).agg(night_orders=("order_id","size"),night_cm=("variable_cm","sum")),on=["customer_id","week"]).fillna({"night_orders":0,"night_cm":0})
    x["night_cm"]/=10000
    x["experiment_group"]=x.customer_id.map(a.experiment_group)
    pd.testing.assert_frame_equal(x.sort_values(["customer_id","week"]).reset_index(drop=True),w[x.columns].sort_values(["customer_id","week"]).reset_index(drop=True),check_dtype=False,check_exact=False,atol=1e-8,rtol=1e-12)
    # Daily dates/city grid verified against raw pandas independent night orders.
    daily2=night.groupby(["city","date"],as_index=False).size().rename(columns={"date":"date_ist","size":"night_orders"})
    pd.testing.assert_frame_equal(daily2.sort_values(["city","date_ist"]).reset_index(drop=True),daily[daily2.columns].sort_values(["city","date_ist"]).reset_index(drop=True),check_dtype=False,check_exact=True)
    return {"user_rows":len(p),"user_week_rows":len(x),"daily_city_rows":len(daily2),"status":"PASS"}
