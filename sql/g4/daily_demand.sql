-- Calendar coverage from all eligible store-nights, not inferred from orders.
SELECT city,date_ist,SUM(night_orders)::BIGINT AS night_orders,COUNT(*) AS eligible_stores
FROM store_nights GROUP BY city,date_ist ORDER BY date_ist,city;
