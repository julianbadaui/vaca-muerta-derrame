"""Control sintético para salarios (remuneración nominal promedio, asalariados registrados privados) por sector."""
import sys, warnings
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sc import placebo
warnings.filterwarnings("ignore")

BASE = Path(__file__).resolve().parents[1]
RAW, P = BASE / "data" / "raw", BASE / "data" / "processed"
NORM = {"Córdoba": "Córdoba", "Entre Ríos": "Entre Ríos", "Neuquén": "Neuquén", "Río Negro": "Río Negro", "Tucumán": "Tucumán"}
EXCLUIR = ["Chubut", "Santa Cruz", "Tierra del Fuego", "Mendoza", "Río Negro", "La Pampa",
           "Catamarca", "San Juan", "Salta", "Jujuy"]
SECT = {"total": "Total", "industria": "D", "construccion": "F", "comercio": "G", "hoteles_rest": "H",
        "transporte": "I", "serv_empresariales": "K"}


def wages():
    x = pd.ExcelFile(RAW / "prov_remun_mensual_2dig.xlsx")
    skip = {"Carátula", "Índice", "Total", "GBA", "Resto Pcia. Bs. As.", "Metodología", "Descriptor 2 dígitos completo"}
    rows = []
    for sh in [s for s in x.sheet_names if s not in skip]:
        r = pd.read_excel(x, sheet_name=sh, header=None)
        h = r.index[r[0].astype(str).str.strip() == "Rama de Actividad"][0]
        dates = pd.to_datetime(r.iloc[h, 2:], errors="coerce")
        codes = r[0].astype(str).str.strip()
        for s, c in SECT.items():
            i = codes[codes == c].index
            if len(i) == 0:
                continue
            v = pd.to_numeric(r.iloc[i[0], 2:], errors="coerce").values
            for dt, val in zip(dates, v):
                if pd.notna(dt):
                    rows.append((sh, s, pd.Period(dt, "Q"), val))
    w = pd.DataFrame(rows, columns=["provincia", "sector", "trimestre", "salario"])
    return w.groupby(["sector", "trimestre", "provincia"]).salario.mean()


if __name__ == "__main__":
    W = wages()
    out, traj, pesos = [], {}, {}
    for s in SECT:
        y = np.log(W.loc[s].unstack("provincia"))
        y = y.loc["2004Q1":].rolling(4).mean().iloc[3:]
        y = y - y.loc["2013Q1":"2013Q4"].mean()
        if y["Neuquén"].isna().any():
            print("sin datos completos para", s); continue
        donors = [c for c in y.columns if c not in EXCLUIR + ["Neuquén"] and y[c].notna().all()]
        if len(donors) < 5:
            print("pocos donantes para", s); continue
        r = placebo(y, "Neuquén", donors, ("2005Q1", "2013Q4"), "2014Q1")
        pesos[s] = r["w"]
        traj[s] = pd.DataFrame({"neuquen": y["Neuquén"], "sintetico": r["synth"]})
        out.append({"sector": s, "brecha_2026T1_pct": (np.exp(r["gap"].iloc[-1]) - 1) * 100,
                    "brecha_prom_2022_26_pct": (np.exp(r["gap"].loc["2022Q1":].mean()) - 1) * 100,
                    "rmspe_pre": r["rmspe_pre"], "rank": r["rank"], "n": r["n"], "p_placebo": r["p"],
                    "donantes": ", ".join(f"{k} {v:.2f}" for k, v in r["w"].sort_values(ascending=False).head(3).items())})
    R = pd.DataFrame(out)
    R.to_csv(P / "resultados_sc_salarios.csv", index=False)
    pd.concat(traj, axis=1).to_csv(P / "trayectorias_sc_salarios.csv")
    pd.concat(pesos).rename("peso").rename_axis(["sector", "provincia"]).reset_index().to_csv(P / "pesos_gemelo_salarios.csv", index=False)
    pd.set_option("display.width", 250)
    print(R.round(3).to_string(index=False))
