#!/usr/bin/env bash
# Runs one Part 2 task. From the repo root:  bash queries/run.sh 03   (or: make run T=03)
# If the task folder has an app.py, runs it (it combines the stores). Otherwise runs each query file.
set -e
task=$(ls -d queries/"$1"_*/ 2>/dev/null | head -n 1)
[ -n "$task" ] || { echo "task '$1' not found in queries/"; exit 1; }
echo "== $task"

dc() { docker compose -f setup/docker-compose.yml "$@"; }
py() { PYTHONPATH=. .venv/bin/python "$@"; }   # PYTHONPATH=. lets the code import pipeline.connections

if [ -f "$task/app.py" ]; then
  py "$task/app.py"
  exit
fi
for file in "$task"*; do
  case "$file" in
    *.sql)    dc exec -T -e MYSQL_PWD=root mysql mysql -uroot --table ecommerce < "$file" ;;
    *.cypher) dc exec -T neo4j cypher-shell -u neo4j -p password123 --format plain < "$file" ;;
    *.js)     dc exec -T mongo mongosh ecommerce --quiet < "$file" | sed -E 's/^(ecommerce> )+//; s/^(\| )+//' ;;
    *.py)     py "$file" ;;
  esac
done
