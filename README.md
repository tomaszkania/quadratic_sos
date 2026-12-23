# quadratic_sos

Find the fewest integral squares whose sum is a given element of a real quadratic ring of integers. Recover the roots, check their sum and find an element attaining the ring's Pythagoras number. The core uses integer arithmetic and needs only Python 3.10 or later.

[User manual](userManual.pdf) · [Worked examples](Src/notebooks/paper_illustrations.ipynb) · [Time and memory measurements](Src/data/sos_method_comparison.json) · [Changelog](CHANGELOG.md)

## Try it locally

Run the model examples directly from the checkout, then install the package for use in Python or at the command line. The Python project lives in `Src/`. Run the remaining commands from there.

```bash
git clone https://github.com/tomaszkania/quadratic_sos.git
cd quadratic_sos/Src
python drivers/check_examples.py
python -m pip install .
```

## Why five squares?

In $\mathbb Z[\sqrt{10}]$, the element $18+2\sqrt{10}$ is a sum of five squares,

$$
18+2\sqrt{10}=(1+\sqrt{10})^2+1^2+1^2+1^2+2^2.
$$

Substitution verifies the identity. The length calculation also rules out every shorter decomposition.

```python
from quadratic_sos import (
    RealQuadraticOrder,
    decomposition,
    exact_length,
    pythagoras_certificate,
    verify_decomposition,
)

order = RealQuadraticOrder(10)
target = (18, 2)
roots = decomposition(order, target, method="stream")
assert roots is not None and verify_decomposition(order, target, roots)
assert len(roots) == exact_length(order, target) == 5
assert exact_length(order, (4, 1)) is None

certificate = pythagoras_certificate(order)
assert certificate.verified and certificate.number == 5
print(roots)
```

For squarefree $D\geq2$, a pair `(u, v)` means $u+v\omega$, with $\omega=(1+\sqrt D)/2$ for $D\equiv1\pmod{4}$ and $\omega=\sqrt D$ otherwise. For a non-zero element that cannot be written as a sum of squares, both `decomposition` and `exact_length` return `None`. Both raise `ValueError` on zero.

## Choose a method

| Option | How it works |
| --- | --- |
| `method="hash"` (default) | Stores pair sums for fast lookups. The table can grow quadratically in the number of admissible squares. |
| `method="stream"` | Generates ordered pair sums as needed. After balancing, storage grows linearly in the number of admissible squares, at the cost of extra work for some targets. |

Both methods compute the same minimum. Different root tuples can realise it. To request a decomposition as JSON, run

```bash
python -m quadratic_sos decompose --D 10 --alpha 18,2 --method stream
```

## Run the checks

Install `.[test]` and run `python scripts/run_all_checks.py` for the examples and regression suite. For independent validation, benchmarks and notebook execution, run

```bash
python -m pip install ".[repro]"
python scripts/run_all_checks.py --full --benchmarks --notebook
```

For the optional [PARI/GP comparison](GP/), install `.[repro,pari]` with a working PARI installation and append `--pari` to the last command. The `notebook` extra includes JupyterLab for interactive use. The notebook locates the local package automatically.

After a full benchmark run, compare the exact results with the reference data using `python scripts/check_results.py`. If you have also run the PARI/GP comparison, use `python scripts/check_results.py --pari`. Version 1.3.1 retains the original 1.3.0 measurements and checks deterministic results separately from timing and allocation data.

Generated files go to `Src/results/` and leave the [reference data](Src/data/) unchanged. The method comparison measures elapsed time and peak Python allocations in separate runs. Both depend on the environment.

For a fixed list of diagonal coefficients, see [quadratic_diagonal](https://github.com/tomaszkania/quadratic_diagonal).

MIT licence · Tomasz Kania
