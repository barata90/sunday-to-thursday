"""Runs the notebooks from top to bottom and saves them with their output. `python notebooks/run.py 1 3` runs two of them."""

import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

HERE = Path(__file__).resolve().parent


def run(path: Path) -> None:
    book = nbformat.read(path, as_version=4)
    NotebookClient(book, timeout=900, kernel_name="python3", resources={"metadata": {"path": str(HERE)}}).execute()
    for cell in book.cells:
        cell.metadata.pop("execution", None)  # when a cell ran is noise in a review
    nbformat.write(book, path)
    print(path.name, sum(c.cell_type == "code" for c in book.cells), "cells")


if __name__ == "__main__":
    for notebook in sorted(HERE.glob("*.ipynb")):
        if len(sys.argv) == 1 or notebook.name[0] in sys.argv[1:]:
            run(notebook)
