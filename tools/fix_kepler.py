"""Prepare a reviewed copy of the Kepler notebook.

Usage: python tools/fix_kepler.py analisis_kepler_py.ipynb kepler_review.ipynb
"""

import argparse
import json
from pathlib import Path


def fix_notebook(notebook):
    predictions = 0
    labels = 0
    for cell in notebook["cells"]:
        if cell.get("cell_type") != "code":
            continue
        source = "".join(cell.get("source", []))
        lines = source.splitlines(keepends=True)
        for index, line in enumerate(lines):
            if line.startswith("df_errores['Prediccion'] = y_pred"):
                lines[index] = "df_errores['Prediccion'] = rf_model_fe.predict(X_test_fe)\n"
                predictions += 1
        source = "".join(lines)
        labels += source.count("Temperatura Superficial Estimada")
        source = source.replace("Temperatura Superficial Estimada", "Temperatura de Equilibrio Estimada")
        cell["source"] = source.splitlines(keepends=True)
        cell["outputs"] = []
        cell["execution_count"] = None
    if (predictions, labels) != (1, 1):
        raise ValueError(f"Unexpected notebook: found {predictions} prediction lines and {labels} labels")
    return notebook


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    notebook = fix_notebook(json.loads(args.input.read_text(encoding="utf-8")))
    with args.output.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(notebook, output, ensure_ascii=False, indent=1)
        output.write("\n")


if __name__ == "__main__":
    main()
