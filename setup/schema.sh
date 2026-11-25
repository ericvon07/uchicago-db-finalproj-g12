#!/usr/bin/env bash
# Creates the empty structure of the 4 databases. Drops whatever exists first.
# Run from the repo root, with the databases up:  bash setup/schema.sh
set -e
dc() { docker compose -f setup/docker-compose.yml "$@"; }

echo "== mysql";  dc exec -T -e MYSQL_PWD=root mysql mysql -uroot < setup/mysql/schema.sql && echo "ok"
echo "== mongo";  .venv/bin/python setup/mongo/init.py
echo "== redis";  dc exec -T redis redis-cli FLUSHALL
echo "== neo4j";  dc exec -T neo4j cypher-shell -u neo4j -p password123 < setup/neo4j/constraints.cypher