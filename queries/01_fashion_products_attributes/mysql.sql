-- Retrieve all products in the "fashion" category
-- along with their attributes, such as size, color, and material.

SELECT products.product_id, p_v.variant_id, products.name, categories.category_name, p_v.size, p_v.color
FROM ecommerce.products as products
JOIN ecommerce.categories as categories on products.category_id = categories.category_id
JOIN ecommerce.product_variants as p_v on products.product_id = p_v.product_id
WHERE categories.category_name = 'Fashion'
ORDER BY products.product_id, p_v.variant_id;