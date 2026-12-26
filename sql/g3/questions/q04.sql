SELECT hour_band,COUNT(*) AS orders,SUM(gross_gmv) AS gross_gmv_inr,AVG(gross_gmv) AS aov_inr
FROM clean_orders WHERE since_launch GROUP BY hour_band ORDER BY hour_band;
