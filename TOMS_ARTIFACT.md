# TOMS Algorithm-paper software component

Package: **quadratic_sos 1.1.0**  
Purpose: exact integral sum-of-squares lengths, minimal decompositions and
Pythagoras certificates in maximal real quadratic orders.

The article PDF and software component are supplied as separate submission files. The
software ZIP produced by `scripts/make_submission_archive.py` contains exactly one
top-level directory, the source package, a universal wheel, tests, examples,
reproduction drivers, deterministic validation summaries, documentation, an executed
notebook, licence and citation metadata, and per-file SHA-256 checksums.

## Offline core check

```bash
python -m pip install --no-index dist/*.whl
quadratic-sos decompose --D 10 --alpha 18,2 --compact
```

The JSON result contains a minimal root tuple and `"certified": true`.

## Referee workflow

```bash
python -m pip install --no-build-isolation -e .[repro]
python scripts/run_all_checks.py
```

The complete validation and notebook path is:

```bash
python scripts/run_all_checks.py --full --with-notebook
```

## Independent validation supplied

The full bounded corpus covers all 61 squarefree fields through `D = 101` and records:

- 3,900 production-versus-independent exact-length comparisons;
- 1,866 minimal decompositions verified by direct substitution and minimality checks;
- 61 theorem-backed Pythagoras certificates;
- zero discrepancies.

The machine-readable summary is `data/sos_validation_summary.json`.

## Portability

The core package has no runtime dependency outside the Python standard library and
uses arbitrary-precision integers. Python 3.10--3.13 is supported. CI is configured
for Linux, macOS and Windows. Optional reproduction dependencies are confined to
pytest, Matplotlib, Jupyter and nbconvert. See `docs/PORTABILITY.md`.

Timing values depend on hardware and interpreter state. All mathematical certificates,
length distributions and validation totals are deterministic.
