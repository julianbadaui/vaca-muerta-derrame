"""Control sintético para Neuquén (Abadie, Diamond y Hainmueller, 2010).
Resultado: log del empleo asalariado registrado privado por sector, normalizado a 2013 (promedio móvil de 4 trimestres).
Pre-tratamiento: 2004T1-2013T4. Post: 2014T1-2026T1. Donantes: provincias sin booms/caídas petroleras relevantes."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize

BASE = Path(__file__).resolve().parents[1]
P = BASE / "data" / "processed"
SECT = {"total": ["TOTAL"], "no_petroleo": None, "industria": ["D"], "ind_proveedora": ["27", "28", "29"],
        "ind_resto": None, "construccion": ["F"], "comercio": ["G"], "hoteles_rest": ["H"],
        "transporte": ["I"], "serv_empresariales": ["K"]}
EXCLUIR = ["Chubut", "Santa Cruz", "Tierra del Fuego", "Mendoza", "Río Negro", "La Pampa",   # petróleo propio o vecino
           "Catamarca", "San Juan", "Salta", "Jujuy"]                                     # booms mineros (oro, cobre, litio)
PRE = ("2004Q1", "2013Q4")
NORM = {"Cordoba": "Córdoba", "Entre Rios": "Entre Ríos", "Neuquen": "Neuquén", "Rio Negro": "Río Negro", "Tucuman": "Tucumán"}


def series():
    e = pd.read_csv(P / "empleo_provincia_trimestre_rama.csv")
    e["provincia"] = e.provincia.replace(NORM)
    w = e.pivot_table(index=["provincia", "trimestre"], columns="codigo", values="empleo", aggfunc="sum")
    out = {}
    for s, cods in SECT.items():
        if s == "no_petroleo":
            v = w["TOTAL"] - w["11"].fillna(0)
        elif s == "ind_resto":
            v = w["D"] - w[["27", "28", "29"]].sum(axis=1, min_count=1).fillna(0)
        else:
            v = w[cods].sum(axis=1, min_count=1)
        y = np.log(v.where(v > 0)).unstack("provincia")
        y.index = pd.PeriodIndex(y.index, freq="Q")
        y = y.loc["2004Q1":].rolling(4).mean()                    # promedio móvil 4T: saca estacionalidad
        y = y.iloc[3:]
        y = y - y.loc["2013Q1":"2013Q4"].mean()                    # normaliza: 0 = 2013
        out[s] = y
    return out


def sc_weights(y1, Y0):
    J = Y0.shape[1]
    f = lambda w: np.sum((y1 - Y0 @ w) ** 2)
    cons = ({"type": "eq", "fun": lambda w: w.sum() - 1},)
    r = minimize(f, np.full(J, 1 / J), bounds=[(0, 1)] * J, constraints=cons, method="SLSQP")
    return r.x


def run(y, treated, donors):
    pre = y.loc[PRE[0]:PRE[1]].index
    pre = pre[pre >= y.index[3]]
    d = [c for c in donors if c != treated and y[c].notna().all()]
    Y0, y1 = y.loc[pre, d].values, y.loc[pre, treated].values
    w = sc_weights(y1, Y0)
    synth = y[d] @ w
    gap = y[treated] - synth
    pre_rmspe = np.sqrt(np.mean(gap.loc[pre] ** 2))
    post_rmspe = np.sqrt(np.mean(gap.loc["2014Q1":] ** 2))
    return gap, synth, pd.Series(w, index=d), pre_rmspe, post_rmspe


if __name__ == "__main__":
    Y = series()
    rows, gaps, synths, weights = [], {}, {}, {}
    for s, y in Y.items():
        donors = [c for c in y.columns if c not in EXCLUIR + ["Neuquén"] and y[c].notna().all()]
        if y["Neuquén"].isna().any():
            continue
        gap, synth, w, pre_r, post_r = run(y, "Neuquén", donors)
        gaps[s], synths[s], weights[s] = gap, synth, w
        # placebos en el espacio: cada donante como "tratado"
        ratios = {"Neuquén": post_r / pre_r}
        for c in donors:
            _, _, _, pr, po = run(y, c, [k for k in donors if k != c])
            ratios[c] = po / pr
        rank = sorted(ratios.values(), reverse=True).index(ratios["Neuquén"]) + 1
        rows.append({"sector": s, "efecto_2026T1_pct": (np.exp(gap.loc["2026Q1"]) - 1) * 100,
                     "efecto_prom_2022_26_pct": (np.exp(gap.loc["2022Q1":].mean()) - 1) * 100,
                     "rmspe_pre": pre_r, "ratio_post_pre": post_r / pre_r,
                     "rank": rank, "n_unidades": len(ratios), "p_placebo": rank / len(ratios),
                     "donantes_principales": ", ".join(f"{k} {v:.2f}" for k, v in w.sort_values(ascending=False).head(3).items())})
    R = pd.DataFrame(rows)
    R.to_csv(P / "resultados_control_sintetico.csv", index=False)
    pd.concat(gaps, axis=1).to_csv(P / "brechas_control_sintetico.csv")
    pd.concat(weights).rename("peso").rename_axis(["sector", "provincia"]).reset_index().to_csv(P / "pesos_gemelo_empleo.csv", index=False)
    Ys = {s: pd.DataFrame({"neuquen": Y[s]["Neuquén"], "sintetico": synths[s]}) for s in synths}
    pd.concat(Ys, axis=1).to_csv(P / "trayectorias_control_sintetico.csv")
    pd.set_option("display.width", 250)
    print(R.round(3).to_string(index=False))
