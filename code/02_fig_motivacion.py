"""Figura de motivación: boom de Vaca Muerta y crecimiento del empleo por sector, Neuquén vs. resto."""
import sys
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import estilo as tb

P = BASE / "data" / "processed"
en = pd.read_csv(P / "produccion_petroleo_gas_provincia_mes.csv", parse_dates=["fecha"])
nq = en[en.provincia == "Neuquén"].set_index("fecha").sort_index()
conv = nq.Petroleo_Convencional_m3.fillna(0) / 1e3
nc = (nq.Petroleo_Shale_m3.fillna(0) + nq.Petroleo_Tight_m3.fillna(0)) / 1e3

e = pd.read_csv(P / "empleo_provincia_trimestre_rama.csv")
sel = {"11": "Petróleo y gas", "F": "Construcción", "D": "Industria", "I": "Transporte",
       "H": "Hoteles y restaurantes", "G": "Comercio", "TOTAL": "Total"}
e = e[e.codigo.isin(sel)]
e["grupo"] = e.provincia.eq("Neuquen").map({True: "Neuquén", False: "Resto del país"})
g = e.groupby(["grupo", "codigo", "trimestre"]).empleo.sum().unstack("trimestre")
var = ((g["2026Q1"] / g["2013Q4"] - 1) * 100).unstack("grupo").rename(index=sel)
var = var.loc[list(sel.values())[::-1]]

fig = plt.figure(figsize=(10, 6.4))
gs = fig.add_gridspec(1, 2, width_ratios=[1, 1.15], wspace=0.55)
a1, a2 = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
fig.subplots_adjust(left=0.07, right=0.95, top=0.80, bottom=0.2)
tb._header(fig, "Vaca Muerta: el petróleo se multiplicó y el empleo creció en todos los sectores",
           "Neuquén frente al resto del país")

a1.stackplot(nq.index, conv, nc, colors=["#9ec5f4", tb.BLUE], lw=0)
a1.set_title("A. Producción de petróleo en Neuquén\n(miles de m³ por mes)", loc="left", fontsize=10.5, fontweight="bold")
a1.text(pd.Timestamp("2011-01-01"), 300, "Convencional", fontsize=9, color=tb.INK2)
a1.text(pd.Timestamp("2019-01-01"), 1900, "No convencional\n(shale + tight)", fontsize=9, color=tb.INK)
a1.xaxis.set_major_locator(mdates.YearLocator(4)); a1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
a1.tick_params(length=0); a1.set_xlim(nq.index.min(), nq.index.max())

y = range(len(var))
h = 0.38
a2.barh([i + h / 2 for i in y], var["Neuquén"], height=h, color=tb.BLUE, label="Neuquén")
a2.barh([i - h / 2 for i in y], var["Resto del país"], height=h, color="#c3c2b7", label="Resto del país")
a2.set_yticks(list(y)); a2.set_yticklabels(var.index)
a2.axvline(0, color=tb.INK2, lw=0.9)
for i, (n, r) in enumerate(zip(var["Neuquén"], var["Resto del país"])):
    a2.text(n + 3, i + h / 2, f"{n:+.0f}%", va="center", fontsize=8.5)
    a2.text(max(r, 0) + 3, i - h / 2, f"{r:+.0f}%", va="center", fontsize=8.5, color=tb.INK2)
a2.set_title("B. Empleo asalariado registrado privado,\nvariación 4T-2013 a 1T-2026", loc="left", fontsize=10.5, fontweight="bold")
a2.grid(axis="y", visible=False); a2.grid(axis="x", visible=True); a2.tick_params(length=0)
a2.set_xlim(-30, 185)
a2.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
a2.legend(loc="lower right", frameon=False, fontsize=9)
tb._footer(fig, "Fuente: elaboración propia con datos de la Secretaría de Energía (producción por provincia y tipo de recurso, vía Alphacast) y del\n"
                "Ministerio de Capital Humano – SIPA/OEDE (asalariados registrados del sector privado por provincia y rama, trimestral).\n"
                "Nota: 4T-2013 es el último trimestre antes de que la producción no convencional despegara.")
fig.savefig(BASE / "figures" / "fig1_motivacion_neuquen.png", dpi=200)
print(var.round(1))
