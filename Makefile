.PHONY: install test reproduce validate smoke paper submission clean

PAPER = integral_sos_real_quadratic

install:
	python -m pip install -e .[repro]

test:
	python -m pytest -q

reproduce:
	python scripts/reproduce_tables.py

validate:
	python scripts/validation_sweep.py --max-D 41 --trace-bound 24

smoke:
	python scripts/run_all_checks.py

paper:
	cd paper && pdflatex -interaction=nonstopmode -halt-on-error $(PAPER).tex
	cd paper && bibtex.original $(PAPER)
	cd paper && pdflatex -interaction=nonstopmode -halt-on-error $(PAPER).tex
	cd paper && pdflatex -interaction=nonstopmode -halt-on-error $(PAPER).tex
	cd paper && pdflatex -interaction=nonstopmode -halt-on-error $(PAPER).tex

submission:
	python scripts/make_submission_archive.py

clean:
	find . -name '__pycache__' -type d -prune -exec rm -rf {} +
	find . -name '*.pyc' -delete
	rm -rf .pytest_cache src/*.egg-info build dist data/smoke
	rm -f paper/*.aux paper/*.log paper/*.out paper/*.toc paper/*.bbl paper/*.blg paper/*.fdb_latexmk paper/*.fls
