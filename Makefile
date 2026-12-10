.PHONY: install demo test site lint ci

install:
	python3 -m venv .venv
	.venv/bin/pip install -U pip
	.venv/bin/pip install -e ".[dev]"

demo:
	python -m crm_score_push demo --clean --commit-docs

test:
	pytest

lint:
	ruff check src tests scripts/build_site.py

site:
	python3 scripts/build_site.py

ci: lint test demo site
