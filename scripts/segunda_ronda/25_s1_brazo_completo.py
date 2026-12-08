# -*- coding: utf-8 -*-
r"""Sentinel-1 sobre el brazo de contexto completo de la Tabla 9 (decisión de Lina, 2026-12-04), con etiquetas v1.1.

24_s1_entrada.py midió Sentinel-1 contra el píxel + medias del objeto SLIC 0,25 ha (188 variables, 0,602). El brazo de
contexto de la Tabla 9 (03_clasificar_segmentos.py, pixel_mas_segmento) lleva además las desviaciones internas del objeto
(258 variables, 0,613). Este script arma los dos brazos como sus scripts de origen, sobre los 820 puntos con la etiqueta
clase_final_v11, les suma las mismas 28 variables S1 de 24 (píxel y media en el objeto SLIC, de s1_2025_puntos.csv) y
contrasta cada brazo con S1 frente a su base sin S1. Control: los brazos sin S1 deben reproducir 0,602 y 0,613, y el de
188 con S1, 0,607 (v11_respaldo/s1_2025_resumen.csv y segmento_2025_resumen_slic_025ha.csv).

SALIDAS: v11_respaldo/s1_completo_2025_{resumen,pruebas}.csv
USO: python 25_s1_brazo_completo.py
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("m24", AQUI / "24_s1_entrada.py"); m24 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m24)
abl, m03, m21, SEGC, CLASES, BUFER = m24.abl, m24.m03, m24.m21, m24.SEGC, m24.CLASES, m24.BUFER
ETIQ = AQUI.parent.parent / "AVANCE TESIS" / "MUESTRA_2025" / "etiquetas_2025_ampliada3.csv"
SAL = AQUI / "v11_respaldo"


def main():
    v11 = pd.read_csv(ETIQ)[["id", "clase_final_v11"]]
    base = pd.read_csv(AQUI / "variables_2025_puntos.csv")
    base = base.merge(v11, on="id", how="left"); assert base.clase_final_v11.notna().all()
    base["clase_final"] = base.pop("clase_final_v11")
    print("leído:", AQUI / "variables_2025_puntos.csv", "| %d puntos, etiqueta clase_final_v11 de %s" % (len(base), ETIQ.name), flush=True)
    # brazo de 24: píxel + medias del objeto (+ S1), con la misma imputación
    d = base.copy()
    for c in SEGC:
        if d[c].isna().any(): d[c] = d[c].fillna(d.groupby("clase_final")[c].transform("median"))
    t = m24.extraer(d[["id", "lon", "lat"]]).set_index("id").loc[d.id].reset_index()
    for pref in ("px_", "os_"):
        d = pd.concat([d.reset_index(drop=True), m24.rasgos(t, pref).reset_index(drop=True)], axis=1)
    d = pd.concat([d.reset_index(drop=True), m21.contexto(d, "slic_025ha", "c025_").reset_index(drop=True)], axis=1)
    for c in d.columns:
        if d[c].dtype != object and d[c].isna().any(): d[c] = d[c].fillna(d.groupby("clase_final")[c].transform("median")).fillna(d[c].median())
    S1 = [c for c in d.columns if c.startswith("px_s1_") or c.startswith("os_s1_")]
    # brazo de 03: píxel + medias + desviaciones del objeto, con la misma construcción
    ids, _, _ = m03.poligonos_de_puntos(m24.DATOS / "segmentos_slic_025ha.tif", base)
    vs = pd.read_csv(AQUI / "segmentos_puntos_slic_025ha.csv")
    F_SD = ["sd_seca_" + b for b in m03.BANDAS] + [a + "_sd" for a in m03.F_AE]
    ds = base[["id", "lon", "lat", "clase_final", "bloque12", "pliegue"]].assign(sid=ids).merge(vs, on="sid", how="left")
    sin = (ds.sid == 0).to_numpy()
    for c in SEGC:
        ds.loc[sin, c] = base.loc[sin, c].values
    for c in F_SD + ["area_ha"]:
        ds[c] = ds[c].fillna(0.0)
    for c in SEGC:
        if ds[c].isna().any(): ds[c] = ds[c].fillna(ds.groupby("clase_final")[c].transform("median"))
    for c in SEGC:
        ds["seg_" + c] = ds[c].values; ds[c] = base[c].values
    for c in S1:
        ds[c] = d[c].values
    F_SEG = ["seg_" + c for c in SEGC]
    assert (ds.id.values == d.id.values).all()
    brazos = [("pixel_mas_slic025_medias", d, SEGC + ["c025_" + c for c in SEGC]),
              ("pixel_mas_slic025_medias_mas_s1", d, SEGC + ["c025_" + c for c in SEGC] + S1),
              ("pixel_mas_slic025_completo", ds, SEGC + F_SEG + F_SD),
              ("pixel_mas_slic025_completo_mas_s1", ds, SEGC + F_SEG + F_SD + S1)]
    y, bloques = d.clase_final.to_numpy(), d.bloque12.to_numpy(); rng = np.random.default_rng(abl.SEMILLA)
    from sklearn.metrics import f1_score
    res, pr, oofs = [], [], {}
    for nombre, df, cc in brazos:
        p = abl.oof(df, cc, BUFER); oofs[nombre] = p
        f1 = dict(zip(CLASES, f1_score(y, p, labels=CLASES, average=None, zero_division=0)))
        res.append(dict(brazo=nombre, n_vars=len(cc), macro_f1_oof=round(abl.macro(y, p, CLASES), 3), exactitud=round(float((p == y).mean()), 3),
                        f1_humedal_herbaceo=round(f1["humedal_herbaceo"], 3), f1_manglar_degradado=round(f1["manglar_degradado"], 3)))
        print(res[-1], flush=True)
        if nombre.endswith("_mas_s1"):
            ref = nombre[:-len("_mas_s1")]
            obs, pv = abl.permutacion_bloques(y, p, oofs[ref], bloques, CLASES, rng); mb, mc, pm = abl.mcnemar(y, p, oofs[ref])
            pr.append(dict(contraste=nombre + " − " + ref, dif_macro_f1=round(obs, 3), p_permutacion_bloques=round(pv, 4), mcnemar_b=mb, mcnemar_c=mc, p_mcnemar=round(pm, 4)))
            print(pr[-1], flush=True)
    pd.DataFrame(res).to_csv(SAL / "s1_completo_2025_resumen.csv", index=False); pd.DataFrame(pr).to_csv(SAL / "s1_completo_2025_pruebas.csv", index=False)
    print("escrito:", SAL / "s1_completo_2025_resumen.csv", flush=True)


if __name__ == "__main__":
    main()
