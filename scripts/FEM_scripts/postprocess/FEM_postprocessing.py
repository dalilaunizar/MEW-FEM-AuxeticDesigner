import sys

import numpy as np
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

# ==========================================
# USER INPUTS
# ==========================================
# INPUT FILE
if len(sys.argv) == 5:
    CSV_X_file = Path(sys.argv[1])

df_x = pd.read_csv(CSV_X_file)

# ==========================================
# SCAFFOLD DIMENSIONS (μm)
# ==========================================
# l0 length X ; w0 width Y ; t thickness 
if len(sys.argv) == 5:
    l0, w0, t = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])

# CALCULATE CROSS-SECTIONAL AREA (μm²)
At_x = w0 * t  # Área perpendicular al eje X


# ==========================================
# STRESS (kPa) & STRAIN (-)
# ==========================================
# Effective stress (kPa): 1e6 from mN/μm² (GPa) to kPa
# abs() bc RF in fixed borders is negative
df_x["sigma_x_kPa"] = (df_x["RF1_left"].abs() / At_x) * 1e6
#print(df_x["sigma_x_kPa"])

# Strain engineering (μm/μm)
df_x["eps_x"] = df_x["U1_right"] / l0
#print(df_x["eps_x"])


# ==========================================
# CALCULATE YOUNG'S MODULUS (kPa)
# ==========================================
# Curve tangent
df_x["E_tangent_x_kPa"] = np.gradient(df_x["sigma_x_kPa"], df_x["eps_x"])

# ==========================================
# FIND MAXIMUM YOUNG'S MODULUS (kPa) X DIR
# ==========================================
idx_sigma_x_peak = df_x["sigma_x_kPa"].idxmax()
asc_x = df_x.loc[:idx_sigma_x_peak]
print(f"Dir X: Emax searched up to eps = {asc_x['eps_x'].iloc[-1]:.4f} (stress peak)")

E_x_max = asc_x["E_tangent_x_kPa"].max()

idx_E_x_max = asc_x["E_tangent_x_kPa"].idxmax()
strain_x_Emax = df_x.loc[idx_E_x_max, "eps_x"]
stress_x_Emax = df_x.loc[idx_E_x_max, "sigma_x_kPa"]

print(f"Emax = {E_x_max:.2f} kPa")
print(f"Strain at Emax = {strain_x_Emax:.4f}")
print(f"Stress at Emax = {stress_x_Emax:.2f} kPa")

# AUXETIC MODULUS (kPa)
E_x_aux = E_x_max/2
print(f"E_aux en dirección X: {E_x_aux:.2f} kPa")   # print(df_x["E_tangent_x_kPa"].to_string())
# Point of Eaux: first point of the ascending phase (before Emax) where E reaches Eaux
_pre_x = df_x.loc[:idx_E_x_max]
idx_aux_x = _pre_x.index[_pre_x["E_tangent_x_kPa"] >= E_x_aux][0]
eps_x_aux = df_x.loc[idx_aux_x, "eps_x"]
sigma_x_aux = df_x.loc[idx_aux_x, "sigma_x_kPa"]
print(f"Strain at Eaux = {eps_x_aux:.4f}")


# ==========================================
# PLOT STRESS-STRAIN CURVE
# ==========================================
plt.figure(figsize=(8, 5))
plt.plot(df_x["eps_x"], df_x["sigma_x_kPa"],
    label=f"Direction X", linewidth=2)

plt.scatter(strain_x_Emax, stress_x_Emax,
            color="red", zorder=3,
            label=f"Emax = {E_x_max:.2f} kPa")
plt.scatter(eps_x_aux, sigma_x_aux,
            color="green", zorder=3,
            label=f"Eaux = {E_x_aux:.2f} kPa (ε aux = {eps_x_aux:.4f})")
plt.xlabel("Strain, ε [μm/μm]")
plt.ylabel("Stress, σ [kPa]")
plt.title("Biaxial Stress-Strain Curve of the Scaffold")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.6)
plt.tight_layout()
plt.show()

plt.figure(figsize=(8, 5))
plt.plot(df_x["eps_x"], df_x["E_tangent_x_kPa"],
    label=f"E", linewidth=2)
plt.axhline(y=E_x_aux, color="red", linestyle="--", linewidth=1.5, label="'E x aux' value")
plt.xlabel("Strain, ε [μm/μm]")
plt.ylabel("E [kPa]")
plt.title("Young Modulus of the X direction")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.6)
plt.tight_layout()
plt.show()
