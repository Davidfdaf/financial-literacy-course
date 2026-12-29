"""Small helpers shared by the notebook generator scripts."""
import json
from pathlib import Path

SETUP_CODE = r'''
# SETUP: just run this cell. No need to change anything.
import sys
import subprocess
from pathlib import Path

REPO_URL = "https://github.com/Davidfdaf/financial-literacy-course.git"
REPO_BRANCH = "main"

if "google.colab" in sys.modules:
    # In Colab: download the class files (only the first time)
    repo = Path("/content/financial-literacy-course")
    if not repo.exists():
        subprocess.run(
            ["git", "clone", "--quiet", "--depth", "1", "--branch", REPO_BRANCH, REPO_URL, str(repo)],
            check=True,
        )
    tools_folder = repo
else:
    # On your own computer: find the class files near this notebook
    # (sliders need:  pip install ipywidgets)
    tools_folder = next(
        folder
        for folder in [Path.cwd(), *Path.cwd().parents]
        if (folder / "edu_data.py").exists()
    )
sys.path.insert(0, str(tools_folder))

import edu_data
import edu_tax
import edu_course
import edu_finance
import pandas as pd
import matplotlib.pyplot as plt
import ipywidgets as widgets
from IPython.display import display, Markdown
from matplotlib.ticker import FuncFormatter

plt.rcParams.update({
    "figure.figsize": (10, 5.5), "figure.dpi": 110,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.3, "font.size": 11,
})
dollars = FuncFormatter(lambda x, _: f"${x:,.0f}")
percent = FuncFormatter(lambda x, _: f"{x:.0%}")
kdollars = FuncFormatter(lambda x, _: f"${x / 1000:,.0f}k")
P = edu_tax.load_tax_params()          # the newest tax year in Datasets/
FACTS = edu_data.course_facts()         # non-tax figures (BLS shares, ...)
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]  # validated colors, always in this order
SLIDER = dict(style={"description_width": "230px"}, layout=widgets.Layout(width="560px"), continuous_update=False)

def money(x):
    """$1,234 for big amounts, $12.34 for small ones; escaped so charts don't treat $ as math."""
    text = f"${x:,.0f}" if abs(x) >= 100 else f"${x:,.2f}"
    return text.replace("$", r"\$")

print("Setup complete ✅")
'''


class Notebook:
    def __init__(self):
        self.cells = []

    def md(self, text):
        self.cells.append({"cell_type": "markdown", "metadata": {}, "source": text.strip("\n")})

    def code(self, text):
        self.cells.append({"cell_type": "code", "metadata": {}, "execution_count": None,
                           "outputs": [], "source": text.strip("\n")})

    def write(self, path):
        nb = {"cells": self.cells,
              "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                           "language_info": {"name": "python"}, "colab": {"provenance": []}},
              "nbformat": 4, "nbformat_minor": 5}
        for i, c in enumerate(nb["cells"]):
            c["id"] = f"cell-{i:02d}"
        Path(path).write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")
        print(f"wrote {path} ({len(self.cells)} cells)")


def colab_badge(filename):
    url = ("https://colab.research.google.com/github/Davidfdaf/financial-literacy-course/blob/main/"
           f"Topics/{filename}")
    return f"[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]({url})"
