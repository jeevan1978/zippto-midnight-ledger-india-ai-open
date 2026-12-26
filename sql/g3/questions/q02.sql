SELECT city,SUM(net_gmv) AS net_gmv_inr,DENSE_RANK() OVER (ORDER BY SUM(net_gmv) DESC) AS city_rank
FROM clean_orders WHERE since_launch GROUP BY city ORDER BY city_rank,city;
