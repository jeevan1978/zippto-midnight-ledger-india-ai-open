SELECT COUNT(*) FILTER (WHERE hour_band='night') AS night_orders,COUNT(*) AS total_orders,
       100.0*COUNT(*) FILTER (WHERE hour_band='night')/NULLIF(COUNT(*),0) AS night_share_pct
FROM clean_orders WHERE since_launch;
