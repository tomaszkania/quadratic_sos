# Exact sums of squares in real quadratic rings

For squarefree `D >= 2` a pair `(a, b)` denotes `a + b*omega`. Here `omega` is
`(1 + sqrt(D))/2` if `D = 1 mod 4`, and `sqrt(D)` otherwise. The core uses
only the Python standard library (3.10 or later).

## Try a verified example

From this directory the command `python drivers/check_examples.py` reproduces
the model output using local sources, with no installation. For use as a library,
run `python -m pip install .` and try

```python
from quadratic_sos import RealQuadraticOrder, decomposition, exact_length, verify_decomposition

order = RealQuadraticOrder(10)
alpha = (18, 2)
roots = decomposition(order, alpha, method="stream")
assert roots is not None and len(roots) == 5
assert verify_decomposition(order, alpha, roots)
assert exact_length(order, (4, 1)) is None
```

The two solver functions return `None` for non-representable elements and
raise `ValueError` on zero. Substitution checks the identity. To check a claimed
minimum separately, compare the number of roots with `exact_length`.

## Choose a search method

The default `method="hash"` stores pair sums. For larger sets of squares,
`method="stream"` uses linear space and may incur extra work during five-root
recovery. The command-line interface accepts the same choice.

```bash
python -m quadratic_sos decompose --D 17 --alpha 1095,0 --method stream
python -m quadratic_sos length --D 10 --alpha 18,2
```

## Validation and measurements

```bash
python -m pip install ".[test]"
python scripts/run_all_checks.py
python scripts/independent_audit.py
python scripts/compare_methods.py
```

The audit uses independent integer arithmetic and successive sumsets for
both methods with balancing on and off. The comparison records elapsed
times and separate peak Python allocations for twelve inputs of known
length. For full validation, figures and notebooks, install `.[repro]` and
run `python scripts/run_all_checks.py --full --benchmarks --notebook`.
Generated files go to `results/`. Supplied references in `data/` remain unchanged.

After a full benchmark run, compare the exact results with the reference data using `python scripts/check_results.py`. If you have also run the PARI/GP comparison, use `python scripts/check_results.py --pari`. Version 1.3.1 retains the original 1.3.0 measurements and checks deterministic results separately from timing and allocation data.
