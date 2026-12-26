SELECT COUNT(*) AS raw_utc_rows FROM raw_orders WHERE source_system='legacy_pos' AND ends_with(created_at,'Z');
