SELECT hour_band,SUM(refunded_gmv) AS refunded_gmv_inr,SUM(gross_gmv) AS gross_gmv_inr,
       100.0*SUM(refunded_gmv)/NULLIF(SUM(gross_gmv),0) AS refund_rate_pct
FROM clean_orders WHERE since_launch GROUP BY hour_band ORDER BY hour_band;
