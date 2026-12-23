"""Execute the supplied notebook in a fresh IPython process without a server."""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output

ROOT = Path(__file__).resolve().parents[1]


def execute(output: Path) -> None:
    """Run all code cells sequentially, preserving rich output and exceptions.

    Parameters
    ----------
    output : pathlib.Path
        Destination notebook. The input file is never overwritten.

    Raises
    ------
    ValueError
        If the destination is the supplied notebook.
    """
    source = ROOT / "notebooks" / "paper_illustrations.ipynb"
    if source.resolve() == output.resolve():
        raise ValueError("Choose a separate output notebook")
    output = output.resolve()
    notebook = nbformat.read(source, as_version=4)
    shell = InteractiveShell.instance(history_load_length=0)
    os.chdir(source.parent)
    counter = 0
    for cell in notebook.cells:
        if cell.cell_type != "code":
            continue
        counter += 1
        cell.execution_count = counter
        cell.outputs = []
        cell.metadata.pop("execution", None)
        with capture_output() as captured:
            result = shell.run_cell(cell.source, store_history=False)
        result.raise_error()
        for name in ("stdout", "stderr"):
            text = getattr(captured, name)
            if text:
                cell.outputs.append(nbformat.v4.new_output("stream", name=name, text=text))
        for item in captured.outputs:
            cell.outputs.append(nbformat.v4.new_output(
                "display_data", data=item.data, metadata=item.metadata
            ))
    notebook.metadata.language_info = {"name": "python"}
    notebook.metadata.kernelspec = {
        "display_name": "Python 3", "language": "python", "name": "python3"
    }
    nbformat.validate(notebook)
    output.parent.mkdir(exist_ok=True, parents=True)
    nbformat.write(notebook, output)
    print(f"Executed {counter} cells. Output saved to {output}")


def main() -> None:
    """Parse the output filename and run the worked examples."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=ROOT / "results" / "paper_illustrations.executed.ipynb")
    execute(parser.parse_args().output)


if __name__ == "__main__":
    main()
