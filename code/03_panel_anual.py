"""Arma el panel anual provincia x año (2010-2025): empleo por sector, salarios por sector y producción de hidrocarburos."""
import warnings
from pathlib import Path
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
BASE = Path(__file__).resolve().parents[1]
RAW, P = BASE / "data" / "raw", BASE / "data" / "processed"
GAS_A_PETROLEO = 0.935   # 1.000 m3 de gas ~ 0,935 m3 de petróleo equivalente (6.000 pies3 por barril)

# nombres homogéneos
NORM = {"Cordoba": "Córdoba", "Entre Rios": "Entre Ríos", "Neuquen": "Neuquén", "Rio Negro": "Río Negro",
        "Tucuman": "Tucumán", "Córdoba": "Córdoba", "Entre Ríos": "Entre Ríos", "Neuquén": "Neuquén",
        "Río Negro": "Río Negro", "Tucumán": "Tucumán"}
norm = lambda s: NORM.get(s, s)

# Grupos de sectores (códigos CIIU rev.3 a 2 dígitos o letras)
GRUPOS = {
    "total": ["TOTAL"],
    "petroleo": ["11"],
    "industria": ["D"],
    "ind_proveedora": ["27", "28", "29"],          # metales comunes, productos de metal, maquinaria y equipo
    "construccion": ["F"],
    "comercio": ["G"],
    "hoteles_rest": ["H"],
    "transporte": ["I"],
    "serv_empresariales": ["K"],
}


def empleo_anual():
    e = pd.read_csv(P / "empleo_provincia_trimestre_rama.csv")
    e["provincia"] = e.provincia.map(norm)
    e["anio"] = e.trimestre.str[:4].astype(int)
    a = e.groupby(["provincia", "codigo", "anio"]).empleo.mean().unstack("codigo")   # promedio de trimestres
    out = pd.DataFrame(index=a.index)
    for g, cods in GRUPOS.items():
        # celdas con secreto estadístico (s.d.) = pocas empresas: se tratan como 0 en las sumas de subramas
        out["emp_" + g] = a[cods].sum(axis=1, min_count=1) if len(cods) > 1 else a[cods[0]]
    out["emp_no_petroleo"] = out.emp_total - out.emp_petroleo.fillna(0)
    out["emp_ind_resto"] = out.emp_industria - out.emp_ind_proveedora.fillna(0)
    return out.reset_index()


def salarios_anual():
    x = pd.ExcelFile(RAW / "prov_remun_mensual_2dig.xlsx")
    skip = {"Carátula", "Índice", "Total", "GBA", "Resto Pcia. Bs. As.", "Metodología", "Descriptor 2 dígitos completo"}
    rows = []
    for sh in [s for s in x.sheet_names if s not in skip]:
        r = pd.read_excel(x, sheet_name=sh, header=None)
        h = r.index[r[0].astype(str).str.strip() == "Rama de Actividad"][0]
        dates = pd.to_datetime(r.iloc[h, 2:], errors="coerce")
        for i in range(h + 1, r.shape[0]):
            code = str(r.iloc[i, 0]).strip()
            if code in ("nan", "") or code.startswith("Fuente"):
                continue
            code = "TOTAL" if code == "Total" else code
            vals = pd.to_numeric(r.iloc[i, 2:], errors="coerce")
            for dt, v in zip(dates, vals):
                if pd.notna(dt):
                    rows.append((norm(sh), code, dt.year, v))
    w = pd.DataFrame(rows, columns=["provincia", "codigo", "anio", "salario"])
    w = w.groupby(["provincia", "codigo", "anio"]).salario.mean().unstack("codigo")
    out = pd.DataFrame(index=w.index)
    for g in ["total", "petroleo", "industria", "construccion", "comercio", "hoteles_rest", "transporte", "serv_empresariales"]:
        out["sal_" + g] = w[GRUPOS[g][0]]
    return out.reset_index()


def produccion_anual():
    d = pd.read_csv(P / "produccion_petroleo_gas_provincia_mes.csv", parse_dates=["fecha"])
    d = d[d.provincia != "Estado Nacional"]                       # producción offshore, sin provincia
    d["provincia"] = d.provincia.map(lambda s: {"Rio Negro": "Río Negro"}.get(s, s))
    d["anio"] = d.fecha.dt.year
    d["prod_m3oe"] = d.Petroleo_Total_m3.fillna(0) + GAS_A_PETROLEO * d.Gas_Total_miles_m3.fillna(0)
    d["prod_nc_m3oe"] = (d.Petroleo_Shale_m3.fillna(0) + d.Petroleo_Tight_m3.fillna(0)
                         + GAS_A_PETROLEO * (d.Gas_Shale_miles_m3.fillna(0) + d.Gas_Tight_miles_m3.fillna(0)))
    return d.groupby(["provincia", "anio"])[["prod_m3oe", "prod_nc_m3oe"]].sum().reset_index()


if __name__ == "__main__":
    emp, sal, prod = empleo_anual(), salarios_anual(), produccion_anual()
    df = emp.merge(sal, on=["provincia", "anio"], how="left").merge(prod, on=["provincia", "anio"], how="left")
    df[["prod_m3oe", "prod_nc_m3oe"]] = df[["prod_m3oe", "prod_nc_m3oe"]].fillna(0)
    df = df[(df.anio >= 2010) & (df.anio <= 2025)]
    base = df[df.anio == 2013].set_index("provincia").emp_total
    df["prod_por_trab"] = df.prod_m3oe / df.provincia.map(base) / 100     # cientos de m3oe por trabajador registrado de 2013
    df["productora"] = df.groupby("provincia").prod_m3oe.transform("max") > 0
    df.to_csv(P / "panel_provincia_anio.csv", index=False)
    print(df.shape, df.provincia.nunique(), "provincias;", sorted(df[df.productora].provincia.unique()))
    print(df[df.provincia == "Neuquén"][["anio", "emp_total", "emp_petroleo", "emp_industria", "sal_total", "prod_m3oe", "prod_por_trab"]].round(1).to_string(index=False))
    print(df.isna().mean().round(3)[df.isna().mean() > 0])
