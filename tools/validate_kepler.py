"""Validate notebook syntax and optionally execute it with cumulative.csv."""
import argparse
from pathlib import Path

import nbformat


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    book = nbformat.read(root / "analisis_kepler_py.ipynb", as_version=4)
    nbformat.validate(book)
    for index, cell in enumerate(book.cells):
        if cell.cell_type == "code":
            compile(cell.source, f"cell_{index}", "exec")
    if args.execute:
        from nbclient import NotebookClient
        if not (root / "cumulative.csv").is_file():
            raise FileNotFoundError("Download cumulative.csv from the NASA Exoplanet Archive first")
        NotebookClient(book, timeout=900, kernel_name="python3",
                       resources={"metadata": {"path": str(root)}}).execute()
    print("Notebook validation passed")


if __name__ == "__main__":
    main()
