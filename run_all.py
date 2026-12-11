"""Corre todo el análisis de punta a punta: python run_all.py"""
import subprocess, sys
from pathlib import Path
CODE = Path(__file__).resolve().parent / "code"
PASOS = ["01_build_panel.py", "02_fig_motivacion.py", "03_panel_anual.py", "04_regresiones.py",
         "05_control_sintetico.py", "06_fig_resultado.py", "07_salarios_sc.py", "08_robustez.py",
         "09_descomposicion.py", "10_fig_substack.py", "11_nacional.py", "12_planilla.py", "13_reporte_pdf.py"]
for p in PASOS:
    if not (CODE / p).exists():
        print("(falta)", p); continue
    print("==>", p, flush=True)
    subprocess.run([sys.executable, str(CODE / p)], check=True)
