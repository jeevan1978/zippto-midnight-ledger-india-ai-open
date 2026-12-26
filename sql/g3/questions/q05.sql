SELECT hour_band,COUNT(*) AS orders,COUNT(*) FILTER (WHERE on_time) AS on_time_orders,
       100.0*COUNT(*) FILTER (WHERE on_time)/NULLIF(COUNT(*),0) AS on_time_pct
FROM clean_orders WHERE since_launch GROUP BY hour_band ORDER BY hour_band;
