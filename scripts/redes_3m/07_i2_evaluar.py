# -*- coding: utf-8 -*-
r"""Tercera extensión del Informe 2 (PREREGISTRO_redes_3m.md, punto 4): evaluación fuera de pliegue de seis clases.
1. Mosaico OOF a 3 m por arquitectura (salida_i2/<modelo>/k<k>/pred/*.tif -> salida_i2/mapa_<modelo>_oof_3m.tif).
2. En los 720 puntos de pixel_2025_oof.csv: clase de la red en el píxel de 3 m; macro-F1 de seis clases, por pliegue y
   por clase; contraste pareado red − píxel unión (permutación por bloques de 12 km, 5.000; McNemar) sobre los puntos
   con predicción; contraste UNet++ − DeepLabV3+. Reglas del preregistro.
SALIDAS en informe2/: redes3m_2025_resumen.csv, redes3m_2025_pruebas.csv, redes3m_2025_oof.csv, redes3m_2025_resumen.json
USO: python -X utf8 07_i2_evaluar.py          (etiquetas v1.3, informe2/)
     python -X utf8 07_i2_evaluar.py --v11    (etiquetas v1.1: lee y escribe en informe2/v11_respaldo/)
"""
import importlib.util
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("PROJ_DATA", os.path.join(os.path.dirname(__import__("rasterio").__file__), "proj_data"))
import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from sklearn.metrics import f1_score

AQUI = Path(__file__).resolve().parent; D = AQUI / "datos_cgsm"; S = AQUI / "salida_i2"
INF2 = AQUI.parents[2] / "PERCEPCION REMOTA AVANZADA" / "informe2" / ("v11_respaldo" if "--v11" in sys.argv else ""); MU = AQUI.parents[2] / "AVANCE TESIS" / "MUESTRA_2025"
spec = importlib.util.spec_from_file_location("abl", MU / "40_ablacion_entradas.py"); abl = importlib.util.module_from_spec(spec); spec.loader.exec_module(abl)
CLASES = ["agua", "humedal_herbaceo", "manglar_degradado", "manglar_intacto", "otro", "vegetacion_flotante"]; MODELOS = ["unetpp", "deeplab"]


def regla(dif, p):
    return "supera" if dif > 0.03 and p < 0.05 else "por_debajo" if dif < -0.03 and p < 0.05 else "iguala"


def main():
    malla = json.load(open(D / "malla.json")); H, W = malla["shape"]; tr = rasterio.Affine(*malla["transform"]); crs = malla["crs"]
    t = pd.read_csv(D / "parches.csv"); mapas = {}
    for m in MODELOS:
        mapa = np.zeros((H, W), "uint8")
        for _, p in t.iterrows():
            f = S / m / f"k{int(p.pliegue)}" / "pred" / f"{p.id}.tif"
            if not f.exists():
                raise SystemExit(f"falta la predicción {f}")
            with rasterio.open(f) as src:
                mapa[int(p.r0):int(p.r0) + 512, int(p.c0):int(p.c0) + 512] = src.read(1)
        with rasterio.open(S / f"mapa_{m}_oof_3m.tif", "w", driver="GTiff", height=H, width=W, count=1, dtype="uint8", crs=crs, transform=tr, compress="deflate", nodata=0) as dst:
            dst.write(mapa, 1)
        v = mapa[mapa > 0]; print(m, "mapa OOF: %s" % {c: round(float((v == i + 1).mean()), 3) for i, c in enumerate(CLASES)}, flush=True); mapas[m] = mapa

    e = pd.read_csv(MU / "etiquetas_2025_ampliada3.csv")[["id", "lon", "lat"]]
    o = pd.read_csv(INF2 / "pixel_2025_oof.csv").merge(e, on="id", validate="1:1")
    x, y = Transformer.from_crs("EPSG:4326", crs, always_xy=True).transform(o.lon.to_numpy(), o.lat.to_numpy()); col, fil = (~tr) * (x, y)
    col = np.floor(col).astype(int); fil = np.floor(fil).astype(int); dentro = (fil >= 0) & (fil < H) & (col >= 0) & (col < W)
    for m in MODELOS:
        v = np.zeros(len(o), "uint8"); v[dentro] = mapas[m][fil[dentro], col[dentro]]
        o[f"oof_{m}_3m"] = np.array([CLASES[c - 1] if c > 0 else "sin_dato" for c in v], dtype=object)
    o = o.rename(columns={"oof_s2_mas_alphaearth": "oof_pixel_union"})
    o[["id", "clase_final", "bloque12", "pliegue", "oof_pixel_union"] + [f"oof_{m}_3m" for m in MODELOS]].to_csv(INF2 / "redes3m_2025_oof.csv", index=False)
    ev = o[(o.oof_unetpp_3m != "sin_dato") & (o.oof_deeplab_3m != "sin_dato")].copy()
    print("puntos evaluables: %d de %d" % (len(ev), len(o)), flush=True)
    y_ref = ev.clase_final.to_numpy(); px = ev.oof_pixel_union.to_numpy(); bl = ev.bloque12.to_numpy(); rng = np.random.default_rng(abl.SEMILLA); abl.N_REP = 5000
    res, pr = [], []; preds = {m: ev[f"oof_{m}_3m"].to_numpy() for m in MODELOS}
    por_pl_px = [abl.macro(y_ref[ev.pliegue == k], px[ev.pliegue == k], CLASES) for k in sorted(ev.pliegue.unique())]
    res.append(dict(brazo="pixel_union_mismos_puntos", n=len(ev), macro_f1_oof=round(abl.macro(y_ref, px, CLASES), 3), min_pliegue=round(min(por_pl_px), 3), max_pliegue=round(max(por_pl_px), 3),
                    exactitud=round(float((px == y_ref).mean()), 3), **{"f1_" + c: round(v, 3) for c, v in zip(CLASES, f1_score(y_ref, px, labels=CLASES, average=None, zero_division=0))}))
    for m in MODELOS:
        p = preds[m]; por_pl = [abl.macro(y_ref[ev.pliegue == k], p[ev.pliegue == k], CLASES) for k in sorted(ev.pliegue.unique())]
        res.append(dict(brazo=f"{m}_3m_etiquetas_debiles", n=len(ev), macro_f1_oof=round(abl.macro(y_ref, p, CLASES), 3), min_pliegue=round(min(por_pl), 3), max_pliegue=round(max(por_pl), 3),
                        exactitud=round(float((p == y_ref).mean()), 3), **{"f1_" + c: round(v, 3) for c, v in zip(CLASES, f1_score(y_ref, p, labels=CLASES, average=None, zero_division=0))}))
        obs, pv = abl.permutacion_bloques(y_ref, p, px, bl, CLASES, rng); mb, mc, pm = abl.mcnemar(y_ref, p, px)
        pr.append(dict(brazo=f"{m}_3m_etiquetas_debiles", entrada="planet_20251216 RGB 3 m", contraste=f"{m} 3 m − pixel union", dif_macro_f1=round(float(obs), 3), p_permutacion_bloques=round(float(pv), 4),
                       mcnemar_b=int(mb), mcnemar_c=int(mc), p_mcnemar=round(float(pm), 4), acuerdo_con_pixel=round(float((p == px).mean()), 3), regla=regla(obs, pv)))
    obs, pv = abl.permutacion_bloques(y_ref, preds["unetpp"], preds["deeplab"], bl, CLASES, rng); mb, mc, pm = abl.mcnemar(y_ref, preds["unetpp"], preds["deeplab"])
    pr.append(dict(brazo="arquitectura", entrada="planet_20251216 RGB 3 m", contraste="unetpp − deeplab", dif_macro_f1=round(float(obs), 3), p_permutacion_bloques=round(float(pv), 4),
                   mcnemar_b=int(mb), mcnemar_c=int(mc), p_mcnemar=round(float(pm), 4), acuerdo_con_pixel=round(float((preds["unetpp"] == preds["deeplab"]).mean()), 3),
                   regla="importa_el_decodificador" if abs(obs) > 0.03 and pv < 0.05 else "no_importa"))
    pd.DataFrame(res).to_csv(INF2 / "redes3m_2025_resumen.csv", index=False); pd.DataFrame(pr).to_csv(INF2 / "redes3m_2025_pruebas.csv", index=False)
    json.dump({"n": int(len(ev)), "resumen": res, "pruebas": pr}, open(INF2 / "redes3m_2025_resumen.json", "w"), indent=1, ensure_ascii=False)
    print(pd.DataFrame(res).to_string(index=False)); print(pd.DataFrame(pr).to_string(index=False))
    for r in pr:
        print("regla", r["brazo"], r["regla"], flush=True)


if __name__ == "__main__":
    main()
