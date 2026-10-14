"""Build the TOMS software component with exactly the prescribed root entries.

The manuscript and repository-maintenance files are deliberately not included.
The ZIP is reproducible for fixed input files: paths are sorted and ZIP metadata
are normalised. The checksum is written beside, not inside, the archive.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_PARTS = frozenset({".git", ".github", ".svn", ".pytest_cache", "__pycache__", ".ipynb_checkpoints", ".venv", "venv", "build", "dist", "results"})
EXCLUDED_SUFFIXES = frozenset({".pyc", ".pyo", ".aux", ".log", ".out", ".toc", ".blg", ".bak", ".tmp", ".whl", ".ttf", ".otf", ".woff", ".woff2"})


def eligible(path: Path, base: Path) -> bool:
    """Decide whether a file belongs to the distributable software.

    Parameters
    ----------
    path : pathlib.Path
        Candidate file.
    base : pathlib.Path
        Source directory whose relative path is checked.

    Returns
    -------
    bool
        Whether the file is a regular, non-generated distributable file.
    """
    relative = path.relative_to(base)
    return (path.is_file() and not path.is_symlink()
            and not any(part in EXCLUDED_PARTS or part.endswith(".egg-info") for part in relative.parts)
            and not any(part.startswith(".git") for part in relative.parts)
            and path.name not in {".DS_Store", ".coverage"}
            and path.suffix.lower() not in EXCLUDED_SUFFIXES)


def add_bytes(archive: zipfile.ZipFile, name: str, content: bytes, directory: bool = False) -> None:
    """Add an entry using deterministic metadata.

    Parameters
    ----------
    archive : zipfile.ZipFile
        Open output archive.
    name : str
        Portable POSIX member name.
    content : bytes
        File contents.
    directory : bool, optional
        Whether this is a directory marker.
    """
    info = zipfile.ZipInfo(name, date_time=(2026, 10, 14, 0, 0, 0))
    info.create_system = 3
    info.external_attr = (0o40755 if directory else 0o100644) << 16
    info.compress_type = zipfile.ZIP_DEFLATED
    archive.writestr(info, content)


def build(destination: Path) -> Path:
    """Create and verify a complete software ZIP.

    Parameters
    ----------
    destination : pathlib.Path
        Output archive path.

    Returns
    -------
    pathlib.Path
        Resolved output path.

    Raises
    ------
    FileNotFoundError
        If the PDF manual or essential software inputs are absent.
    RuntimeError
        If the resulting layout or integrity check fails.
    """
    required = [ROOT / "userManual.pdf", ROOT / "userManual/userManual.tex",
                ROOT / "Src/pyproject.toml", ROOT / "Src/Makefile",
                ROOT / "Src/drivers/check_examples.py", ROOT / "Src/data/model/example_output.json"]
    for file in required:
        if not file.is_file():
            raise FileNotFoundError(file)
    destination = destination.resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    files: dict[str, Path] = {"userManual.pdf": ROOT / "userManual.pdf"}
    for folder in ("userManual", "Src"):
        for file in sorted((ROOT / folder).rglob("*")):
            if eligible(file, ROOT / folder):
                if folder == "userManual" and file.suffix.lower() == ".pdf":
                    continue
                files[file.relative_to(ROOT).as_posix()] = file
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        add_bytes(archive, "Src/", b"", True)
        add_bytes(archive, "userManual/", b"", True)
        for name, file in sorted(files.items()):
            add_bytes(archive, name, file.read_bytes())
    with zipfile.ZipFile(destination) as archive:
        roots = {name.split("/")[0] for name in archive.namelist()}
        if roots != {"userManual.pdf", "userManual", "Src"} or archive.testzip() is not None:
            raise RuntimeError("The software archive failed its layout or integrity check")
    digest = hashlib.sha256(destination.read_bytes()).hexdigest()
    destination.with_suffix(destination.suffix + ".sha256").write_text(f"{digest}  {destination.name}\n", encoding="ascii")
    return destination


def main() -> int:
    """Parse command-line arguments and build the software component.

    Returns
    -------
    int
        Zero after successful archive verification.
    """
    project = (ROOT / "Src/pyproject.toml").read_text(encoding="utf-8")
    name = re.search(r'^name = "([^"]+)"', project, re.MULTILINE)
    version = re.search(r'^version = "([^"]+)"', project, re.MULTILINE)
    if name is None or version is None:
        raise RuntimeError("Missing project name or version")
    default = ROOT.parent / f"{name.group(1).replace('-', '_')}-{version.group(1)}-software.zip"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=default)
    args = parser.parse_args()
    result = build(args.output)
    print(f"Verified software component: {result}")
    print("Root entries: Src/, userManual/, userManual.pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
