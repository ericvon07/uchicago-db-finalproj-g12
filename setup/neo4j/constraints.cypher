// No CREATE TABLE exists for Neo4j, nodes and relationships are born when created.
// Only constraints are pre-declared.

MATCH (n) DETACH DELETE n;
CREATE CONSTRAINT user_id IF NOT EXISTS FOR (u:User) REQUIRE u.user_id IS UNIQUE;
CREATE CONSTRAINT product_id IF NOT EXISTS FOR (p:Product) REQUIRE p.product_id IS UNIQUE;
CREATE CONSTRAINT category_id IF NOT EXISTS FOR (c:Category) REQUIRE c.category_id IS UNIQUE;
SHOW CONSTRAINTS YIELD name, labelsOrTypes, properties;