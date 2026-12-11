"""Gráfico de resultado para el Substack: Neuquén vs. gemelo en consumo local y en el resto de la industria."""
import sys, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parent))
from sc import placebo
import estilo as tb

BASE = Path(__file__).resolve().parents[1]
P = BASE / "data" / "processed"
spec = importlib.util.spec_from_file_location("m05", BASE / "code" / "05_control_sintetico.py")
m05 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m05)
e = pd.read_csv(P / "empleo_provincia_trimestre_rama.csv"); e["provincia"] = e.provincia.replace(m05.NORM)
w = e.pivot_table(index=["provincia", "trimestre"], columns="codigo", values="empleo", aggfunc="sum")
IND = [c for c in w.columns if c.isdigit() and 15 <= int(c) <= 37]
GR = {"consumo_local": ["G", "H", "M", "N", "O"],
      "ind_resto_estricto": [c for c in IND if c not in ("23", "24", "25", "26", "27", "28", "29")]}
res = {}
for g, cods in GR.items():
    v = w[cods].sum(axis=1, min_count=1)
    y = np.log(v.where(v > 0)).unstack("provincia"); y.index = pd.PeriodIndex(y.index, freq="Q")
    y = y.loc["2004Q1":].rolling(4).mean().iloc[3:]; y = y - y.loc["2013Q1":"2013Q4"].mean()
    donors = [c for c in y.columns if c not in m05.EXCLUIR + ["Neuquén"] and y[c].notna().all()]
    r = placebo(y, "Neuquén", donors, ("2005Q1", "2013Q4"), "2014Q1")
    res[g] = (y["Neuquén"], r["synth"], r)
    pd.DataFrame({"neuquen": y["Neuquén"], "sintetico": r["synth"]}).to_csv(P / f"trayectoria_sc_{g}.csv")
    print(g, round((np.exp(r["gap"].iloc[-1]) - 1) * 100, 1), r["rank"], r["n"], r["w"].sort_values().tail(3).round(2).to_dict())

fig, axes = plt.subplots(1, 2, figsize=(10, 5.2))
fig.subplots_adjust(left=0.08, right=0.97, top=0.74, bottom=0.2, wspace=0.28)
tb._header(fig, "Vaca Muerta derramó sobre el consumo local sin achicar la industria",
           "Empleo asalariado registrado privado en Neuquén y en su \"gemelo\" sin petróleo, variación % respecto de 2013")
tit = {"consumo_local": "A. Comercio, hoteles, enseñanza,\nsalud y servicios personales",
       "ind_resto_estricto": "B. Industria que no le vende\nal petróleo"}
for a, g in zip(axes, GR):
    n, s, r = res[g]
    x = n.index.to_timestamp()
    a.axvspan(pd.Timestamp("2014-01-01"), x[-1], color="#f0efec", lw=0, zorder=0)
    a.plot(x, (np.exp(s) - 1) * 100, color=tb.INK2, lw=1.6, ls=(0, (4, 2)), label="Neuquén sin Vaca Muerta (gemelo)")
    a.plot(x, (np.exp(n) - 1) * 100, color=tb.BLUE, lw=2.2, label="Neuquén")
    a.axhline(0, color=tb.GRID, lw=1)
    a.set_title(tit[g], loc="left", fontsize=10.5, fontweight="bold", pad=6)
    a.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    a.tick_params(length=0)
    a.text(pd.Timestamp("2014-06-01"), a.get_ylim()[0] + 0.04 * (a.get_ylim()[1] - a.get_ylim()[0]),
           "Boom de Vaca Muerta", fontsize=8.5, color=tb.INK2)
axes[0].legend(loc="upper left", frameon=False, fontsize=8.8)
tb._footer(fig, "Fuente: elaboración propia con datos de SIPA/OEDE (Ministerio de Capital Humano). El \"gemelo\" es una combinación de provincias sin\n"
                "petróleo ni minería que replica la evolución del empleo de Neuquén entre 2004 y 2013 (control sintético). Promedio móvil de 4 trimestres.\n"
                "Panel B excluye metales, productos de metal, maquinaria, refinación, química, plásticos y minerales no metálicos.")
fig.savefig(BASE / "figures" / "fig_substack_resultado.png", dpi=200)
