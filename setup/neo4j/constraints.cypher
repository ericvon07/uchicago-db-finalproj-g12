// No CREATE TABLE exists for Neo4j, nodes and relationships are born when created.
// Only constraints are pre-declared.

// Empty the graph in batches: deleting a full-size graph in one transaction
// runs out of transaction memory. Relationships first, then nodes.
MATCH ()-[r]->() CALL { WITH r DELETE r } IN TRANSACTIONS OF 20000 ROWS;
MATCH (n) CALL { WITH n DELETE n } IN TRANSACTIONS OF 20000 ROWS;
CREATE CONSTRAINT user_id IF NOT EXISTS FOR (u:User) REQUIRE u.user_id IS UNIQUE;
CREATE CONSTRAINT product_id IF NOT EXISTS FOR (p:Product) REQUIRE p.product_id IS UNIQUE;
CREATE CONSTRAINT category_id IF NOT EXISTS FOR (c:Category) REQUIRE c.category_id IS UNIQUE;
SHOW CONSTRAINTS YIELD name, labelsOrTypes, properties;