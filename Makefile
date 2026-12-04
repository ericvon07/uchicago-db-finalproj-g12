# Project commands. Run `make` (or `make help`) to list them.
# Every recipe line below starts with a TAB, not spaces.

# Note for grading: Coding agents were used to help setup the Makefile and make bash commands.

COMPOSE := docker compose -f setup/docker-compose.yml
PYTHON  := .venv/bin/python

# These names are commands, not files to build.
.PHONY: help install up down ps wipe schema small check typecheck run

help:            ## List the commands
	@awk -F ':.*## ' '/^[a-z]+:.*## / {printf "  %-10s %s\n", $$1, $$2}' Makefile

install:         ## Create .venv and install the Python packages
	python3 -m venv .venv
	.venv/bin/pip install -r requirements.txt

up:              ## Start the databases and wait until they are ready
	$(COMPOSE) up -d --wait

down:            ## Stop the databases (data is kept)
	$(COMPOSE) down

ps:              ## Show the database containers
	$(COMPOSE) ps

wipe:            ## Stop the databases and delete all their data
	$(COMPOSE) down -v

schema: up       ## Create the empty structure (drops existing data)
	bash setup/schema.sh

small: schema    ## Generate, load, and sync the small dataset
	$(PYTHON) -m datagen.small.generate
	$(PYTHON) -m pipeline.load small
	$(PYTHON) -m pipeline.sync

check:           ## Count what each database holds
	$(PYTHON) -m pipeline.check

typecheck:       ## Run mypy on the Python code
	.venv/bin/mypy --strict datagen pipeline setup/mongo

run:             ## Run one Part 2 task: make run T=03
	bash queries/run.sh $(T)



.PHONY: generate-big big validate

generate-big:
	.venv/bin/python -m datagen.big.generate

big: generate-big schema
	.venv/bin/python -m pipeline.load big
	.venv/bin/python -m pipeline.sync

validate:
	.venv/bin/python -m datagen.big.validate

.PHONY: bench optimize unoptimize

bench:           ## Time the 13 tasks before and after the optimizations, and save the plans
	$(PYTHON) -m bench.run

optimize:        ## Create the indexes in bench/optimizations.py
	$(PYTHON) -m bench.optimizations apply

unoptimize:      ## Drop the indexes in bench/optimizations.py
	$(PYTHON) -m bench.optimizations drop
