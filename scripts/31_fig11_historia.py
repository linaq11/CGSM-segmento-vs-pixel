# -*- coding: utf-8 -*-
r"""Figura 11 del Informe 2: mediana de NDVI de época seca por lustro y clase v1.1 en los 880 puntos (Landsat Collection 2).
Entrada: AVANCE TESIS/CONDICION/landsat_historia_puntos.csv. SALIDA: figuras/fig11_historia_ndvi.png
USO: python -X utf8 31_fig11_historia.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import _leyenda_mayus  # noqa: F401  primera letra en mayúscula en las leyendas
import pandas as pd

AQUI = Path(__file__).resolve().parent; T = AQUI.parent.parent / "AVANCE TESIS"
plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9})
from coma_decimal import activar, num
activar()
CL = [("manglar_intacto", "manglar intacto", "#146e28", "o"), ("humedal_herbaceo", "humedal herbáceo", "#a89a2a", "s"), ("manglar_degradado", "manglar degradado", "#e6963c", "D")]


def main():
    l = pd.read_csv(T / "CONDICION" / "landsat_historia_puntos.csv"); e = pd.read_csv(T / "MUESTRA_2025" / "etiquetas_2025_ampliada3.csv")[["id", "clase_final_v11"]]; d = l.merge(e, on="id")
    per = [c for c in d.columns if c.startswith("ndvi_")]; et = [c[5:].replace("_", "-") for c in per]
    fig, ax = plt.subplots(figsize=(7.2, 3.8), dpi=170)
    for c, nom, col, m in CL:
        q = d[d.clase_final_v11 == c][per]; x = range(len(per)); med = q.median().to_numpy()
        ax.fill_between(x, q.quantile(0.25).to_numpy(), q.quantile(0.75).to_numpy(), color=col, alpha=0.14, lw=0); ax.plot(x, med, color=col, lw=2, marker=m, ms=5, label=nom)
        ax.annotate(num(med[-1], 2), (len(per) - 1, med[-1]), xytext=(6, 0), textcoords="offset points", fontsize=7.5, va="center", color="#333333")
    ax.set_xticks(range(len(per))); ax.set_xticklabels(et, rotation=30, ha="right"); ax.set_ylabel("NDVI, mediana de diciembre a abril"); ax.set_xlim(-0.3, len(per) - 0.4)
    ax.grid(axis="y", alpha=0.3); ax.legend(loc="lower right", fontsize=9.5, framealpha=0.9)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(AQUI / "figuras" / "fig11_historia_ndvi.png", bbox_inches="tight"); print("fig11 escrita")


if __name__ == "__main__":
    main()
