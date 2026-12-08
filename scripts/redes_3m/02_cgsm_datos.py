# -*- coding: utf-8 -*-
r"""Variante CGSM del cuaderno UNet++ (preregistro PREREGISTRO_cgsm_unetpp.md): datos.
1. Mosaico PlanetScope 16-dic-2025 a 3 m (UTM 18N), RGB 8 bits, escena más despejada encima; máscara udm2 clear.
2. Etiquetas por pliegue desde mapa_pixel_2025_k<k>.tif (10 m, EPSG:9377): 0 sin dato, 1 no manglar, 2 manglar.
3. Parches 512 x 512 sobre la AOI (>= 50 % válidos): image/<id>.tif, label_k<k>/<id>.tif, y tabla parches.csv con el
   pliegue del bloque de 12 km de cada centro.
USO: python -X utf8 02_cgsm_datos.py
"""
import glob
import json
import os
from pathlib import Path

os.environ.setdefault("PROJ_DATA", os.path.join(os.path.dirname(__import__("rasterio").__file__), "proj_data"))
import numpy as np
import pandas as pd
import rasterio
from rasterio.merge import merge
from rasterio.warp import Resampling, reproject
from rasterio.windows import Window
from shapely.geometry import box, shape
from shapely.ops import unary_union
from pyproj import Transformer

AQUI = Path(__file__).resolve().parent; D = AQUI / "datos_cgsm"; D.mkdir(exist_ok=True)
ESC = AQUI.parents[2] / "AVANCE TESIS" / "PLANET" / "descargas" / "CGSM_20251216" / "files"
INF2 = AQUI.parents[2] / "PERCEPCION REMOTA AVANZADA" / "informe2" / "datos"
MU = AQUI.parents[2] / "AVANCE TESIS" / "MUESTRA_2025"
AOI = AQUI.parents[2] / "AVANCE TESIS" / "AOI" / "AOI_tesis_CGSM_v1.geojson"
P = 512; RES = 3.0; ESCALA = 3000.0


def main():
    escenas = []
    for f in sorted(glob.glob(str(ESC / "*_3B_AnalyticMS_SR_8b_clip.tif"))):
        iid = Path(f).name.split("_3B")[0]; m = json.load(open(ESC / (iid + "_metadata.json")))["properties"]
        escenas.append(dict(id=iid, sr=f, udm=f.replace("AnalyticMS_SR_8b", "udm2"), clear=m["clear_percent"]))
    escenas.sort(key=lambda s: -s["clear"])          # merge toma el primer dato válido: la más despejada primero
    print(len(escenas), "escenas; clear de", escenas[0]["clear"], "a", escenas[-1]["clear"], flush=True)

    # 1. mosaico RGB 8 bits: primero los píxeles despejados (udm2 clear = 1) de cualquier escena, en orden de clear_percent;
    #    después, relleno con píxeles no despejados, que se marcan como sin dato. (Corrección del 2026-10-28: el mosaico por
    #    escena entera dejaba sin tesela 388 de 720 puntos; esta regla es la misma que usó la extracción por punto.)
    tmp = D / "_tmp_clear"; tmp.mkdir(exist_ok=True); claros = []
    for s in escenas:
        with rasterio.open(s["sr"]) as r, rasterio.open(s["udm"]) as u:
            a = r.read([6, 4, 2]); c = u.read(1); a[:, c != 1] = 0; perfil = r.profile; perfil.update(count=3, nodata=0, compress="deflate")
            f = tmp / (s["id"] + "_clear.tif")
            with rasterio.open(f, "w", **perfil) as dst:
                dst.write(a)
            claros.append(f)
    srcs = [rasterio.open(f) for f in claros]
    rgb, tr = merge(srcs, nodata=0, res=RES)                                   # primer píxel despejado por orden de clear_percent
    crs = srcs[0].crs; [s.close() for s in srcs]
    valido = rgb[0] > 0
    srcs = [rasterio.open(s["sr"]) for s in escenas]
    rgb_any, _ = merge(srcs, indexes=[6, 4, 2], nodata=0, res=RES, bounds=(tr.c, tr.f + tr.e * rgb.shape[1], tr.c + tr.a * rgb.shape[2], tr.f)); [s.close() for s in srcs]
    assert rgb_any.shape == rgb.shape
    rgb = np.where(valido[None], rgb, rgb_any)                                 # relleno visual; sigue siendo no válido (nube) para la etiqueta
    import shutil; shutil.rmtree(tmp, ignore_errors=True)
    rgb8 = np.clip(rgb.astype("float32") / ESCALA * 255.0, 0, 255).astype("uint8"); rgb8[:, ~valido] = 0
    perfil = dict(driver="GTiff", height=rgb8.shape[1], width=rgb8.shape[2], count=3, dtype="uint8", crs=crs, transform=tr, compress="deflate", nodata=0)
    with rasterio.open(D / "planet_20251216_rgb8_3m.tif", "w", **perfil) as dst:
        dst.write(rgb8)
    print("mosaico", rgb8.shape, "válido %.1f %%" % (100 * valido.mean()), flush=True)

    # 2. etiquetas por pliegue en la malla de 3 m
    etiquetas = {}
    for k in range(1, 6):
        with rasterio.open(INF2 / f"mapa_pixel_2025_k{k}.tif") as src:
            dst_arr = np.zeros(rgb8.shape[1:], "uint8")
            reproject(src.read(1), dst_arr, src_transform=src.transform, src_crs="EPSG:9377", dst_transform=tr, dst_crs=crs, resampling=Resampling.nearest, dst_nodata=0)
        lab = np.where(np.isin(dst_arr, (3, 4)), 2, np.where(dst_arr == 0, 0, 1)).astype("uint8"); lab[~valido] = 0
        etiquetas[k] = lab
        print("etiqueta k%d: manglar %.1f %% de lo válido" % (k, 100 * (lab == 2).sum() / max((lab > 0).sum(), 1)), flush=True)

    # 3. parches sobre la AOI
    aoi = unary_union([shape(f["geometry"]) for f in json.load(open(AOI, encoding="utf-8"))["features"]])
    to_utm = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
    from shapely.ops import transform as sh_transform
    aoi_utm = sh_transform(lambda x, y: to_utm.transform(x, y), aoi)
    pl = pd.read_csv(MU / "pliegues_cv_ampliada3.csv"); bloque_pliegue = pl.groupby("bloque12").pliegue.first().to_dict()
    for k in range(1, 6):
        (D / f"label_k{k}").mkdir(exist_ok=True)
    (D / "image").mkdir(exist_ok=True)
    filas = []; H, W = rgb8.shape[1:]
    for r0 in range(0, H - P + 1, P):
        for c0 in range(0, W - P + 1, P):
            x0, y0 = tr * (c0, r0); x1, y1 = tr * (c0 + P, r0 + P)
            caja = box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
            if caja.intersection(aoi_utm).area / caja.area < 0.5:
                continue
            v = valido[r0:r0 + P, c0:c0 + P]
            if v.mean() < 0.5:
                continue
            pid = f"r{r0 // P:02d}c{c0 // P:02d}"; cx, cy = caja.centroid.x, caja.centroid.y
            bloque = int(np.floor(cx / 12000) * 10000 + np.floor(cy / 12000)); pliegue = int(bloque_pliegue.get(bloque, 0))
            win = Window(c0, r0, P, P); wtr = rasterio.windows.transform(win, tr)
            with rasterio.open(D / "image" / f"{pid}.tif", "w", driver="GTiff", height=P, width=P, count=3, dtype="uint8", crs=crs, transform=wtr, compress="deflate") as dst:
                dst.write(rgb8[:, r0:r0 + P, c0:c0 + P])
            fr = []
            for k in range(1, 6):
                lab = etiquetas[k][r0:r0 + P, c0:c0 + P]
                with rasterio.open(D / f"label_k{k}" / f"{pid}.tif", "w", driver="GTiff", height=P, width=P, count=1, dtype="uint8", crs=crs, transform=wtr, compress="deflate") as dst:
                    dst.write(lab, 1)
                fr.append(float((lab == 2).sum() / max((lab > 0).sum(), 1)))
            filas.append(dict(id=pid, r0=r0, c0=c0, x=cx, y=cy, bloque12=bloque, pliegue=pliegue, valido=float(v.mean()), **{f"frac_manglar_k{k}": round(fr[k - 1], 3) for k in range(1, 6)}))
    t = pd.DataFrame(filas); t.to_csv(D / "parches.csv", index=False)
    print("parches:", len(t), "| por pliegue:", t.pliegue.value_counts().sort_index().to_dict(), flush=True)
    json.dump({"crs": str(crs), "transform": list(tr)[:6], "shape": [H, W], "P": P}, open(D / "malla.json", "w"))


if __name__ == "__main__":
    main()
