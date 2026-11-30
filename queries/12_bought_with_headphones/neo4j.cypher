// Find the 3 products most frequently purchased in the same order
// as products in the "headphones" category.
// BOUGHT_TOGETHER {count} is built by pipeline/sync.py (cancelled orders excluded),
// stored once per pair, so the pattern ignores direction.
// Other headphones are excluded: the goal is products that complement headphones.

MATCH (:Category {name: "Headphones"})<-[:BELONGS_TO]-(:Product)
      -[bt:BOUGHT_TOGETHER]-(other:Product)-[:BELONGS_TO]->(c:Category)
WHERE c.name <> "Headphones"
RETURN other.product_id AS product_id,
       other.name AS product,
       c.name AS category,
       sum(bt.count) AS times_bought_together
ORDER BY times_bought_together DESC, product_id
LIMIT 3;
