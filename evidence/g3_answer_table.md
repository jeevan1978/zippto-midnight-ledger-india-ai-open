# G3 — official answer table

All currency INR. Monetary answers displayed to 2 decimals; percentages to 2 decimals; frequencies to 6 decimals. Full-precision results and exact SQL in evidence/g3_answers.json. Each query runs after sql/g3/financial_model.sql on verified G2 DuckDB.

| ID | Question | Answer (executed) | Query | Check |
|---|---|---|---|---|
| Q01 | Delivered orders after cleaning (all 16 weeks) | delivered orders: 316,981 | [SQL](../sql/g3/questions/q01.sql) | PASS |
| Q02 | Net GMV by city since launch, ranked | city: Bengaluru; net gmv inr: 32,123,771.74; city rank: 1<br>city: Mumbai; net gmv inr: 29,164,027.49; city rank: 2<br>city: Gurugram; net gmv inr: 17,017,372.66; city rank: 3<br>city: Hyderabad; net gmv inr: 16,815,852.52; city rank: 4 | [SQL](../sql/g3/questions/q02.sql) | PASS |
| Q03 | Share of orders since launch that are night orders | night orders: 29,343; total orders: 173,726; night share pct: 16.89 | [SQL](../sql/g3/questions/q03.sql) | PASS |
| Q04 | Gross-GMV AOV by hour band since launch | hour band: day; orders: 144,383; gross gmv inr: 83,063,651.18; aov inr: 575.30<br>hour band: night; orders: 29,343; gross gmv inr: 13,940,154.26; aov inr: 475.08 | [SQL](../sql/g3/questions/q04.sql) | PASS |
| Q05 | On-time percentage by hour band since launch | hour band: day; orders: 144,383; on time orders: 96,136; on time pct: 66.58<br>hour band: night; orders: 29,343; on time orders: 23,566; on time pct: 80.31 | [SQL](../sql/g3/questions/q05.sql) | PASS |
| Q06 | Full contribution margin per order by hour band since launch, all eligible fixed costs | hour band: day; orders: 144,383; net revenue: 20,067,264.76; rider cost: 5,026,270.00; packaging cost: 1,010,681.00; fixed cost: 0.00; full cm: 14,030,313.76; cm per order: 97.17<br>hour band: night; orders: 29,343; net revenue: 3,336,581.57; rider cost: 1,701,894.00; packaging cost: 205,401.00; fixed cost: 2,060,800.00; full cm: -631,513.43; cm per order: -21.52 | [SQL](../sql/g3/questions/q06.sql) | PASS |
| Q07 | City with most negative contribution per night order | city: Hyderabad; orders: 5,061; full cm: -263,896.17; cm per order: -52.14 | [SQL](../sql/g3/questions/q07.sql) | PASS |
| Q08 | Night repeat rate among customers with at least one delivered night order | night buyers: 8,968; repeat buyers: 7,687; repeat pct: 85.72 | [SQL](../sql/g3/questions/q08.sql) | PASS |
| Q09 | Refunded GMV as percentage of gross GMV by hour band since launch | hour band: day; refunded gmv inr: 1,503,782.75; gross gmv inr: 83,063,651.18; refund rate pct: 1.81<br>hour band: night; refunded gmv inr: 378,998.28; gross gmv inr: 13,940,154.26; refund rate pct: 2.72 | [SQL](../sql/g3/questions/q09.sql) | PASS |
| Q10 | Duplicate order rows removed (raw-to-canonical) | duplicate rows removed: 3,702 | [SQL](../sql/g3/questions/q10.sql) | PASS |
| Q11 | Raw rows timestamped in UTC | raw utc rows: 102,224 | [SQL](../sql/g3/questions/q11.sql) | PASS |
| Q12 | Night orders per assigned user by arm since launch and lift versus control | experiment group: control; assigned users: 20,902; night orders: 13,589; orders per assigned user: 0.650129; lift vs control pct: 0.00<br>experiment group: free_delivery; assigned users: 21,098; night orders: 15,754; orders per assigned user: 0.746706; lift vs control pct: 14.85 | [SQL](../sql/g3/questions/q12.sql) | PASS |

## Exact queries

### Q01

~~~sql
SELECT COUNT(*) AS delivered_orders FROM clean_orders;
~~~

### Q02

~~~sql
SELECT city,SUM(net_gmv) AS net_gmv_inr,DENSE_RANK() OVER (ORDER BY SUM(net_gmv) DESC) AS city_rank
FROM clean_orders WHERE since_launch GROUP BY city ORDER BY city_rank,city;
~~~

### Q03

~~~sql
SELECT COUNT(*) FILTER (WHERE hour_band='night') AS night_orders,COUNT(*) AS total_orders,
       100.0*COUNT(*) FILTER (WHERE hour_band='night')/NULLIF(COUNT(*),0) AS night_share_pct
FROM clean_orders WHERE since_launch;
~~~

### Q04

~~~sql
SELECT hour_band,COUNT(*) AS orders,SUM(gross_gmv) AS gross_gmv_inr,AVG(gross_gmv) AS aov_inr
FROM clean_orders WHERE since_launch GROUP BY hour_band ORDER BY hour_band;
~~~

### Q05

~~~sql
SELECT hour_band,COUNT(*) AS orders,COUNT(*) FILTER (WHERE on_time) AS on_time_orders,
       100.0*COUNT(*) FILTER (WHERE on_time)/NULLIF(COUNT(*),0) AS on_time_pct
FROM clean_orders WHERE since_launch GROUP BY hour_band ORDER BY hour_band;
~~~

### Q06

~~~sql
SELECT hour_band,orders,net_revenue,rider_cost,packaging_cost,fixed_cost,full_cm,cm_per_order
FROM launch_rollup WHERE city='All' AND launch_week=0 ORDER BY hour_band;
~~~

### Q07

~~~sql
SELECT city,orders,full_cm,cm_per_order
FROM launch_rollup WHERE city<>'All' AND launch_week=0 AND hour_band='night'
AND cm_per_order IS NOT NULL ORDER BY cm_per_order,city LIMIT 1;
~~~

### Q08

~~~sql
WITH buyers AS (SELECT customer_id,COUNT(*) AS n FROM clean_orders WHERE since_launch AND hour_band='night' GROUP BY customer_id)
SELECT COUNT(*) AS night_buyers,COUNT(*) FILTER (WHERE n>=2) AS repeat_buyers,
       100.0*COUNT(*) FILTER (WHERE n>=2)/NULLIF(COUNT(*),0) AS repeat_pct FROM buyers;
~~~

### Q09

~~~sql
SELECT hour_band,SUM(refunded_gmv) AS refunded_gmv_inr,SUM(gross_gmv) AS gross_gmv_inr,
       100.0*SUM(refunded_gmv)/NULLIF(SUM(gross_gmv),0) AS refund_rate_pct
FROM clean_orders WHERE since_launch GROUP BY hour_band ORDER BY hour_band;
~~~

### Q10

~~~sql
SELECT COUNT(*) FILTER (WHERE NOT is_survivor) AS duplicate_rows_removed FROM event_lineage;
~~~

### Q11

~~~sql
SELECT COUNT(*) AS raw_utc_rows FROM raw_orders WHERE source_system='legacy_pos' AND ends_with(created_at,'Z');
~~~

### Q12

~~~sql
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
~~~

