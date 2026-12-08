# -*- coding: utf-8 -*-
r"""Parches de la CGSM para el preentrenamiento geocluster (PREREGISTRO_ssl_cgsm.md).

1. Rejilla regular de celdas de 24 x 24 px sobre la malla del cubo (EPSG:9377, 10 m) con los cuatro trimestres de 2025
   apilados (q1..q4 x B2,B3,B4,B8,B11,B12 = 24 canales); se guardan las celdas con >= 90 % de píxeles válidos.
2. Conjunto de pretexto por pliegue k: fuera de la reserva de validación de la tesis, fuera de los bloques de 12 km
   con puntos de prueba del pliegue k y a >= 2,6 km de esos puntos; k-medias k = 20 sobre los centros; 10 % reservado.
3. Parches de 24 x 24 px centrados en los 720 puntos (píxel central en la posición 12, 12).
Contraprueba (c): el bloque de 12 km se reconstruye con la regla de 32_esquema_cv.py y debe coincidir con bloque12.

SALIDAS en datos_cgsm/: celdas.npy (uint16, N x 24 x 24 x 24, memmap), celdas.csv (fila, col, x9377, y9377,
bloque12, en_reserva, valido), puntos.npy (720 x 24 x 24 x 24), puntos.csv, pretexto_k<k>.npz (indices, grupo,
reservada), resumen_parches.json
USO: python -X utf8 10_parches_cgsm.py
"""
import json
import os
import sys
from pathlib import Path

for v in ("PROJ_LIB", "PROJ_DATA"):   # el PROJ de PostGIS vuelve lenta la apertura de TIFF; se usa el de rasterio
    os.environ.pop(v, None)
import numpy as np
import pandas as pd
import rasterio
import shapely
from pyproj import Transformer
from rasterio.windows import Window
from scipy.spatial import cKDTree
from sklearn.cluster import KMeans

AQUI = Path(__file__).resolve().parent
PRA = AQUI.parents[2]                                   # ...\PERCEPCION REMOTA AVANZADA
I2 = PRA / "informe2"; MU = PRA.parent / "AVANCE TESIS" / "MUESTRA_2025"
SAL = AQUI / "datos_cgsm"; SAL.mkdir(exist_ok=True)
TRIM = [I2 / "datos" / ("s2_2025_q%d.tif" % q) for q in (1, 2, 3, 4)]
T, LADO, BUFER, K_GRUPOS, SEMILLA, MIN_VALIDO = 24, 12000, 2600, 20, 20261106, 0.90
A_UTM = Transformer.from_crs(9377, 32618, always_xy=True)


def bloque12(x_utm, y_utm):
    return (np.floor(x_utm / LADO) * 10000 + np.floor(y_utm / LADO)).astype(int)


def main():
    V = pd.read_csv(I2 / "variables_2025_puntos.csv")[["id", "lon", "lat", "bloque12", "pliegue"]]
    pu_x, pu_y = Transformer.from_crs(4326, 32618, always_xy=True).transform(V.lon.values, V.lat.values)
    desplazo = 1000 if "--prueba-negativa" in sys.argv else 0   # la contraprueba debe fallar si la rejilla se corre 1 km
    rec = bloque12(pu_x + desplazo, pu_y); desac = int((rec != V.bloque12.values).sum())
    print("contraprueba (c): bloque12 reconstruido (rejilla corrida %d m) vs pliegues_cv, desacuerdos %d de %d" % (desplazo, desac, len(V)), flush=True)
    if desac:
        sys.exit("la regla de bloques no reproduce bloque12: no se sigue")
    srcs = [rasterio.open(f) for f in TRIM]
    W, H, tr = srcs[0].width, srcs[0].height, srcs[0].transform
    assert all(s.width == W and s.height == H and s.transform == tr and s.count == 6 for s in srcs)
    assert [s.descriptions for s in srcs] == [("B2", "B3", "B4", "B8", "B11", "B12")] * 4
    print("malla %d x %d, %s" % (W, H, tr), flush=True)

    # 1. celdas válidas, leídas por franjas de 24 filas para no cargar 2 GB en memoria
    nc, nr = W // T, H // T
    filas, guardadas = [], []
    mm_tmp = SAL / "celdas_tmp.npy"
    tmp = np.lib.format.open_memmap(mm_tmp, mode="w+", dtype=np.uint16, shape=(nr * nc, 4 * 6, T, T))
    n = 0
    for r in range(nr):
        franja = np.concatenate([s.read(window=Window(0, r * T, nc * T, T)) for s in srcs])   # 24 x T x nc*T
        celdas = franja.reshape(24, T, nc, T).transpose(2, 0, 1, 3)                            # nc x 24 x T x T
        val = (celdas > 0).all(axis=1).mean(axis=(1, 2))
        for c in np.where(val >= MIN_VALIDO)[0]:
            tmp[n] = celdas[c]; filas.append((r * T, c * T, float(val[c]))); n += 1
        if r % 50 == 0:
            print("franja %d/%d, celdas válidas %d" % (r, nr, n), flush=True)
    tmp.flush()
    cel = np.lib.format.open_memmap(SAL / "celdas.npy", mode="w+", dtype=np.uint16, shape=(n, 24, T, T))
    for i in range(0, n, 2000):
        cel[i:i + 2000] = tmp[i:min(i + 2000, n)]
    cel.flush(); del tmp; mm_tmp.unlink()
    C = pd.DataFrame(filas, columns=["fila", "col", "valido"])
    C["x9377"] = tr.c + (C.col + T / 2) * tr.a; C["y9377"] = tr.f + (C.fila + T / 2) * tr.e
    xu, yu = A_UTM.transform(C.x9377.values, C.y9377.values); C["x_utm"], C["y_utm"] = xu, yu
    C["bloque12"] = bloque12(xu, yu)
    res = json.load(open(MU / "reserva_validacion.geojson", encoding="utf-8"))
    reserva = shapely.union_all([shapely.geometry.shape(f["geometry"]) for f in res["features"]])
    lon, lat = Transformer.from_crs(9377, 4326, always_xy=True).transform(C.x9377.values, C.y9377.values)
    C["en_reserva"] = shapely.contains_xy(reserva, lon, lat)
    C.to_csv(SAL / "celdas.csv", index=False)
    print("celdas válidas %d de %d; en la reserva %d" % (n, nr * nc, C.en_reserva.sum()), flush=True)

    # 3. parches de los puntos
    x9, y9 = Transformer.from_crs(4326, 9377, always_xy=True).transform(V.lon.values, V.lat.values)
    fil =np.floor((y9 - tr.f) / tr.e).astype(int); col = np.floor((x9 - tr.c) / tr.a).astype(int)
    P = np.zeros((len(V), 24, T, T), np.uint16)
    for i, (f, c) in enumerate(zip(fil, col)):
        P[i] = np.concatenate([s.read(window=Window(c - T // 2, f - T // 2, T, T), boundless=True, fill_value=0) for s in srcs])
    V["valido"] = (P > 0).all(axis=1).mean(axis=(1, 2)); V["centro_valido"] = (P[:, :, T // 2, T // 2] > 0).all(axis=1)
    np.save(SAL / "puntos.npy", P); V.to_csv(SAL / "puntos.csv", index=False)
    print("puntos: %d; con parche completo %d; con centro inválido %d; fracción válida mínima %.2f"
          % (len(V), (V.valido == 1).sum(), (~V.centro_valido).sum(), V.valido.min()), flush=True)

    # 2. conjunto de pretexto por pliegue
    XYc = C[["x_utm", "y_utm"]].to_numpy(); XYp = np.c_[pu_x, pu_y]; resumen = {"celdas_validas": n, "celdas_reserva": int(C.en_reserva.sum())}
    for k in sorted(V.pliegue.unique()):
        te = (V.pliegue == k).to_numpy()
        lejos = cKDTree(XYp[te]).query(XYc)[0] >= BUFER
        ok = (~C.en_reserva.to_numpy()) & (~C.bloque12.isin(V.bloque12[te].unique()).to_numpy()) & lejos
        idx = np.where(ok)[0]
        grupo = KMeans(n_clusters=K_GRUPOS, n_init=10, random_state=SEMILLA).fit_predict(C[["x9377", "y9377"]].to_numpy()[idx])
        rng = np.random.default_rng([SEMILLA, int(k)]); reservada = rng.random(len(idx)) < 0.10
        np.savez(SAL / ("pretexto_k%d.npz" % k), indices=idx, grupo=grupo, reservada=reservada)
        resumen["k%d" % k] = dict(celdas=int(len(idx)), reservadas=int(reservada.sum()), grupo_min=int(np.bincount(grupo).min()), grupo_max=int(np.bincount(grupo).max()),
                                  puntos_prueba=int(te.sum()), dist_min_celda_prueba_m=round(float(cKDTree(XYp[te]).query(XYc[idx])[0].min()), 1))
        print("pliegue %d: %s" % (k, resumen["k%d" % k]), flush=True)
    json.dump(resumen, open(SAL / "resumen_parches.json", "w"), indent=1)


if __name__ == "__main__":
    main()
