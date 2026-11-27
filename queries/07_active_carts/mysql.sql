-- Retrieve information about all active carts:
-- the device last used (for example, laptop or tablet),
-- the number of items in the cart,
-- and the cart's total amount.

SELECT carts.cart_id as id,
       carts.last_device as device,
       COALESCE(SUM(cart_item.quantity),0) as n_items,
       COALESCE(SUM(products.base_price * cart_item.quantity),0) as total_amount_pre_tax
    FROM ecommerce.carts as carts
    LEFT JOIN ecommerce.cart_items as cart_item on carts.cart_id = cart_item.cart_id
    LEFT JOIN ecommerce.product_variants as pv on cart_item.variant_id = pv.variant_id
    LEFT JOIN ecommerce.products as products on pv.product_id = products.product_id
WHERE carts.status = 'active'
GROUP BY carts.cart_id;