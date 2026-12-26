-- Static assigned-city accounting only; not measured policy change. Compare last two weeks.
WITH user_share AS (
 SELECT c.city,COUNT(*) FILTER(WHERE a.experiment_group='control')::DOUBLE/COUNT(*) AS control_share
 FROM raw_assignment a JOIN raw_customers c USING(customer_id) GROUP BY c.city
), paid AS (
 SELECT city,COUNT(*) AS orders,SUM(variable_cm) AS variable_cm
 FROM economics WHERE since_launch AND hour_band='night' AND launch_week IN (7,8) AND experiment_group='control' GROUP BY city
), fixed AS (
 SELECT city,SUM(night_store_cost) AS fixed_cost FROM store_nights WHERE launch_week IN (7,8) GROUP BY city
)
SELECT f.city,p.orders,p.variable_cm,u.control_share,f.fixed_cost*u.control_share AS standardized_control_fixed,
       (p.variable_cm-f.fixed_cost*u.control_share)/NULLIF(p.orders,0) AS standardized_control_cm_per_order
FROM fixed f JOIN user_share u USING(city) LEFT JOIN paid p USING(city) ORDER BY f.city;
