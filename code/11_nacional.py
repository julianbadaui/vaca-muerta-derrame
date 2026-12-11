"""Sección nacional (descriptiva, sin pretensión causal): producción de hidrocarburos, tipo de cambio real multilateral
y empleo industrial registrado a nivel país, trimestral 2010-2026, índice 2013 = 100."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
sys.path.insert(0, str(Path(__file__).resolve().parent))
import estilo as tb

BASE = Path(__file__).resolve().parents[1]
RAW, P = BASE / "data" / "raw", BASE / "data" / "processed"
GAS = 0.935

en = pd.read_csv(P / "produccion_petroleo_gas_provincia_mes.csv", parse_dates=["fecha"])
en["m3oe"] = en.Petroleo_Total_m3.fillna(0) + GAS * en.Gas_Total_miles_m3.fillna(0)
en["nc"] = (en.Petroleo_Shale_m3.fillna(0) + en.Petroleo_Tight_m3.fillna(0)
            + GAS * (en.Gas_Shale_miles_m3.fillna(0) + en.Gas_Tight_miles_m3.fillna(0)))
prod = en.groupby(en.fecha.dt.to_period("Q"))[["m3oe", "nc"]].sum()
prod = prod[en.groupby(en.fecha.dt.to_period("Q")).fecha.nunique() == 3]          # solo trimestres completos

tcr = pd.read_csv(RAW / "itcrm_bcra_diario.csv", parse_dates=["Date"]).set_index("Date").ITCRM
tcr = tcr.groupby(tcr.index.to_period("Q")).mean()

e = pd.read_csv(P / "empleo_provincia_trimestre_rama.csv")
nat = e[e.codigo.isin(["TOTAL", "D", "11"])].groupby(["trimestre", "codigo"]).empleo.sum().unstack()
nat.index = pd.PeriodIndex(nat.index, freq="Q")

df = pd.DataFrame({"produccion_m3oe": prod.m3oe, "produccion_no_conv_m3oe": prod.nc, "itcrm": tcr,
                   "empleo_industria": nat["D"], "empleo_total": nat["TOTAL"], "empleo_petroleo": nat["11"]}).loc["2010Q1":"2026Q3"]
df["participacion_industria_pct"] = df.empleo_industria / df.empleo_total * 100
base = df.loc["2013Q1":"2013Q4"].mean()
for c in ["produccion_m3oe", "itcrm", "empleo_industria", "empleo_total"]:
    df["idx_" + c] = df[c] / base[c] * 100
df.round(3).to_csv(P / "nacional_trimestral.csv", index_label="trimestre")

x = df.index.to_timestamp()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 5.2))
fig.subplots_adjust(left=0.07, right=0.97, top=0.74, bottom=0.21, wspace=0.25)
tb._header(fig, "A nivel país: más hidrocarburos, peso apreciado y menos empleo industrial",
           "Argentina, trimestral 2010–2026, índice 2013 = 100")
a1.plot(x, df.idx_produccion_m3oe, color=tb.BLUE, lw=2.2)
a1.set_title("A. Producción de petróleo y gas\n(m³ de petróleo equivalente)", loc="left", fontsize=10.5, fontweight="bold")
a2.plot(x, df.idx_itcrm, color=tb.ORANGE, lw=2.2, label="Tipo de cambio real multilateral")
a2.plot(x, df.idx_empleo_industria, color=tb.INK2, lw=2.2, label="Empleo industrial registrado")
a2.set_title("B. Tipo de cambio real y empleo industrial", loc="left", fontsize=10.5, fontweight="bold")
a2.legend(loc="upper right", frameon=False, fontsize=9)
for a in (a1, a2):
    a.axhline(100, color=tb.GRID, lw=1); a.tick_params(length=0)
    a.xaxis.set_major_locator(mdates.YearLocator(4)); a.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
tb._footer(fig, "Fuente: elaboración propia con datos de la Secretaría de Energía (vía Alphacast), BCRA (ITCRM, promedio trimestral) y SIPA/OEDE (asalariados\n"
                "registrados privados, industria manufacturera). Gas convertido a petróleo equivalente (1.000 m³ = 0,935 m³). Gráfico descriptivo: el tipo de\n"
                "cambio real y el empleo industrial responden a muchos factores además del boom energético; no se puede atribuir causalidad.")
fig.savefig(BASE / "figures" / "fig3_nacional.png", dpi=200)
r = df.loc[[pd.Period(q, "Q") for q in ["2013Q4", "2017Q4", "2019Q4", "2023Q4"]] + [df.index[df.empleo_industria.notna()][-1]]]
print(r[["idx_produccion_m3oe", "idx_itcrm", "idx_empleo_industria", "participacion_industria_pct"]].round(1))
print("ultimo tcr", df.idx_itcrm.dropna().index[-1], df.idx_itcrm.dropna().iloc[-1].round(1), "prod", df.idx_produccion_m3oe.dropna().index[-1], df.idx_produccion_m3oe.dropna().iloc[-1].round(1))
