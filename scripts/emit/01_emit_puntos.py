# -*- coding: utf-8 -*-
r"""E0 del preregistro EMIT: espectros EMIT en los 880 puntos v1.3 y Sentinel-2 de la cadena a 60 m.

EMIT: para cada punto, el píxel de 60 m cuyo centro está más cerca (archivos L2A RFL del 19-feb-2025 y 27-mar-2025 en
la carpeta CGSM_EMIT_DIR); se usa el 19 de febrero y, si allí falta o tiene nube, cirro o nube dilatada, el 27 de marzo. Bandas: las
285, con la marca good_wavelengths del producto; las ventanas de absorción atmosférica se descartan en los contrastes.
Media 3 x 3 (180 m) como sensibilidad (E3).
Sentinel-2: medianas anuales 2025 del cubo de la cadena (B2, B3, B4, B8, B11, B12, NDVI, NDWI, CMRI) promediadas en el
cuadrado de 60 m centrado en el píxel EMIT del punto (reduceRegions, escala 10 m), por tandas de 100 puntos en GEE.
SALIDA: emit_puntos_2025.csv (una fila por punto: clase, bloque, pliegue, escena, lon/lat del píxel EMIT, e_<nm> x 285,
        e3_<nm> x 285, s2_<banda> x 9, validez).
USO: python -X utf8 01_emit_puntos.py
"""
import json
import os
from pathlib import Path

import netCDF4
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

AQUI = Path(__file__).resolve().parent; E = Path(os.environ.get("CGSM_EMIT_DIR", AQUI.parents[3] / "EMIT")); MU = AQUI.parents[2] / "AVANCE TESIS" / "MUESTRA_2025"
ESCENAS = ["EMIT_L2A_RFL_001_20250219T173828_2505012_015", "EMIT_L2A_RFL_001_20250327T163346_2508611_010"]
RAIZ = "projects/basic-buttress-338101/assets/cgsm_datacube_v1/s2/"; S2B = ["B2", "B3", "B4", "B8", "B11", "B12", "NDVI", "NDWI", "CMRI"]


def main():
    d = pd.read_csv(MU / "etiquetas_2025_ampliada3.csv")[["id", "lon", "lat", "clase_final"]].merge(pd.read_csv(MU / "pliegues_cv_ampliada3.csv"), on="id", validate="1:1")
    n = len(d); print("puntos", n, flush=True)
    cache = AQUI / "emit_puntos_2025_solo_emit.csv"
    if cache.exists():
        d = pd.read_csv(cache); escena = d.escena_emit.fillna("").astype(str).to_numpy(); print("EMIT desde caché:", int((escena != "").sum()), flush=True)
        return gee(d, escena)
    wl = None; esp = np.full((n, 285), np.nan, "float32"); esp3 = np.full((n, 285), np.nan, "float32"); escena = np.array([""] * n, dtype=object); elon = np.full(n, np.nan); elat = np.full(n, np.nan); dist = np.full(n, np.nan)
    for gid in ESCENAS:
        rfl = netCDF4.Dataset(E / (gid + ".nc")); msk = netCDF4.Dataset(E / (gid.replace("_RFL_", "_MASK_") + ".nc"))
        lon = rfl["location"]["lon"][:].filled(np.nan); lat = rfl["location"]["lat"][:].filled(np.nan); H, W = lon.shape
        if wl is None:
            wl = rfl["sensor_band_parameters"]["wavelengths"][:].filled(np.nan); good = rfl["sensor_band_parameters"]["good_wavelengths"][:].filled(0).astype(bool)
        m = msk["mask"][:].filled(np.nan); malo = (m[..., 0] > 0) | (m[..., 1] > 0) | (m[..., 4] > 0)     # nube, cirro, nube dilatada
        ok = np.isfinite(lon)
        # distancia en metros aproximada: escala la longitud por cos(lat)
        k = np.cos(np.radians(10.9)) * 111320.0; arbol = cKDTree(np.c_[lon[ok] * k, lat[ok] * 111320.0]); idx = np.flatnonzero(ok)
        q = np.c_[d.lon.to_numpy() * k, d.lat.to_numpy() * 111320.0]; dd, ii = arbol.query(q)
        R = rfl["reflectance"]
        for p in range(n):
            if escena[p] or dd[p] > 45:        # ya asignado, o el centro más cercano está a más de 45 m (fuera de la escena)
                continue
            r, c = np.unravel_index(idx[ii[p]], (H, W))
            if malo[r, c]:
                continue
            v = R[r, c, :].filled(np.nan)
            if not np.isfinite(v).all() or (v <= -0.01).all():
                continue
            esp[p] = v; escena[p] = gid[17:25]; elon[p] = lon[r, c]; elat[p] = lat[r, c]; dist[p] = dd[p]
            r0, r1, c0, c1 = max(r - 1, 0), min(r + 2, H), max(c - 1, 0), min(c + 2, W)
            w3 = R[r0:r1, c0:c1, :].filled(np.nan); m3 = ~malo[r0:r1, c0:c1]
            esp3[p] = np.nanmean(w3[m3], axis=0) if m3.sum() >= 5 else np.nan
        rfl.close(); msk.close(); print(gid[17:25], "asignados hasta ahora:", int((escena != "").sum()), flush=True)
    d["escena_emit"] = escena; d["emit_lon"] = elon; d["emit_lat"] = elat; d["emit_dist_m"] = dist
    for j in range(285):
        d["e_%d" % int(round(wl[j]))] = esp[:, j]
    for j in range(285):
        d["e3_%d" % int(round(wl[j]))] = esp3[:, j]
    json.dump({"wavelengths": [float(x) for x in wl], "good": [bool(x) for x in good]}, open(AQUI / "emit_bandas.json", "w"))
    print("con EMIT válido:", int((escena != "").sum()), "| por clase:", d[escena != ""].clase_final.value_counts().to_dict(), flush=True)
    d.to_csv(cache, index=False)
    return gee(d, escena)


def gee(d, escena):
    # Sentinel-2 a 60 m en GEE, centrado en el píxel EMIT (sin crs explícito: GEE no tiene EPSG:9377 en su base; usa la proyección del cubo)
    import ee
    ee.Initialize(project="basic-buttress-338101")
    col = ee.ImageCollection([ee.Image(RAIZ + "2025%02d" % mth) for mth in range(1, 13)])
    img = col.select(S2B).median()
    v = d[escena != ""]; out = []
    for k0 in range(0, len(v), 100):
        s = v.iloc[k0:k0 + 100]
        fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point([float(r.emit_lon), float(r.emit_lat)]).buffer(30).bounds(), {"id": int(r.id)}) for r in s.itertuples()])
        res = img.reduceRegions(collection=fc, reducer=ee.Reducer.mean(), scale=10).getInfo()
        for f in res["features"]:
            pr = f["properties"]; out.append({"id": pr["id"], **{"s2_" + b: pr.get(b) for b in S2B}})
        print("GEE", k0 + len(s), "de", len(v), flush=True)
    d = d.merge(pd.DataFrame(out), on="id", how="left")
    d.to_csv(AQUI / "emit_puntos_2025.csv", index=False)
    print("escrito emit_puntos_2025.csv", d.shape, "| con S2 a 60 m:", int(d["s2_B4"].notna().sum()))


if __name__ == "__main__":
    main()
