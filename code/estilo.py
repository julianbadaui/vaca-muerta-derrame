"""Estilo común de los gráficos."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#ffffff"
BLUE, ORANGE = "#2a78d6", "#eb6834"
FONT = "Inter" if any("Inter" in f.name for f in matplotlib.font_manager.fontManager.ttflist) else "DejaVu Sans"
plt.rcParams.update({
    "font.family": FONT, "font.size": 10.5, "text.color": INK, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": GRID,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
})


def _header(fig, title, subtitle, y=0.975):
    fig.text(0.035, y, title, fontsize=15, fontweight="bold", va="top")
    fig.text(0.035, y - 0.05, subtitle, fontsize=10.5, color=INK2, va="top")


def _footer(fig, text):
    fig.text(0.035, 0.02, text, fontsize=8, color=INK2, va="bottom", linespacing=1.45)
