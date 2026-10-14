# quadratic_sos

Exact integral sum-of-squares lengths, minimal decompositions and Pythagoras witnesses over maximal real quadratic orders. The package combines Peters' criterion, exact row enumeration, finite sumsets and exact unit-square normalisation.

**Version 1.2.1.** [Source repository](https://github.com/tomaszkania/quadratic_sos) · [User manual](userManual.pdf) · [Article](paper/integral_sos_real_quadratic.pdf) · [Worked examples](Src/notebooks/paper_illustrations.ipynb)

The arithmetic core uses only the Python standard library and exact integers. It requires Python 3.10 or newer. Floating-point arithmetic is used only for measurements and plots, never to decide representability.

## Install and run

From this repository directory:

```bash
python -m pip install ./Src
python Src/drivers/check_examples.py
```

The non-interactive example driver also runs directly from an extracted software archive without installing the package. Its input and model output are supplied in `Src/data/model/`.

```python
from quadratic_sos import RealQuadraticOrder, decomposition, exact_length, verify_decomposition

order = RealQuadraticOrder(10)
alpha = (18, 2)
roots = decomposition(order, alpha)
assert roots is not None
assert exact_length(order, alpha) == len(roots) == 5
assert verify_decomposition(order, alpha, roots)
print(roots)
```

A pair `(a, b)` denotes `a + b*omega`, where `omega = (1 + sqrt(D))/2` for `D % 4 == 1`, and `omega = sqrt(D)` otherwise. Radicands must be squarefree integers greater than one. Consult the manual for zero, positivity and certificate contracts.

## Tests and full reproduction

```bash
python -m pip install "./Src[repro]"
python Src/scripts/run_all_checks.py
python Src/scripts/run_all_checks.py --full --benchmarks --notebook
```

Generated output is written to `Src/results/`; the supplied reference data in `Src/data/` are not overwritten by these commands. Each requested stage must succeed. Optional plotting and notebook stages require the explicitly installed extras.

The supplied full sweep covers all 61 squarefree fields through D = 101: 3,900 exact-length comparisons, 1,866 verified minimal decompositions and 61 checked Pythagoras witnesses, with zero discrepancies. The current regression suite contains 71 tests.

These are bounded checks, not substitutes for the proofs. The comparison algorithms' shared arithmetic and the additional independent rational-coordinate tests are described in the article and manual. The local recorded execution used CPython 3.13.5 on Linux x86_64. The CI matrix covers other interpreters and operating systems, but an unexecuted CI configuration is not presented as a test result.

## Repository and software component

```text
quadratic_sos/
  README.md, CITATION.cff, LICENSE, Makefile
  paper/                 article source, bibliography, figures, tables and PDF
  userManual.pdf         complete software documentation
  userManual/            manual LaTeX source
  Src/
    src/                 installable package
    tests/               regression tests
    drivers/             non-interactive example driver
    data/                model results and measured reference data
    scripts/             validation and reproduction programs
    notebooks/           executed worked examples
    examples/            small API example
    pyproject.toml, Makefile, run_tests.bat, LICENSE
  tools/                 document and software-archive builders
```

The article and software are separate submission files. Build the software component with:

```bash
python tools/build_software.py --output ../quadratic_sos-1.2.1-software.zip
```

The software ZIP has exactly three root entries: `userManual.pdf`, `userManual/`, and `Src/`. It does not include the article, repository metadata or generated build residue. Its SHA-256 checksum is written beside the ZIP. Do not submit a ZIP of the entire GitHub repository in place of this software component.

## Rebuild documentation

With a TeX distribution containing `acmart`, BibTeX and the packages used by the sources:

```bash
python tools/synchronise_article.py
python tools/build_documents.py
```

The first command updates article table fragments and reference data from the measured `Src/results/` run; run reproduction first. The second builds the article and manual. It accepts `--pdflatex` and `--bibtex` overrides. The manuscript retains `Algorithm XXXX:` until an algorithm number is assigned by the journal.

## Availability and citation

`CITATION.cff` identifies this software snapshot. No published article, arXiv identifier, DOI, CALGO number or pre-existing GitHub release is claimed. The related package is [quadratic_diagonal](https://github.com/tomaszkania/quadratic_diagonal).

MIT licence. Author: Tomasz Kania, Institute of Mathematics, Czech Academy of Sciences, and Institute of Mathematics, Jagiellonian University. Contact: tomasz.marcin.kania@gmail.com.

### Exact inputs and independent validation

Solver and certificate entry points reject non-integral coordinates rather than rounding them.
An independently implemented integer reference audit is included in the full validation path.
It uses no production arithmetic, row search, Peters criterion or Pythagoras table.
Run `python scripts/independent_audit.py` from `Src/` to reproduce its bounded checks.
The notebook demonstrates both integral-certificate validation and this independent audit.

The separate integer-reference audit checks all 628 totally positive targets of trace at most 16 over the 26 squarefree fields through D = 41. It performs 628 square-search comparisons, 1,256 balanced/unbalanced length comparisons and 340 certificate checks, with zero discrepancies. The interpretation of absence through five summands uses the known five-square bound, not the field-by-field Pythagoras classification.
