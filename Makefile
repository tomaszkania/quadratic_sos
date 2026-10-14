PYTHON ?= python3
.PHONY: examples test validate reproduce documents software
examples:
	$(PYTHON) Src/drivers/check_examples.py
test:
	$(PYTHON) Src/scripts/run_all_checks.py
validate:
	$(PYTHON) Src/scripts/run_all_checks.py --full
reproduce:
	$(PYTHON) Src/scripts/run_all_checks.py --full --benchmarks --notebook
	$(PYTHON) tools/synchronise_article.py
documents:
	$(PYTHON) tools/build_documents.py
software:
	$(PYTHON) tools/build_software.py
