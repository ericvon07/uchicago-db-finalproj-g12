SELECT
    users.name as buyer,
    p.payment_method,
    products.name,
    pv.size,
    pv.color,
    o_items.unit_price as price,
    o_items.quantity,
    shipping_opt.name as shipping_method,
    o.order_id,
    p.status as payment_status,
    o.status as order_status
FROM ecommerce.orders as o
JOIN ecommerce.users as users on o.user_id = users.user_id
JOIN ecommerce.order_items as o_items on o.order_id = o_items.order_id
JOIN ecommerce.payments as p on o.order_id = p.order_id
JOIN ecommerce.shipments as shipping on o.order_id = shipping.order_id
JOIN ecommerce.shipping_options as shipping_opt on shipping.shipping_option_id = shipping_opt.shipping_option_id
JOIN ecommerce.product_variants as pv on o_items.variant_id = pv.variant_id
JOIN ecommerce.products as products on pv.product_id = products.product_id
WHERE (users.name = "Sarah") AND (p.status != "declined")
ORDER BY o.order_id;
