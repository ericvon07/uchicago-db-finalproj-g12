-- Calculate the percentage of carts created in the past 30 days
-- that never converted to an order.

SELECT ROUND(SUM(carts.status <> 'converted') / COUNT(carts.cart_id) * 100, 2) as not_converted_pct
    FROM ecommerce.carts as carts
    WHERE DATEDIFF(CURDATE(),carts.created_at) <= 30;