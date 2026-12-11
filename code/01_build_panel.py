"""Construye el panel provincia x trimestre x sector (empleo asalariado registrado privado, SIPA/OEDE)
y el panel provincia x mes de producción de petróleo y gas (Secretaría de Energía, vía Alphacast)."""
import warnings
from pathlib import Path
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
BASE = Path(__file__).resolve().parents[1]
RAW, OUT = BASE / "data" / "raw", BASE / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

TRIM = {"1º": 1, "1°": 1, "2º": 2, "2°": 2, "3º": 3, "3°": 3, "4º": 4, "4°": 4}


def parse_quarter(lbl):
    lbl = str(lbl).strip()
    q = TRIM.get(lbl[:2])
    yr = int(lbl[-4:])
    return pd.Period(f"{yr}Q{q}")


def read_province_sheet(xls, sheet):
    e = pd.read_excel(xls, sheet_name=sheet, header=None)
    hdr_row = e.index[e[1].astype(str).str.strip() == "Ramas de actividad"][0]
    cols = {j: parse_quarter(e.iloc[hdr_row, j]) for j in range(2, e.shape[1])
            if isinstance(e.iloc[hdr_row, j], str) and "Trim" in e.iloc[hdr_row, j]}
    rows = []
    for i in range(hdr_row + 2, e.shape[0]):
        code, name = e.iloc[i, 0], e.iloc[i, 1]
        if pd.isna(name) and str(code).strip() != "nan":
            continue
        if str(name).strip().upper() == "TOTAL" or (pd.isna(code) and str(name).strip() == "TOTAL"):
            code, name = "TOTAL", "TOTAL"
        if pd.isna(code) or pd.isna(name):
            continue
        for j, per in cols.items():
            rows.append((sheet, str(code).strip(), str(name).strip(), per, e.iloc[i, j]))
    df = pd.DataFrame(rows, columns=["prov_hoja", "codigo", "rama", "trimestre", "empleo"])
    df["empleo"] = pd.to_numeric(df.empleo, errors="coerce")       # "s.d." -> NaN (secreto estadístico)
    return df


def build_employment():
    xls = pd.ExcelFile(RAW / "prov_empleo_trim_2dig.xlsx")
    sheets = [s for s in xls.sheet_names if s not in ("Carátula", "Indice", "Descriptores de actividad")]
    df = pd.concat([read_province_sheet(xls, s) for s in sheets], ignore_index=True)
    # Buenos Aires = Partidos de GBA + Resto de Buenos Aires (CABA queda aparte)
    df["provincia"] = df.prov_hoja.replace({"Partidos de GBA": "Buenos Aires", "Resto de Buenos Aires": "Buenos Aires"})
    df = df.groupby(["provincia", "codigo", "rama", "trimestre"], as_index=False).empleo.sum(min_count=1)
    df.to_csv(OUT / "empleo_provincia_trimestre_rama.csv", index=False)
    return df


def build_energy():
    d = pd.read_csv(RAW / "energia" / "prod_petroleo_gas_provincia_tipo.csv", parse_dates=["Date"])
    d = d.rename(columns={"Date": "fecha", "Provincia": "provincia"})
    d.to_csv(OUT / "produccion_petroleo_gas_provincia_mes.csv", index=False)
    return d


if __name__ == "__main__":
    emp = build_employment()
    en = build_energy()
    print(emp.provincia.nunique(), "provincias;", emp.trimestre.min(), "-", emp.trimestre.max())
    print(emp[(emp.provincia == "Neuquen") & (emp.codigo.isin(["11", "F", "G", "D", "TOTAL"]))]
          .pivot_table(index="rama", columns="trimestre", values="empleo").iloc[:, [0, 71, -1]])
