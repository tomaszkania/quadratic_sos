"""Build the article and user manual using the installed TeX distribution."""
from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(command: list[str], directory: Path) -> None:
    """Run a build command and stop on any error.

    Parameters
    ----------
    command : list[str]
        Argument vector.
    directory : pathlib.Path
        Working directory for the command.
    """
    subprocess.run(command, cwd=directory, check=True)


def executable(requested: str, fallback: str | None = None) -> str:
    """Resolve a requested executable.

    Parameters
    ----------
    requested : str
        Executable name or path.
    fallback : str or None, optional
        Alternative name to try.

    Returns
    -------
    str
        Resolved executable path.

    Raises
    ------
    FileNotFoundError
        If neither executable is installed.
    """
    found = shutil.which(requested) or (shutil.which(fallback) if fallback else None)
    if found is None:
        raise FileNotFoundError(f"Install a TeX distribution providing {requested}")
    return found


def main() -> int:
    """Compile both documents and copy the manual to the software root.

    Returns
    -------
    int
        Zero on successful completion.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdflatex", default="pdflatex")
    parser.add_argument("--bibtex", default="bibtex")
    args = parser.parse_args()
    tex = executable(args.pdflatex)
    bib = executable(args.bibtex, "bibtex.original")
    papers = sorted((ROOT / "paper").glob("*.tex"))
    if len(papers) != 1:
        raise RuntimeError("Expected exactly one article source in paper/")
    article = papers[0]
    command = [tex, "-interaction=nonstopmode", "-halt-on-error", article.name]
    run(command, article.parent)
    run([bib, article.stem], article.parent)
    for _ in range(3):
        run(command, article.parent)
    manual = ROOT / "userManual/userManual.tex"
    for _ in range(3):
        run([tex, "-interaction=nonstopmode", "-halt-on-error", manual.name], manual.parent)
    shutil.copy2(manual.with_suffix(".pdf"), ROOT / "userManual.pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
