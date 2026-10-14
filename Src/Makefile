PYTHON ?= python3
OUTPUT ?= results
.PHONY: examples test validate benchmark notebook all
examples:
	$(PYTHON) drivers/check_examples.py --output $(OUTPUT)/example_output.json
test:
	$(PYTHON) scripts/run_all_checks.py --output-dir $(OUTPUT)
validate:
	$(PYTHON) scripts/full_validation.py --output-dir $(OUTPUT)
benchmark:
	$(PYTHON) scripts/reproduce_tables.py --output-dir $(OUTPUT)
notebook:
	$(PYTHON) scripts/run_all_checks.py --notebook --output-dir $(OUTPUT)
all:
	$(PYTHON) scripts/run_all_checks.py --full --benchmarks --notebook --output-dir $(OUTPUT)
