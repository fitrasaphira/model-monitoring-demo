"""Run the notebook end-to-end in a temporary directory without Jupyter."""
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import warnings

ROOT = Path(__file__).resolve().parent
notebook = json.loads((ROOT / "model_monitoring_demo.ipynb").read_text(encoding="utf-8"))
for cell in notebook["cells"]:
    if cell["cell_type"] == "code":
        compile("".join(cell["source"]), f"notebook:{cell['id']}", "exec")
with tempfile.TemporaryDirectory() as temp:
    cwd = Path.cwd()
    try:
        os.environ.setdefault("MPLBACKEND", "Agg")
        os.environ.setdefault("MPLCONFIGDIR", str(Path(temp) / ".matplotlib"))
        os.chdir(temp)
        scope = {"__name__": "__main__"}
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured), warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="FigureCanvasAgg is non-interactive.*")
            for cell in notebook["cells"]:
                if cell["cell_type"] == "code":
                    exec(compile("".join(cell["source"]), f"notebook:{cell['id']}", "exec"), scope)
        expected = next(
            "".join(out["text"]) for cell in notebook["cells"] if cell["cell_type"] == "code"
            for out in cell["outputs"] if out.get("output_type") == "stream"
            and "Post-drift accuracy" in "".join(out["text"])
        )
        assert captured.getvalue() == expected, "Metrics differed from saved notebook outputs."
        assert Path("monitoring_results.png").stat().st_size > 10000
        print(captured.getvalue().rstrip())
        print("Notebook code, metric reproduction and figure checks passed.")
    finally:
        os.chdir(cwd)
