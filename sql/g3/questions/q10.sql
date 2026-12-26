SELECT COUNT(*) FILTER (WHERE NOT is_survivor) AS duplicate_rows_removed FROM event_lineage;
