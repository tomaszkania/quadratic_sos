"""Reproduce the direct trace-lattice comparison using optional CyPari2.

This is a bounded experiment. PARI's qfminim uses floating-point arithmetic
internally. The GP code checks both coordinates exactly for each candidate,
and Python verifies the final witness for each flag on every positive case.
"""
from __future__ import annotations

import argparse
import csv
import json
import platform
import sys
from ast import literal_eval
from importlib.metadata import version
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from typing import Any, Callable, TypeVar

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from quadratic_sos import RealQuadraticOrder, __version__, exact_length, verify_decomposition

Pair = tuple[int, int]
Case = tuple[int, list[Pair], Pair]
T = TypeVar("T")


def cases() -> list[Case]:
    """Load the pre-existing examples independently of any timing result.

    Returns
    -------
    list of tuple
        Radicand, weights and target in the integral basis.
    """
    with (ROOT / "data/sos_exact_length_baseline.tsv").open(encoding="utf-8") as f:
        return [(int(r["D"]), [(1, 0)] * 5, literal_eval(r["alpha"]))
                for r in csv.DictReader(f, delimiter="\t")]


def measure(call: Callable[[], T], repeats: int) -> tuple[T, list[int]]:
    """Warm up a callable, then retain every measured duration.

    Parameters
    ----------
    call : callable
        Zero-argument computation to repeat.
    repeats : int
        Number of timed calls.

    Returns
    -------
    tuple
        The final result and all durations in nanoseconds.
    """
    result = call()
    samples = []
    for _ in range(repeats):
        start = perf_counter_ns()
        result = call()
        samples.append(perf_counter_ns() - start)
    return result, samples


def compare(case: Case, search: Any, repeats: int) -> dict[str, Any]:
    """Run both algorithms on a single input and check the returned answers.

    Parameters
    ----------
    case : tuple
        Radicand, weights and target.
    search : callable
        The trace_search GP closure loaded by CyPari2.
    repeats : int
        Number of samples per algorithm.

    Returns
    -------
    dict
        Decisions, candidate counts, medians and raw measurements.
    """
    D, weights, target = case
    order = RealQuadraticOrder(D)

    def generic(flag: int) -> tuple[int, list[int], list[Pair]]:
        """Return the answer, counts by rank and a possible witness."""
        counts = []
        for rank in range(1, 6):
            ok, count, flat = search(D, weights[:rank], target, flag).python()
            counts.append(count)
            if ok:
                return rank, counts, list(zip(flat[::2], flat[1::2]))
        return 0, counts, []

    result, samples = measure(lambda: exact_length(order, target), repeats)
    (answer, counts, roots), pari_samples = measure(lambda: generic(0), repeats)
    check, extra_counts, extra_roots = generic(2)
    if answer != (result or 0) or (answer, counts) != (check, extra_counts):
        raise ArithmeticError(f"Different answers or vector counts for {case}")
    if answer:
        for witness in (roots, extra_roots):
            if len(witness) != answer or not verify_decomposition(order, target, witness):
                raise ArithmeticError(f"Invalid certificate for {case}")
    return {"D": D, "target": target, "weights": weights, "answer": answer,
            "columns_by_rank": counts, "columns_total": sum(counts),
            "package_ms": median(samples) / 1e6, "pari_ms": median(pari_samples) / 1e6,
            "package_ns": samples, "pari_ns": pari_samples}


def main() -> None:
    """Write the measured cases and machine information in a single JSON file."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    parser.add_argument("--repeats", type=int, default=7)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    try:
        from cypari2 import Pari
    except ImportError:
        parser.error("Install the optional 'pari' extra for this experiment.")
    pari = Pari()
    pari.allocatemem(128 * 1024**2, silent=True)
    gp_dir = ROOT / "GP" if (ROOT / "GP").is_dir() else ROOT.parent / "GP"
    pari.read(str(gp_dir / "trace_search.gp"))
    search = pari("trace_search")
    records = [compare(case, search, args.repeats) for case in cases()]
    processor = platform.processor()
    if not processor and Path("/proc/cpuinfo").is_file():
        processor = next((line.partition(":")[2].strip() for line in
                          Path("/proc/cpuinfo").read_text().splitlines()
                          if line.startswith("model name")), "unknown")
    output = {"platform": platform.platform(), "processor": processor,
              "python": platform.python_version(), "package_version": __version__,
              "cypari2": version("cypari2"), "pari": str(pari("version()")),
              "repeats": args.repeats, "warmups": 1, "timed_flag": 0,
              "cross_check_flag": 2, "cases": records}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    path = args.output_dir / "pari_comparison.json"
    path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(f"Checked {len(records)} examples. Results written to {path}")


if __name__ == "__main__":
    main()
