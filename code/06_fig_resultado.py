"""Figura de resultado: Neuquén vs. su control sintético, por sector."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parent))
import estilo as tb

BASE = Path(__file__).resolve().parents[1]
P = BASE / "data" / "processed"
T = pd.read_csv(P / "trayectorias_control_sintetico.csv", header=[0, 1], index_col=0)
R = pd.read_csv(P / "resultados_control_sintetico.csv").set_index("sector")
idx = pd.PeriodIndex(T.index, freq="Q").to_timestamp()
paneles = [("no_petroleo", "A. Empleo total sin petróleo"), ("construccion", "B. Construcción"),
           ("ind_proveedora", "C. Industria proveedora del petróleo\n(metales, productos de metal, maquinaria)"),
           ("ind_resto", "D. Resto de la industria\n(test de enfermedad holandesa)")]
fig, axes = plt.subplots(2, 2, figsize=(10, 7.8))
fig.subplots_adjust(left=0.08, right=0.97, top=0.83, bottom=0.15, hspace=0.55, wspace=0.25)
tb._header(fig, "Con Vaca Muerta, Neuquén se despegó de su \"gemelo\" sin petróleo",
           "Empleo asalariado registrado privado, variación % respecto de 2013. Neuquén vs. control sintético", y=0.975)
for a, (s, tit) in zip(axes.flat, paneles):
    n = (np.exp(T[(s, "neuquen")]) - 1) * 100
    c = (np.exp(T[(s, "sintetico")]) - 1) * 100
    a.axvspan(pd.Timestamp("2014-01-01"), idx[-1], color="#f0efec", lw=0, zorder=0)
    a.plot(idx, c, color=tb.INK2, lw=1.6, ls=(0, (4, 2)), label="Neuquén sintético")
    a.plot(idx, n, color=tb.BLUE, lw=2, label="Neuquén")
    a.axhline(0, color=tb.GRID, lw=1)
    r = R.loc[s]
    a.set_title(tit, loc="left", fontsize=10.5, fontweight="bold", pad=6)
    a.text(0.02, 0.95, f"Brecha 1T-2026: {r.efecto_2026T1_pct:+.0f}%\nPlacebo: puesto {int(r['rank'])} de {int(r.n_unidades)}",
           transform=a.transAxes, va="top", fontsize=8.8, color=tb.INK)
    a.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    a.tick_params(length=0)
axes[0, 0].legend(loc="lower right", frameon=False, fontsize=8.8)
tb._footer(fig, "Fuente: elaboración propia con datos de SIPA/OEDE (Ministerio de Capital Humano). Control sintético (Abadie et al., 2010): combinación de provincias\n"
                "sin booms petroleros ni mineros que replica la trayectoria de Neuquén entre 2004 y 2013. Promedio móvil de 4 trimestres. Zona gris: boom no\n"
                "convencional (desde 2014). Placebo: ranking de Neuquén entre todas las provincias según el cociente de ajuste post/pre (1 = efecto más grande).")
fig.savefig(BASE / "figures" / "fig2_control_sintetico.png", dpi=200)
