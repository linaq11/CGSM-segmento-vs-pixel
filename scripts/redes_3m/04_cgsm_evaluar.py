# -*- coding: utf-8 -*-
r"""Variante CGSM del cuaderno UNet++: evaluación fuera de pliegue (preregistro PREREGISTRO_cgsm_unetpp.md, punto 4).
1. Mosaico fuera de pliegue a 3 m con las predicciones de los cinco pliegues (salida_cgsm/k<k>/pred/*.tif).
2. En los 720 puntos de la cadena del Informe 2: clase de la red en el píxel de 3 m (principal) y por mayoría 3 x 3
   (sensibilidad); maestro = oof_s2_mas_alphaearth colapsado a manglar / no manglar; referencia = clase_final colapsada.
   Macro-F1 de dos clases, por pliegue, permutación pareada por bloques de 12 km y McNemar; quién corrige a quién.
3. Secundario: los 880 puntos v1.3 frente al mosaico.
SALIDAS: salida_cgsm/mapa_unetpp_oof_3m.tif, cgsm_unetpp_puntos.csv, cgsm_unetpp_resumen.json
USO: python -X utf8 04_cgsm_evaluar.py          (etiquetas v1.3)
     python -X utf8 04_cgsm_evaluar.py --v11    (etiquetas v1.1: lee informe2/v11_respaldo/ y clase_final_v11; salidas con sufijo _v11)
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

AQUI = Path(__file__).resolve().parent; D = AQUI / "datos_cgsm"; S = AQUI / "salida_cgsm"
V11 = "--v11" in sys.argv; SUF = "_v11" if V11 else ""; COL880 = "clase_final_v11" if V11 else "clase_final"
INF2 = AQUI.parents[2] / "PERCEPCION REMOTA AVANZADA" / "informe2" / ("v11_respaldo" if V11 else ""); MU = AQUI.parents[2] / "AVANCE TESIS" / "MUESTRA_2025"
spec = importlib.util.spec_from_file_location("abl", MU / "40_ablacion_entradas.py"); abl = importlib.util.module_from_spec(spec); spec.loader.exec_module(abl)
MANGLAR = {"manglar_intacto", "manglar_degradado"}; CL = ["manglar", "no_manglar"]


def binaria(s):
    return np.where(pd.Series(s).isin(MANGLAR), "manglar", "no_manglar")


def main():
    malla = json.load(open(D / "malla.json")); H, W = malla["shape"]; tr = rasterio.Affine(*malla["transform"]); crs = malla["crs"]
    mapa = np.zeros((H, W), "uint8"); t = pd.read_csv(D / "parches.csv")
    for _, p in t.iterrows():
        f = S / f"k{int(p.pliegue)}" / "pred" / f"{p.id}.tif"
        if not f.exists():
            raise SystemExit(f"falta la predicción {f}")
        with rasterio.open(f) as src:
            mapa[int(p.r0):int(p.r0) + 512, int(p.c0):int(p.c0) + 512] = src.read(1)
    with rasterio.open(S / "mapa_unetpp_oof_3m.tif", "w", driver="GTiff", height=H, width=W, count=1, dtype="uint8", crs=crs, transform=tr, compress="deflate", nodata=0) as dst:
        dst.write(mapa, 1)
    print("mapa OOF: manglar %.1f %% de lo predicho" % (100 * (mapa == 2).sum() / max((mapa > 0).sum(), 1)), flush=True)

    # puntos
    e = pd.read_csv(MU / "etiquetas_2025_ampliada3.csv")[["id", "lon", "lat"]]
    to_utm = Transformer.from_crs("EPSG:4326", crs, always_xy=True)

    def muestrear(df):
        x, y = to_utm.transform(df.lon.to_numpy(), df.lat.to_numpy()); col, fil = (~tr) * (x, y); col = np.floor(col).astype(int); fil = np.floor(fil).astype(int)
        v1 = np.full(len(df), 0, "uint8"); v3 = np.full(len(df), 0, "uint8")
        for i, (r, c) in enumerate(zip(fil, col)):
            if 0 <= r < H and 0 <= c < W:
                v1[i] = mapa[r, c]; w = mapa[max(r - 1, 0):r + 2, max(c - 1, 0):c + 2]; w = w[w > 0]
                v3[i] = (2 if (w == 2).sum() > len(w) / 2 else 1) if len(w) else 0
        return v1, v3

    o = pd.read_csv(INF2 / "pixel_2025_oof.csv").merge(e, on="id", validate="1:1")
    o["red_px"], o["red_3x3"] = muestrear(o)
    o["ref"] = binaria(o.clase_final); o["maestro"] = binaria(o.oof_s2_mas_alphaearth)
    o["red"] = np.where(o.red_px == 2, "manglar", np.where(o.red_px == 1, "no_manglar", "sin_dato")); o["red3"] = np.where(o.red_3x3 == 2, "manglar", np.where(o.red_3x3 == 1, "no_manglar", "sin_dato"))
    o.to_csv(S / f"cgsm_unetpp_puntos{SUF}.csv", index=False)
    v = o[o.red != "sin_dato"].copy(); print("puntos evaluables: %d de %d (sin dato: nubes o fuera del mosaico)" % (len(v), len(o)), flush=True)
    rng = np.random.default_rng(abl.SEMILLA); abl.N_REP = 5000
    y, m, r, r3, bl = v.ref.to_numpy(), v.maestro.to_numpy(), v.red.to_numpy(), v.red3.to_numpy(), v.bloque12.to_numpy()
    res = {"n": int(len(v)), "macro_f1": {"maestro": abl.macro(y, m, CL), "red_pixel": abl.macro(y, r, CL), "red_3x3": abl.macro(y, r3, CL)},
           "por_pliegue": {int(k): {"maestro": abl.macro(y[v.pliegue == k], m[v.pliegue == k], CL), "red": abl.macro(y[v.pliegue == k], r[v.pliegue == k], CL), "n": int((v.pliegue == k).sum())} for k in sorted(v.pliegue.unique())}}
    for nombre, pred in (("red_pixel", r), ("red_3x3", r3)):
        obs, p = abl.permutacion_bloques(y, pred, m, bl, CL, rng); b, c, pm = abl.mcnemar(y, pred, m)
        res[nombre + "_vs_maestro"] = {"dif_macro_f1": round(float(obs), 4), "p_permutacion": round(float(p), 4), "solo_red": int(b), "solo_maestro": int(c), "p_mcnemar": round(float(pm), 4)}
    res["f1_por_clase"] = {k: dict(zip(CL, f1_score(y, pred, labels=CL, average=None, zero_division=0).round(3).tolist())) for k, pred in (("maestro", m), ("red_pixel", r))}
    res["corrige"] = {"maestro_falla_red_acierta": int(((m != y) & (r == y)).sum()), "red_falla_maestro_acierta": int(((r != y) & (m == y)).sum()), "ambos_fallan": int(((m != y) & (r != y)).sum())}
    res["acuerdo_red_maestro"] = round(float((r == m).mean()), 4)
    # secundario: 880 puntos v1.3
    a = pd.read_csv(MU / "etiquetas_2025_ampliada3.csv"); a["red_px"], a["red_3x3"] = muestrear(a); a["ref"] = binaria(a[COL880])
    va = a[a.red_px > 0]; ra = np.where(va.red_px == 2, "manglar", "no_manglar")
    res["v13_880"] = {"n": int(len(va)), "macro_f1_red": abl.macro(va.ref.to_numpy(), ra, CL), "f1_manglar": float(f1_score(va.ref, ra, pos_label="manglar"))}
    res["regla"] = ("corrige" if res["red_pixel_vs_maestro"]["dif_macro_f1"] > 0.03 and res["red_pixel_vs_maestro"]["p_permutacion"] < 0.05 else
                    "empeora" if res["red_pixel_vs_maestro"]["dif_macro_f1"] < -0.03 and res["red_pixel_vs_maestro"]["p_permutacion"] < 0.05 else "reproduce")
    (S / f"cgsm_unetpp_resumen{SUF}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
