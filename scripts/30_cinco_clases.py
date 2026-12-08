# -*- coding: utf-8 -*-
r"""Lectura de cinco clases del Informe 2 (análisis posterior declarado, 2026-10-30): humedal herbáceo y manglar degradado unidos.
Dos formas: (a) colapsar las predicciones de seis clases ya hechas; (b) reentrenar el Random Forest en cinco clases.
Mismas variables, pliegues y búfer de la Tabla 1, etiquetas v1.1 (principal) y v1.3 (sensibilidad). Contrastes por permutación
pareada por bloques.
SALIDAS: cinco_clases_2025_resumen.csv, cinco_clases_2025_pruebas.csv
USO: python -X utf8 30_cinco_clases.py
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

AQUI = Path(__file__).resolve().parent; MU = AQUI.parent.parent / "AVANCE TESIS" / "MUESTRA_2025"
spec = importlib.util.spec_from_file_location("abl", MU / "40_ablacion_entradas.py"); abl = importlib.util.module_from_spec(spec); spec.loader.exec_module(abl)
C5 = ["agua", "abierto", "manglar_intacto", "otro", "vegetacion_flotante"]; UNE = {"humedal_herbaceo": "abierto", "manglar_degradado": "abierto"}
BANDAS = ["B2", "B3", "B4", "B8", "B11", "B12"]
F_S2 = ["%s_%s" % (e, b) for e in ("seca", "humeda") for b in BANDAS + ["NDVI", "NDWI", "MNDWI"]] + ["fen_%s_%s" % (c, s) for c in ("NDVI", "NDWI", "MNDWI") for s in ("min", "max", "amp", "sd")]
F_AE = ["A%02d" % i for i in range(64)]
ENT = {"s2_multitemporal": F_S2, "alphaearth": F_AE, "s2_mas_alphaearth": F_S2 + F_AE}
VER = {"v1.1": AQUI / "v11_respaldo" / "pixel_2025_oof.csv", "v1.3": AQUI / "pixel_2025_oof.csv"}


def main():
    V = pd.read_csv(AQUI / "variables_2025_puntos.csv").drop(columns=["clase_final"]); rng = np.random.default_rng(abl.SEMILLA); abl.N_REP = 2000; res, pr = [], []
    for ver, f in VER.items():
        o = pd.read_csv(f); d = V.merge(o[["id", "clase_final"]], on="id", validate="1:1"); d["clase_final"] = d.clase_final.replace(UNE); y = d.clase_final.to_numpy(); bl = d.bloque12.to_numpy(); oo = {}
        for e, cols in ENT.items():
            col = o.set_index("id").loc[d.id, "oof_" + e].replace(UNE).to_numpy(); oo[e] = abl.oof(d, cols, 2600)
            por = [abl.macro(y[d.pliegue == k], oo[e][d.pliegue == k], C5) for k in sorted(d.pliegue.unique())]
            res.append(dict(version=ver, entrada=e, colapsado=round(abl.macro(y, col, C5), 3), reentrenado=round(abl.macro(y, oo[e], C5), 3), min_pliegue=round(min(por), 3), max_pliegue=round(max(por), 3), exactitud=round(float((oo[e] == y).mean()), 3),
                            **{"f1_" + c: round(v, 3) for c, v in zip(C5, f1_score(y, oo[e], labels=C5, average=None, zero_division=0))}))
        for a, b in (("alphaearth", "s2_multitemporal"), ("s2_mas_alphaearth", "s2_multitemporal"), ("s2_mas_alphaearth", "alphaearth")):
            obs, pv = abl.permutacion_bloques(y, oo[a], oo[b], bl, C5, rng); pr.append(dict(version=ver, contraste=a + " - " + b, dif=round(float(obs), 3), p=round(float(pv), 4)))
    R = pd.DataFrame(res); P = pd.DataFrame(pr); R.to_csv(AQUI / "cinco_clases_2025_resumen.csv", index=False); P.to_csv(AQUI / "cinco_clases_2025_pruebas.csv", index=False); print(R.to_string(index=False)); print(P.to_string(index=False))


if __name__ == "__main__":
    main()
