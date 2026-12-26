-- Complete post-launch eligible store-night calendar, not inferred from order events.
CREATE TABLE store_nights AS
WITH calendar AS (
    SELECT CAST(day AS DATE) AS date_ist
    FROM generate_series(DATE '2026-09-28',DATE '2026-11-22',INTERVAL '1 day') AS t(day)
), actual AS (
    SELECT store_id, placed_date_ist AS date_ist,count(*) AS night_orders
    FROM clean_orders WHERE since_launch AND hour_band='night'
    GROUP BY store_id,placed_date_ist
)
SELECT s.store_id,s.city,c.date_ist,
       CAST(floor(date_diff('day',DATE '2026-09-28',c.date_ist)/7.0)+1 AS INTEGER) AS launch_week,
       COALESCE(a.night_orders,0) AS night_orders,
       cost.night_store_cost AS night_store_cost
FROM raw_stores s CROSS JOIN calendar c CROSS JOIN cost_config cost
LEFT JOIN actual a ON s.store_id=a.store_id AND c.date_ist=a.date_ist
WHERE s.night_enabled;
