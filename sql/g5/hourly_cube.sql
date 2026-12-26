-- Public aggregate cells only. Private DB connection is read-only.
SELECT city, launch_week+8 AS week, placed_hour_ist AS hour, hour_band AS band,
       experiment_group AS arm, COUNT(*) AS orders, COUNT(*) FILTER(WHERE on_time) AS on_time_orders,
       SUM(gross_gmv) AS gross_gmv, SUM(discount) AS discount, SUM(refunded_gmv) AS refunded_gmv,
       SUM(net_gmv) AS net_gmv, SUM(delivery_fee) AS delivery_fee, SUM(goods_revenue) AS goods_revenue,
       SUM(net_revenue) AS net_revenue, SUM(rider_cost) AS rider_cost, SUM(packaging_cost) AS packaging_cost,
       SUM(variable_cm) AS variable_cm, SUM(allocated_fixed) AS fixed_cost,
       SUM(refund_commission_sensitivity) AS refund_commission_sensitivity,
       COUNT(DISTINCT customer_id) AS privacy_buyers
FROM economics GROUP BY ALL ORDER BY city,week,hour,arm;
