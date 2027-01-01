"""Keep execution artifacts out of shared research notebooks."""

import json
from pathlib import Path


def test_notebooks_have_no_saved_outputs():
    root = Path(__file__).resolve().parents[1] / "notebooks"
    for path in root.rglob("*.ipynb"):
        if ".ipynb_checkpoints" in path.parts:
            continue
        notebook = json.loads(path.read_text(encoding="utf-8"))
        for number, cell in enumerate(notebook["cells"], 1):
            if cell["cell_type"] == "code":
                assert not cell.get("outputs"), f"Clear outputs in {path.name}, cell {number}"
