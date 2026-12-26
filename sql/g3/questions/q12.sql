WITH person AS (
  SELECT a.customer_id,a.experiment_group,COUNT(o.order_id) AS n
  FROM raw_assignment a LEFT JOIN clean_orders o ON a.customer_id=o.customer_id AND o.since_launch AND o.hour_band='night'
  GROUP BY a.customer_id,a.experiment_group
), arms AS (
  SELECT experiment_group,COUNT(*) AS assigned_users,SUM(n) AS night_orders,AVG(n) AS orders_per_assigned_user
  FROM person GROUP BY experiment_group
), baseline AS (SELECT orders_per_assigned_user AS f FROM arms WHERE experiment_group='control')
SELECT experiment_group,assigned_users,night_orders,orders_per_assigned_user,
       100.0*(orders_per_assigned_user/NULLIF(f,0)-1) AS lift_vs_control_pct
FROM arms CROSS JOIN baseline ORDER BY experiment_group;
