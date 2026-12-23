PYTHON ?= python3
OUTPUT ?= results
.PHONY: examples test validate benchmark notebook pari all check-results
examples:
	$(PYTHON) drivers/check_examples.py --output $(OUTPUT)/example_output.json
test:
	$(PYTHON) scripts/run_all_checks.py --output-dir $(OUTPUT)
validate:
	$(PYTHON) scripts/run_all_checks.py --full --output-dir $(OUTPUT)
benchmark:
	$(PYTHON) scripts/run_all_checks.py --benchmarks --output-dir $(OUTPUT)
pari:
	$(PYTHON) scripts/compare_pari.py --output-dir $(OUTPUT)
notebook:
	$(PYTHON) scripts/run_all_checks.py --notebook --output-dir $(OUTPUT)
all:
	$(PYTHON) scripts/run_all_checks.py --full --benchmarks --notebook --output-dir $(OUTPUT)
check-results:
	$(PYTHON) scripts/check_results.py --output-dir "$(OUTPUT)"
