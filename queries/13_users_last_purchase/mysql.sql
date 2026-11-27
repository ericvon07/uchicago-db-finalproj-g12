-- For each user, compute the number of days since their last
-- purchase and their total number of orders.

SELECT users.user_id, users.name, COUNT(DISTINCT orders.order_id) as n_orders, DATEDIFF(CURDATE(),MAX(orders.order_date)) as days_since_last_order
    FROM ecommerce.users as users
    LEFT JOIN ecommerce.orders as orders on users.user_id = orders.user_id
    GROUP BY users.user_id;
