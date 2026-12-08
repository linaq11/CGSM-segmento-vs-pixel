# -*- coding: utf-8 -*-
r"""Figura 9 del Informe 2: segunda ronda, etiquetas v1.1 (las de la Tabla 9).
a) curva de aprendizaje de humedal sobre los 820 puntos; b) macro-F1 de los brazos principales en las dos rondas.
FUENTES (v1.1): 720 en informe2/v11_respaldo/, 820 en informe2_ampliada/v11_respaldo/ (copia del 2026-12-04 de los
resultados del 19-20 oct, ver ORIGEN.txt). Las carpetas raíz de informe2/ e informe2_ampliada/ son v1.3 desde el 22-23 oct
y no reproducen la Tabla 9; por eso la figura no las lee.
Estilo de revista: sin título dentro, letras de panel, leyenda fuera de los ejes.
SALIDA: figuras/fig9_segunda_ronda.png
USO: python 26_fig9_segunda_ronda.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import _leyenda_mayus  # noqa: F401  primera letra en mayúscula en las leyendas
import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
V720 = AQUI / "v11_respaldo"
V820 = AQUI.parent / "informe2_ampliada" / "v11_respaldo"
FIG = AQUI / "figuras"
plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9})
from coma_decimal import activar, num
activar()


def macro(dirn, archivo, brazo):
    d = pd.read_csv(dirn / archivo); return float(d.loc[d.brazo == brazo, "macro_f1_oof"].iloc[0])


def main():
    print("lee 720 de", V720); print("lee 820 de", V820)
    c = pd.read_csv(V820 / "curva_humedal_820.csv"); g = c.groupby("n_humedal").agg(["mean", "std"])
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.4), dpi=150, gridspec_kw={"width_ratios": [1, 1.4]})
    for col, nombre, color in (("f1_humedal", "F1 humedal herbáceo", "#b8a63c"), ("f1_degradado", "F1 manglar degradado", "#e6963c"), ("macro_f1", "macro-F1 (seis clases)", "#333333")):
        ax[0].errorbar(g.index, g[col]["mean"], yerr=g[col]["std"].fillna(0), fmt="o-", color=color, capsize=3, label=nombre)
    ax[0].set_xlabel("puntos de humedal herbáceo en la muestra"); ax[0].set_ylabel("F1 fuera de pliegue"); ax[0].set_xticks(sorted(g.index)); ax[0].set_ylim(0, 0.7); ax[0].grid(alpha=0.3)
    ax[0].axvline(73, color="grey", ls=":", lw=0.8); ax[0].text(74, 0.66, "muestra inicial", fontsize=8.5, color="grey", va="top")
    ax[0].legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=1, fontsize=12, frameon=False)
    ax[0].text(0.02, 0.98, "a", transform=ax[0].transAxes, fontweight="bold", fontsize=12, va="top")
    brazos = [("píxel unión", "pixel_2025_resumen.csv", "s2_mas_alphaearth"), ("SLIC 0,25 ha\nsegmento", "segmento_2025_resumen_slic_025ha.csv", "s2_mas_alphaearth"),
              ("SLIC 0,25 ha\npíxel + contexto", "segmento_2025_resumen_slic_025ha.csv", "pixel_mas_segmento"), ("Felzenszwalb 1 ha\nsegmento", "segmento_2025_resumen_felz_1ha.csv", "s2_mas_alphaearth"),
              ("píxel + Felzenszwalb\n0,25 y 1 ha", "multiescala_2025_resumen.csv", "pixel_mas_felz_025_1"), ("filtro 5x5", "filtro5_2025_resumen.csv", "pixel_union_filtro5"),
              ("SLIC 4 ha\nsegmento", "segmento_2025_resumen_slic_4ha.csv", "s2_mas_alphaearth"), ("SLIC 16 ha\nsegmento", "segmento_2025_resumen_slic_16ha.csv", "s2_mas_alphaearth"), ("SAM grueso\nsegmento", "segmento_2025_resumen_sam.csv", "s2_mas_alphaearth")]
    v720 = [macro(V720, a, b) for _, a, b in brazos]; v820 = [macro(V820, a, b) for _, a, b in brazos]; x = np.arange(len(brazos))
    for (n, _, _), a, b in zip(brazos, v720, v820):
        print("%-28s 720 %.3f  820 %.3f" % (n.replace("\n", " "), a, b))
    ax[1].bar(x - 0.2, v720, 0.4, color="#7a9cc6", label="muestra inicial: 720 puntos"); ax[1].bar(x + 0.2, v820, 0.4, color="#1f4e79", label="muestra ampliada: 820 puntos")
    ax[1].axhline(v720[0], color="#7a9cc6", ls="--", lw=0.8, label="píxel, muestra inicial"); ax[1].axhline(v820[0], color="#1f4e79", ls="--", lw=0.8, label="píxel, muestra ampliada")
    for i, (a, b) in enumerate(zip(v720, v820)):
        ax[1].text(i - 0.2, a + 0.005, num(a, 2), ha="center", fontsize=6.5); ax[1].text(i + 0.2, b + 0.005, num(b, 2), ha="center", fontsize=6.5)
    ax[1].set_xticks(x); ax[1].set_xticklabels([n.replace("\n", " ") for n, _, _ in brazos], fontsize=7, rotation=28, ha="right"); ax[1].set_ylim(0.3, 0.68); ax[1].set_ylabel("macro-F1 fuera de pliegue"); ax[1].grid(axis="y", alpha=0.3)
    ax[1].legend(loc="upper center", bbox_to_anchor=(0.5, -0.45), ncol=2, fontsize=12, frameon=False)
    ax[1].text(0.01, 0.98, "b", transform=ax[1].transAxes, fontweight="bold", fontsize=12, va="top")
    fig.tight_layout(); fig.savefig(FIG / "fig9_segunda_ronda.png", bbox_inches="tight"); plt.close(fig); print("fig9 escrita")


if __name__ == "__main__":
    main()
