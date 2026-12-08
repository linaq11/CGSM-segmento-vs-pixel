# -*- coding: utf-8 -*-
r"""Figuras del Informe 2 (segmento frente a píxel, CGSM 2025). Todas se leen de las salidas reales de 01 a 10.

SALIDA: figuras/fig1_muestra.png, fig2_segmentaciones.png, fig3_diferencias.png, fig4_bordes.png,
        fig5_delimitacion.png, fig6_exploratorios.png, fig7_clases.png; con la leyenda de cinco clases, las
        figuras 1, 3, 4, 5 y 7 llevan el sufijo _5c. fig1_muestra_5c.png no se distribuye: ubica los puntos.
USO: python 11_figuras.py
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
import pandas as pd
import rasterio
from rasterio.windows import Window

AQUI = Path(__file__).resolve().parent
DATOS = AQUI / "datos"
FIG = AQUI / "figuras"; FIG.mkdir(exist_ok=True)
MUESTRA = AQUI.parent.parent / "AVANCE TESIS" / "MUESTRA_2025"
AOI = AQUI.parent.parent / "AVANCE TESIS" / "AOI" / "AOI_tesis_CGSM_v1.geojson"
CLASES = ["agua", "humedal_herbaceo", "manglar_degradado", "manglar_intacto", "otro", "vegetacion_flotante"]
NOMBRE = {"agua": "agua", "humedal_herbaceo": "humedal herbáceo", "manglar_degradado": "manglar degradado", "manglar_intacto": "manglar intacto", "otro": "otro", "vegetacion_flotante": "vegetación flotante"}
COLOR = {"agua": "#3b6fc8", "humedal_herbaceo": "#c8c878", "manglar_degradado": "#e6963c", "manglar_intacto": "#146e28", "otro": "#b4b4b4", "vegetacion_flotante": "#8cc85a"}
SEGS = ["sam", "sam_fino", "slic", "slic_16ha", "slic_4ha", "slic_fino", "slic_025ha"]
NSEG = {"sam": "SAM grueso\n(1024/32)", "sam_fino": "SAM fino\n(512/64)", "slic": "SLIC 139 ha", "slic_16ha": "SLIC 16 ha", "slic_4ha": "SLIC 4 ha", "slic_fino": "SLIC 1 ha", "slic_025ha": "SLIC 0,25 ha"}
ENT = {"s2_multitemporal": "espectral (30)", "alphaearth": "AlphaEarth (64)", "s2_mas_alphaearth": "unión (94)", "pixel_mas_segmento": "píxel + contexto", "voto_mayoria_union": "voto por mayoría"}
# INFORME2_LEYENDA=5: lectura principal en cinco clases (PLAN, desviación del 2026-11-18). Lee de cinco_clases/ y escribe
# figuras con sufijo _5c; las de seis clases no se tocan. Las figuras 1, 2 y 6 no dependen de la leyenda principal.
C5 = os.environ.get("INFORME2_LEYENDA") == "5"
RES = AQUI / "cinco_clases" if C5 else AQUI
SUF = "_5c" if C5 else ""
MAPA = DATOS / "cinco_clases" / "mapa_pixel_2025.tif" if C5 else DATOS / "mapa_pixel_2025.tif"
MANG, AGUA = ([3], 2) if C5 else ([3, 4], 1)   # códigos del mapa: índice en CLASES de 06_mapas.py + 1
if C5:
    CLASES = ["abierto", "agua", "manglar_intacto", "otro", "vegetacion_flotante"]
    NOMBRE["abierto"] = "abierto (humedal + degradado)"; COLOR["abierto"] = "#d9a441"
    SEGS = ["sam", "sam_fino", "slic", "slic_16ha", "slic_4ha", "slic_fino", "slic_025ha", "felz_1ha", "felz_025ha", "felz_ae_025ha"]
    NSEG.update({"felz_1ha": "Felzenszwalb 1 ha", "felz_025ha": "Felzenszwalb 0,25 ha", "felz_ae_025ha": "Felzenszwalb 0,25 ha\nsobre AlphaEarth"})
V11 = AQUI / "v11_respaldo"
def de6(nombre):
    """Entrada de seis clases v1.1: la copia de v11_respaldo/ si existe; si no, la de la raíz, que debe ser anterior al
    2026-10-22, fecha en que la corrida con v1.3 sobrescribió las salidas de la raíz."""
    if (V11 / nombre).exists():
        return V11 / nombre
    import datetime
    assert datetime.date.fromtimestamp((AQUI / nombre).stat().st_mtime) < datetime.date(2026, 10, 22), "%s es posterior a v1.3" % nombre
    return AQUI / nombre
plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9})
from coma_decimal import activar, num
activar()


def rgb_8bit(sub=4):
    with rasterio.open(DATOS / "s2_2025_seca_8bit.tif") as src:
        a = src.read([3, 2, 1], out_shape=(3, src.height // sub, src.width // sub)); tr = src.transform * src.transform.scale(sub, sub)
    a = np.moveaxis(a, 0, -1).astype(np.float32); a = np.clip(a * 1.6, 0, 255) / 255.0
    ext = (tr.c, tr.c + tr.a * a.shape[1], tr.f + tr.e * a.shape[0], tr.f)
    return a, ext


def fig1():
    import geopandas as gpd
    from pyproj import Transformer
    d = pd.read_csv(de6("pixel_2025_oof.csv")).merge(pd.read_csv(MUESTRA / "etiquetas_2025.csv")[["id", "lon", "lat"]], on="id")
    if C5:
        d["clase_final"] = d.clase_final.replace({"humedal_herbaceo": "abierto", "manglar_degradado": "abierto"})
    x, y = Transformer.from_crs(4326, 9377, always_xy=True).transform(d.lon.values, d.lat.values)
    a, ext = rgb_8bit(); aoi = gpd.read_file(AOI).to_crs(9377)
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.2), dpi=150)
    for ax in axs:
        ax.imshow(a, extent=ext); aoi.boundary.plot(ax=ax, color="white", linewidth=0.6); ax.set_axis_off()
    for c in CLASES:
        m = d.clase_final == c; axs[0].scatter(x[m], y[m], s=7, c=COLOR[c], edgecolors="black", linewidths=0.2, label="%s (%d)" % (NOMBRE[c], m.sum()))
    axs[0].legend(loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2, fontsize=12.5, frameon=False, markerscale=2.4, handletextpad=0.3, columnspacing=1.2); axs[0].text(0.01, 0.99, "a", transform=axs[0].transAxes, fontweight="bold", fontsize=12, va="top", color="white")
    cm = plt.get_cmap("tab10")
    for k in sorted(d.pliegue.unique()):
        m = d.pliegue == k; axs[1].scatter(x[m], y[m], s=7, color=cm(k - 1), edgecolors="black", linewidths=0.2, label="pliegue %d (%d)" % (k, m.sum()))
    b = d.borde_final.astype(str).str.lower().isin(["si", "sí", "true", "1"]) if "borde_final" in d.columns else np.zeros(len(d), bool)
    axs[1].scatter(x[b], y[b], s=26, facecolors="none", edgecolors="yellow", linewidths=0.5, label="punto de borde (%d)" % b.sum())
    leg1 = axs[1].legend(loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2, fontsize=12.5, frameon=False, markerscale=2.4, handletextpad=0.3, columnspacing=1.2)
    for h in getattr(leg1, "legend_handles", None) or leg1.legendHandles:   # el amarillo claro no se ve sobre fondo blanco
        if h.get_label().startswith("punto de borde") or (hasattr(h, "get_facecolor") and len(h.get_facecolor()) and h.get_facecolor()[0][3] == 0):
            h.set_edgecolor("#b08d00"); h.set_linewidth(1.4)
    axs[1].text(0.01, 0.99, "b", transform=axs[1].transAxes, fontweight="bold", fontsize=12, va="top", color="white")
    fig.tight_layout(); fig.savefig(FIG / ("fig1_muestra%s.png" % SUF), bbox_inches="tight"); plt.close(fig); print("fig1")


def fig2():
    from pyproj import Transformer
    e = pd.read_csv(de6("variables_2025_puntos.csv"))   # etiquetas v1.1, con lon y lat
    bb = e[(e.clase_final == "manglar_degradado") & (e.borde_final.astype(str).str.lower().isin(["si", "sí", "true", "1"]))]
    sel = bb[(bb.lon > -74.62) & (bb.lon < -74.48) & (bb.lat > 10.72) & (bb.lat < 10.90)]; p = sel.iloc[len(sel) // 2] if len(sel) else bb.iloc[0]
    x, y = Transformer.from_crs(4326, 9377, always_xy=True).transform(p.lon, p.lat)
    with rasterio.open(DATOS / "s2_2025_seca_8bit.tif") as src:
        r0, c0 = src.index(x, y); L = 150   # 3 km x 3 km
        win = Window(c0 - L, r0 - L, 2 * L, 2 * L); rgb = np.moveaxis(src.read([3, 2, 1], window=win), 0, -1).astype(np.float32); rgb = np.clip(rgb * 1.6, 0, 255) / 255
    paneles = [("sam", "SAM grueso (1024/32)"), ("sam_fino", "SAM fino (512/64)"), ("slic_16ha", "SLIC 16 ha"), ("slic_4ha", "SLIC 4 ha"), ("slic_fino", "SLIC 1 ha"), ("slic_025ha", "SLIC 0,25 ha")]
    fig, axs = plt.subplots(2, 3, figsize=(11, 7.4), dpi=150)
    for k, (ax, (s, t)) in enumerate(zip(axs.ravel(), paneles)):
        with rasterio.open(DATOS / ("segmentos_%s.tif" % s)) as src:
            seg = src.read(1, window=win)
        ax.imshow(rgb); bord = (np.diff(seg, axis=0, prepend=seg[:1]) != 0) | (np.diff(seg, axis=1, prepend=seg[:, :1]) != 0)
        ov = np.zeros(bord.shape + (4,)); ov[bord] = (1, 1, 0, 0.9); ax.imshow(ov)
        ax.plot(L, L, "o", mfc="none", mec="red", mew=1.2, ms=10); ax.text(0.02, 0.98, "abcdef"[k], transform=ax.transAxes, fontweight="bold", fontsize=12, va="top", color="white"); ax.set_axis_off(); print("fig2", "abcdef"[k], t, len(np.unique(seg)), "objetos")
    fig.tight_layout(); fig.savefig(FIG / "fig2_segmentaciones.png", bbox_inches="tight"); plt.close(fig); print("fig2", int(p.id))


def fig3():
    r = pd.read_csv(RES / "resumen_segmento_vs_pixel.csv")
    fig, ax = plt.subplots(figsize=(8.5, 5), dpi=150)
    marc = {"s2_multitemporal": ("o", "#7a4a1e"), "alphaearth": ("s", "#1f5fa8"), "s2_mas_alphaearth": ("D", "#2a7d2a"), "pixel_mas_segmento": ("^", "#8a8a8a"), "voto_mayoria_union": ("v", "#b03060")}
    ys = {s: i for i, s in enumerate(SEGS)}
    for ent, (m, col) in marc.items():
        q = r[r.entrada == ent]
        for _, f in q.iterrows():
            y = ys[f.segmentador] + {"s2_multitemporal": -0.3, "alphaearth": -0.15, "s2_mas_alphaearth": 0, "pixel_mas_segmento": 0.15, "voto_mayoria_union": 0.3}[ent]
            ax.plot(f.dif, y, m, color=col, ms=6, mfc=col if f.significativo_holm else "white", mew=1.2)
        ax.plot([], [], m, color=col, label=ENT[ent])
    ax.axvline(0, color="black", linewidth=0.8); ax.axvspan(-0.016, 0.016, color="grey", alpha=0.15, label="diferencia mínima detectable (±0,016)")
    ax.set_yticks(list(ys.values())); ax.set_yticklabels([NSEG[s].replace("\n", " ") for s in SEGS]); ax.invert_yaxis()
    ax.set_xlabel("diferencia de macro-F1 fuera de pliegue (brazo − píxel con la misma entrada)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=3, fontsize=10.5, frameon=False); ax.grid(axis="x", alpha=0.3)
    fig.tight_layout(); fig.savefig(FIG / ("fig3_diferencias%s.png" % SUF), bbox_inches="tight"); plt.close(fig); print("fig3")


def fig4():
    filas = []
    SB = [s for s in SEGS if not s.startswith("felz")]   # el voto por mayoría solo existe para SAM y SLIC
    for s in SB:
        b = pd.read_csv(RES / ("segmento_2025_bordes_%s.csv" % s)); b = b[b.entrada == "s2_mas_alphaearth"]
        v = pd.read_csv(RES / "voto_2025_bordes.csv"); v = v[v.segmentador == s]
        for g in ["borde", "interior"]:
            filas.append(dict(seg=s, grupo=g, pixel=float(b[b.grupo == g].macro_f1_pixel.iloc[0]), segmento=float(b[b.grupo == g].macro_f1_segmento.iloc[0]), voto=float(v[v.grupo == g].macro_f1_voto.iloc[0])))
    t = pd.DataFrame(filas)
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.9), dpi=150, sharey=True)
    CORTO = {s: NSEG[s].split("\n")[0] for s in SB}   # sin parametros de SAM: las etiquetas se pisaban
    for ax, g, n in zip(axs, ["borde", "interior"], [208, 512]):
        q = t[t.grupo == g]; x = np.arange(len(SB))
        ax.bar(x - 0.27, q.pixel, 0.27, color="#8a8a8a", label="píxel (misma entrada unión)")
        ax.bar(x, q.segmento, 0.27, color="#2a7d2a", label="segmento como unidad")
        ax.bar(x + 0.27, q.voto, 0.27, color="#b03060", label="voto por mayoría")
        ax.set_xticks(x); ax.set_xticklabels([CORTO[s] for s in SB], fontsize=9.5, rotation=40, ha="right", rotation_mode="anchor"); ax.text(0.02, 0.97, "a" if g == "borde" else "b", transform=ax.transAxes, fontweight="bold", fontsize=11, va="top"); ax.set_ylim(0, 0.8); ax.grid(axis="y", alpha=0.3)
    axs[0].set_ylabel("macro-F1 fuera de pliegue"); fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.legend(*axs[0].get_legend_handles_labels(), loc="upper center", ncol=3, fontsize=10, frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.savefig(FIG / ("fig4_bordes%s.png" % SUF), bbox_inches="tight"); plt.close(fig); print("fig4")


def fig5():
    import geopandas as gpd
    from rasterio import features
    from scipy.ndimage import distance_transform_edt
    with rasterio.open(MAPA) as src:
        m = src.read(1); tr = src.transform
    aoi = gpd.read_file(AOI).to_crs(4326)
    inv = gpd.read_file(Path(os.environ.get("CGSM_INVEMAR_GEOJSON", AQUI.parent.parent / "PROG_SIG" / "Docker_1" / "proyecto-cgsm" / "data" / "validation" / "invemar_manglar_25k.geojson"))).to_crs(9377)
    gmw = gpd.read_file("zip://" + str(AQUI.parent.parent / "AVANCE TESIS" / "PROYECTO" / "gmw_v3_2020_vec.zip"), bbox=tuple(aoi.total_bounds)).to_crs(9377)
    dom = m > 0
    rz = lambda g: features.rasterize(((x, 1) for x in g.geometry), out_shape=m.shape, transform=tr, fill=0, dtype="uint8").astype(bool) & dom
    ri, rg = rz(inv), rz(gmw); ru = ri | rg; corr = (distance_transform_edt(~ru) * 10 <= 1000) & dom
    mang = np.isin(m, MANG) & dom
    cat = np.zeros(m.shape, np.uint8)                       # 1 acuerdo, 2 mapa fuera de ref en corredor, 3 mapa fuera del corredor, 4 ref sin mapa
    cat[mang & ru] = 1; cat[mang & ~ru & corr] = 2; cat[mang & ~corr] = 3; cat[ru & ~mang] = 4
    col = np.full(m.shape + (3,), 255, np.uint8); col[dom] = (235, 235, 235); col[(m == AGUA) & dom] = (200, 215, 235)
    col[cat == 1] = (20, 110, 40); col[cat == 2] = (240, 170, 50); col[cat == 3] = (200, 40, 40); col[cat == 4] = (120, 60, 200)
    sub = 3; ext = (tr.c, tr.c + tr.a * m.shape[1], tr.f + tr.e * m.shape[0], tr.f)
    fig, ax = plt.subplots(figsize=(8.5, 7), dpi=150); ax.imshow(col[::sub, ::sub], extent=ext)
    bc = corr & ~(np.roll(corr, 1, 0) & np.roll(corr, -1, 0) & np.roll(corr, 1, 1) & np.roll(corr, -1, 1))
    ov = np.zeros(m.shape + (4,), np.float32); ov[bc] = (0, 0, 0, 1); ax.imshow(ov[::sub, ::sub], extent=ext)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color="#146e28", label="manglar del mapa dentro de INVEMAR o GMW (%.0f km²)" % ((cat == 1).sum() / 1e4)),
                       Patch(color="#f0aa32", label="manglar del mapa fuera de las referencias, en el corredor de 1 km (%.0f km²)" % ((cat == 2).sum() / 1e4)),
                       Patch(color="#c82828", label="manglar del mapa fuera del corredor (%.0f km²)" % ((cat == 3).sum() / 1e4)),
                       Patch(color="#783cc8", label="referencia sin manglar en el mapa (%.0f km²)" % ((cat == 4).sum() / 1e4)),
                       Patch(facecolor="white", edgecolor="black", label="límite del corredor de 1 km")], loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=1, fontsize=10.5, frameon=False, handlelength=2.2, labelspacing=0.45)
    ax.set_axis_off()
    fig.tight_layout(); fig.savefig(FIG / ("fig5_delimitacion%s.png" % SUF), bbox_inches="tight"); plt.close(fig); print("fig5")


def fig6():
    px = pd.read_csv(de6("pixel_2025_resumen.csv"))
    filas = [dict(n="píxel, espectral (30)", v=px.loc[px.brazo == "s2_multitemporal"].iloc[0]), dict(n="píxel, AlphaEarth (64)", v=px.loc[px.brazo == "alphaearth"].iloc[0]), dict(n="píxel, unión (94)", v=px.loc[px.brazo == "s2_mas_alphaearth"].iloc[0])]
    for s, t in [("slic_025ha", "segmento SLIC 0,25 ha, unión"), ("slic_fino", "segmento SLIC 1 ha, unión (primario)"), ("sam_fino", "segmento SAM fino, unión")]:
        r = pd.read_csv(de6("segmento_2025_resumen_%s.csv" % s)); filas.append(dict(n=t, v=r.loc[r.brazo == "s2_mas_alphaearth"].iloc[0]))
    pr = pd.read_csv(de6("propagacion_2025_resumen.csv"))
    filas.append(dict(n="k vecinos sobre AlphaEarth (solo puntos)", v=pr.loc[pr.brazo == "knn_alphaearth"].iloc[0])); filas.append(dict(n="propagación AlphaEarth + 20.000 píxeles", v=pr.loc[pr.brazo == "propagacion_alphaearth"].iloc[0]))
    filas.append(dict(n="DeepLabV3+ etiquetas débiles", v=pd.read_csv(de6("deeplab_2025_resumen.csv")).iloc[0])); filas.append(dict(n="DeepLabV3+ débiles + parches de puntos", v=pd.read_csv(de6("deeplab_corr_2025_resumen.csv")).iloc[0]))
    fig, ax = plt.subplots(figsize=(8.5, 4.8), dpi=150); y = np.arange(len(filas))
    for i, f in enumerate(filas):
        v = f["v"]; c = "#8a8a8a" if f["n"].startswith("píxel") else ("#2a7d2a" if f["n"].startswith("segmento") else "#1f5fa8")
        ax.plot([v.min_pliegue, v.max_pliegue], [i, i], color=c, linewidth=2, alpha=0.5); ax.plot(v.macro_f1_oof, i, "o", color=c, ms=7)
        ax.text(v.max_pliegue + 0.01, i, num(v.macro_f1_oof, 3), va="center", fontsize=8)
    ax.axvline(px.loc[px.brazo == "s2_mas_alphaearth", "macro_f1_oof"].iloc[0], color="black", linestyle="--", linewidth=0.8)
    ax.set_yticks(y); ax.set_yticklabels([f["n"] for f in filas], fontsize=8); ax.invert_yaxis(); ax.set_xlim(0.2, 0.75); ax.grid(axis="x", alpha=0.3)
    ax.set_xlabel("macro-F1 fuera de pliegue (punto) y rango entre pliegues (línea)")
    fig.tight_layout(); fig.savefig(FIG / "fig6_exploratorios.png", bbox_inches="tight"); plt.close(fig); print("fig6")


def fig7():
    px = pd.read_csv(RES / "pixel_2025_clases.csv"); px = px[px.brazo == "s2_mas_alphaearth"].set_index("clase").f1
    s25 = pd.read_csv(RES / "segmento_2025_clases_slic_025ha.csv"); s25 = s25[s25.brazo == "s2_mas_alphaearth"].set_index("clase").f1_segmento
    s1 = pd.read_csv(RES / "segmento_2025_clases_slic_fino.csv"); s1 = s1[s1.brazo == "s2_mas_alphaearth"].set_index("clase").f1_segmento
    sf = pd.read_csv(RES / "segmento_2025_clases_sam_fino.csv"); sf = sf[sf.brazo == "s2_mas_alphaearth"].set_index("clase").f1_segmento
    dl = pd.read_csv(AQUI / "deeplab_2025_resumen.csv").iloc[0]
    x = np.arange(len(CLASES)); w = 0.17
    fig, ax = plt.subplots(figsize=(9, 4.2), dpi=150)
    barras = [("píxel, unión", px, "#8a8a8a"), ("SLIC 0,25 ha, unión", s25, "#5aa05a"), ("SLIC 1 ha, unión", s1, "#2a7d2a"), ("SAM fino, unión", sf, "#b03060")]
    if not C5:   # la red exploratoria solo existe en seis clases
        barras.append(("DeepLabV3+ débiles", pd.Series({c: dl["f1_" + c] for c in CLASES}), "#1f5fa8"))
    for i, (nom, ser, c) in enumerate(barras):
        ax.bar(x + (i - (len(barras) - 1) / 2) * w, [ser[c] for c in CLASES], w, color=c, label=nom)
    ax.set_xticks(x); ax.set_xticklabels([NOMBRE[c] for c in CLASES], fontsize=10.5); ax.set_ylabel("F1 fuera de pliegue"); ax.set_ylim(0, 0.9); ax.grid(axis="y", alpha=0.3); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=len(barras), fontsize=11, frameon=False)
    fig.tight_layout(); fig.savefig(FIG / ("fig7_clases%s.png" % SUF), bbox_inches="tight"); plt.close(fig); print("fig7")


if __name__ == "__main__":
    # en seis clases solo se rehacen 1, 2 y 6: las 3, 4, 5 y 7 de seis clases pasan al anexo como tablas, y el mapa de
    # datos/mapa_pixel_2025.tif ya es de v1.3
    for f in ((fig1, fig3, fig4, fig5, fig7) if C5 else (fig1, fig2, fig6)):
        try:
            f()
        except Exception as ex:
            print(f.__name__, "ERROR", repr(ex)[:300])
