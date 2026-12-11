"""Chequeos 5 y 6.
(5) Qué subsectores explican la evolución del 'resto de la industria' en Neuquén (contribuciones), con Río Negro de comparación (Alto Valle).
(6) Derrame 'limpio' (consumo local: comercio, hoteles, enseñanza, salud, servicios personales) vs. servicios que pueden ser
    actividad petrolera registrada en otra rama (construcción, transporte terrestre/ductos, alquiler de maquinaria, servicios a empresas).
    También un 'resto de la industria' estricto que excluye además refinación, química, plásticos y minerales no metálicos."""
import sys, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sc import placebo, fit

BASE = Path(__file__).resolve().parents[1]
P = BASE / "data" / "processed"
spec = importlib.util.spec_from_file_location("m05", BASE / "code" / "05_control_sintetico.py")
m05 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m05)

e = pd.read_csv(P / "empleo_provincia_trimestre_rama.csv")
e["provincia"] = e.provincia.replace(m05.NORM)
names = e.drop_duplicates("codigo").set_index("codigo").rama
w = e.pivot_table(index=["provincia", "trimestre"], columns="codigo", values="empleo", aggfunc="sum")

# ---------- (5) contribuciones dentro del resto de la industria
IND = [c for c in w.columns if c.isdigit() and 15 <= int(c) <= 37]
RESTO = [c for c in IND if c not in ("27", "28", "29")]
def contrib(prov, t0, t1):
    a = w.loc[(prov, t0), RESTO].fillna(0); b = w.loc[(prov, t1), RESTO].fillna(0)
    tot0 = a.sum()
    c = ((b - a) / tot0 * 100).rename("aporte_pp")
    return pd.DataFrame({"rama": names.reindex(RESTO).values, "empleo_" + t0: a.values, "empleo_" + t1: b.values,
                         "aporte_pp": c.values}, index=RESTO).sort_values("aporte_pp")
tabs = {}
for prov in ["Neuquén", "Río Negro"]:
    for t0, t1 in [("2015Q4", "2020Q4"), ("2020Q4", "2026Q1")]:
        tabs[(prov, t0, t1)] = contrib(prov, t0, t1)
        t = tabs[(prov, t0, t1)]
        print(f"\n{prov} {t0}->{t1}: resto industria {t.iloc[:, 1].sum():.0f} -> {t.iloc[:, 2].sum():.0f} "
              f"({t.aporte_pp.sum():+.1f}%)")
        print(t[abs(t.aporte_pp) >= 1].round(1).to_string())
pd.concat({f"{k[0]} {k[1]}-{k[2]}": v for k, v in tabs.items()}).to_csv(P / "descomposicion_resto_industria.csv")

# ---------- (6) agregados y control sintético
GR = {
    "consumo_local": ["G", "H", "M", "N", "O"],                     # comercio, hoteles, enseñanza, salud, serv. personales
    "comercio_minorista": ["52"],
    "vinculados_petroleo": ["F", "60", "71", "74"],                 # construcción, transporte terrestre y ductos, alquiler maquinaria, serv. a empresas
    "ind_resto_estricto": [c for c in RESTO if c not in ("23", "24", "25", "26")],
}
rows = []
for g, cods in GR.items():
    v = w[cods].sum(axis=1, min_count=1)
    y = np.log(v.where(v > 0)).unstack("provincia")
    y.index = pd.PeriodIndex(y.index, freq="Q")
    y = y.loc["2004Q1":].rolling(4).mean().iloc[3:]
    y = y - y.loc["2013Q1":"2013Q4"].mean()
    donors = [c for c in y.columns if c not in m05.EXCLUIR + ["Neuquén"] and y[c].notna().all()]
    r = placebo(y, "Neuquén", donors, ("2005Q1", "2013Q4"), "2014Q1")
    loo = []
    for c in r["w"][r["w"] > 0.01].index:
        gg, _, _, _, _ = fit(y, "Neuquén", [k for k in donors if k != c], ("2005Q1", "2013Q4"), "2014Q1")
        loo.append((np.exp(gg.iloc[-1]) - 1) * 100)
    yp = y.loc[:"2013Q4"].copy(); yp = yp - yp.loc["2008Q1":"2008Q4"].mean()
    rp = placebo(yp, "Neuquén", donors, ("2005Q1", "2008Q4"), "2009Q1")
    rows.append({"grupo": g, "brecha_2026T1_pct": (np.exp(r["gap"].iloc[-1]) - 1) * 100,
                 "rmspe_pre": r["rmspe_pre"], "rank": r["rank"], "n": r["n"],
                 "loo_min": min(loo), "loo_max": max(loo),
                 "placebo2009_brecha": (np.exp(rp["gap"].iloc[-1]) - 1) * 100, "placebo2009_rank": rp["rank"]})
R = pd.DataFrame(rows)
R.to_csv(P / "resultados_derrame_limpio.csv", index=False)
pd.set_option("display.width", 220)
print("\n", R.round(2).to_string(index=False))
