-- Private temporary aggregation. Never export the customer_id or user-week rows.
SELECT customer_id,city,experiment_group AS arm,launch_week+8 AS week,hour_band AS band,COUNT(*) AS orders
FROM economics GROUP BY ALL ORDER BY city,arm,customer_id,week,band;
