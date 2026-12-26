SELECT hour_band,orders,net_revenue,rider_cost,packaging_cost,fixed_cost,full_cm,cm_per_order
FROM launch_rollup WHERE city='All' AND launch_week=0 ORDER BY hour_band;
