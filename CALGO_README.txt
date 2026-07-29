quadratic_sos 1.1.0
===================

Purpose
-------
Exact integral sum-of-squares lengths, minimal decompositions, and Pythagoras
certificates in maximal real quadratic orders.

Requirements
------------
CPython 3.10--3.13. The core package has no third-party runtime dependency.
A universal wheel is supplied in dist/.

Offline core installation and certificate example
-------------------------------------------------
python -m pip install --no-index dist/*.whl
quadratic-sos decompose --D 10 --alpha 18,2 --compact

Source-tree smoke test
----------------------
Install the reproducibility requirements, then run:
python -m pip install --no-build-isolation -e .[repro]
python scripts/run_all_checks.py

Full reproduction
-----------------
python scripts/run_all_checks.py --full --with-notebook

The command-line example prints JSON containing a minimal decomposition and an
independent certificate flag. The full workflow ends with OK.
