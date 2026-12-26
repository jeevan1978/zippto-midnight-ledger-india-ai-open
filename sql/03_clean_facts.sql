CREATE TABLE delivered_base AS
SELECT * FROM canonical_events WHERE NOT is_test AND status='DELIVERED';

CREATE TABLE refund_events AS
SELECT f.order_id AS refund_event_id, parent_refund_id(f.order_id) AS order_id,
       f.raw_row_id AS refund_raw_row_id, f.placed_ist AS refund_occurred_ist,
       d.placed_ist AS parent_placed_ist, d.city, d.store_id, d.customer_id,
       -f.gmv AS refunded_gmv, d.gmv AS parent_gross_gmv
FROM canonical_events f JOIN delivered_base d
ON parent_refund_id(f.order_id)=d.order_id
WHERE NOT f.is_test AND f.status='REFUNDED';

CREATE TABLE clean_orders AS
SELECT d.order_id, d.raw_row_id, d.customer_id,d.store_id,d.rider_id,d.city,d.placed_ist,
       CAST(d.placed_ist AS DATE) AS placed_date_ist, CAST(hour(d.placed_ist) AS INTEGER) AS placed_hour_ist,
       order_band(d.placed_ist) AS hour_band,
       d.placed_ist>=TIMESTAMP '2026-09-28 00:00:00' AS since_launch,
       CAST(floor(date_diff('day',DATE '2026-09-28',CAST(d.placed_ist AS DATE))/7.0)+1 AS INTEGER) AS launch_week,
       d.gmv AS gross_gmv, d.discount,d.delivery_fee,d.promo_code,d.promised_minutes,d.delivered_minutes,
       d.delivered_minutes<=d.promised_minutes AS on_time,
       COALESCE(f.refunded_gmv,CAST(0 AS DECIMAL(16,2))) AS refunded_gmv,
       d.gmv-COALESCE(f.refunded_gmv,CAST(0 AS DECIMAL(16,2))) AS net_gmv,
       a.experiment_group
FROM delivered_base d
LEFT JOIN refund_events f USING(order_id)
JOIN raw_assignment a ON d.customer_id=a.customer_id;

