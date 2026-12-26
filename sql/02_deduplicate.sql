-- Python asserts all same-ID canonical fields agree BEFORE running this file.
-- Raw order_id is the event ID: refund suffix is not stripped during dedup.
CREATE TABLE canonical_events AS
SELECT * FROM normalized_events
QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY raw_row_id)=1;

-- Row-level lineage is PRIVATE. The survivor is deterministic, even for mixed source copies.
CREATE TABLE event_lineage AS
SELECT r.raw_row_id,r.order_id,c.raw_row_id AS survivor_raw_row_id,
       r.raw_row_id=c.raw_row_id AS is_survivor,
       r.city AS raw_city,r.created_at AS raw_created_at,r.source_system,
       r.is_test,r.status
FROM raw_orders r JOIN canonical_events c USING(order_id);
