# -*- coding: utf-8 -*-
r"""Tercera extensión del Informe 2 (PREREGISTRO_redes_3m.md): etiquetas de seis clases a 3 m por pliegue.
Reutiliza el mosaico y los parches de 02_cgsm_datos.py; escribe datos_cgsm/label6_k<k>/<id>.tif con los códigos del
mapa por píxel (1 agua, 2 humedal, 3 degradado, 4 intacto, 5 otro, 6 flotante; 0 sin dato, nube o fuera de la AOI).
USO: python -X utf8 05_i2_etiquetas6.py
"""
import json
import os
from pathlib import Path

os.environ.setdefault("PROJ_DATA", os.path.join(os.path.dirname(__import__("rasterio").__file__), "proj_data"))
import numpy as np
import pandas as pd
import rasterio
from rasterio.warp import Resampling, reproject
from rasterio.windows import Window

AQUI = Path(__file__).resolve().parent; D = AQUI / "datos_cgsm"
INF2 = AQUI.parents[2] / "PERCEPCION REMOTA AVANZADA" / "informe2" / "datos"; P = 512


def main():
    malla = json.load(open(D / "malla.json")); H, W = malla["shape"]; tr = rasterio.Affine(*malla["transform"]); crs = malla["crs"]
    with rasterio.open(D / "planet_20251216_rgb8_3m.tif") as src:
        valido = src.read(1) > 0
    t = pd.read_csv(D / "parches.csv")
    for k in range(1, 6):
        with rasterio.open(INF2 / f"mapa_pixel_2025_k{k}.tif") as src:
            lab = np.zeros((H, W), "uint8")
            reproject(src.read(1), lab, src_transform=src.transform, src_crs="EPSG:9377", dst_transform=tr, dst_crs=crs, resampling=Resampling.nearest, dst_nodata=0)
        lab[~valido] = 0; lab[lab > 6] = 0
        (D / f"label6_k{k}").mkdir(exist_ok=True)
        for p in t.itertuples():
            r0, c0 = int(p.r0), int(p.c0); wtr = rasterio.windows.transform(Window(c0, r0, P, P), tr)
            with rasterio.open(D / f"label6_k{k}" / f"{p.id}.tif", "w", driver="GTiff", height=P, width=P, count=1, dtype="uint8", crs=crs, transform=wtr, compress="deflate") as dst:
                dst.write(lab[r0:r0 + P, c0:c0 + P], 1)
        v = lab[lab > 0]; print("k%d: %s" % (k, {c: round(float((v == c).mean()), 3) for c in range(1, 7)}), flush=True)
    print("parches etiquetados:", len(t), flush=True)


if __name__ == "__main__":
    main()
