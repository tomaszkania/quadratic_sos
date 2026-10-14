"""Run the supplied non-interactive examples and compare with model results.

Only the Python standard library and the local source package are required.
Run this file from any working directory; no installed package is needed.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from quadratic_sos import (
    RealQuadraticOrder, exact_length, decomposition,
    pythagoras_certificate, verify_decomposition,
)


def run_examples(inputs: dict[str, Any]) -> dict[str, Any]:
    """Execute length and Pythagoras examples and verify positive certificates.

    Parameters
    ----------
    inputs : dict
        JSON-compatible inputs supplied in data/model/example_input.json.

    Returns
    -------
    dict
        Deterministic mathematical results; timings are deliberately excluded.
    """
    records = []
    for case in inputs["lengths"]:
        order = RealQuadraticOrder(case["D"])
        alpha = tuple(case["target"])
        length = exact_length(order, alpha)
        roots = decomposition(order, alpha)
        valid = roots is not None and verify_decomposition(order, alpha, roots)
        if length is not None and (not valid or len(roots) != length):
            raise AssertionError("Invalid minimal decomposition")
        if length is None and roots is not None:
            raise AssertionError("Decision and construction disagree")
        records.append({"D": case["D"], "target": case["target"], "length": length,
                        "represented": roots is not None, "certificate_valid": valid})
    certificates = []
    for D in inputs["pythagoras_fields"]:
        certificate = pythagoras_certificate(RealQuadraticOrder(D))
        if not certificate.verified:
            raise AssertionError("Pythagoras certificate failed")
        certificates.append({"D": D, "number": certificate.number,
                             "element": list(certificate.element),
                             "computed_length": certificate.computed_length,
                             "verified": certificate.verified})
    return {"lengths": records, "pythagoras": certificates}


def main() -> int:
    """Run examples and fail on disagreement with the supplied model.

    Returns
    -------
    int
        Zero on success; an exception gives a nonzero process status.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "data/model/example_input.json")
    parser.add_argument("--model", type=Path, default=ROOT / "data/model/example_output.json")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    actual = run_examples(json.loads(args.input.read_text(encoding="utf-8")))
    expected = json.loads(args.model.read_text(encoding="utf-8"))
    if actual != expected:
        raise AssertionError("Example output does not match the supplied model")
    text = json.dumps(actual, sort_keys=True, indent=2) + "\n"
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
