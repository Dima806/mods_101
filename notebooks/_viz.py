"""Shared styling and save helpers for the mods_101 notebooks.

Not part of the linted/typed package (notebooks are support material); kept ASCII
and uv-only so the conventions check stays clean. Importing this module also puts
the repository root on sys.path so the notebooks can `import src...` whatever the
working directory.

Colors are the validated default palette from the dataviz skill (light surface).
The orange/aqua slots sit below 3:1 contrast on white, so every chart that uses
them carries direct value or axis labels (the documented relief rule).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import matplotlib as mpl
import matplotlib.pyplot as plt

FIG_DIR = REPO / "outputs" / "figures"
DATA_DIR = REPO / "outputs" / "data"
FIG_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Validated categorical slots (light surface).
PALETTE = {
    "blue": "#257de0",
    "orange": "#f47230",
    "aqua": "#00b894",
    "yellow": "#f2a600",
    "magenta": "#ee7fac",
    "green": "#008a17",
    "violet": "#6a4ce2",
    "red": "#ec4647",
}
# Fixed status palette (never themed); always shown with a text label, never color alone.
STATUS = {"good": "#0aac23", "warning": "#fbb315", "serious": "#f18a59", "critical": "#dc3c3d"}
INK = {
    "primary": "#191919",
    "secondary": "#666666",
    "grid": "#e7e7e7",
    "baseline": "#c2c2c2",
    "surface": "#ffffff",
}
# Pane check states -> (color, short label). Unknown recedes toward the surface.
STATE_STYLE = {
    "pass": (STATUS["good"], "PASS"),
    "fail": (STATUS["critical"], "FAIL"),
    "unknown": ("#d7d7d7", "n/a"),
}


def setup() -> None:
    """Apply the shared, legible matplotlib style."""
    mpl.rcParams.update(
        {
            "figure.dpi": 130,
            "savefig.dpi": 130,
            "figure.facecolor": INK["surface"],
            "axes.facecolor": INK["surface"],
            "axes.edgecolor": INK["baseline"],
            "axes.labelcolor": INK["primary"],
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "xtick.color": INK["secondary"],
            "ytick.color": INK["secondary"],
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "text.color": INK["primary"],
            "font.size": 11,
            "font.family": "sans-serif",
            "axes.grid": True,
            "grid.color": INK["grid"],
            "grid.linewidth": 0.8,
            "axes.axisbelow": True,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "legend.fontsize": 10,
            "legend.frameon": False,
        }
    )


def save_fig(fig: "plt.Figure", name: str) -> Path:
    """Save a figure as a PNG under outputs/figures and return its path."""
    path = FIG_DIR / name
    fig.savefig(path, bbox_inches="tight", facecolor=INK["surface"])
    return path


def save_json(obj: object, name: str) -> Path:
    """Save data as JSON under outputs/data and return its path."""
    path = DATA_DIR / name
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    return path
