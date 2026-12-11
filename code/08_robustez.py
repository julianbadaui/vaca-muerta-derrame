"""Chequeos de robustez del control sintético de empleo:
(2) placebo en el tiempo (tratamiento ficticio 2009), (3) leave-one-out de donantes y grupo de donantes alternativo,
(4) inicio alternativo del tratamiento (2012, 2015) y período previo largo (desde 1997)."""
import sys, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sc import fit, placebo

BASE = Path(__file__).resolve().parents[1]
P = BASE / "data" / "processed"
spec = importlib.util.spec_from_file_location("m05", BASE / "code" / "05_control_sintetico.py")
m05 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m05)
EXCL = m05.EXCLUIR
SECTORES = ["no_petroleo", "construccion", "comercio", "hoteles_rest", "industria", "ind_resto"]


def series(start="2004Q1", base=("2013Q1", "2013Q4")):
    m05_start = start
    e = pd.read_csv(P / "empleo_provincia_trimestre_rama.csv")
    e["provincia"] = e.provincia.replace(m05.NORM)
    w = e.pivot_table(index=["provincia", "trimestre"], columns="codigo", values="empleo", aggfunc="sum")
    out = {}
    for s, cods in m05.SECT.items():
        if s == "no_petroleo":
            v = w["TOTAL"] - w["11"].fillna(0)
        elif s == "ind_resto":
            v = w["D"] - w[["27", "28", "29"]].sum(axis=1, min_count=1).fillna(0)
        else:
            v = w[cods].sum(axis=1, min_count=1)
        y = np.log(v.where(v > 0)).unstack("provincia")
        y.index = pd.PeriodIndex(y.index, freq="Q")
        y = y.loc[m05_start:].rolling(4).mean().iloc[3:]
        out[s] = y - y.loc[base[0]:base[1]].mean()
    return out


def donors_of(y, extra_excl=()):
    return [c for c in y.columns if c not in EXCL + ["Neuquén"] + list(extra_excl) and y[c].notna().all()]


rows = []
# (2) placebo en el tiempo: pre 2004-2008, "tratamiento" 2009, se evalúa solo hasta 2013T4
Yt = series(base=("2008Q1", "2008Q4"))
for s in SECTORES:
    y = Yt[s].loc[:"2013Q4"]
    r = placebo(y, "Neuquén", donors_of(y), ("2005Q1", "2008Q4"), "2009Q1")
    rows.append({"chequeo": "placebo tiempo 2009", "sector": s, "brecha_final_pct": (np.exp(r["gap"].iloc[-1]) - 1) * 100,
                 "rank": r["rank"], "n": r["n"]})

Y = series()
# (4a) inicio alternativo del tratamiento
for t0, pre_end in [("2012Q1", "2011Q4"), ("2015Q1", "2014Q4")]:
    for s in SECTORES:
        y = Y[s]
        r = placebo(y, "Neuquén", donors_of(y), ("2005Q1", pre_end), t0)
        rows.append({"chequeo": f"inicio {t0[:4]}", "sector": s, "brecha_final_pct": (np.exp(r["gap"].iloc[-1]) - 1) * 100,
                     "rank": r["rank"], "n": r["n"]})
# (4b) período previo largo desde 1997
YL = series(start="1996Q1")
for s in SECTORES:
    y = YL[s]
    d = donors_of(y)
    r = placebo(y, "Neuquén", d, ("1997Q1", "2013Q4"), "2014Q1")
    rows.append({"chequeo": "pre desde 1997", "sector": s, "brecha_final_pct": (np.exp(r["gap"].iloc[-1]) - 1) * 100,
                 "rank": r["rank"], "n": r["n"]})
# (3a) leave-one-out: se saca de a uno cada donante con peso > 0
for s in SECTORES:
    y = Y[s]
    base_gap, _, w, _, _ = fit(y, "Neuquén", donors_of(y), ("2005Q1", "2013Q4"), "2014Q1")
    gaps = []
    for c in w[w > 0.01].index:
        g, _, _, _, _ = fit(y, "Neuquén", donors_of(y, [c]), ("2005Q1", "2013Q4"), "2014Q1")
        gaps.append((np.exp(g.iloc[-1]) - 1) * 100)
    rows.append({"chequeo": "leave-one-out (mín–máx)", "sector": s,
                 "brecha_final_pct": (np.exp(base_gap.iloc[-1]) - 1) * 100, "rank": np.nan, "n": np.nan,
                 "min": min(gaps), "max": max(gaps)})
# (3b) donantes alternativos: sólo provincias del interior (sin CABA ni Buenos Aires)
for s in SECTORES:
    y = Y[s]
    d = donors_of(y, ["CABA", "Buenos Aires"])
    r = placebo(y, "Neuquén", d, ("2005Q1", "2013Q4"), "2014Q1")
    rows.append({"chequeo": "sin CABA ni Bs. As.", "sector": s, "brecha_final_pct": (np.exp(r["gap"].iloc[-1]) - 1) * 100,
                 "rank": r["rank"], "n": r["n"]})
R = pd.DataFrame(rows)
R.to_csv(P / "resultados_robustez.csv", index=False)
pd.set_option("display.width", 200)
print(R.round(1).to_string(index=False))
