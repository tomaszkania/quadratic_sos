"""Run non-interactive checks without modifying supplied reference data.

The default runs the model example and regression suite. Optional flags add
full validation, benchmark regeneration and notebook execution.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_step(name: str, command: list[str], output_dir: Path) -> None:
    """Execute one command and retain its complete log.

    Parameters
    ----------
    name : str
        Log basename.
    command : list[str]
        Argument vector, executed without a shell.
    output_dir : pathlib.Path
        Location for generated logs.

    Raises
    ------
    RuntimeError
        If the command exits unsuccessfully.
    """
    environment = dict(os.environ)
    environment["PYTHONPATH"] = str(ROOT / "src") + os.pathsep + environment.get("PYTHONPATH", "")
    environment["PYTHONHASHSEED"] = "0"
    environment["MPLBACKEND"] = "Agg"
    result = subprocess.run(command, cwd=ROOT, env=environment, text=True, capture_output=True)
    (output_dir / f"{name}.log").write_text(result.stdout + result.stderr, encoding="utf-8")
    print(f"{name}: {'PASS' if result.returncode == 0 else 'FAIL'}", flush=True)
    if result.returncode:
        raise RuntimeError(f"{name} failed; see {output_dir / (name + '.log')}")


def main() -> int:
    """Run the requested checks and record the observed execution environment.

    Returns
    -------
    int
        Zero if all requested checks pass.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="run the full independent validation sweep")
    parser.add_argument("--benchmarks", action="store_true", help="regenerate benchmark tables and plots")
    parser.add_argument("--notebook", action="store_true", help="execute the worked-examples notebook")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    # This checks syntax compatibility, not execution on an untested interpreter.
    sources = sorted((ROOT / "src").rglob("*.py"))
    for source in sources:
        ast.parse(source.read_text(encoding="utf-8"), filename=str(source), feature_version=(3, 10))
    run_step("examples", [sys.executable, "drivers/check_examples.py", "--output", str(output_dir / "example_output.json")], output_dir)
    run_step("tests", [sys.executable, "-m", "pytest", "-q", "-o", "addopts=", "--junitxml", str(output_dir / "tests.xml")], output_dir)
    if args.full:
        run_step("full_validation", [sys.executable, "scripts/full_validation.py", "--output-dir", str(output_dir)], output_dir)
    if args.full:
        run_step("independent_audit", [sys.executable, "scripts/independent_audit.py", "--output", str(output_dir / "independent_audit.json")], output_dir)
    if args.benchmarks:
        run_step("benchmarks", [sys.executable, "scripts/reproduce_tables.py", "--output-dir", str(output_dir)], output_dir)
    if args.notebook:
        run_step("notebook", [sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute",
                              "--ExecutePreprocessor.timeout=600", "--output", "paper_illustrations.executed.ipynb",
                              "--output-dir", str(output_dir), "notebooks/paper_illustrations.ipynb"], output_dir)
    record = {"python": platform.python_version(), "platform": platform.platform(),
              "implementation": platform.python_implementation(), "machine": platform.machine(),
              "package_version": "1.2.1", "syntax_target": "3.10", "source_files_checked": len(sources),
              "full_validation": args.full, "benchmarks": args.benchmarks, "notebook": args.notebook,
              "requested_checks_passed": True}
    (output_dir / "verification.json").write_text(json.dumps(record, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(f"All requested checks passed. Generated output: {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
