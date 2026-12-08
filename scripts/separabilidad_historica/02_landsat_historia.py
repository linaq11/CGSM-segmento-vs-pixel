# -*- coding: utf-8 -*-
r"""Historia Landsat de los puntos de la muestra (PREREGISTRO_coherencia_trayectoria.md, punto 4).
Mediana de NDVI de diciembre a abril por lustro, Collection 2 L2 (TM, ETM+ y OLI), nubes por QA_PIXEL, en los 880 puntos.
SALIDA: landsat_historia_puntos.csv (id, ndvi_<periodo>, n_<periodo>)
USO: python -X utf8 02_landsat_historia.py
"""
from pathlib import Path

import ee
import pandas as pd

AQUI = Path(__file__).resolve().parent; MU = AQUI.parent / "MUESTRA_2025"
PERIODOS = [(1984, 1990), (1991, 1995), (1996, 2000), (2001, 2005), (2006, 2010), (2011, 2015), (2016, 2020), (2021, 2025)]
OLI = ("SR_B5", "SR_B4"); TM = ("SR_B4", "SR_B3")


def preparar(img, nir, red):
    q = img.select("QA_PIXEL"); limpio = q.bitwiseAnd(0b11111).eq(0)
    s = img.select([nir, red]).multiply(0.0000275).add(-0.2)
    return s.normalizedDifference([nir, red]).rename("ndvi").updateMask(limpio)


def coleccion(i0, i1, puntos):
    def col(nombre, nir, red):
        return ee.ImageCollection(nombre).filterBounds(puntos).filterDate("%d-01-01" % i0, "%d-12-31" % i1).filter(ee.Filter.calendarRange(12, 4, "month")).map(lambda im: preparar(im, nir, red))
    return col("LANDSAT/LT05/C02/T1_L2", *TM).merge(col("LANDSAT/LE07/C02/T1_L2", *TM)).merge(col("LANDSAT/LC08/C02/T1_L2", *OLI)).merge(col("LANDSAT/LC09/C02/T1_L2", *OLI))


def main():
    ee.Initialize(project="basic-buttress-338101")
    e = pd.read_csv(MU / "etiquetas_2025_ampliada3.csv")[["id", "lon", "lat"]]
    fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([r.lon, r.lat]), {"id": int(r.id)}) for r in e.itertuples()])
    sal = AQUI / "landsat_historia_puntos.csv"
    t = pd.read_csv(sal) if sal.exists() else e[["id"]].copy()         # reanudable: los periodos ya extraídos se saltan
    for i0, i1 in PERIODOS:
        et = "%d_%d" % (i0, i1)
        if "ndvi_" + et in t.columns:
            continue
        c = coleccion(i0, i1, fc.geometry().bounds())
        img = c.median().rename("ndvi_" + et).addBands(c.count().rename("n_" + et))
        filas = []
        for k in range(0, len(e), 80):
            for intento in range(5):
                try:
                    sub = fc.toList(80, k); r = img.reduceRegions(collection=ee.FeatureCollection(sub), reducer=ee.Reducer.first(), scale=30, tileScale=4).getInfo(); break
                except Exception as ex:
                    print(et, "lote", k, "reintento", intento, str(ex)[:60], flush=True)
                    if intento == 4:
                        raise
            filas += [f["properties"] for f in r["features"]]
        d = pd.DataFrame(filas); d = d.rename(columns={"first": "ndvi_" + et}) if "first" in d else d
        t = t.merge(d[["id", "ndvi_" + et, "n_" + et]], on="id", how="left")
        print(et, "puntos con dato", int(t["ndvi_" + et].notna().sum()), "| mediana de observaciones", t["n_" + et].median(), flush=True)
        t.to_csv(AQUI / "landsat_historia_puntos.csv", index=False)
    print("listo")


if __name__ == "__main__":
    main()
