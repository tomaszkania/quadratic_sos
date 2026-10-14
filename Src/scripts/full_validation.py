#!/usr/bin/env python3
"""Run the full independent exact-length validation corpus."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from quadratic_sos import (
    RealQuadraticOrder,
    decomposition,
    exact_length,
    pythagoras_certificate,
    verify_decomposition,
)
from quadratic_sos.experiments import brute_force_exact_length
from quadratic_sos.tables import enumerate_totally_positive


def _squarefree_fields(max_D: int) -> list[int]:
    """Return all squarefree nonsquare radicands up to ``max_D``."""
    fields: list[int] = []
    for D in range(2, max_D + 1):
        if math.isqrt(D) ** 2 == D:
            continue
        if all(D % (p * p) for p in range(2, math.isqrt(D) + 1)):
            fields.append(D)
    return fields


def main() -> None:
    """Execute the full deterministic corpus and write its JSON summary."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    fields = _squarefree_fields(101)
    elements_compared = 0
    decompositions_checked = 0
    pythagoras_witnesses = 0
    mismatches = 0

    for D in fields:
        order = RealQuadraticOrder(D)
        for alpha in enumerate_totally_positive(order, 32):
            specialised = exact_length(order, alpha)
            independent = brute_force_exact_length(order, alpha)
            elements_compared += 1
            if specialised != independent:
                mismatches += 1
                continue
            if specialised is not None:
                roots = decomposition(order, alpha)
                if roots is None or len(roots) != specialised or not verify_decomposition(order, alpha, roots):
                    mismatches += 1
                else:
                    decompositions_checked += 1

        certificate = pythagoras_certificate(order)
        pythagoras_witnesses += 1
        if not certificate.verified:
            mismatches += 1

    summary = {
        "fields": len(fields),
        "max_D": 101,
        "trace_bound": 32,
        "elements_compared": elements_compared,
        "decompositions_checked": decompositions_checked,
        "pythagoras_witnesses": pythagoras_witnesses,
        "mismatches": mismatches,
    }
    output = args.output_dir / "sos_validation_summary.json"
    output.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
