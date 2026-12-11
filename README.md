# ¿Vaca Muerta derrama? Efectos locales del boom petrolero en Neuquén

Trabajo final – Macroeconomía III, Maestría en Economía (UCEMA), 2026. Autor: Julián Badaui.

**Pregunta.** ¿El boom de Vaca Muerta generó derrame (más empleo en otros sectores de Neuquén) o enfermedad holandesa local (achique de la industria que no está vinculada al petróleo)?

**Método.** Control sintético (Abadie, Diamond y Hainmueller, 2010): se construye un "gemelo" de Neuquén con provincias sin booms petroleros ni mineros que replica su empleo en 2005–2013, y se compara su evolución con la de Neuquén desde 2014. Inferencia con placebos en el espacio y en el tiempo, más chequeos de robustez.

## Paper

El paper está en [`paper/paper.pdf`](paper/paper.pdf) (fuente LaTeX: `paper/paper.tex`; se compila con `latexmk -pdf paper.tex` dentro de `paper/`).

## Cómo replicar

```bash
pip install -r requirements.txt
python run_all.py
```

Genera las series procesadas (`data/processed/`), los gráficos (`figures/`) y la planilla con todos los resultados (`resultados_vaca_muerta.xlsx`).

## Datos (`data/raw/`)

| Archivo | Contenido | Fuente |
|---|---|---|
| `prov_empleo_trim_2dig.xlsx` | Asalariados registrados del sector privado por provincia y rama (2 dígitos), trimestral 1996–2026 | Ministerio de Capital Humano – OEDE/SIPA ([link](https://www.argentina.gob.ar/trabajo/estadisticas/oede-estadisticas-provinciales)) |
| `prov_remun_mensual_2dig.xlsx` | Remuneración promedio por provincia y rama, mensual 1995–2026 | Ídem |
| *(no incluido)* `depto_empleo_salarios_sector.csv` | Empleo por departamento, mensual 2019–2026. Solo exploratorio, no lo usa ningún script; no se sube por tamaño (22 MB). Se descarga del mismo portal | Ídem |
| `energia/prod_petroleo_gas_provincia_tipo.csv` | Producción mensual de petróleo y gas por provincia y tipo (convencional, shale, tight), 2010–2026 | Secretaría de Energía, vía Alphacast ([dataset original](https://datos.gob.ar/dataset/produccion-de-petroleo-y-gas-tablas-dinamicas)) |
| `itcrm_bcra_diario.csv` | Índice de tipo de cambio real multilateral, diario | BCRA, vía Alphacast |

Descargados entre el 29-nov y el 1-dic de 2026.

## Código (`code/`)

| Script | Qué hace |
|---|---|
| `01_build_panel.py` | Lee las planillas del OEDE y arma el panel provincia × trimestre × rama; ordena la producción |
| `02_fig_motivacion.py` | Figura 1: producción de Neuquén y crecimiento del empleo por sector vs. resto del país |
| `03_panel_anual.py` | Panel provincia × año 2010–2025 (empleo, salarios, producción) |
| `04_regresiones.py` | Regresión de panel con efectos fijos (apéndice); errores agrupados y wild cluster bootstrap |
| `05_control_sintetico.py` | Control sintético de empleo por sector + placebos en el espacio |
| `06_fig_resultado.py` | Figura 2: Neuquén vs. gemelo por sector |
| `07_salarios_sc.py` | Control sintético de salarios |
| `08_robustez.py` | Placebo en el tiempo, inicios alternativos, pre-período largo, leave-one-out, otros donantes |
| `09_descomposicion.py` | Descomposición del resto de la industria; consumo local vs. sectores vinculados al petróleo |
| `10_fig_substack.py` | Figura de resultado para el Substack |
| `11_nacional.py` | Sección nacional descriptiva (producción, TCR, empleo industrial) |
| `12_planilla.py` | Planilla Excel con todos los cálculos |
| `sc.py`, `econ.py`, `estilo.py` | Funciones de control sintético, econometría y estilo de gráficos |

## Uso de IA

Se usó Claude (Anthropic) como asistente de investigación: búsqueda de fuentes de datos, escritura y depuración del código, y revisión de la redacción. Las decisiones de pregunta, método e interpretación son del autor.
