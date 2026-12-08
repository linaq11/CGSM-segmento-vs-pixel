# -*- coding: utf-8 -*-
r"""Figura 8 del Informe 2: cambio 2021 a 2025 por píxel y por objeto en una ventana de 10 km x 10 km del complejo occidental.
Reproduce la figura hecha el 2026-10-19 en línea (sin script) a partir de las salidas de 15_cambio_objeto.py: misma ventana
(1.000 x 1.000 píxeles de 10 m centrados en 74,55 O, 10,80 N), mismos colores y misma regla de cambio por objeto (clase
mayoritaria de cada objeto de Felzenszwalb de 1 ha en cada fecha). Estilo de revista: sin título dentro, letras de panel,
leyenda fuera de los mapas. Las fracciones de cambio de la ventana se imprimen para el pie de figura.
ENTRADAS: datos/mapa_2021_modelo2021.tif, datos/mapa_2025_modelo2021.tif, datos/segmentos_felz_1ha.tif
SALIDA: figuras/fig8_cambio_objeto.png
USO: python 15b_fig8_cambio_objeto.py
"""
import importlib.util
import os

os.environ["PROJ_DATA"] = os.path.join(importlib.util.find_spec("rasterio").submodule_search_locations[0], "proj_data"); os.environ["PROJ_LIB"] = os.environ["PROJ_DATA"]
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import _leyenda_mayus  # noqa: F401  primera letra en mayúscula en las leyendas
import numpy as np
import rasterio
from matplotlib.patches import Patch
from pyproj import Transformer
from rasterio.transform import rowcol

AQUI = Path(__file__).resolve().parent
DATOS = AQUI / "datos"
FIG = AQUI / "figuras"
CENTRO = (-74.55, 10.80)       # lon, lat
L = 500                        # semilado en píxeles de 10 m: ventana de 10 km
COL = {1: (60, 110, 200), 2: (200, 200, 120), 3: (20, 110, 40), 4: (180, 180, 180)}
NOMBRE = {1: "agua", 2: "humedal herbáceo", 3: "manglar", 4: "otro"}
plt.rcParams.update({"font.size": 9})


def moda(seg, mapa):
    n = int(seg.max()) + 1; mejor = np.zeros(n, np.int64); cl = np.zeros(n, np.uint8)
    for c in range(1, 5):
        cnt = np.bincount(seg[(mapa == c) & (seg > 0)], minlength=n); g = cnt > mejor; cl[g] = c; mejor[g] = cnt[g]
    return cl


def rgb(m):
    out = np.zeros(m.shape + (3,), np.uint8)
    for k, v in COL.items():
        out[m == k] = v
    return out


def main():
    with rasterio.open(DATOS / "mapa_2021_modelo2021.tif") as s:
        m21 = s.read(1); trf = s.transform
    with rasterio.open(DATOS / "mapa_2025_modelo2021.tif") as s:
        m25 = s.read(1)
    with rasterio.open(DATOS / "segmentos_felz_1ha.tif") as s:
        seg = s.read(1).astype(np.int64)
    x, y = Transformer.from_crs(4326, 9377, always_xy=True).transform(*CENTRO); r0, c0 = rowcol(trf, x, y)
    w = (slice(r0 - L, r0 + L), slice(c0 - L, c0 + L)); a21, a25, sg = m21[w], m25[w], seg[w]
    dom = (a21 > 0) & (a25 > 0) & (sg > 0)
    o21, o25 = moda(sg, np.where(dom, a21, 0))[sg], moda(sg, np.where(dom, a25, 0))[sg]
    cpx = dom & (a21 != a25); cob = dom & (o21 != o25) & (o21 > 0) & (o25 > 0)
    print("ventana %d x %d px, fila %d, columna %d; dominio %.1f %%" % (a21.shape[0], a21.shape[1], r0, c0, 100 * dom.mean()))
    print("cambio por píxel: %.1f %% de la ventana; por objeto: %.1f %%" % (100 * cpx.sum() / dom.sum(), 100 * cob.sum() / dom.sum()))

    fig, axs = plt.subplots(2, 2, figsize=(10, 10.4), dpi=150)
    axs[0, 0].imshow(rgb(a21)); axs[0, 1].imshow(rgb(a25))
    for ax, cm in ((axs[1, 0], cpx), (axs[1, 1], cob)):
        im = np.full(cm.shape + (3,), 235, np.uint8); im[~dom] = 0; im[cm] = (200, 30, 30); ax.imshow(im)
    for ax, letra in zip(axs.ravel(), "abcd"):
        ax.set_axis_off()
        ax.text(0.015, 0.985, letra, transform=ax.transAxes, fontweight="bold", fontsize=13, va="top", ha="left",
                color="black", bbox=dict(boxstyle="square,pad=0.15", fc="white", ec="none", alpha=0.85))
    # barra de escala de 2 km en el panel a (1 px = 10 m)
    axs[0, 0].add_patch(plt.Rectangle((25, 905), 230, 80, fc="white", ec="none", alpha=0.85))
    axs[0, 0].plot([40, 240], [965, 965], color="black", lw=3, solid_capstyle="butt"); axs[0, 0].text(140, 948, "2 km", ha="center", va="bottom", fontsize=10)
    clases = [Patch(facecolor=np.array(COL[k]) / 255, label=NOMBRE[k]) for k in (1, 2, 3, 4)]
    cambio = [Patch(facecolor=(200 / 255, 30 / 255, 30 / 255), label="cambio de clase"), Patch(facecolor=(235 / 255,) * 3, edgecolor="0.6", label="sin cambio")]
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.legend(handles=clases, loc="lower center", bbox_to_anchor=(0.5, 0.05), ncol=4, fontsize=12, frameon=False, title="a, b: clase", title_fontsize=12)
    fig.legend(handles=cambio, loc="lower center", bbox_to_anchor=(0.5, -0.005), ncol=2, fontsize=12, frameon=False, title="c, d: 2021 frente a 2025", title_fontsize=12)
    fig.savefig(FIG / "fig8_cambio_objeto.png", bbox_inches="tight"); plt.close(fig); print("fig8 escrita")


if __name__ == "__main__":
    main()
