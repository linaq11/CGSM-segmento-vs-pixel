# -*- coding: utf-8 -*-
"""Figura 2 del Informe 2 (Diseño experimental): flujo de trabajo en ocho etapas con sus productos.

Diseño propio, distinto del de la figura de flujo del informe de radar: dos filas. Arriba, las tres etapas de
preparación en secuencia, unidas por flechas horizontales; abajo, los cinco bloques de análisis, que parten de la
muestra y de los segmentos y no dependen entre sí. Cada tarjeta lleva un número en círculo, dos o tres frases cortas
y, al pie, una banda con el producto de la etapa. Dos colores: uno para preparación y otro para análisis.
Variante con miniaturas (argumento "miniaturas"): una imagen en cada etapa de preparación: el área completa de
datos/s2_2025_seca_rgb.tif (compuesto seco), el panel a completo de figuras/fig1_muestra_5c.png (puntos) y el panel b
de figuras/fig2_segmentaciones.png (SAM fino, ventana de 3 km). Solo la fila de arriba: abajo las tarjetas son demasiado angostas.
DATOS: ninguno más; los textos resumen el diseño del Informe 2 (2026-12-08). fig_flujo_miniaturas.png no se
distribuye, porque su miniatura de la muestra ubica los puntos.
SALIDA: figuras/fig_flujo.png o figuras/fig_flujo_miniaturas.png
USO: python -X utf8 34_figura_flujo.py [miniaturas]
"""
import os
import sys

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

AQUI = os.path.dirname(os.path.abspath(__file__))
MINIS = len(sys.argv) > 1 and sys.argv[1] == "miniaturas"
SALIDA = os.path.join(AQUI, "figuras", "fig_flujo_miniaturas.png" if MINIS else "fig_flujo.png")
MH = 1.0  # alto de la miniatura, pulgadas

TINTA = "#1c2326"
GRIS = "#6b7378"
BORDE = "#b8bfc2"
GRUPO = {  # color fuerte (barra, círculo) y tinte (banda de productos)
    "prep": ("#1f5a63", "#dcebec"),
    "anal": ("#9a5a2a", "#f3e6da"),
}

# (número, título, frases cortas, producto). Como en los flujos publicados, la banda nombra el producto, no tablas ni figuras.
PREP = [
    ("1", "Datos de entrada",
     ["Sentinel-2 y AlphaEarth, 2025", "PlanetScope, Landsat, Sentinel-1 y ECOSTRESS", "Referencias: INVEMAR, GMW y WorldCover"],
     "Entradas de 30, 64\ny 94 variables"),
    ("2", "Muestra y validación",
     ["Interpretación a ciegas, 2025", "Seis y cinco clases", "Pliegues por bloques de 12 km"],
     "720 puntos\ny cinco pliegues"),
    ("3", "Segmentación",
     ["SAM, SLIC y Felzenszwalb", "De 139 a 0,25 ha", "Variables agregadas por segmento"],
     "Segmentos de\n10 segmentadores"),
]
ANAL = [
    ("4", "Segmento frente a píxel",
     ["Random Forest, tres brazos", "Permutación por bloques", "Bordes e interiores"],
     "Macro-F1 por brazo,\nborde e interior"),
    ("5", "Delimitación",
     ["Índice de Jaccard", "Corredor de 1 km"],
     "Acuerdo con\nINVEMAR y GMW"),
    ("6", "Transferencia y cambio",
     ["Entrena con 2021, evalúa con 2025", "Cambio por píxel y por objeto"],
     "Mapas de cambio\n2021 a 2025"),
    ("7", "Exploratorios",
     ["Redes, SAM y Prithvi-EO", "Sentinel-1 y ECOSTRESS", "Eficiencia de etiquetas"],
     "Comparaciones\nexploratorias"),
    ("8", "Humedal frente a degradado",
     ["100 puntos dirigidos", "Curva con 820 puntos", "Historia del NDVI en Landsat"],
     "Leyenda de\ncinco clases"),
]

W = 6.6
M = 0.05
GAP_T, GAP_B = 0.26, 0.09
FS_TIT, FS_TXT, FS_PROD, FS_ROT = 7.2, 6.5, 6.2, 6.6
LH_TIT, LH_TXT, LH_PROD = 0.12, 0.108, 0.104
BARRA, PAD, R = 0.035, 0.075, 0.072
SEPF = 0.045  # aire entre frases

wt = (W - 2 * M - GAP_T * (len(PREP) - 1)) / len(PREP)
wb = (W - 2 * M - GAP_B * (len(ANAL) - 1)) / len(ANAL)


_fig_med = plt.figure(figsize=(W, 2))
_rend = _fig_med.canvas.get_renderer()


def ancho_in(s, fs, negrita=False):
    t = _fig_med.text(0, 0, s, fontsize=fs, fontweight="bold" if negrita else "normal")
    w = t.get_window_extent(_rend).width / _fig_med.dpi
    t.remove()
    return w


def envolver(texto, maximo, fs, negrita=False):
    """Ajuste de línea medido con el ancho real del texto, no por número de caracteres."""
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = (actual + " " + palabra).strip()
        if actual and ancho_in(prueba, fs, negrita) > maximo:
            lineas.append(actual)
            actual = palabra
        else:
            actual = prueba
    return lineas + [actual]


def preparar(etapas, ancho, mini=False):
    out = []
    for num, tit, txt, prod in etapas:
        lt = envolver(tit, ancho - (0.06 + 2 * R + 0.06) - 0.07, FS_TIT, True)
        lb = []
        for j, frase in enumerate(txt):
            for k, ln in enumerate(envolver(frase, ancho - 0.17, FS_TXT)):
                lb.append((ln, j > 0 and k == 0))
        lp = prod.split("\n")
        h_cab = max(2 * R, LH_TIT * len(lt))
        h_prod = 0.07 + LH_PROD * len(lp)
        alto = BARRA + PAD + h_cab + 0.07 + LH_TXT * len(lb) + SEPF * sum(n for _, n in lb) + 0.08 + h_prod
        if mini:
            alto += MH + 0.08
        out.append(dict(num=num, lt=lt, lb=lb, lp=lp, h_cab=h_cab, h_prod=h_prod, alto=alto, ancho=ancho))
    # misma cabecera en toda la fila, para que los textos empiecen a la misma altura
    hc = max(c["h_cab"] for c in out)
    for c in out:
        c["alto"] += hc - c["h_cab"]
        c["h_cab"] = hc
    return out


fila_t = preparar(PREP, wt, MINIS)
fila_b = preparar(ANAL, wb)
plt.close(_fig_med)


def recorte(arr, aspecto, fx, fy, fw):
    """Recorta arr alrededor de (fx, fy), en fracciones, con ancho fw de la imagen y la proporción pedida."""
    h, w = arr.shape[:2]
    cw = int(w * fw); ch = int(cw / aspecto)
    x0 = int(min(max(fx * w - cw / 2, 0), w - cw)); y0 = int(min(max(fy * h - ch / 2, 0), h - ch))
    return arr[y0:y0 + ch, x0:x0 + cw]


if MINIS:
    import rasterio
    from PIL import Image
    asp = (wt - 0.14) / MH
    with rasterio.open(os.path.join(AQUI, "datos", "s2_2025_seca_rgb.tif")) as src:
        f = 900 / src.width
        rgb = src.read([1, 2, 3], out_shape=(3, int(src.height * f), 900)).transpose(1, 2, 0)
    fig1 = np.asarray(Image.open(os.path.join(AQUI, "figuras", "fig1_muestra_5c.png")).convert("RGB"))[15:650, 15:770]
    def sin_negro(im):  # fuera del área de estudio el raster y la figura 1 son negros; se pasa a blanco
        im = im.copy(); im[im.astype(int).sum(axis=2) < 20] = 255
        return im
    # área de estudio y muestra completas; la segmentación en su ventana de 3 km, porque a escala de toda el área
    # los segmentos de 0,25 a 1 ha no se verían
    fila_t[0]["img"] = sin_negro(rgb)
    fila_t[1]["img"] = sin_negro(fig1)
    fila_t[2]["img"] = np.asarray(Image.open(os.path.join(AQUI, "figuras", "fig2_segmentaciones.png")).convert("RGB"))[55:537, 575:1057]

hT = max(c["alto"] for c in fila_t)
hB = max(c["alto"] for c in fila_b)

# alturas de arriba hacia abajo, en pulgadas (1 unidad = 1 pulgada)
ROT = 0.20      # rótulo de fila
CONEX = 0.50    # zona entre filas: rótulo, bus y flechas
H = 0.04 + ROT + hT + CONEX + hB + 0.04

fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off"); ax.set_aspect("auto")
textos = []


def tarjeta(x0, ytop, alto, c, grupo):
    fuerte, tinte = GRUPO[grupo]
    w = c["ancho"]
    ax.add_patch(Rectangle((x0, ytop - alto), w, alto, fc="white", ec=BORDE, lw=0.6))
    ax.add_patch(Rectangle((x0, ytop - BARRA), w, BARRA, fc=fuerte, ec="none"))
    yc = ytop - BARRA - PAD - R
    ax.add_patch(Circle((x0 + 0.06 + R, yc), R, fc=fuerte, ec="none"))
    ax.text(x0 + 0.06 + R, yc - 0.003, c["num"], ha="center", va="center", fontsize=6.8, fontweight="bold", color="white")
    xt = x0 + 0.06 + 2 * R + 0.06
    ycab = ytop - BARRA - PAD
    ytit = ycab - max(0, 2 * R - LH_TIT * len(c["lt"])) / 2
    for k, ln in enumerate(c["lt"]):
        textos.append((ax.text(xt, ytit - k * LH_TIT, ln, ha="left", va="top", fontsize=FS_TIT, fontweight="bold", color=TINTA), x0 + w))
    yy = ycab - c["h_cab"] - 0.07
    if c.get("img") is not None:
        ih, iw = c["img"].shape[:2]
        ancho_i = min(w - 0.14, MH * iw / ih)  # imagen completa, centrada, sin deformar
        x_i0 = x0 + (w - ancho_i) / 2; x_i1 = x_i0 + ancho_i
        ax.imshow(c["img"], extent=(x_i0, x_i1, yy - MH, yy), interpolation="lanczos", zorder=3)
        ax.add_patch(Rectangle((x_i0, yy - MH), x_i1 - x_i0, MH, fc="none", ec=BORDE, lw=0.5, zorder=4))
        yy -= MH + 0.08
    for ln, nueva in c["lb"]:
        if nueva:
            yy -= SEPF
        textos.append((ax.text(x0 + 0.07, yy, ln, ha="left", va="top", fontsize=FS_TXT, color=TINTA), x0 + w))
        yy -= LH_TXT
    yp = ytop - alto
    ax.add_patch(Rectangle((x0, yp), w, c["h_prod"], fc=tinte, ec="none"))
    ax.plot([x0, x0 + w], [yp + c["h_prod"]] * 2, color=fuerte, lw=0.6)
    for k, ln in enumerate(c["lp"]):
        textos.append((ax.text(x0 + w / 2, yp + c["h_prod"] - 0.04 - k * LH_PROD, ln, ha="center", va="top", fontsize=FS_PROD, color=fuerte, fontweight="bold"), x0 + w))
    ax.add_patch(Rectangle((x0, ytop - alto), w, alto, fc="none", ec=BORDE, lw=0.6))


def flecha(p, q, lw=0.8):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=7, lw=lw, color=TINTA, shrinkA=0, shrinkB=0))


# fila de preparación
y = H - 0.04
ax.text(M, y - 0.03, "Preparación, en secuencia", ha="left", va="top", fontsize=FS_ROT, style="italic", color=GRIS)
ytop_t = y - ROT
xs_t = [M + i * (wt + GAP_T) for i in range(len(PREP))]
for i, (x0, c) in enumerate(zip(xs_t, fila_t)):
    tarjeta(x0, ytop_t, hT, c, "prep")
    if i < len(PREP) - 1:
        ym = ytop_t - hT / 2
        flecha((x0 + wt + 0.03, ym), (x0 + wt + GAP_T - 0.03, ym))

# conexión: de la segmentación a los cinco bloques
yb_t = ytop_t - hT
ax.text(M, yb_t - 0.07, "Análisis, en bloques independientes que parten de la muestra y de los segmentos",
        ha="left", va="top", fontsize=FS_ROT, style="italic", color=GRIS)
ytop_b = yb_t - CONEX
xs_b = [M + i * (wb + GAP_B) for i in range(len(ANAL))]
cx_b = [x + wb / 2 for x in xs_b]
y_bus = ytop_b + 0.17
x_baja = xs_t[-1] + wt / 2
ax.plot([x_baja, x_baja], [yb_t, y_bus], color=TINTA, lw=0.9, solid_capstyle="butt")
ax.plot([cx_b[0], cx_b[-1]], [y_bus, y_bus], color=TINTA, lw=0.9, solid_capstyle="butt")
for cx in cx_b:
    flecha((cx, y_bus), (cx, ytop_b + 0.01))

for x0, c in zip(xs_b, fila_b):
    tarjeta(x0, ytop_b, hB, c, "anal")

fig.canvas.draw()
rend = fig.canvas.get_renderer()
malos = 0
for t, borde in textos:
    bb = t.get_window_extent(rend)
    if bb.x1 / fig.dpi > borde - 0.03:
        malos += 1
        print("DESBORDA: %s" % t.get_text()[:60])
fig.savefig(SALIDA, dpi=300)
print("ok", SALIDA, "%.2f x %.2f in" % (W, H), "desbordes:", malos)
