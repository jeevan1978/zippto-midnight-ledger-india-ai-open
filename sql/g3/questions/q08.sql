WITH buyers AS (SELECT customer_id,COUNT(*) AS n FROM clean_orders WHERE since_launch AND hour_band='night' GROUP BY customer_id)
SELECT COUNT(*) AS night_buyers,COUNT(*) FILTER (WHERE n>=2) AS repeat_buyers,
       100.0*COUNT(*) FILTER (WHERE n>=2)/NULLIF(COUNT(*),0) AS repeat_pct FROM buyers;
