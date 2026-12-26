SELECT city,orders,full_cm,cm_per_order
FROM launch_rollup WHERE city<>'All' AND launch_week=0 AND hour_band='night'
AND cm_per_order IS NOT NULL ORDER BY cm_per_order,city LIMIT 1;
