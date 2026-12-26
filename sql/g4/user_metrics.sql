-- PRIVATE user-grain inputs; never export or track.
WITH sums AS (
    SELECT customer_id,
      COUNT(*) FILTER(WHERE NOT since_launch) AS pre_orders,
      COALESCE(SUM(gross_gmv) FILTER(WHERE NOT since_launch),0) AS pre_gmv,
      COUNT(*) FILTER(WHERE since_launch AND hour_band='night') AS night_orders,
      COALESCE(SUM(gross_gmv) FILTER(WHERE since_launch AND hour_band='night'),0) AS night_gmv,
      COALESCE(SUM(variable_cm) FILTER(WHERE since_launch AND hour_band='night'),0) AS night_cm,
      COALESCE(SUM(variable_cm-refund_commission_sensitivity) FILTER(WHERE since_launch AND hour_band='night'),0) AS night_cm_refund,
      COALESCE(SUM(allocated_fixed) FILTER(WHERE since_launch AND hour_band='night'),0) AS night_realized_fixed,
      COUNT(*) FILTER(WHERE since_launch AND hour_band='day') AS day_orders,
      COALESCE(SUM(variable_cm) FILTER(WHERE since_launch AND hour_band='day'),0) AS day_cm,
      COUNT(*) FILTER(WHERE NOT since_launch AND hour_band='day') AS pre_day_orders
    FROM economics GROUP BY customer_id
)
SELECT a.customer_id,a.experiment_group,c.city, date_diff('day',c.signup_date,a.assigned_at) AS tenure_days,
       COALESCE(s.pre_orders,0) AS pre_orders,COALESCE(s.pre_gmv,0) AS pre_gmv,
       COALESCE(s.night_orders,0) AS night_orders,COALESCE(s.night_gmv,0) AS night_gmv,
       COALESCE(s.night_cm,0) AS night_cm,COALESCE(s.night_cm_refund,0) AS night_cm_refund,
       COALESCE(s.night_realized_fixed,0) AS night_realized_fixed,
       COALESCE(s.day_orders,0) AS day_orders,COALESCE(s.day_cm,0) AS day_cm,COALESCE(s.pre_day_orders,0) AS pre_day_orders
FROM raw_assignment a JOIN raw_customers c USING(customer_id) LEFT JOIN sums s USING(customer_id)
ORDER BY a.customer_id;
