# quadratic_sos software sources

Start with `../userManual.pdf` for installation, input conventions, API contracts and reproduction instructions.

Run the supplied non-interactive example without installation:

```bash
python drivers/check_examples.py
```

Install the package and test tools from this directory:

```bash
python -m pip install ".[test]"
python scripts/run_all_checks.py
```

For full validation, figures and notebooks install `.[repro]` and use
`python scripts/run_all_checks.py --full --benchmarks --notebook`.
Generated files go to `results/`; supplied references in `data/` remain unchanged.

### Exact inputs and independent validation

Solver and certificate entry points reject non-integral coordinates rather than rounding them.
An independently implemented integer reference audit is included in the full validation path.
It uses no production arithmetic, row search, Peters criterion or Pythagoras table.
Run `python scripts/independent_audit.py` from `Src/` to reproduce its bounded checks.
The notebook now demonstrates both integer-certificate validation and this independent audit.
