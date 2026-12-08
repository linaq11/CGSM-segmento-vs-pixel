# -*- coding: utf-8 -*-
r"""Figura 1 del Informe 2: área de estudio (estilo artículo: sin título, leyenda fuera del mapa).

a) Localización: Colombia y el departamento del Magdalena (Natural Earth 1:50 m y 1:10 m, en disco).
b) Dominio analítico (AOI_tesis_CGSM_v1, 2.042 km²) sobre el compuesto seco de Sentinel-2 de 2025
   (datos/s2_2025_seca_8bit.tif, EPSG:9377 reproyectado a EPSG:4326) y la capa de manglar 1:25.000 del INVEMAR.
Leyenda con mayúscula inicial en cada palabra (pedido de Lina, 2026-12-08).
SALIDA: figuras/fig_area_estudio.png
USO: python 35_fig_area_estudio.py
"""
import importlib.util
import os

os.environ["PROJ_DATA"] = os.path.join(importlib.util.find_spec("rasterio").submodule_search_locations[0], "proj_data"); os.environ["PROJ_LIB"] = os.environ["PROJ_DATA"]
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FuncFormatter
import numpy as np
import rasterio
from rasterio.warp import Resampling, calculate_default_transform, reproject

AQUI = Path(__file__).resolve().parent
AOI = AQUI.parent.parent / "AVANCE TESIS" / "AOI" / "AOI_tesis_CGSM_v1.geojson"
INV = Path(os.environ.get("CGSM_INVEMAR_GEOJSON", AQUI.parent.parent / "PROG_SIG" / "Docker_1" / "proyecto-cgsm" / "data" / "validation" / "invemar_manglar_25k.geojson"))
NE0 = Path(os.environ.get("CGSM_NATURALEARTH_DIR", AQUI.parent.parent.parent / "MODELOS COBERTURAS" / "Data" / "naturalearth")) / "ne_50m_admin_0_countries.shp"
NE1 = Path(os.environ.get("CGSM_NATURALEARTH_DIR", AQUI.parent.parent.parent / "MODELOS COBERTURAS" / "Data" / "naturalearth")) / "ne_10m_admin_1_states_provinces.shp"
S2 = AQUI / "datos" / "s2_2025_seca_8bit.tif"
OUT = AQUI / "figuras" / "fig_area_estudio.png"

AOI_COL, INV_COL, MAG_COL = "#ffcf3f", "#ff4f8b", "#c9643b"


def coma(v, _):
    return ("%g" % v).replace(".", ",").replace("-", "−")


aoi = gpd.read_file(AOI).to_crs(4326)
inv = gpd.read_file(INV).to_crs(4326)
paises = gpd.read_file(NE0)
col = paises[paises.NAME == "Colombia"]
vecinos = paises[paises.NAME.isin(["Venezuela", "Ecuador", "Peru", "Brazil", "Panama"])]
dptos = gpd.read_file(NE1, where="admin = 'Colombia'")
mag = dptos[dptos.name.astype(str) == "Magdalena"]
assert len(col) == 1 and len(mag) == 1, (len(col), len(mag))
km2 = aoi.to_crs(9377).area.sum() / 1e6
print("AOI km2 = %.1f | INVEMAR en el AOI: %d polígonos, %.1f km2" % (km2, len(inv), inv.to_crs(9377).area.sum() / 1e6))

# Compuesto Sentinel-2 (B4, B3, B2) reproyectado a geográficas, con 1/4 de la resolución
with rasterio.open(S2) as src:
    sub = 4
    a = src.read([3, 2, 1], out_shape=(3, src.height // sub, src.width // sub))
    tr = src.transform * src.transform.scale(src.width / a.shape[2], src.height / a.shape[1])
    dst_tr, w, h = calculate_default_transform(src.crs, "EPSG:4326", a.shape[2], a.shape[1],
                                               *rasterio.transform.array_bounds(a.shape[1], a.shape[2], tr))
    g = np.zeros((3, h, w), np.uint8)
    for k in range(3):
        reproject(a[k], g[k], src_transform=tr, src_crs=src.crs, dst_transform=dst_tr, dst_crs="EPSG:4326",
                  resampling=Resampling.bilinear, src_nodata=0, dst_nodata=0)
rgb = np.moveaxis(g, 0, -1).astype(np.float32)
vacio = rgb.sum(axis=2) == 0
rgb = np.clip(rgb * 1.6, 0, 255) / 255.0
rgb = np.dstack([rgb, np.where(vacio, 0.0, 1.0)])
ext_r = (dst_tr.c, dst_tr.c + dst_tr.a * w, dst_tr.f + dst_tr.e * h, dst_tr.f)

x0, y0, x1, y1 = aoi.total_bounds
pad = 0.04
ext = [x0 - pad, x1 + pad, y0 - pad, y1 + pad]

plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans"})
fig = plt.figure(figsize=(10, 5.9), dpi=200)
axa = fig.add_axes([0.03, 0.22, 0.27, 0.74])
axb = fig.add_axes([0.37, 0.22, 0.60, 0.74])

# a) Localización
axa.set_facecolor("#dbe9f1")
vecinos.plot(ax=axa, color="#efece6", edgecolor="#9a958c", lw=0.4)
col.plot(ax=axa, color="#e3dccd", edgecolor="#4d4a45", lw=0.6)
mag.plot(ax=axa, color=MAG_COL, edgecolor="#4d4a45", lw=0.4)
axa.add_patch(Rectangle((ext[0], ext[2]), ext[1] - ext[0], ext[3] - ext[2], fill=False, ec="black", lw=1.0))
axa.set_xlim(-80.5, -66); axa.set_ylim(-5, 13.5); axa.set_aspect("equal")
axa.text(-73.6, 3.4, "Colombia", ha="center", fontsize=9, color="#3a3833")
axa.text(-76.2, 12.6, "Mar Caribe", ha="center", fontsize=8, style="italic", color="#3d6178")
axa.text(-79.3, 3.0, "Océano\nPacífico", ha="center", fontsize=8, style="italic", color="#3d6178")
for eje in (axa.xaxis, axa.yaxis):
    eje.set_major_formatter(FuncFormatter(coma))
axa.tick_params(labelsize=7)
axa.text(0.03, 0.97, "a", transform=axa.transAxes, fontweight="bold", fontsize=12, va="top")

# b) Dominio analítico
axb.set_facecolor("#dbe9f1")   # mar
dptos.plot(ax=axb, color="#e9e4d8", edgecolor="#8a857b", lw=0.5, zorder=0.5)   # tierra; el límite oeste del Magdalena es el río
axb.imshow(rgb, extent=ext_r, interpolation="bilinear", zorder=1)
inv.plot(ax=axb, facecolor="none", edgecolor=INV_COL, lw=0.35, zorder=2)
aoi.boundary.plot(ax=axb, color=AOI_COL, lw=1.4, zorder=3)
axb.set_xlim(ext[0], ext[1]); axb.set_ylim(ext[2], ext[3])
axb.set_aspect(1 / np.cos(np.radians((y0 + y1) / 2)))
for txt, lon, lat in [("Ciénaga Grande\nde Santa Marta", -74.40, 10.86), ("Complejo\nPajarales", -74.62, 10.86)]:
    axb.text(lon, lat, txt, color="white", fontsize=8.5, style="italic", ha="center", va="center", zorder=5,
             bbox=dict(boxstyle="round,pad=0.2", fc="black", ec="none", alpha=0.45))
axb.text(-74.50, 11.105, "Mar Caribe", color="#3d6178", fontsize=9, style="italic", ha="center", va="center", zorder=5)
for eje in (axb.xaxis, axb.yaxis):
    eje.set_major_formatter(FuncFormatter(coma))
axb.tick_params(labelsize=7.5)
axb.set_xlabel("Longitud (°)"); axb.set_ylabel("Latitud (°)")
axb.grid(color="#7a7a7a", lw=0.3, alpha=0.4, zorder=4)
# Escala de 10 km y norte
lat_e = ext[2] + 0.035
dlon = 10 / (111.32 * np.cos(np.radians(lat_e)))
xb = ext[1] - 0.05 - dlon
axb.add_patch(Rectangle((xb, lat_e), dlon / 2, 0.006, fc="white", ec="black", lw=0.5, zorder=6))
axb.add_patch(Rectangle((xb + dlon / 2, lat_e), dlon / 2, 0.006, fc="black", ec="black", lw=0.5, zorder=6))
for k, t in ((0, "0"), (0.5, "5"), (1, "10 km")):
    axb.text(xb + k * dlon, lat_e + 0.012, t, ha="center", fontsize=7.5, color="black", zorder=6)
axb.annotate("N", xy=(ext[0] + 0.035, ext[3] - 0.025), xytext=(ext[0] + 0.035, ext[3] - 0.085), color="black",
             ha="center", fontsize=11, fontweight="bold", arrowprops=dict(arrowstyle="-|>", color="black", lw=1.3), zorder=6)
axb.text(0.985, 0.975, "b", transform=axb.transAxes, fontweight="bold", fontsize=12, va="top", ha="right", color="black")

# Leyenda fuera de los mapas, mayúscula inicial en cada palabra
manejadores = [
    Patch(fc=MAG_COL, ec="#4d4a45", lw=0.4, label="Departamento Del Magdalena"),
    Rectangle((0, 0), 1, 1, fill=False, ec="black", lw=1.0, label="Extensión Del Panel b"),
    Line2D([], [], color=AOI_COL, lw=1.8, label="Área De Estudio (%s km²)" % ("{:,.0f}".format(km2).replace(",", "."))),
    Patch(fc="none", ec=INV_COL, lw=0.9, label="Manglar INVEMAR 1:25.000 (2020)"),
]
fig.legend(handles=manejadores, loc="lower center", ncol=2, fontsize=12, frameon=False, bbox_to_anchor=(0.52, 0.02))
fig.savefig(OUT, dpi=200, facecolor="white", bbox_inches="tight")
print("escrito:", OUT)
