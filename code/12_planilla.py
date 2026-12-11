"""Arma la planilla Excel con todos los datos, cálculos y resultados del trabajo."""
from pathlib import Path
import numpy as np
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

BASE = Path(__file__).resolve().parents[1]
P = BASE / "data" / "processed"
OUT = BASE / "resultados_vaca_muerta.xlsx"
pct = lambda s: (np.exp(s) - 1) * 100

FUENTES = pd.DataFrame([
    ["Empleo asalariado registrado privado por provincia y rama (2 dígitos CIIU rev.3), trimestral 1996T1–2026T1",
     "Ministerio de Capital Humano – OEDE en base a SIPA", "https://www.argentina.gob.ar/trabajo/estadisticas/oede-estadisticas-provinciales",
     "provinciales_serie_empleo_trimestral_2dig_7.xlsx"],
    ["Remuneración promedio por provincia y rama, mensual 1995–2026",
     "Ministerio de Capital Humano – OEDE en base a SIPA", "https://www.argentina.gob.ar/trabajo/estadisticas/oede-estadisticas-provinciales",
     "provinciales_serie_remuneraciones_mensual_2dig_9.xlsx"],
    ["Empleo y salarios por departamento y sector, mensual 2019–2026 (no usado en el análisis principal)",
     "Ministerio de Capital Humano – OEDE en base a SIPA", "https://www.argentina.gob.ar/trabajo/estadisticas/oede-estadisticas-provinciales",
     "departamento_series_empleo_y_salarios_mensual_sector_2.csv"],
    ["Producción mensual de petróleo y gas por provincia y tipo de recurso (convencional, shale, tight), 2010–2026",
     "Secretaría de Energía (SESCO + Capítulo IV), compilado vía Alphacast", "https://datos.gob.ar/dataset/produccion-de-petroleo-y-gas-tablas-dinamicas",
     "prod_petroleo_gas_provincia_tipo.csv"],
    ["Índice de tipo de cambio real multilateral, diario (base 17-12-2015 = 100)", "BCRA (vía Alphacast)",
     "https://www.bcra.gob.ar", "itcrm_bcra_diario.csv"],
], columns=["Serie", "Fuente", "Link", "Archivo en data/raw"])

INDICE = pd.DataFrame([
    ["Verificacion_gemelo", "Gemelo de consumo local recalculado con fórmulas de Excel (SUMAPRODUCTO): permite comprobar a mano la brecha"],
    ["Resumen", "Cifras clave citadas en el Substack, la presentación y el paper, con la hoja de donde salen"],
    ["Fuentes", "Datos usados, institución, link y nombre del archivo original"],
    ["Metodo", "Definiciones, transformaciones y método de control sintético"],
    ["SC_empleo", "Control sintético por sector: brecha Neuquén vs. gemelo, ajuste pre-boom y placebos"],
    ["SC_empleo_trayectorias", "Series trimestrales de Neuquén y su gemelo (variación % vs. 2013), por sector"],
    ["Pesos_gemelo", "Provincias que forman el gemelo y su peso, por sector (empleo y salarios)"],
    ["SC_salarios", "Control sintético de salarios por sector"],
    ["Robustez", "Placebo en el tiempo (2009), inicios alternativos (2012, 2015), pre-período desde 1997, leave-one-out, sin CABA/Bs. As."],
    ["Derrame_limpio", "Consumo local vs. sectores vinculados al petróleo; resto de la industria estricto"],
    ["Descomp_industria", "Contribución de cada rama a la variación del resto de la industria (Neuquén y Río Negro)"],
    ["Regresion_panel", "Regresión de panel provincia × año (apéndice): coeficientes, errores agrupados y wild bootstrap"],
    ["Nacional", "Producción de hidrocarburos, TCR multilateral y empleo industrial a nivel país (descriptivo)"],
    ["Panel_anual", "Panel provincia × año 2010–2025: empleo y salarios por sector, producción"],
    ["Produccion_mensual", "Producción mensual de petróleo y gas por provincia y tipo"],
    ["Empleo_trimestral", "Empleo por provincia, rama y trimestre (base de todo el análisis)"],
], columns=["Hoja", "Contenido"])

METODO = pd.DataFrame([
    ["Pregunta", "¿El boom de Vaca Muerta generó derrame (más empleo en otros sectores) o enfermedad holandesa local (achique de la industria) en Neuquén?"],
    ["Tratamiento", "Neuquén a partir de 2014T1 (despegue de la producción no convencional). Robustez: 2012 y 2015."],
    ["Resultado", "Log del empleo asalariado registrado privado por sector; promedio móvil de 4 trimestres; normalizado a 0 en 2013 (en las hojas, variación % = exp(log) - 1)."],
    ["Control sintético", "Pesos w >= 0 que suman 1 sobre provincias donantes, elegidos para minimizar el error cuadrático entre Neuquén y el gemelo en 2005T1–2013T4 (Abadie, Diamond y Hainmueller, 2010)."],
    ["Donantes", "Todas las provincias excepto Neuquén, productoras de petróleo (Chubut, Santa Cruz, Tierra del Fuego, Mendoza, Río Negro, La Pampa) y mineras (Catamarca, San Juan, Salta, Jujuy). Quedan 13 donantes."],
    ["Brecha", "Neuquén menos gemelo, en el último trimestre (2026T1), expresada en %."],
    ["Placebos en el espacio", "Se repite el ejercicio tratando a cada donante como si hubiera tenido el boom. Ranking según cociente RMSPE post/pre. Puesto 1 de 14 = efecto más grande; p-valor = puesto/14 (mínimo 0,07)."],
    ["Placebo en el tiempo", "Tratamiento ficticio en 2009T1 con pre-período 2005–2008, evaluado hasta 2013T4 (antes del boom real)."],
    ["Consumo local", "Comercio (G), hoteles y restaurantes (H), enseñanza (M), salud (N), servicios comunitarios y personales (O)."],
    ["Vinculados al petróleo", "Construcción (F), transporte terrestre y por ductos (60), alquiler de maquinaria (71), servicios a empresas (74)."],
    ["Industria proveedora", "Metales comunes (27), productos de metal (28), maquinaria y equipo (29)."],
    ["Resto de la industria estricto", "Industria (15–37) sin 23–29 (refinación, química, plásticos, minerales no metálicos, metales, productos de metal, maquinaria)."],
    ["Celdas s.d.", "Secreto estadístico (pocas empresas): se tratan como dato faltante; en sumas de subramas, como 0."],
    ["Regresión de panel", "log(empleo) = b · producción por trabajador de 2013 (cientos de m3 de petróleo equivalente) + efectos fijos de provincia y año; errores agrupados por provincia y p-valores por wild cluster bootstrap (pesos de Webb, 999 repeticiones)."],
    ["Gas a petróleo equivalente", "1.000 m3 de gas = 0,935 m3 de petróleo equivalente."],
], columns=["Concepto", "Definición"])


def resumen():
    sc = pd.read_csv(P / "resultados_control_sintetico.csv").set_index("sector")
    dl = pd.read_csv(P / "resultados_derrame_limpio.csv").set_index("grupo")
    sal = pd.read_csv(P / "resultados_sc_salarios.csv").set_index("sector")
    nat = pd.read_csv(P / "nacional_trimestral.csv", index_col=0)
    en = pd.read_csv(P / "produccion_petroleo_gas_provincia_mes.csv", parse_dates=["fecha"])
    nq = en[en.provincia == "Neuquén"].set_index("fecha").Petroleo_Total_m3
    e = pd.read_csv(P / "empleo_provincia_trimestre_rama.csv")
    tot = e[e.codigo == "TOTAL"].assign(g=lambda d: d.provincia.eq("Neuquen")).groupby(["g", "trimestre"]).empleo.sum().unstack()
    r = [
        ["Producción de petróleo de Neuquén, promedio mensual 2013 (miles de m3)", nq["2013"].mean() / 1e3, "Produccion_mensual"],
        ["Producción de petróleo de Neuquén, oct-2026 (miles de m3)", nq.iloc[-1] / 1e3, "Produccion_mensual"],
        ["Empleo total registrado, Neuquén, var. % 2013T4–2026T1", (tot.loc[True, "2026Q1"] / tot.loc[True, "2013Q4"] - 1) * 100, "Empleo_trimestral"],
        ["Empleo total registrado, resto del país, var. % 2013T4–2026T1", (tot.loc[False, "2026Q1"] / tot.loc[False, "2013Q4"] - 1) * 100, "Empleo_trimestral"],
        ["Brecha vs. gemelo: empleo total sin petróleo (%)", sc.loc["no_petroleo", "efecto_2026T1_pct"], "SC_empleo"],
        ["Brecha vs. gemelo: consumo local (%)", dl.loc["consumo_local", "brecha_2026T1_pct"], "Derrame_limpio"],
        ["Puesto de Neuquén en placebos, consumo local (de 14)", dl.loc["consumo_local", "rank"], "Derrame_limpio"],
        ["Brecha vs. gemelo: comercio minorista (%)", dl.loc["comercio_minorista", "brecha_2026T1_pct"], "Derrame_limpio"],
        ["Brecha vs. gemelo: resto de la industria estricto (%)", dl.loc["ind_resto_estricto", "brecha_2026T1_pct"], "Derrame_limpio"],
        ["Puesto en placebos, resto de la industria estricto (de 14)", dl.loc["ind_resto_estricto", "rank"], "Derrame_limpio"],
        ["Brecha salarial vs. gemelo, total, promedio 2022–2026 (%)", sal.loc["total", "brecha_prom_2022_26_pct"], "SC_salarios"],
        ["Puesto en placebos, salario total (de 13)", sal.loc["total", "rank"], "SC_salarios"],
        ["Error de ajuste pre-boom (RMSPE, log), consumo local", dl.loc["consumo_local", "rmspe_pre"], "Derrame_limpio"],
        ["Producción nacional de hidrocarburos, último trimestre (índice 2013 = 100)", nat.idx_produccion_m3oe.dropna().iloc[-1], "Nacional"],
        ["TCR multilateral, último trimestre (índice 2013 = 100)", nat.idx_itcrm.dropna().iloc[-1], "Nacional"],
        ["Empleo industrial nacional, último trimestre (índice 2013 = 100)", nat.idx_empleo_industria.dropna().iloc[-1], "Nacional"],
    ]
    return pd.DataFrame(r, columns=["Indicador", "Valor", "Hoja de origen"]).round(3)


def trayectorias():
    T = pd.read_csv(P / "trayectorias_control_sintetico.csv", header=[0, 1], index_col=0)
    out = pd.DataFrame(index=T.index)
    for s in T.columns.levels[0]:
        out[f"{s}_neuquen_%"] = pct(T[(s, "neuquen")]); out[f"{s}_gemelo_%"] = pct(T[(s, "sintetico")])
        out[f"{s}_brecha_%"] = pct(T[(s, "neuquen")] - T[(s, "sintetico")])
    for g in ["consumo_local", "ind_resto_estricto"]:
        t = pd.read_csv(P / f"trayectoria_sc_{g}.csv", index_col=0)
        out[f"{g}_neuquen_%"] = pct(t.neuquen); out[f"{g}_gemelo_%"] = pct(t.sintetico)
        out[f"{g}_brecha_%"] = pct(t.neuquen - t.sintetico)
    return out.round(2).rename_axis("trimestre").reset_index()


def sal_tray():
    T = pd.read_csv(P / "trayectorias_sc_salarios.csv", header=[0, 1], index_col=0)
    out = pd.DataFrame(index=T.index)
    for s in T.columns.levels[0]:
        out[f"{s}_brecha_%"] = pct(T[(s, "neuquen")] - T[(s, "sintetico")])
    return out.round(2).rename_axis("trimestre").reset_index()


def pesos():
    a = pd.read_csv(P / "pesos_gemelo_empleo.csv").assign(variable="empleo")
    b = pd.read_csv(P / "pesos_gemelo_salarios.csv").assign(variable="salario")
    d = pd.concat([a, b]); d = d[d.peso > 0.005]
    return d[["variable", "sector", "provincia", "peso"]].round(3).sort_values(["variable", "sector", "peso"], ascending=[True, True, False])


def verificacion():
    """Gemelo de consumo local recalculado con fórmulas de Excel (SUMAPRODUCTO) a partir de las series de cada provincia."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("m05", BASE / "code" / "05_control_sintetico.py")
    m05 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m05)
    e = pd.read_csv(P / "empleo_provincia_trimestre_rama.csv"); e["provincia"] = e.provincia.replace(m05.NORM)
    w = e.pivot_table(index=["provincia", "trimestre"], columns="codigo", values="empleo", aggfunc="sum")
    v = w[["G", "H", "M", "N", "O"]].sum(axis=1, min_count=1)
    y = np.log(v.where(v > 0)).unstack("provincia"); y.index = pd.PeriodIndex(y.index, freq="Q")
    y = y.loc["2004Q1":].rolling(4).mean().iloc[3:]; y = y - y.loc["2013Q1":"2013Q4"].mean()
    t = pd.read_csv(P / "trayectoria_sc_consumo_local.csv", index_col=0)
    return y, t


sheets = {
    "Indice": INDICE, "Resumen": resumen(), "Fuentes": FUENTES, "Metodo": METODO,
    "SC_empleo": pd.read_csv(P / "resultados_control_sintetico.csv").round(3),
    "SC_empleo_trayectorias": trayectorias(),
    "Pesos_gemelo": pesos(),
    "SC_salarios": pd.read_csv(P / "resultados_sc_salarios.csv").round(3),
    "SC_salarios_trayectorias": sal_tray(),
    "Robustez": pd.read_csv(P / "resultados_robustez.csv").round(2),
    "Derrame_limpio": pd.read_csv(P / "resultados_derrame_limpio.csv").round(3),
    "Descomp_industria": pd.read_csv(P / "descomposicion_resto_industria.csv").round(2),
    "Regresion_panel": pd.read_csv(P / "resultados_regresiones.csv").round(4),
    "Nacional": pd.read_csv(P / "nacional_trimestral.csv").round(2),
    "Panel_anual": pd.read_csv(P / "panel_provincia_anio.csv").round(3),
    "Produccion_mensual": pd.read_csv(P / "produccion_petroleo_gas_provincia_mes.csv"),
    "Empleo_trimestral": pd.read_csv(P / "empleo_provincia_trimestre_rama.csv"),
}
with pd.ExcelWriter(OUT, engine="openpyxl") as xw:
    for name, df in sheets.items():
        df.to_excel(xw, sheet_name=name, index=False)

wb = load_workbook(OUT)
head = PatternFill("solid", fgColor="DCE8F7")
for ws in wb.worksheets:
    for c in ws[1]:
        c.font = Font(bold=True); c.fill = head; c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    for j, col in enumerate(ws.iter_cols(min_row=1, max_row=min(ws.max_row, 200)), start=1):
        width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
        ws.column_dimensions[get_column_letter(j)].width = min(max(10, width + 2), 90 if ws.title in ("Indice", "Metodo", "Fuentes", "Resumen") else 40)
    if ws.title in ("Metodo", "Indice", "Fuentes"):
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
# ---- hoja de verificación con fórmulas
from scipy.optimize import minimize
y, t = verificacion()
import importlib.util
spec = importlib.util.spec_from_file_location("sc", BASE / "code" / "sc.py"); scm = importlib.util.module_from_spec(spec); spec.loader.exec_module(scm)
import importlib
m05s = importlib.util.spec_from_file_location("m05b", BASE / "code" / "05_control_sintetico.py"); m05b = importlib.util.module_from_spec(m05s); m05s.loader.exec_module(m05b)
donors = [c for c in y.columns if c not in m05b.EXCLUIR + ["Neuquén"] and y[c].notna().all()]
_, _, wts, _, _ = scm.fit(y, "Neuquén", donors, ("2005Q1", "2013Q4"), "2014Q1")
wts = wts[wts > 1e-4].sort_values(ascending=False)
ws = wb.create_sheet("Verificacion_gemelo", 1)
ws["A1"] = "Verificación del gemelo de CONSUMO LOCAL con fórmulas: gemelo = SUMAPRODUCTO(pesos; series de las provincias). Series: log del empleo, promedio móvil 4T, normalizado a 0 en 2013."
ws["A1"].font = Font(bold=True)
ws["A3"] = "Pesos del gemelo →"; ws["A3"].font = Font(bold=True)
cols = ["trimestre", "Neuquén"] + list(wts.index) + ["Gemelo (fórmula)", "Gemelo (código)", "Brecha % (fórmula)", "Neuquén % vs 2013", "Gemelo % vs 2013"]
for j, c in enumerate(cols, start=1):
    ws.cell(row=4, column=j, value=c).font = Font(bold=True); ws.cell(row=4, column=j).fill = head
for k, prov in enumerate(wts.index):
    ws.cell(row=3, column=3 + k, value=float(round(wts[prov], 6)))
nd = len(wts); cw0 = get_column_letter(3); cw1 = get_column_letter(2 + nd)
for i, q in enumerate(y.index, start=5):
    ws.cell(row=i, column=1, value=str(q))
    ws.cell(row=i, column=2, value=float(y.loc[q, "Neuquén"]))
    for k, prov in enumerate(wts.index):
        ws.cell(row=i, column=3 + k, value=float(y.loc[q, prov]))
    cg = 3 + nd
    ws.cell(row=i, column=cg, value=f"=SUMPRODUCT(${cw0}$3:${cw1}$3,{cw0}{i}:{cw1}{i})")
    ws.cell(row=i, column=cg + 1, value=float(t.loc[str(q), "sintetico"]) if str(q) in t.index else None)
    G = get_column_letter(cg)
    ws.cell(row=i, column=cg + 2, value=f"=(EXP(B{i}-{G}{i})-1)*100")
    ws.cell(row=i, column=cg + 3, value=f"=(EXP(B{i})-1)*100")
    ws.cell(row=i, column=cg + 4, value=f"=(EXP({G}{i})-1)*100")
for j in range(1, len(cols) + 1):
    ws.column_dimensions[get_column_letter(j)].width = 16
ws.freeze_panes = "B5"
wb.save(OUT)
wb.save(OUT)
print("OK", OUT, [ (n, len(d)) for n, d in sheets.items()])
