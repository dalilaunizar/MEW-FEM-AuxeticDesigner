"""
main_postprocessing.py
1) Run odb-extract.py with Abaqus on the .odb file -> creates the CSV with RF and U
2) Asks for l0, w0 and t
3) Runs FEM_postprocessing.py -> Emax, Eaux, epsilon aux and the curves

Launch:  python main_postprocessing.py
"""
import subprocess
import sys
from pathlib import Path

# ==========================================
# USER INPUT: ruta del .odb
# ==========================================
project_dir = Path(__file__).resolve().parents[3]
odb_dir = project_dir / "output" / "SkinBottom-noOffset" / "SINV-FEM"
odb_file = odb_dir / "sinv_NoOff.odb"
# ==========================================

here = Path(__file__).resolve().parent
odb = Path(odb_file)
csv = odb.parent / f"RF_U_{odb.stem}.csv"    
if not odb.exists():
    sys.exit(f"No encuentro el .odb: {odb}")

# --- 1) odb-extract (necesita el Python de Abaqus) ---
print(f"\n[1/3] Extrayendo RF y U de {odb.name} ...")
cmd = f'abaqus python "{here / "odb-extract.py"}" "{odb}" "{csv}"'
if subprocess.run(cmd, shell=True).returncode != 0 or not csv.exists():
    sys.exit("odb-extract.py ha fallado: no se ha creado el CSV.")
print(f"CSV creado: {csv}")

# --- 2) dimensiones ---
print("\n[2/3] Dimensiones del scaffold (µm)")
l0 = float(input("  l0 (longitud X): ").replace(",", "."))
w0 = float(input("  w0 (anchura Y):  ").replace(",", "."))
t = float(input("  t  (grosor):     ").replace(",", "."))

# --- 3) postprocesado ---
print("\n[3/3] Postprocesado\n")
subprocess.run([sys.executable, str(here / "FEM_postprocessing.py"),
                str(csv), str(l0), str(w0), str(t)])