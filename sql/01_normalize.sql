-- Canonicalize before deduplication; the immutable raw table retains provenance.
CREATE TABLE city_map(raw_city VARCHAR PRIMARY KEY, canonical_city VARCHAR NOT NULL);
INSERT INTO city_map VALUES
    ('Bengaluru','Bengaluru'), ('Bangalore','Bengaluru'), ('BLR','Bengaluru'), ('bengaluru ','Bengaluru'),
    ('Mumbai','Mumbai'), ('Bombay','Mumbai'), ('mumbai','Mumbai'),
    ('Gurugram','Gurugram'), ('Gurgaon','Gurugram'), ('gurugram','Gurugram'),
    ('Hyderabad','Hyderabad'), ('Hyd','Hyderabad'), ('hyderabad ','Hyderabad');

CREATE MACRO placement_ist(raw_timestamp, source) AS
CASE
    WHEN source = 'legacy_pos' AND regexp_full_match(raw_timestamp, '[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z')
        THEN try_strptime(raw_timestamp, '%Y-%m-%dT%H:%M:%SZ') + INTERVAL '5 hours 30 minutes'
    WHEN source = 'app' AND regexp_full_match(raw_timestamp, '[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}')
        THEN try_strptime(raw_timestamp, '%Y-%m-%d %H:%M:%S')
    ELSE NULL
END;

CREATE MACRO order_band(ts) AS CASE WHEN ts IS NULL THEN NULL WHEN hour(ts) < 4 THEN 'night' ELSE 'day' END;
CREATE MACRO parent_refund_id(event_id) AS
    CASE WHEN ends_with(event_id,'-R') THEN left(event_id,length(event_id)-2) ELSE NULL END;

CREATE TABLE normalized_events AS
SELECT r.raw_row_id, r.order_id, r.customer_id, r.store_id, r.rider_id,
       m.canonical_city AS city, placement_ist(r.created_at,r.source_system) AS placed_ist,
       r.status,r.gmv,r.discount,r.delivery_fee,r.promo_code,r.promised_minutes,r.delivered_minutes,r.is_test
FROM raw_orders r LEFT JOIN city_map m ON r.city=m.raw_city;
