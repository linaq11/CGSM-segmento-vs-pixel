# -*- coding: utf-8 -*-
r"""Análisis exploratorio de datos del Informe 2 (Anexo B): la muestra y las entradas, descriptivo y posterior.

ENTRADA: v11_respaldo/variables_2025_puntos.csv (720 puntos, etiquetas v1.1, 30 variables espectrales y 64 de AlphaEarth).
SALIDAS: eda_2025_clases.csv (por clase: n, bordes, medianas y rango intercuartílico de tres índices),
         eda_2025_redundancia.csv (|rho| de Spearman por grupo de pares y componentes principales para el 90 %),
         eda_2025_auc_humedal_degradado.csv (AUC univariada humedal frente a degradado, sin orientar),
         figuras/figB2_eda.png
USO: python -X utf8 33_eda.py
No cambia ningún resultado del informe: no hay prueba ni regla, solo descripción.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.decomposition import PCA
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

from coma_decimal import activar, num

activar()
AQUI = Path(__file__).resolve().parent
ENTRADA = AQUI / "v11_respaldo" / "variables_2025_puntos.csv"
plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9})
CLASES = ["agua", "manglar_intacto", "vegetacion_flotante", "manglar_degradado", "humedal_herbaceo", "otro"]
NOMBRE = {"agua": "agua", "humedal_herbaceo": "humedal herbáceo", "manglar_degradado": "manglar degradado", "manglar_intacto": "manglar intacto", "otro": "otro", "vegetacion_flotante": "vegetación flotante"}
COLOR = {"agua": "#3b6fc8", "humedal_herbaceo": "#c8c878", "manglar_degradado": "#e6963c", "manglar_intacto": "#146e28", "otro": "#b4b4b4", "vegetacion_flotante": "#8cc85a"}
INDICES = [("seca_NDVI", "NDVI seco"), ("seca_MNDWI", "MNDWI seco"), ("fen_NDVI_amp", "amplitud anual del NDVI")]


def main():
    d = pd.read_csv(ENTRADA)
    print("lee", ENTRADA, d.shape)
    esp = [c for c in d.columns if c.startswith(("seca_", "humeda_", "fen_"))]
    ae = [c for c in d.columns if c.startswith("A") and c[1:].isdigit()]
    assert len(d) == 720 and len(esp) == 30 and len(ae) == 64, (len(d), len(esp), len(ae))
    assert d[esp + ae].notna().all().all(), "hay valores faltantes"
    borde = d.borde_final.astype(str).str.lower().isin(["si", "sí"])
    assert borde.sum() == 208

    # 1. por clase
    filas = []
    for c in CLASES:
        q = d[d.clase_final == c]; b = borde[d.clase_final == c]
        f = dict(clase=c, n=len(q), borde=int(b.sum()), pct_borde=round(100 * b.mean(), 1))
        for v, _ in INDICES:
            f[v + "_med"], f[v + "_q1"], f[v + "_q3"] = q[v].median(), q[v].quantile(0.25), q[v].quantile(0.75)
        filas.append(f)
    T = pd.DataFrame(filas); T.to_csv(AQUI / "eda_2025_clases.csv", index=False)
    print(T[["clase", "n", "borde", "pct_borde", "seca_NDVI_med", "seca_MNDWI_med", "fen_NDVI_amp_med"]].round(3).to_string(index=False))

    # 2. redundancia entre variables
    rho = np.abs(spearmanr(d[esp + ae].to_numpy()).correlation)
    ne = len(esp); iu = np.triu_indices(ne, 1); ia = np.triu_indices(len(ae), 1)
    grupos = {"espectral": rho[:ne, :ne][iu], "AlphaEarth": rho[ne:, ne:][ia], "espectral frente a AlphaEarth": rho[:ne, ne:].ravel()}
    filas = []
    for g, r in grupos.items():
        filas.append(dict(grupo=g, pares=len(r), mediana_abs_rho=np.median(r), pct_mayor_0_8=100 * (r > 0.8).mean(), max_abs_rho=r.max()))
    for g, cols in (("espectral", esp), ("AlphaEarth", ae), ("unión", esp + ae)):
        x = StandardScaler().fit_transform(d[cols]); acum = np.cumsum(PCA().fit(x).explained_variance_ratio_)
        filas.append(dict(grupo="componentes para el 90 %: " + g, pares=len(cols), comp_90=int(np.searchsorted(acum, 0.90) + 1)))
    R = pd.DataFrame(filas); R.to_csv(AQUI / "eda_2025_redundancia.csv", index=False)
    print(R.round(3).to_string(index=False))

    # 3. separación univariada humedal frente a degradado
    q = d[d.clase_final.isin(["humedal_herbaceo", "manglar_degradado"])]; y = (q.clase_final == "manglar_degradado").astype(int)
    A = pd.DataFrame([dict(variable=v, grupo="espectral" if v in esp else "AlphaEarth", auc=max(a, 1 - a))
                      for v in esp + ae for a in [roc_auc_score(y, q[v])]]).sort_values("auc", ascending=False)
    A.to_csv(AQUI / "eda_2025_auc_humedal_degradado.csv", index=False)
    print("humedal frente a degradado, n =", len(q)); print(A.groupby("grupo").head(3).round(3).to_string(index=False))

    # figura
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.9), dpi=170, gridspec_kw={"width_ratios": [1, 1, 1.1]})
    for k, (v, nom) in enumerate(INDICES[:2]):
        ax = axs[k]; datos = [d.loc[d.clase_final == c, v] for c in CLASES]
        b = ax.boxplot(datos, patch_artist=True, widths=0.6, showfliers=False, medianprops=dict(color="black", lw=1.2))
        for caja, c in zip(b["boxes"], CLASES):
            caja.set_facecolor(COLOR[c]); caja.set_alpha(0.85)
        ax.set_xticks(range(1, len(CLASES) + 1)); ax.set_xticklabels([NOMBRE[c] for c in CLASES], rotation=35, ha="right", fontsize=7.5)
        ax.set_ylabel(nom); ax.grid(axis="y", alpha=0.3); ax.text(0.03, 0.97, "ab"[k], transform=ax.transAxes, fontweight="bold", fontsize=12, va="top")
    ax = axs[2]; bins = np.linspace(0, 1, 26)
    for (g, r), col in zip(grupos.items(), ("#b5651d", "#1f5fa8", "#7a7a7a")):
        ax.hist(r, bins=bins, density=True, histtype="step", lw=1.8, color=col, label="%s (%s pares)" % (g, format(len(r), ",").replace(",", ".")))
    ax.set_xlabel("|ρ| de Spearman entre pares de variables"); ax.set_ylabel("densidad"); ax.grid(alpha=0.3)
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1); ax.text(0.03, 0.97, "c", transform=ax.transAxes, fontweight="bold", fontsize=12, va="top")
    for a in axs:
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(AQUI / "figuras" / "figB2_eda.png", bbox_inches="tight"); print("figB2 escrita")


if __name__ == "__main__":
    main()
