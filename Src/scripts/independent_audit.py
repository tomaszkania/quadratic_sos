#!/usr/bin/env python3
"""Run the independent integer-reference audit without installing the package."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'tests')]
import reference_oracle as ref
PACKAGE_NAME = 'quadratic_sos'

def run() -> dict[str, object]:
    """Audit bounded inputs with independent arithmetic and enumeration.

    Returns
    -------
    dict[str, object]
        Deterministic coverage totals; raises AssertionError on a discrepancy.
    """
    from quadratic_sos import RealQuadraticOrder, exact_length, decomposition
    from quadratic_sos.enumeration import relevant_squares
    if not __debug__:
        raise RuntimeError("Run this validation script without Python -O.")
    counts = {'package': PACKAGE_NAME, 'fields': 0, 'targets': 0, 'searches': 0, 'decisions': 0, 'certificates': 0, 'bounded_comparisons': 0, 'discrepancies': 0}
    for D in range(2, 42):
        if any((D % (p * p) == 0 for p in range(2, D + 1))):
            continue
        order = RealQuadraticOrder(D)
        counts['fields'] += 1
        alphas = ref.targets(D, 16)
        counts['targets'] += len(alphas)
        for alpha in alphas:
            expected_values = ref.weighted_values(D, (1, 0), alpha)
            assert set(relevant_squares(order, alpha)) == {(0, 0), *expected_values}, (D, alpha)
            counts['searches'] += 1
            expected = ref.length(D, alpha)
            for method in ("hash", "stream"):
                for balance in (False, True):
                    actual = exact_length(order, alpha, method=method, balance=balance)
                    assert actual == expected, (D, alpha, method, balance)
                    counts["decisions"] += 1
                    roots = decomposition(order, alpha, method=method, balance=balance)
                    if expected is None:
                        assert roots is None
                    else:
                        assert roots is not None and len(roots) == expected
                        assert ref.verify(D, [(1, 0)] * len(roots), alpha, roots)
                        counts["certificates"] += 1
    return counts

def main() -> None:
    """Write a deterministic JSON audit summary.

    Returns
    -------
    None
        The summary is printed and optionally written to disk.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    summary = run()
    text = json.dumps(summary, indent=2, sort_keys=True) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    print(text, end='')
if __name__ == '__main__':
    main()
