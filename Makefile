PYTHON ?= python3
OUTPUT ?= results
.PHONY: all examples test validate benchmark notebook pari
all examples test validate benchmark notebook pari:
	$(MAKE) -C Src $@ PYTHON="$(PYTHON)" OUTPUT="$(OUTPUT)"
