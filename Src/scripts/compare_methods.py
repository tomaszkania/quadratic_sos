#!/usr/bin/env python3
"""Compare minimal decomposition by stored and streamed pair sums."""

from __future__ import annotations

import argparse
import gc
import json
import platform
import sys
import tracemalloc
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from typing import Literal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from quadratic_sos import RealQuadraticOrder, __version__, decomposition, verify_decomposition
from quadratic_sos.enumeration import relevant_squares
from quadratic_sos.ring import Pair

Method = Literal["hash", "stream"]
METHODS: tuple[Method, Method] = ("hash", "stream")


def _check(
    order: RealQuadraticOrder, target: Pair, expected: int, roots: list[Pair] | None
) -> None:
    """Check length and substitution outside the measured region."""
    if roots is None or len(roots) != expected or not verify_decomposition(order, target, roots):
        raise AssertionError((order.D, target, expected, roots))


def compare(D: int, target: Pair, expected: int, repeats: int) -> dict[str, object]:
    """Collect wall times and separate Python allocation measurements.

    Parameters
    ----------
    D : int
        Squarefree radicand.
    target : tuple[int, int]
        Element to decompose.
    expected : int
        Length known in advance.
    repeats : int
        Number of timed repetitions for each method.

    Returns
    -------
    dict
        Structural counts, raw times in nanoseconds and peak traced bytes.
    """
    order = RealQuadraticOrder(D)
    times: dict[Method, list[int]] = {method: [] for method in METHODS}
    peaks: dict[Method, int] = {}
    for method in METHODS:
        _check(order, target, expected, decomposition(order, target, method=method))
    for k in range(repeats):
        for method in (METHODS if k % 2 == 0 else METHODS[::-1]):
            gc.collect()
            start = perf_counter_ns()
            roots = decomposition(order, target, method=method)
            elapsed = perf_counter_ns() - start
            _check(order, target, expected, roots)
            times[method].append(elapsed)
    for method in METHODS:
        gc.collect()
        tracemalloc.start()
        try:
            roots = decomposition(order, target, method=method)
            peaks[method] = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        _check(order, target, expected, roots)
    beta, _ = order.balance_by_pell_unit(target)
    count = len(relevant_squares(order, beta))
    return {
        "D": D,
        "target": target,
        "length": expected,
        "squares": count,
        "unordered_pairs": count * (count + 1) // 2,
        "hash_ns": times["hash"],
        "stream_ns": times["stream"],
        "hash_ms": round(median(times["hash"]) / 1e6, 6),
        "stream_ms": round(median(times["stream"]) / 1e6, 6),
        "hash_peak_bytes": peaks["hash"],
        "stream_peak_bytes": peaks["stream"],
    }


def main() -> None:
    """Write all measurements and the environment to a machine-readable file."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    if tracemalloc.is_tracing():
        parser.error("start Python without allocation tracing for independent measurements")
    # Reduction modulo 8, sending omega_17 to 4, excludes shorter lengths.
    cases = [(17, (k * k + c, 0), ell) for k in (11, 17, 23, 33) for c, ell in ((2, 3), (6, 4))]
    # These squarefree D = k**2 + 1 have a proved five-square witness.
    cases += [(k*k+1, (k*k+9, 2), 5) for k in (61, 127, 259, 511)]
    cpu = platform.processor()
    try:
        for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines():
            if line.startswith("model name"):
                cpu = line.partition(":")[2].strip()
                break
    except OSError:
        pass
    payload = {
        "package_version": __version__,
        "interpreter": platform.python_implementation(),
        "python": platform.python_version(),
        "machine": platform.machine(),
        "platform": platform.platform(),
        "processor": cpu or "unknown",
        "repeats": args.repeats,
        "measurements": [compare(D, alpha, ell, args.repeats) for D, alpha, ell in cases],
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    path = args.output_dir / "sos_method_comparison.json"
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(cases)} checked comparisons to {path}")


if __name__ == "__main__":
    main()
