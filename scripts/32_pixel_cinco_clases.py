# -*- coding: utf-8 -*-
r"""Lectura principal en cinco clases (desviación del 2026-11-18 en PLAN_informe2.md): línea base por píxel.
Etiquetas v1.1 (v11_respaldo/variables_2025_puntos.csv) con humedal herbáceo y manglar degradado unidos en "abierto".
Mismo motor que 01 y 30 (40_ablacion_entradas.py): Random Forest, pliegues de 12 km, búfer de 2.600 m, semilla.
SALIDAS (cinco_clases/): variables_2025_puntos.csv (v1.1 con la clase unida), pixel_2025_oof.csv, pixel_2025_resumen.csv,
pixel_2025_clases.csv, pixel_2025_pruebas.csv, con los mismos nombres de columnas que las de seis clases.
USO: python -X utf8 32_pixel_cinco_clases.py
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

AQUI = Path(__file__).resolve().parent; MU = AQUI.parent.parent / "AVANCE TESIS" / "MUESTRA_2025"; SAL = AQUI / "cinco_clases"; SAL.mkdir(exist_ok=True)
spec = importlib.util.spec_from_file_location("abl", MU / "40_ablacion_entradas.py"); abl = importlib.util.module_from_spec(spec); spec.loader.exec_module(abl)
UNE = {"humedal_herbaceo": "abierto", "manglar_degradado": "abierto"}
BANDAS = ["B2", "B3", "B4", "B8", "B11", "B12"]
F_S2 = ["%s_%s" % (e, b) for e in ("seca", "humeda") for b in BANDAS + ["NDVI", "NDWI", "MNDWI"]] + ["fen_%s_%s" % (c, s) for c in ("NDVI", "NDWI", "MNDWI") for s in ("min", "max", "amp", "sd")]
F_AE = ["A%02d" % i for i in range(64)]
ENT = {"s2_multitemporal": F_S2, "alphaearth": F_AE, "s2_mas_alphaearth": F_S2 + F_AE}


def main():
    d = pd.read_csv(AQUI / "v11_respaldo" / "variables_2025_puntos.csv")
    print("etiquetas leídas de", AQUI / "v11_respaldo" / "variables_2025_puntos.csv", d.clase_final.value_counts().to_dict())
    d["clase_final"] = d.clase_final.replace(UNE); d.to_csv(SAL / "variables_2025_puntos.csv", index=False, lineterminator="\n")
    C5 = sorted(d.clase_final.unique()); assert len(C5) == 5, C5
    y, bl = d.clase_final.to_numpy(), d.bloque12.to_numpy(); rng = np.random.default_rng(abl.SEMILLA); abl.N_REP = 2000
    o = d[["id", "clase_final", "borde_final", "bloque12", "pliegue"]].copy(); res, cls, pr = [], [], []
    for e, cols in ENT.items():
        p = abl.oof(d, cols, 2600); o["oof_" + e] = p
        por = [abl.macro(y[d.pliegue == k], p[d.pliegue == k], C5) for k in sorted(d.pliegue.unique())]
        res.append(dict(brazo=e, n_vars=len(cols), macro_f1_oof=round(abl.macro(y, p, C5), 3), min_pliegue=round(min(por), 3), max_pliegue=round(max(por), 3), exactitud=round(float((p == y).mean()), 3)))
        for c, f in zip(C5, f1_score(y, p, labels=C5, average=None, zero_division=0)):
            cls.append(dict(brazo=e, clase=c, f1=round(f, 3), n=int((y == c).sum())))
    for a, b in (("alphaearth", "s2_multitemporal"), ("s2_mas_alphaearth", "s2_multitemporal"), ("s2_mas_alphaearth", "alphaearth")):
        obs, pv = abl.permutacion_bloques(y, o["oof_" + a].to_numpy(), o["oof_" + b].to_numpy(), bl, C5, rng); mb, mc, pm = abl.mcnemar(y, o["oof_" + a].to_numpy(), o["oof_" + b].to_numpy())
        pr.append(dict(contraste="%s − %s" % (a, b), dif_macro_f1=round(float(obs), 3), p_permutacion_bloques=round(float(pv), 4), mcnemar_b=mb, mcnemar_c=mc, p_mcnemar=round(pm, 4)))
    o.to_csv(SAL / "pixel_2025_oof.csv", index=False); pd.DataFrame(res).to_csv(SAL / "pixel_2025_resumen.csv", index=False)
    pd.DataFrame(cls).to_csv(SAL / "pixel_2025_clases.csv", index=False); pd.DataFrame(pr).to_csv(SAL / "pixel_2025_pruebas.csv", index=False)
    print(pd.DataFrame(res).to_string(index=False)); print(pd.DataFrame(pr).to_string(index=False)); print(pd.DataFrame(cls).pivot(index="clase", columns="brazo", values="f1").to_string())


if __name__ == "__main__":
    main()
