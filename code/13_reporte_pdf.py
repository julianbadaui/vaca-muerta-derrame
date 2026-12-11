"""Reporte PDF de resultados preliminares (para la reunión con el profesor)."""
import base64
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
P, F = BASE / "data" / "processed", BASE / "figures"
OUT = BASE / "reporte_resultados_preliminares.pdf"
img = lambda f: "data:image/png;base64," + base64.b64encode((F / f).read_bytes()).decode()
n0 = lambda v: f"{v:+.0f}%".replace("-", "−")
d1 = lambda v: f"{v:.1f}".replace(".", ",")

sc = pd.read_csv(P / "resultados_control_sintetico.csv").set_index("sector")
dl = pd.read_csv(P / "resultados_derrame_limpio.csv").set_index("grupo")
sal = pd.read_csv(P / "resultados_sc_salarios.csv").set_index("sector")
rob = pd.read_csv(P / "resultados_robustez.csv")
reg = pd.read_csv(P / "resultados_regresiones.csv")
dec = pd.read_csv(P / "descomposicion_resto_industria.csv")
pesos = pd.read_csv(P / "pesos_gemelo_empleo.csv")

NOM = {"total": "Empleo total", "no_petroleo": "Empleo total sin petróleo", "comercio": "Comercio",
       "construccion": "Construcción", "ind_proveedora": "Industria proveedora (metales, maquinaria)",
       "hoteles_rest": "Hoteles y restaurantes", "industria": "Industria total", "transporte": "Transporte",
       "serv_empresariales": "Servicios a empresas", "ind_resto": "Resto de la industria",
       "consumo_local": "Consumo local (comercio, hoteles, enseñanza, salud, serv. personales)",
       "comercio_minorista": "Comercio minorista",
       "vinculados_petroleo": "Vinculados al petróleo (construcción, transporte, alquiler de maquinaria, serv. a empresas)",
       "ind_resto_estricto": "Industria no vinculada al petróleo (estricta)", "petroleo": "Petróleo y gas",
       "ind_resto_estr": ""}

def tabla(head, rows, widths=None):
    th = "".join(f"<th{' style=\"width:'+w+'\"' if widths else ''}>{h}</th>" for h, w in zip(head, widths or [""] * len(head)))
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>"

def gem(s):
    g = pesos[(pesos.sector == s) & (pesos.peso >= 0.01)].sort_values("peso", ascending=False)
    return " · ".join(f"{r.provincia} {r.peso*100:.0f}%" for r in g.itertuples())

# Tabla 1: control sintético por sector
orden = ["no_petroleo", "comercio", "construccion", "ind_proveedora", "hoteles_rest", "industria", "transporte", "serv_empresariales", "ind_resto"]
t1 = tabla(["Sector", "Brecha 1T-2026", "Puesto (de 14)", "Error pre-boom", "Gemelo (principales provincias)"],
           [[NOM[s], n0(sc.loc[s, "efecto_2026T1_pct"]), f"{int(sc.loc[s,'rank'])}° de {int(sc.loc[s,'n_unidades'])}",
             f"{d1(sc.loc[s,'rmspe_pre']*100)}%", gem(s)] for s in orden],
           ["30%", "12%", "12%", "12%", "34%"])
# Tabla 2: derrame limpio
t2 = tabla(["Grupo", "Brecha 1T-2026", "Puesto", "Sacando cada donante", "Placebo 2009 (puesto)"],
           [[NOM[g], n0(dl.loc[g, "brecha_2026T1_pct"]), f"{int(dl.loc[g,'rank'])}° de {int(dl.loc[g,'n'])}",
             f"{n0(dl.loc[g,'loo_min'])} a {n0(dl.loc[g,'loo_max'])}",
             f"{n0(dl.loc[g,'placebo2009_brecha'])} ({int(dl.loc[g,'placebo2009_rank'])}°)"] for g in dl.index],
           ["38%", "13%", "13%", "18%", "18%"])
# Tabla 3: robustez
def rb(ch, s):
    r = rob[(rob.chequeo == ch) & (rob.sector == s)].iloc[0]
    if ch.startswith("leave"):
        return f"{n0(r['min'])} a {n0(r['max'])}"
    return f"{n0(r.brecha_final_pct)}" + (f" ({int(r['rank'])}°)" if pd.notna(r["rank"]) else "")
checks = [("placebo tiempo 2009", "Boom ficticio en 2009 (evaluado hasta 2013)"), ("inicio 2012", "Inicio del boom en 2012"),
          ("inicio 2015", "Inicio del boom en 2015"), ("pre desde 1997", "Período previo desde 1997"),
          ("leave-one-out (mín–máx)", "Sacando cada donante (rango)"), ("sin CABA ni Bs. As.", "Gemelo sin CABA ni Buenos Aires")]
base_row = ["<b>Base (boom desde 2014)</b>"] + [f"<b>{n0(sc.loc[s,'efecto_2026T1_pct'])} ({int(sc.loc[s,'rank'])}°)</b>" for s in ["no_petroleo", "comercio", "construccion", "ind_resto"]]
t3 = tabla(["Chequeo", "Empleo sin petróleo", "Comercio", "Construcción", "Resto de la industria"],
           [base_row] + [[lab] + [rb(c, s) for s in ["no_petroleo", "comercio", "construccion", "ind_resto"]] for c, lab in checks],
           ["36%", "16%", "16%", "16%", "16%"])
# Tabla 4: salarios
ordsal = ["total", "industria", "comercio", "construccion", "hoteles_rest", "transporte", "serv_empresariales"]
t4 = tabla(["Sector", "Brecha salarial prom. 2022–26", "Brecha último trimestre", "Puesto (de 13)", "Error pre-boom"],
           [[NOM[s].replace("Empleo total", "Total"), n0(sal.loc[s, "brecha_prom_2022_26_pct"]), n0(sal.loc[s, "brecha_2026T1_pct"]),
             f"{int(sal.loc[s,'rank'])}°", f"{d1(sal.loc[s,'rmspe_pre']*100)}%"] for s in ordsal],
           ["32%", "20%", "16%", "16%", "16%"])
# Tabla 5: descomposición
dec.columns = ["periodo", "codigo", "rama", "e0", "e1", "aporte_pp", "e2"]
def dtab(per):
    d = dec[dec.periodo == per].copy(); d = d[d.aporte_pp.abs() >= 1].sort_values("aporte_pp")
    return [[f"{r.rama}", f"{r.e0:,.0f}".replace(",", "."), f"{r.e1:,.0f}".replace(",", "."), f"{r.aporte_pp:+.1f}".replace(".", ",").replace("-", "−")] for r in d.itertuples()]
t5a = tabla(["Rama (Neuquén, 4T-2015 → 4T-2020)", "Empleo inicial", "Empleo final", "Aporte (pp)"], dtab("Neuquén 2015Q4-2020Q4"), ["52%", "16%", "16%", "16%"])
t5b = tabla(["Rama (Río Negro, 4T-2015 → 4T-2020)", "Empleo inicial", "Empleo final", "Aporte (pp)"], dtab("Río Negro 2015Q4-2020Q4"), ["52%", "16%", "16%", "16%"])
# Tabla 6: regresión de panel
rr = reg[reg.variable == "empleo"].set_index("sector")
t6 = tabla(["Sector (log empleo)", "β", "Error est. agrupado", "p habitual", "p wild bootstrap", "Obs."],
           [[NOM[s], f"{rr.loc[s,'coef_A']:.3f}".replace(".", ","), f"{rr.loc[s,'se_A']:.3f}".replace(".", ","),
             f"{rr.loc[s,'p_A']:.3f}".replace(".", ","), f"{rr.loc[s,'p_boot_A']:.3f}".replace(".", ","), int(rr.loc[s, "n_A"])]
            for s in ["total", "no_petroleo", "construccion", "industria", "ind_proveedora", "ind_resto", "comercio", "hoteles_rest", "transporte"]],
           ["34%", "11%", "17%", "13%", "15%", "10%"])
w_cl = "Tucumán 63,5% · Corrientes 34,0% · San Luis 2,5%"

html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<style>
@page {{ size: A4; margin: 18mm 17mm 18mm 17mm; }}
body {{ font-family: 'Inter','DejaVu Sans',sans-serif; color:#14213D; font-size:10.3pt; line-height:1.45; }}
h1 {{ font-size:20pt; margin:0 0 4px; }} h2 {{ page-break-after: avoid; break-after: avoid; font-size:13.5pt; margin:22px 0 6px; border-bottom:2px solid #2A78D6; padding-bottom:3px; }}
h3 {{ font-size:11pt; margin:14px 0 4px; }}
.sub {{ color:#52514e; font-size:10.5pt; margin-bottom:10px; }}
.keep {{ break-inside: avoid; page-break-inside: avoid; }}
table {{ break-inside: avoid; page-break-inside: avoid; width:100%; border-collapse:collapse; margin:6px 0 4px; font-size:9pt; }}
th {{ background:#DCE8F7; text-align:left; padding:5px 6px; font-weight:600; }}
td {{ padding:4px 6px; border-bottom:1px solid #E4E3DF; vertical-align:top; }}
img {{ width:100%; margin:6px 0; }}
.note {{ font-size:8.5pt; color:#52514e; }}
.box {{ background:#F3F6FA; border-left:4px solid #2A78D6; padding:8px 12px; margin:10px 0; }}
.box.warm {{ border-left-color:#C2501F; background:#FBF4F0; }}
.pb {{ page-break-before: always; }}
ul {{ margin:4px 0 4px 18px; padding:0; }} li {{ margin:2px 0; }}
</style></head><body>
<h1>¿Vaca Muerta derrama?</h1>
<div class="sub">Efectos locales del boom petrolero sobre el empleo en Neuquén: derrame o enfermedad holandesa. <b>Resultados preliminares</b> — Julián Badaui, Macroeconomía III, Maestría en Economía (UCEMA), diciembre de 2026.</div>

<div class="box"><b>Resumen.</b> Con un control sintético, el empleo registrado en los sectores de consumo local de Neuquén es <b>{n0(dl.loc['consumo_local','brecha_2026T1_pct'])}</b> mayor que en un “gemelo” sin Vaca Muerta (puesto 1 de 14 en los placebos; sin efecto en un placebo temporal en 2009). La industria no vinculada al petróleo no cayó frente al gemelo (puesto {int(dl.loc['ind_resto_estricto','rank'])} de 14: sin efecto distinguible) y los salarios no petroleros no subieron en términos relativos. Evidencia de <b>derrame local sin enfermedad holandesa local</b>.</div>

<h2>1. Pregunta y diseño</h2>
<p><b>Pregunta.</b> ¿El boom de hidrocarburos no convencionales de Neuquén (desde 2014) aumentó el empleo en otros sectores de la provincia (derrame) o achicó la industria no vinculada al petróleo (enfermedad holandesa local; Corden y Neary, 1982)?</p>
<p><b>Datos.</b> Asalariados registrados del sector privado y remuneraciones por provincia y rama CIIU a 2 dígitos (SIPA, Ministerio de Capital Humano – OEDE), trimestral 1996–2026. Producción mensual de petróleo y gas por provincia y tipo de recurso (Secretaría de Energía, vía Alphacast), 2010–2026.</p>
<p><b>Método.</b> Control sintético (Abadie, Diamond y Hainmueller, 2010). El “gemelo” de Neuquén es un promedio ponderado de provincias donantes, con pesos no negativos que suman 1 y que minimizan la distancia con la trayectoria de Neuquén en 2005–2013. Resultado: log del empleo, promedio móvil de 4 trimestres, normalizado a 2013. Donantes (13): Buenos Aires, CABA, Chaco, Córdoba, Corrientes, Entre Ríos, Formosa, La Rioja, Misiones, San Luis, Santa Fe, Santiago del Estero y Tucumán. Excluidas: provincias petroleras (Chubut, Santa Cruz, Tierra del Fuego, Mendoza, La Pampa), Río Negro (vecina, derrame directo) y mineras (Catamarca, San Juan, Salta, Jujuy).</p>
<p><b>Inferencia.</b> Placebos en el espacio: se repite el ejercicio con cada donante como si hubiera tenido el boom; se ordenan las 14 unidades por el cociente RMSPE post/pre. Puesto 1 equivale a p = 1/14 ≈ 0,07 (mínimo posible). Se agregan un placebo temporal (2009) y chequeos de robustez.</p>
<p class="note">Por qué no un panel: en una regresión provincia × año (apéndice, Tabla A1), toda la variación en producción la aporta Neuquén (cambio en producción por trabajador 2013–2025: Neuquén +4,0; resto entre −0,7 y 0). Con una sola unidad tratada, los errores agrupados están subestimados.</p>

<div class="keep"><h2>2. Motivación</h2>
<img src="{img('fig1_motivacion_neuquen.png')}"></div>

<h2 class="pb">3. Resultado principal: empleo por sector</h2>
<p><b>Tabla 1.</b> Neuquén vs. su gemelo, por sector (brecha en el 1T-2026; puesto de Neuquén en los placebos; error de ajuste 2005–2013).</p>
{t1}
<p class="note">Lectura: puesto 1–2 = efecto más grande que el de cualquier provincia sin boom; puesto 5 o más = no se distingue del ruido. El error pre-boom es el RMSPE en log (≈ % de desvío promedio).</p>
<img src="{img('fig2_control_sintetico.png')}">

<h2 class="pb">4. Derrame “limpio” vs. petróleo mal clasificado</h2>
<p>Parte del crecimiento de construcción y transporte puede ser actividad petrolera registrada en esas ramas. Por eso se separa el <b>consumo local</b>, donde es difícil que haya empleo petrolero “disfrazado”. Gemelo del consumo local: {w_cl}.</p>
<p><b>Tabla 2.</b> Consumo local, sectores vinculados al petróleo e industria no vinculada.</p>
{t2}
<img src="{img('fig_substack_resultado.png')}">
<div class="box">El consumo local es el resultado más sólido: puesto 1 de 14, se mantiene al sacar cada donante (27%–35%) y el placebo en 2009 da prácticamente cero. Los sectores vinculados al petróleo crecen más, pero su placebo 2009 queda primero: resultado menos limpio.</div>

<h2 class="pb">5. Robustez</h2>
<p><b>Tabla 3.</b> Brecha vs. gemelo al final del período (entre paréntesis, puesto en los placebos).</p>
{t3}
<p class="note">El placebo 2009 usa un pre-período 2005–2008 y evalúa la brecha en 2013T4, antes del boom real: un valor cercano a cero o negativo indica que no había una divergencia previa a favor de Neuquén.</p>

<div class="keep"><h2>6. Mecanismo: salarios</h2>
<p><b>Tabla 4.</b> Control sintético de la remuneración promedio (nominal) por sector. La inflación nacional se cancela porque el gemelo es un promedio de provincias.</p>
{t4}
<div class="box warm">Ningún sector no petrolero muestra una suba salarial relativa robusta (puestos 3 a 11 de 13). Sin presión salarial no opera el canal de costos de la enfermedad holandesa; es compatible con una oferta de trabajo elástica (migración hacia Neuquén). Advertencia: con inflación alta el ajuste pre-boom de salarios es peor que el de empleo.</div></div>

<h2 class="pb">7. ¿Qué pasó con el resto de la industria en 2016–2020?</h2>
<p><b>Tabla 5.</b> Contribución de cada rama a la variación del empleo del resto de la industria (ramas con aporte de al menos 1 punto).</p>
{t5a}
{t5b}
<p class="note">La caída en Neuquén se concentra en alimentos y en refinación (esta última es del propio sector petrolero). En Río Negro, en el mismo período, el empleo en alimentos creció: no fue una crisis regional de la fruticultura. Puede ser un efecto transitorio del boom o relocalización de empresas; con estos datos no se distingue.</p>

<h2 class="pb">8. Contexto nacional (descriptivo)</h2>
<img src="{img('fig3_nacional.png')}">
<p class="note">La comparación entre provincias mide un efecto local y relativo: si el boom aprecia el tipo de cambio real y afecta a la industria de todo el país, también afecta al gemelo. Este gráfico no permite atribuir causalidad.</p>

<h2>9. Limitaciones y preguntas abiertas</h2>
<ul>
<li><b>Inferencia:</b> con 14 unidades el p-valor mínimo es 0,07.</li>
<li><b>Efecto relativo:</b> los donantes pueden estar afectados por la enfermedad holandesa nacional (violación de SUTVA).</li>
<li><b>Solo empleo registrado:</b> no capta informalidad (extensión posible con EPH, Neuquén–Plottier).</li>
<li><b>Empleo no es bienestar:</b> parte del crecimiento es migración.</li>
<li><b>Gemelos endebles</b> en industria proveedora (La Rioja, Santiago del Estero) y en el resto de la industria (94% CABA).</li>
<li><b>Versión simple del método:</b> el gemelo se ajusta solo con la trayectoria del resultado; podrían agregarse covariables.</li>
</ul>

<h2 class="pb">Apéndice. Regresión de panel provincia × año (2010–2025)</h2>
<p><b>Tabla A1.</b> log(empleo del sector)<sub>pt</sub> = β · producción de hidrocarburos por trabajador registrado de 2013 (cientos de m³ de petróleo equivalente)<sub>pt</sub> + efectos fijos de provincia y de año. Errores agrupados por provincia (24) y p-valores por wild cluster bootstrap (pesos de Webb, 999 repeticiones).</p>
{t6}
<p class="note">Los p-valores habituales son casi todos cero y los del bootstrap, en general, altos: con una sola unidad que aporta variación, la incertidumbre no se puede medir bien con este diseño. Los signos coinciden con el control sintético.</p>

<h2>Fuentes, replicación y uso de IA</h2>
<p class="note">Datos: Ministerio de Capital Humano – OEDE/SIPA (empleo y remuneraciones por provincia y rama, https://www.argentina.gob.ar/trabajo/estadisticas/oede-estadisticas-provinciales); Secretaría de Energía (producción de petróleo y gas por provincia y tipo, vía Alphacast); BCRA (ITCRM). Código y datos replicables (Python): todos los números de este reporte se regeneran con <i>run_all.py</i> y están en la planilla <i>resultados_vaca_muerta.xlsx</i>. Referencias: Abadie, Diamond y Hainmueller (2010), JASA; Abadie (2021), JEL; Allcott y Keniston (2018), REStud; Cameron, Gelbach y Miller (2008), REStat; Corden y Neary (1982), Economic Journal; MacKinnon y Webb (2017), J. Applied Econometrics. Uso de IA: se usó Claude (Anthropic) como asistente para la elección del método, la escritura del código y la propuesta de chequeos; la pregunta, los datos y la validación de cada decisión son del autor.</p>
</body></html>"""
(BASE / "reporte_tmp.html").write_text(html, encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.goto((BASE / "reporte_tmp.html").as_uri()); pg.wait_for_timeout(500)
    pg.pdf(path=str(OUT), format="A4", print_background=True, margin={"top": "18mm", "bottom": "18mm", "left": "17mm", "right": "17mm"})
    b.close()
(BASE / "reporte_tmp.html").unlink()
print("OK", OUT)
