"""Post-launch four-week city-coherent demand forecast; temporal validation."""
import numpy as np
import pandas as pd
from src.g4_inference import SEED

def predict(y,steps,method):
    y=np.asarray(y,float)
    if len(y)<14:raise ValueError("Need at least 14 complete days")
    if method=="seasonal_naive":return np.tile(y[-7:],(int(np.ceil(steps/7)),1))[:steps]
    if method!="weekday_trend":raise ValueError(method)
    t=np.arange(len(y));future=np.arange(len(y),len(y)+steps)
    # Intercept, week-day indicators (Monday baseline), linear time. No future target.
    def design(i):return np.column_stack([np.ones(len(i)),i/7,*[(i%7==d).astype(float) for d in range(1,7)]])
    coef=np.linalg.lstsq(design(t),y,rcond=None)[0]
    return np.maximum(0,design(future)@coef)

def scores(actual,pred):
    actual=np.asarray(actual);pred=np.asarray(pred)
    return {"city_day_mae":float(np.abs(actual-pred).mean()),"city_day_wape_pct":float(100*np.abs(actual-pred).sum()/actual.sum()),
            "total_day_mae":float(np.abs(actual.sum(axis=1)-pred.sum(axis=1)).mean()),
            "total_day_wape_pct":float(100*np.abs(actual.sum(axis=1)-pred.sum(axis=1)).sum()/actual.sum())}

def forecast(daily):
    dates=pd.date_range("2026-09-28","2026-11-22")
    y=daily.pivot(index="date_ist",columns="city",values="night_orders")
    y.index=pd.to_datetime(y.index).as_unit("ns")
    assert y.index.equals(dates) and y.shape==(56,4) and not y.isna().any().any()
    assert (daily.eligible_stores==4).all() # coverage verified by independent store-night spine
    x=y.to_numpy(float);cities=list(y.columns)
    methods=["seasonal_naive","weekday_trend"]
    # Model selection only on two chronological 7-day validation folds, never final 14-day holdout.
    validation={}
    for method in methods:
        preds=np.concatenate([predict(x[:start],7,method) for start in [28,35]],axis=0)
        validation[method]=scores(x[28:42],preds)
    chosen=min(methods,key=lambda m:(validation[m]["city_day_wape_pct"],methods.index(m)))
    holdout={m:scores(x[42:],predict(x[:42],14,m)) for m in methods}
    hold_pred=predict(x[:42],14,chosen)
    future=predict(x,28,chosen)
    # Heuristic paths from four out-of-sample 7-day residual blocks.
    # Sample each vector across cities jointly; coherent sums, no claim of calibrated 95% CI.
    validation_pred=np.concatenate([predict(x[:start],7,chosen) for start in [28,35]])
    residual=np.concatenate([x[28:42]-validation_pred,x[42:]-hold_pred],axis=0)
    # Center residuals: scenario ranges are dispersion around the refit forecast, not a biased point forecast.
    residual_mean=residual.mean(axis=0)
    residual=residual-residual_mean
    rng=np.random.default_rng(SEED)
    choices=rng.integers(0,4,size=(5000,4))
    block=residual.reshape(4,7,4)
    paths=np.maximum(0,future[None,:,:]+block[choices].reshape(5000,28,4))
    point=future.reshape(4,7,4).sum(axis=1)
    scenarios=paths.reshape(5000,4,7,4).sum(axis=2)
    dates_future=pd.date_range("2026-11-23",periods=28)
    weeks=[]
    for w in range(4):
        for k,c in enumerate(cities+["All"]):
            expected=point[w,k] if k<4 else point[w].sum()
            dist=scenarios[:,w,k] if k<4 else scenarios[:,w].sum(axis=1)
            lo,hi=np.quantile(dist,[.05,.95])
            weeks.append(dict(week=w+1,week_start=str(dates_future[w*7].date()),week_end=str(dates_future[w*7+6].date()),city=c,point_orders=float(expected),scenario_p05=float(lo),scenario_p95=float(hi)))
    daily_future=[dict(date=str(d.date()),city=c,point_orders=float(future[i,k])) for i,d in enumerate(dates_future) for k,c in enumerate(cities)]
    return {"status":"PASS","selection_metric":"city-day WAPE; lower is better","selected_model":chosen,"validation_folds":[{"train_days":28,"validation_days":7},{"train_days":35,"validation_days":7}],"validation":validation,"untouched_holdout":{"train_through":"2026-11-08","test":"2026-11-09 to 2026-11-22","scores":holdout},"refit_days":56,"forecast_dates":"2026-11-23 to 2026-12-20","forecast_weekly":weeks,"forecast_daily":daily_future,"backtest_mean_actual_minus_predicted_by_city":{c:float(residual_mean[k]) for k,c in enumerate(cities)},"interval_note":"Heuristic centered residual-block 5th–95th percentile scenarios from only four out-of-sample weekly blocks; not calibrated prediction intervals. Selection folds also used in calibration; no forecast of a fee or schedule change.","actual_history":[dict(date=str(d.date()),city=c,orders=int(x[i,k])) for i,d in enumerate(dates) for k,c in enumerate(cities)]}
