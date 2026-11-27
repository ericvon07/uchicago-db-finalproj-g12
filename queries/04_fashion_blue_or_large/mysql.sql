-- Retrieve all products in the "fashion" category that
-- are available in blue or in size large.

SELECT DISTINCT products.product_id, products.name
    FROM ecommerce.product_variants as p_v
    JOIN ecommerce.products as products on p_v.product_id = products.product_id
    JOIN ecommerce.categories as categories on products.category_id = categories.category_id
    WHERE (categories.category_name = 'Fashion') AND (p_v.stock_quantity > 0) AND
          (p_v.size = 'L' OR p_v.color = 'Blue')
    ORDER BY product_id;