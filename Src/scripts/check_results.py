"""Check regenerated results against the bundled mathematical reference data.

First run scripts/run_all_checks.py --full --benchmarks, optionally with
--notebook and --pari. This comparison needs only the Python standard
library and the local package. Use --pari to check an existing PARI report.
Neither the generated data nor the reference files are overwritten.
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from quadratic_sos import __version__

DATA = ROOT / "data"
MODEL = DATA / "model"
MACHINE = {"python", "implementation", "interpreter", "platform", "processor", "machine"}
MEASUREMENTS = ("_ms", "_ns", "_us", "_peak_bytes")
TABLES = (
    "sos_balancing_ablation.tsv",
    "sos_cross_field.tsv",
    "sos_exact_length_baseline.tsv",
    "sos_validation_summary.tsv",
)
REPORTS = (
    "verification.json",
    "example_output.json",
    "independent_audit.json",
    "benchmark_environment.json",
    "sos_validation_summary.json",
    "sos_method_comparison.json",
)
EXAMPLES = (
    "examples/quickstart.py",
    "scripts/validation_sweep.py",
    "scripts/cross_field_distributions.py",
    "scripts/real_quadratic_sos_table.py",
)


def compare(expected: Any, actual: Any, location: str) -> None:
    """Compare nested records exactly, distinguishing booleans from integers.

    Parameters
    ----------
    expected, actual : object
        Model and observed data, with ordered rows and named fields.
    location : str
        File name or field path to include in a discrepancy report.

    Raises
    ------
    ValueError
        If the structures, types or values differ.
    """
    if type(expected) is not type(actual):
        raise ValueError(f"{location}: expected {type(expected).__name__}, got {type(actual).__name__}")
    if isinstance(expected, dict):
        missing = sorted(expected.keys() - actual.keys())
        extra = sorted(actual.keys() - expected.keys())
        if missing or extra:
            raise ValueError(f"{location}: missing {missing}, unexpected {extra}")
        for key, value in expected.items():
            compare(value, actual[key], f"{location}.{key}")
    elif isinstance(expected, list):
        if len(expected) != len(actual):
            raise ValueError(f"{location}: expected {len(expected)} entries, got {len(actual)}")
        for index, (left, right) in enumerate(zip(expected, actual)):
            compare(left, right, f"{location}[{index}]")
    elif expected != actual:
        raise ValueError(f"{location}: expected {expected!r}, got {actual!r}")


def read_json(path: Path) -> Any:
    """Read a JSON model or report with a file-specific error message.

    Parameters
    ----------
    path : pathlib.Path
        UTF-8 input file.

    Returns
    -------
    object
        Decoded JSON data.
    """
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"{path}: {error}") from error


def report(path: Path) -> dict[str, Any]:
    """Select the reproducible fields of a generated or reference report.

    Parameters
    ----------
    path : pathlib.Path
        JSON report from a full validation and benchmark run.

    Returns
    -------
    dict
        Inputs, answers, counts and deterministic run settings.
    """
    record = read_json(path)
    if not isinstance(record, dict):
        raise ValueError(f"{path}: expected a JSON object")
    if path.name in {"benchmark_environment.json", "verification.json", "pari_comparison.json",
                     "search_environment.json", "sos_method_comparison.json"}:
        # Keep the original timing baseline distinct from the current software.
        expected = "1.3.0" if path.parent == DATA else __version__
        compare(expected, record.get("package_version"), f"{path.name}.package_version")
        record.pop("package_version")
    if path.name == "verification.json":
        # These record invocations. Either optional stage can run separately.
        for key in ("notebook", "pari"):
            if not isinstance(record.pop(key, None), bool):
                raise ValueError(f"{path}: expected a boolean for {key}")
    if path.name == "pari_comparison.json":
        record.pop("cypari2", None)
        record.pop("pari", None)
    for key in MACHINE:
        record.pop(key, None)
    for key in ("cases", "measurements"):
        if key in record:
            rows = record[key]
            if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
                raise ValueError(f"{path}: expected a list of records for {key}")
            record[key] = [
                {name: value for name, value in row.items() if not name.endswith(MEASUREMENTS)}
                for row in rows
            ]
    return record


def table(path: Path) -> list[dict[str, str]]:
    """Read ordered TSV rows and remove only measured columns.

    Parameters
    ----------
    path : pathlib.Path
        A reference or regenerated TSV table with a header.

    Returns
    -------
    list of dict
        Deterministic columns labelled by name, in the original row order.
    """
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t", strict=True)
        header = next(reader, [])
        if not header or "" in header or len(header) != len(set(header)):
            raise ValueError(f"{path}: missing or duplicate column names")
        rows = []
        for number, row in enumerate(reader, 2):
            if len(row) != len(header):
                raise ValueError(f"{path}, line {number}: expected {len(header)} fields, got {len(row)}")
            rows.append({k: v for k, v in zip(header, row) if not k.endswith(MEASUREMENTS)})
    return rows


def check_examples() -> None:
    """Run the short command-line examples and compare their output line by line.

    Raises
    ------
    ValueError
        If an example fails or its output differs from the model.
    """
    for script in EXAMPLES:
        model = MODEL / f"{Path(script).stem}.txt"
        run = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", script], cwd=ROOT,
            capture_output=True, encoding="utf-8",
        )
        if run.returncode:
            raise ValueError(f"{script} failed: {run.stderr.strip() or run.stdout.strip()}")
        compare(model.read_text(encoding="utf-8").splitlines(), run.stdout.splitlines(), model.name)
        print(f"PASS {model.name}")


def check_balancing(path: Path) -> None:
    """Check the balancing report without repeating its timing loops.

    Parameters
    ----------
    path : pathlib.Path
        Generated table of Pell-orbit geometry.

    Notes
    -----
    The printed report omits the two square counts already checked in the
    TSV. Its sixth and eleventh data columns are machine-dependent timings.
    """
    model = MODEL / "balancing_ablation.txt"
    expected = []
    for number, line in enumerate(model.read_text(encoding="utf-8").splitlines()[4:], 5):
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 11:
            raise ValueError(f"{model}, line {number}: expected 11 columns")
        expected.append(cells[:5] + cells[6:10])
    fields = ("k", "raw_trace", "raw_trace_v_bound", "raw_rows", "raw_box",
              "balanced_trace", "balanced_trace_v_bound", "balanced_rows", "balanced_box")
    compare(expected, [[row[key] for key in fields] for row in table(path)], model.name)
    print(f"PASS {model.name}")


def check(output: Path, pari: bool) -> None:
    """Check all mathematical outputs of a complete run.

    Parameters
    ----------
    output : pathlib.Path
        Directory populated by run_all_checks.py.
    pari : bool
        Also compare the optional PARI inputs, answers and column counts.
    """
    for name in REPORTS + (("pari_comparison.json",) if pari else ()):
        actual = report(output / name)
        compare(report(DATA / name), actual, name)
        if name == "example_output.json":
            compare(read_json(MODEL / name), actual, f"model/{name}")
        print(f"PASS {name}")
    for name in TABLES:
        compare(table(DATA / name), table(output / name), name)
        print(f"PASS {name}")
    name = "sos_D10_distribution.txt"
    compare((DATA / name).read_text(encoding="utf-8").splitlines(),
            (output / name).read_text(encoding="utf-8").splitlines(), name)
    print(f"PASS {name}")
    check_balancing(output / "sos_balancing_ablation.tsv")
    check_examples()
    print("All requested comparisons passed.")


def main() -> int:
    """Run the command-line comparison.

    Returns
    -------
    int
        Zero on success, one for missing, invalid or mismatched results.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results",
                        help="directory of generated results (default: Python/results)")
    parser.add_argument("--pari", action="store_true", help="also check pari_comparison.json")
    args = parser.parse_args()
    if args.output_dir.resolve().is_relative_to(DATA.resolve()):
        parser.error("choose a results directory outside the reference data tree")
    try:
        check(args.output_dir, args.pari)
    except (OSError, ValueError, csv.Error) as error:
        print(f"FAIL {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
