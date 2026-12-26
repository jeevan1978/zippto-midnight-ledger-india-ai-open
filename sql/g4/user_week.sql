-- PRIVATE one eligible user × each of 8 complete postlaunch weeks.
WITH weekly AS (
 SELECT customer_id,launch_week,COUNT(*) AS orders,SUM(variable_cm) AS variable_cm
 FROM economics WHERE since_launch AND hour_band='night' GROUP BY customer_id,launch_week
)
SELECT a.customer_id,a.experiment_group,w.week,
       COALESCE(s.orders,0) AS night_orders,COALESCE(s.variable_cm,0) AS night_cm
FROM raw_assignment a CROSS JOIN range(1,9) w(week)
LEFT JOIN weekly s ON s.customer_id=a.customer_id AND s.launch_week=w.week
ORDER BY a.customer_id,w.week;
