"""Regresiones principales: efecto de la producción de hidrocarburos sobre empleo y salarios por sector."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from econ import fe_ols

BASE = Path(__file__).resolve().parents[1]
P = BASE / "data" / "processed"
df = pd.read_csv(P / "panel_provincia_anio.csv")
SECT = ["total", "no_petroleo", "petroleo", "industria", "ind_proveedora", "ind_resto",
        "construccion", "comercio", "hoteles_rest", "transporte", "serv_empresariales"]
for s in SECT:
    df["lemp_" + s] = np.log(df["emp_" + s].where(df["emp_" + s] > 0))
for s in ["total", "industria", "construccion", "comercio", "hoteles_rest", "transporte", "serv_empresariales"]:
    df["lsal_" + s] = np.log(df["sal_" + s])
df["lprod"] = np.log(df.prod_m3oe.where(df.prod_m3oe > 0))

res = []
for s in SECT:
    r1 = fe_ols(df, "lemp_" + s, ["prod_por_trab"])                               # 24 provincias
    r2 = fe_ols(df[df.productora], "lemp_" + s, ["lprod"])                         # solo productoras: elasticidad
    res.append({"variable": "empleo", "sector": s, **{k + "_A": v for k, v in r1.items()},
                **{k + "_B": v for k, v in r2.items()}})
for s in ["total", "industria", "construccion", "comercio", "hoteles_rest", "transporte", "serv_empresariales"]:
    r1 = fe_ols(df, "lsal_" + s, ["prod_por_trab"])
    r2 = fe_ols(df[df.productora], "lsal_" + s, ["lprod"])
    res.append({"variable": "salario", "sector": s, **{k + "_A": v for k, v in r1.items()},
                **{k + "_B": v for k, v in r2.items()}})
R = pd.DataFrame(res)
R.to_csv(P / "resultados_regresiones.csv", index=False)
pd.set_option("display.width", 220)
print(R[["variable", "sector", "coef_A", "se_A", "p_boot_A", "n_A", "clusters_A", "coef_B", "se_B", "p_boot_B", "n_B", "clusters_B"]].round(3).to_string(index=False))
