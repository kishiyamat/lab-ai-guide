UV ?= uv
PYTHON_VERSION ?= 3.12
VENV ?= .venv
PYTHON ?= $(VENV)/bin/python

.PHONY: help venv lock sync sync-all sync-nlp clean check-headers test test-skills

help:
	@echo "Targets:"
	@echo "  make venv        - Create .venv with uv (Python $(PYTHON_VERSION))"
	@echo "  make sync        - Sync deps into .venv (creates/updates uv.lock)"
	@echo "  make sync-all    - Sync with all extras"
	@echo "  make sync-nlp    - Sync with NLP extras (chapter 7)"
	@echo "  make lock        - Update uv.lock without installing"
	@echo "  make clean       - Remove .venv, .uv cache dir, uv.lock"
	@echo "  make check-headers - Run markdown heading checks for docs/chapters"
	@echo "  make test        - Run tests with pytest (repo-wide)"
	@echo "  make test-skills - Alias for 'make test'"

venv:
	@if [ -d "$(VENV)" ]; then \
		echo "$(VENV) already exists; skipping venv creation (use 'make clean' to recreate)."; \
	else \
		$(UV) venv $(VENV) --python $(PYTHON_VERSION); \
	fi

lock:
	$(UV) lock

sync: venv
	$(UV) sync --no-install-project

sync-all: venv
	$(UV) sync --all-extras --no-install-project

sync-nlp: venv
	$(UV) sync --extra nlp --no-install-project

clean:
	rm -rf $(VENV) .uv uv.lock

check-headers: sync
	$(PYTHON) .github/skills/article-proofreading/scripts/check_markdown_headers.py --mode chapter docs/chapters

test: test-skills

test-skills: sync
	$(PYTHON) -m pytest
