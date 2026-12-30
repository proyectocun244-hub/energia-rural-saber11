"""Dibuja el esquema estrella del modelo dimensional (data/dw/) y lo guarda en results/figures/FA2_06_esquema_estrella.png/svg.

Uso (desde la raíz del repositorio, después de ejecutar el cuaderno ACA2):  python docs/esquema_estrella.py
"""
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
with sqlite3.connect(ROOT / "data/dw/modelo_dimensional.sqlite") as con:
    cols = {t: [r[1] for r in con.execute(f"PRAGMA table_info({t})")] for (t,) in
            con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    filas = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in cols}

POS = {"fact_saber11_rural": (0.16, 0.50), "fact_cobertura": (0.84, 0.50), "dim_municipio": (0.46, 0.86),
       "dim_tiempo": (0.50, 0.50), "dim_banda_icee": (0.50, 0.13), "dim_region": (0.90, 0.88)}
ENLACES = [("fact_saber11_rural", "dim_municipio", "cod_mpio"), ("fact_saber11_rural", "dim_tiempo", "anio"),
           ("fact_saber11_rural", "dim_banda_icee", "id_banda"), ("fact_cobertura", "dim_municipio", "cod_mpio"),
           ("fact_cobertura", "dim_tiempo", "anio"), ("fact_cobertura", "dim_banda_icee", "id_banda"),
           ("dim_municipio", "dim_region", "region")]

fig, ax = plt.subplots(figsize=(11, 7.2))
ax.set_xlim(-0.1, 1.1); ax.set_ylim(-0.08, 1.08); ax.axis("off")
for a, b, llave in ENLACES:
    (x1, y1), (x2, y2) = POS[a], POS[b]
    ax.plot([x1, x2], [y1, y2], color="#8a8984", lw=1.2, zorder=1)
    ax.text(x1 + 0.45 * (x2 - x1), y1 + 0.45 * (y2 - y1), llave, fontsize=7.5, color="#555", ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=1), zorder=2)
for t, (x, y) in POS.items():
    hecho = t.startswith("fact")
    campos = cols[t] if len(cols[t]) <= 9 else cols[t][:8] + [f"… (+{len(cols[t]) - 8})"]
    alto = 0.05 + 0.028 * len(campos); ancho = 0.25
    ax.add_patch(FancyBboxPatch((x - ancho / 2, y - alto / 2), ancho, alto, boxstyle="round,pad=0.01",
                                fc="#dbe8f8" if hecho else "#f4f3ef", ec="#2a78d6" if hecho else "#8a8984", lw=1.4, zorder=3))
    ax.text(x, y + alto / 2 - 0.025, f"{t}  ({filas[t]:,} filas)".replace(",", "."), ha="center", va="center",
            fontsize=8.5, fontweight="bold", zorder=4)
    for i, c in enumerate(campos):
        ax.text(x - ancho / 2 + 0.012, y + alto / 2 - 0.058 - 0.028 * i, c, fontsize=7.5, va="center", zorder=4)
ax.set_title("Modelo dimensional (esquema estrella): dos tablas de hechos con grano municipio–año y cuatro dimensiones",
             fontsize=10.5, fontweight="bold")
for ext in ("png", "svg"):
    fig.savefig(ROOT / f"results/figures/FA2_06_esquema_estrella.{ext}", dpi=300, bbox_inches="tight", facecolor="white")
print("Listo: results/figures/FA2_06_esquema_estrella.png")
