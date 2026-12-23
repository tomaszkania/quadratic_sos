PYTHON ?= python3
OUTPUT ?= results
.PHONY: all examples test validate benchmark notebook pari check-results
all examples test validate benchmark notebook pari check-results:
	$(MAKE) -C Src $@ PYTHON="$(PYTHON)" OUTPUT="$(OUTPUT)"
