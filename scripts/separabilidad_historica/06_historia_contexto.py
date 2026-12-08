# -*- coding: utf-8 -*-
r"""Exploratorio, no preregistrado (2026-10-30): dos ideas de la intérprete.
A. "Solo leñoso" frente a "con vegetación rasa": ¿cuántos puntos tienen NDVI bajo en el óptico de 2025, y cómo se reparten?
B. Temporal: ¿en la zona indecisa hubo dosel antes o después? Descriptores de la serie Landsat por lustro: máximo, mínimo, rango,
   pendiente, último menos primero, y lustros con NDVI >= 0,70. AUC entre degradado y humedal v1.1, global y solo en los puntos
   donde el RF duda (probabilidad fuera de pliegue entre 0,35 y 0,65).
C. RF binario degradado-humedal: 94 variables; más distancia; más historia; más ambas.
SALIDA: historia_contexto_resumen.txt
USO: python -X utf8 06_historia_contexto.py
"""
import importlib.util
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.spatial import cKDTree
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, roc_auc_score

warnings.filterwarnings("ignore")
AQUI = Path(__file__).resolve().parent; T = AQUI.parent; MU = T / "MUESTRA_2025"; R3 = T.parent / "PERCEPCION REMOTA AVANZADA" / "informe2_ronda3"
spec = importlib.util.spec_from_file_location("abl", MU / "40_ablacion_entradas.py"); abl = importlib.util.module_from_spec(spec); spec.loader.exec_module(abl)
BANDAS = ["B2", "B3", "B4", "B8", "B11", "B12"]
F_S2 = ["%s_%s" % (e, b) for e in ("seca", "humeda") for b in BANDAS + ["NDVI", "NDWI", "MNDWI"]] + ["fen_%s_%s" % (c, s) for c in ("NDVI", "NDWI", "MNDWI") for s in ("min", "max", "amp", "sd")]
F_AE = ["A%02d" % i for i in range(64)]; X = F_S2 + F_AE; SAL = []


def p(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); SAL.append(s)


def oof(d, y, cols):
    x, yy = Transformer.from_crs(4326, 32618, always_xy=True).transform(d.lon.values, d.lat.values); XY = np.c_[x, yy]; Xm = d[cols].to_numpy(); pr = np.full(len(d), np.nan)
    for k in sorted(d.pliegue.unique()):
        te = (d.pliegue == k).to_numpy(); tr = (~te) & (cKDTree(XY[te]).query(XY)[0] >= 2600)
        pr[te] = RandomForestClassifier(n_estimators=500, random_state=abl.SEMILLA, n_jobs=4).fit(Xm[tr], y[tr]).predict_proba(Xm[te])[:, 1]
    return pr


def main():
    V = pd.read_csv(R3 / "variables_2025_puntos.csv").drop(columns=["clase_final", "pliegue", "bloque12"], errors="ignore")
    c = pd.read_csv(AQUI / "definicion_contexto_puntos.csv")[["id", "clase_final_v11", "troncos_muertos_20261022", "fraccion_copa_20261022", "pliegue", "dist_ref"]]
    l = pd.read_csv(AQUI / "landsat_historia_puntos.csv"); per = [k for k in l.columns if k.startswith("ndvi_")]
    d = V.merge(c, on="id").merge(l[["id"] + per], on="id"); d[X] = d[X].fillna(d[X].median()); n = d[per].to_numpy(); t = np.arange(len(per))
    d["h_max"], d["h_min"] = np.nanmax(n, 1), np.nanmin(n, 1); d["h_rango"] = d.h_max - d.h_min; d["h_ult_primero"] = n[:, -1] - n[:, 0]
    d["h_pend"] = [np.polyfit(t[np.isfinite(f)], f[np.isfinite(f)], 1)[0] if np.isfinite(f).sum() > 2 else np.nan for f in n]; d["h_lustros_07"] = (n >= 0.70).sum(1); H = ["h_max", "h_min", "h_rango", "h_ult_primero", "h_pend", "h_lustros_07"]
    p("== A. NDVI seco 2025 por clase (v1.1, 880 puntos)")
    for u in (0.30, 0.40):
        p("NDVI seco <", u, {k: "%d/%d" % ((g.seca_NDVI < u).sum(), len(g)) for k, g in d.groupby("clase_final_v11")})
    dh = d[d.clase_final_v11.isin(["manglar_degradado", "humedal_herbaceo"])].reset_index(drop=True); y = (dh.clase_final_v11 == "manglar_degradado").astype(int).to_numpy()
    p("== B. Historia, degradado frente a humedal (n %d, %d)" % (y.sum(), (y == 0).sum()))
    for v in per + H:
        m = dh[v].notna(); a = roc_auc_score(y[m], dh[v][m]); p(v, "AUC %.3f" % max(a, 1 - a), "mayor en degradado" if a >= 0.5 else "mayor en humedal", "| medianas %.2f %.2f" % (dh[y == 1][v].median(), dh[y == 0][v].median()))
    dh[H] = dh[H].fillna(dh[H].median()); dh[per] = dh[per].fillna(dh[per].median())
    p("== C. RF binario, fuera de pliegue")
    base = oof(dh, y, X); ind = (base > 0.35) & (base < 0.65)
    for nom, cols in (("94 variables", X), ("94 + distancia", X + ["dist_ref"]), ("94 + historia", X + per + H), ("94 + distancia + historia", X + ["dist_ref"] + per + H), ("solo distancia + historia", ["dist_ref"] + per + H)):
        pr = oof(dh, y, cols); p(nom, "AUC %.3f" % roc_auc_score(y, pr), "macro-F1 %.3f" % f1_score(y, pr > 0.5, average="macro"), "| en zona indecisa (n %d) AUC %.3f" % (ind.sum(), roc_auc_score(y[ind], pr[ind])))
    q = dh[ind]; yi = y[ind]; p("== En la zona indecisa, n", len(q))
    for v in ("dist_ref", "h_max", "h_lustros_07", "h_ult_primero", per[0], per[-1]):
        a = roc_auc_score(yi, q[v]); p(v, "AUC %.3f" % max(a, 1 - a), "mayor en degradado" if a >= 0.5 else "mayor en humedal")
    (AQUI / "historia_contexto_resumen.txt").write_text("\n".join(SAL), encoding="utf-8")


if __name__ == "__main__":
    main()
