# -*- coding: utf-8 -*-
r"""Figura 10 del Informe 2: curva de eficiencia de etiquetas (PREREGISTRO_eficiencia_etiquetas.md).
Lee eficiencia_etiquetas_2025_resumen.csv (mediana y percentiles 2,5 y 97,5 entre 20 repeticiones por tamaño y entrada)
y dibuja dos paneles, v1.1 (principal) y v1.3 (sensibilidad), con el total de entrenamiento como último punto.
SALIDA: figuras/fig10_eficiencia_etiquetas.png
USO: python -X utf8 28_fig10_eficiencia.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import _leyenda_mayus  # noqa: F401  primera letra en mayúscula en las leyendas
import pandas as pd

AQUI = Path(__file__).resolve().parent; FIG = AQUI / "figuras"
plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9})
from coma_decimal import activar, num
activar()
ENTRADAS = [("s2_multitemporal", "espectral multitemporal (30)", "#b5651d", "o"), ("alphaearth", "AlphaEarth 2025 (64)", "#1f5fa8", "s"), ("s2_mas_alphaearth", "unión (94)", "#2a7d2a", "D")]
ORDEN = {"25": 0, "50": 1, "100": 2, "200": 3, "400": 4, "todo": 5}


def main():
    R = pd.read_csv(AQUI / "eficiencia_etiquetas_2025_resumen.csv"); R["n"] = R.n.astype(str); R["x"] = R.n.map(ORDEN)
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), dpi=170, sharey=True)
    for ax, ver, titulo in zip(axs, ("v11", "v13"), ("a) etiquetas v1.1 (principal)", "b) etiquetas v1.3 (sensibilidad)")):
        r = R[R.version == ver]
        finales = {e: float(r[(r.entrada == e) & (r.n == "todo")].mediana.iloc[0]) for e, *_ in ENTRADAS}
        orden = sorted(finales, key=finales.get); dy = {e: 0 for e in finales}
        for a, b in zip(orden, orden[1:]):                          # etiquetas finales a menos de 0,006: una baja y otra sube
            if finales[b] - finales[a] < 0.006:
                dy[a] -= 5; dy[b] += 5
        for e, nombre, color, marca in ENTRADAS:
            q = r[r.entrada == e].sort_values("x")
            ax.fill_between(q.x, q.p2_5, q.p97_5, color=color, alpha=0.12, lw=0)
            ax.plot(q.x, q.mediana, color=color, lw=2, marker=marca, ms=5, label=nombre)
            ax.annotate(num(q.mediana.iloc[-1], 3), (q.x.iloc[-1], q.mediana.iloc[-1]), xytext=(6, dy[e]), textcoords="offset points", fontsize=7.5, va="center", color="#333333")
        n_tot = int(round(r[r.n == "todo"].n_medio.iloc[0]))
        ax.set_xticks(range(6)); ax.set_xticklabels(["25", "50", "100", "200", "400", "total\n(~%d)" % n_tot])
        ax.set_xlabel("puntos de entrenamiento por pliegue"); ax.text(0.02, 0.98, titulo[0], transform=ax.transAxes, fontweight="bold", fontsize=12, va="top"); ax.grid(axis="y", alpha=0.3); ax.set_xlim(-0.3, 5.9)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axs[0].set_ylabel("macro-F1 fuera de pliegue (6 clases)"); fig.legend(*axs[0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(0.5, -0.06), ncol=3, fontsize=12, frameon=False)
    fig.tight_layout(); fig.savefig(FIG / "fig10_eficiencia_etiquetas.png", bbox_inches="tight"); print("fig10 escrita")


if __name__ == "__main__":
    main()
