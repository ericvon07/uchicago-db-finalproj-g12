SELECT users.name, products.name as returned_product, returns.return_type, returns.status, returns.refund_amount, returns.restocking_fee
FROM ecommerce.returns as returns
JOIN ecommerce.order_items as order_items on returns.order_item_id = order_items.order_item_id
JOIN ecommerce.orders as orders on order_items.order_id = orders.order_id
JOIN ecommerce.users as users on orders.user_id = users.user_id
JOIN ecommerce.product_variants as product_variants on order_items.variant_id = product_variants.variant_id
JOIN ecommerce.products as products on product_variants.product_id = products.product_id
WHERE users.name = 'Sarah';
