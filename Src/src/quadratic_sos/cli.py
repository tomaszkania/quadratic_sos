"""JSON command-line interface for :mod:`quadratic_sos`."""

from __future__ import annotations

import argparse
import json
from typing import Any, Sequence

from .length import decomposition, exact_length, verify_decomposition
from .pythagoras import pythagoras_certificate
from .ring import Pair, RealQuadraticOrder


def _parse_pair(value: str) -> Pair:
    """Parse a coefficient pair written as ``a,b``."""
    parts = value.split(",")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError("Expected a coefficient pair of the form a,b")
    try:
        return (int(parts[0].strip()), int(parts[1].strip()))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Both pair coordinates must be integers") from exc


def _emit(payload: dict[str, Any], compact: bool) -> None:
    """Write a deterministic JSON object to standard output."""
    if compact:
        print(json.dumps(payload, sort_keys=True, separators=(",", ": ")))
    else:
        print(json.dumps(payload, sort_keys=True, indent=2))


def _build_parser() -> argparse.ArgumentParser:
    """Create the command-line parser."""
    parser = argparse.ArgumentParser(
        prog="quadratic-sos",
        description="Exact integral sum-of-squares lengths in maximal real quadratic orders.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    length_parser = subparsers.add_parser("length", help="Compute the exact integral length.")
    length_parser.add_argument("--D", type=int, required=True)
    length_parser.add_argument("--alpha", type=_parse_pair, required=True)
    length_parser.add_argument("--no-balance", action="store_true")
    length_parser.add_argument("--compact", action="store_true")

    decompose_parser = subparsers.add_parser("decompose", help="Return a minimal decomposition.")
    decompose_parser.add_argument("--D", type=int, required=True)
    decompose_parser.add_argument("--alpha", type=_parse_pair, required=True)
    decompose_parser.add_argument("--no-balance", action="store_true")
    decompose_parser.add_argument("--compact", action="store_true")

    for subparser in (length_parser, decompose_parser):
        subparser.add_argument(
            "--method",
            choices=("hash", "stream"),
            default="hash",
            help="Store pair sums (hash) or search in linear space (stream).",
        )

    pythagoras_parser = subparsers.add_parser(
        "pythagoras", help="Return the Pythagoras number and a verified witness."
    )
    pythagoras_parser.add_argument("--D", type=int, required=True)
    pythagoras_parser.add_argument("--compact", action="store_true")
    return parser


def _run(args: argparse.Namespace) -> int:
    """Run the command-line interface and return a process status code."""
    order = RealQuadraticOrder(args.D)

    if args.command == "length":
        value = exact_length(order, args.alpha, balance=not args.no_balance, method=args.method)
        _emit(
            {
                "D": args.D,
                "target": list(args.alpha),
                "length": value,
                "represented": value is not None,
            },
            args.compact,
        )
        return 0

    if args.command == "decompose":
        roots = decomposition(order, args.alpha, balance=not args.no_balance, method=args.method)
        certified = roots is not None and verify_decomposition(order, args.alpha, roots)
        _emit(
            {
                "D": args.D,
                "target": list(args.alpha),
                "length": None if roots is None else len(roots),
                "represented": roots is not None,
                "certified": certified,
                "roots": None if roots is None else [list(root) for root in roots],
            },
            args.compact,
        )
        return 0

    if args.command == "pythagoras":
        certificate = pythagoras_certificate(order)
        _emit(
            {
                "D": args.D,
                "number": certificate.number,
                "element": list(certificate.element),
                "computed_length": certificate.computed_length,
                "verified": certificate.verified,
            },
            args.compact,
        )
        return 0

    raise RuntimeError("Unreachable command dispatch")


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI with concise diagnostics for invalid integral inputs.

    Parameters
    ----------
    argv : sequence[str] or None, optional
        Arguments excluding the executable name.

    Returns
    -------
    int
        Zero on a completed mathematical computation. Invalid arguments are
        reported by argparse with exit status two and no Python traceback.
    """
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        return _run(args)
    except (TypeError, ValueError) as exc:
        parser.error(str(exc))
    return 2  # parser.error raises SystemExit; retained for type checkers.


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
