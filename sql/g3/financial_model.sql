-- TEMP objects only: G2 database remains read-only and unmodified.
CREATE TEMP VIEW economics AS
SELECT o.*, c.rider_cost_per_order AS rider_cost, k.packaging_cost,
       (o.gross_gmv-o.discount)*k.gross_margin_on_goods AS goods_revenue,
       (o.gross_gmv-o.discount)*k.gross_margin_on_goods+o.delivery_fee AS net_revenue,
       (o.gross_gmv-o.discount)*k.gross_margin_on_goods+o.delivery_fee-c.rider_cost_per_order-k.packaging_cost AS variable_cm,
       o.refunded_gmv*k.gross_margin_on_goods AS refund_commission_sensitivity,
       CASE WHEN o.since_launch AND o.hour_band='night' THEN n.night_store_cost/NULLIF(n.night_orders,0) ELSE 0 END AS allocated_fixed
FROM clean_orders o
JOIN raw_rider_cost c ON c.hour=o.placed_hour_ist
CROSS JOIN cost_config k
LEFT JOIN store_nights n ON o.store_id=n.store_id AND o.placed_date_ist=n.date_ist AND o.hour_band='night' AND o.since_launch;

-- An order-component ledger UNION ALL the independent fixed-cost ledger.
-- Exact decimal sums; empty store-nights persist even when there are no orders.
CREATE TEMP VIEW launch_ledger AS
SELECT city, hour_band, launch_week, 1 AS orders, gross_gmv, discount, refunded_gmv, net_gmv, delivery_fee,
       goods_revenue, net_revenue, rider_cost, packaging_cost, variable_cm, refund_commission_sensitivity,
       0::DECIMAL(16,2) AS fixed_cost, CAST(on_time AS INTEGER) AS on_time_orders
FROM economics WHERE since_launch
UNION ALL
SELECT city,'night',launch_week,0,0,0,0,0,0,0,0,0,0,0,0,night_store_cost,0
FROM store_nights;

CREATE TEMP VIEW launch_rollup AS
SELECT COALESCE(city,'All') AS city, hour_band, COALESCE(launch_week,0) AS launch_week,
       SUM(orders) AS orders, SUM(gross_gmv) AS gross_gmv,SUM(discount) AS discount,
       SUM(refunded_gmv) AS refunded_gmv,SUM(net_gmv) AS net_gmv,SUM(delivery_fee) AS delivery_fee,
       SUM(goods_revenue) AS goods_revenue,SUM(net_revenue) AS net_revenue,
       SUM(rider_cost) AS rider_cost,SUM(packaging_cost) AS packaging_cost,SUM(variable_cm) AS variable_cm,
       SUM(fixed_cost) AS fixed_cost,SUM(variable_cm)-SUM(fixed_cost) AS full_cm,
       SUM(refund_commission_sensitivity) AS refund_commission_sensitivity,
       SUM(variable_cm)-SUM(fixed_cost)-SUM(refund_commission_sensitivity) AS refund_adjusted_cm,
       SUM(gross_gmv)/NULLIF(SUM(orders),0) AS aov,
       SUM(variable_cm)/NULLIF(SUM(orders),0) AS variable_cm_per_order,
       (SUM(variable_cm)-SUM(fixed_cost))/NULLIF(SUM(orders),0) AS cm_per_order,
       (SUM(variable_cm)-SUM(fixed_cost)-SUM(refund_commission_sensitivity))/NULLIF(SUM(orders),0) AS refund_adjusted_cm_per_order,
       100.0*SUM(on_time_orders)/NULLIF(SUM(orders),0) AS on_time_pct,
       100.0*SUM(refunded_gmv)/NULLIF(SUM(gross_gmv),0) AS refund_rate_pct
FROM launch_ledger
GROUP BY GROUPING SETS ((hour_band),(city,hour_band),(hour_band,launch_week),(city,hour_band,launch_week));

CREATE TEMP VIEW launch_hourly AS
-- The fixed cost share is the ORIGINAL whole store-night order count, not a filtered denominator.
-- Unallocated cost for empty store-nights appears in separate residual view.
SELECT COALESCE(city,'All') AS city, placed_hour_ist AS hour, hour_band, COUNT(*) AS orders,
       SUM(gross_gmv) AS gross_gmv,SUM(net_revenue) AS net_revenue, SUM(rider_cost) AS rider_cost,
       SUM(packaging_cost) AS packaging_cost,SUM(variable_cm) AS variable_cm,
       SUM(allocated_fixed) AS allocated_fixed,
       SUM(variable_cm)-SUM(allocated_fixed) AS allocated_full_cm,
       (SUM(variable_cm)-SUM(allocated_fixed))/COUNT(*) AS allocated_cm_per_order,
       (SUM(variable_cm)-SUM(allocated_fixed)-SUM(refund_commission_sensitivity))/COUNT(*) AS refund_adjusted_cm_per_order
FROM economics WHERE since_launch
GROUP BY GROUPING SETS ((city,placed_hour_ist,hour_band),(placed_hour_ist,hour_band));

CREATE TEMP VIEW empty_night_residual AS
SELECT city,launch_week,COUNT(*) AS empty_nights,SUM(night_store_cost) AS unallocated_fixed
FROM store_nights WHERE night_orders=0 GROUP BY city,launch_week;

-- Exact ceiling for discrete order scenarios, using integer 1/10000 INR.
CREATE TEMP MACRO demand_threshold(fixed,vc,n) AS
CASE WHEN n>0 AND vc>0 THEN CAST(
    (CAST(fixed*10000 AS HUGEINT)*CAST(n AS HUGEINT)+CAST(vc*10000 AS HUGEINT)-1)
    // CAST(vc*10000 AS HUGEINT) AS BIGINT) END;

CREATE TEMP VIEW hourly_coverage AS
WITH grid AS (
    SELECT city,hour FROM (SELECT DISTINCT city FROM store_nights UNION ALL SELECT 'All')
    CROSS JOIN range(24) AS hours(hour)
)
SELECT g.city,g.hour,CASE WHEN g.hour<4 THEN 'night' ELSE 'day' END AS hour_band,
       COALESCE(h.orders,0) AS orders,h.allocated_cm_per_order
FROM grid g LEFT JOIN launch_hourly h ON g.city=h.city AND g.hour=h.hour;

CREATE TEMP VIEW break_even AS
SELECT city,orders,variable_cm,fixed_cost,full_cm,variable_cm_per_order,
       demand_threshold(fixed_cost,variable_cm,orders) AS required_total_orders,
       CASE WHEN variable_cm_per_order>0 THEN GREATEST(0,demand_threshold(fixed_cost,variable_cm,orders)-orders) END AS additional_orders,
       CASE WHEN variable_cm_per_order>0 AND orders>0 THEN 100.0*GREATEST(0,demand_threshold(fixed_cost,variable_cm,orders)-orders)/orders END AS additional_orders_pct,
       CASE WHEN orders>0 THEN fixed_cost/orders END AS required_variable_cm_per_order,
       CASE WHEN orders>0 THEN GREATEST(0,-full_cm/orders) END AS cm_improvement_per_order,
       demand_threshold(fixed_cost,variable_cm-refund_commission_sensitivity,orders) AS refund_adjusted_required_orders,
       CASE WHEN variable_cm>refund_commission_sensitivity AND orders>0 THEN
           GREATEST(0,demand_threshold(fixed_cost,variable_cm-refund_commission_sensitivity,orders)-orders) END AS refund_adjusted_additional_orders
FROM launch_rollup WHERE hour_band='night' AND launch_week=0;
