-- Calculate the average number of days between Sarah's purchases.

SELECT name, ROUND(AVG(days_since_previous),0)
FROM (
    SELECT users.name, DATE(orders.order_date) as order_date,
           DATEDIFF(orders.order_date, LAG(orders.order_date) OVER (PARTITION BY users.user_id ORDER BY orders.order_date)) AS days_since_previous
    FROM ecommerce.orders as orders
    JOIN ecommerce.users as users on orders.user_id = users.user_id
    WHERE users.name = 'Sarah'
    ORDER BY users.user_id) as orders_window
GROUP BY name;

