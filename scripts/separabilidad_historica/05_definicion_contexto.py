# -*- coding: utf-8 -*-
r"""Exploratorio, no preregistrado (2026-10-30, pregunta de la intérprete): ¿una definición por estructura y contexto separa mejor?
Regla propuesta: degradado si hay troncos o estructura leñosa Y manglar cerca; humedal si es cobertura rasa o no hay manglar cerca.
1. Distancia de cada punto a la unión INVEMAR 1:25.000 + GMW 2020 (referencias independientes) y al punto intacto más cercano.
2. AUC de esas distancias entre degradado y humedal v1.1.
3. Etiquetas nuevas con la regla, en los puntos con indicador de troncos, para D = 300, 500 y 1.000 m: cuántos puntos cambian.
4. ¿Se aprende? RF binario (bloques de 12 km, búfer 2,6 km, 94 variables) con la etiqueta v1.1 y con las etiquetas nuevas, sin
   usar la distancia como variable; y con v1.1 añadiendo la distancia como variable.
5. Dónde se equivoca el modelo: acierto de seis clases por troncos, copa y distancia.
SALIDAS: definicion_contexto_puntos.csv, definicion_contexto_resumen.txt
USO: python -X utf8 05_definicion_contexto.py
"""
import importlib.util
import os
from pathlib import Path

os.environ.setdefault("PROJ_DATA", os.path.join(os.path.dirname(__import__("pyogrio").__file__), "proj_data"))
import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.spatial import cKDTree
from shapely.ops import unary_union
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, roc_auc_score

AQUI = Path(__file__).resolve().parent; T = AQUI.parent; MU = T / "MUESTRA_2025"; R3 = T.parent / "PERCEPCION REMOTA AVANZADA" / "informe2_ronda3"
spec = importlib.util.spec_from_file_location("abl", MU / "40_ablacion_entradas.py"); abl = importlib.util.module_from_spec(spec); spec.loader.exec_module(abl)
BANDAS = ["B2", "B3", "B4", "B8", "B11", "B12"]
F_S2 = ["%s_%s" % (e, b) for e in ("seca", "humeda") for b in BANDAS + ["NDVI", "NDWI", "MNDWI"]] + ["fen_%s_%s" % (c, s) for c in ("NDVI", "NDWI", "MNDWI") for s in ("min", "max", "amp", "sd")]
F_AE = ["A%02d" % i for i in range(64)]; X_COLS = F_S2 + F_AE; C6 = ["agua", "humedal_herbaceo", "manglar_degradado", "manglar_intacto", "otro", "vegetacion_flotante"]
SAL = []


def p(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); SAL.append(s)


def oof_bin(d, y, cols):
    x, yy = Transformer.from_crs(4326, 32618, always_xy=True).transform(d.lon.values, d.lat.values); XY = np.c_[x, yy]; X = d[cols].to_numpy(); pr = np.full(len(d), np.nan)
    for k in sorted(d.pliegue.unique()):
        te = (d.pliegue == k).to_numpy(); tr = (~te) & (cKDTree(XY[te]).query(XY)[0] >= 2600)
        pr[te] = RandomForestClassifier(n_estimators=500, random_state=abl.SEMILLA, n_jobs=4).fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
    return pr


def main():
    V = pd.read_csv(R3 / "variables_2025_puntos.csv").drop(columns=["clase_final", "pliegue", "bloque12"], errors="ignore")
    e = pd.read_csv(MU / "etiquetas_2025_ampliada3.csv")[["id", "clase_final_v11", "fraccion_copa_20261022", "troncos_muertos_20261022"]].merge(pd.read_csv(MU / "pliegues_cv_ampliada3.csv"), on="id")
    d = V.merge(e, on="id", validate="1:1"); d = d[d.clase_final_v11.isin(C6)].reset_index(drop=True); d[X_COLS] = d[X_COLS].fillna(d[X_COLS].median())
    aoi = gpd.read_file(T / "AOI" / "AOI_tesis_CGSM_v1.geojson").to_crs(4326)
    inv = gpd.read_file(Path(os.environ.get("CGSM_INVEMAR_GEOJSON", T.parent / "PROG_SIG" / "Docker_1" / "proyecto-cgsm" / "data" / "validation" / "invemar_manglar_25k.geojson"))).to_crs(9377)
    gmw = gpd.read_file("zip://" + str(T / "PROYECTO" / "gmw_v3_2020_vec.zip"), bbox=tuple(aoi.total_bounds)).to_crs(9377)
    ref = unary_union([inv.geometry.buffer(0).union_all(), gmw.geometry.buffer(0).union_all()])
    pts = gpd.GeoSeries(gpd.points_from_xy(d.lon, d.lat), crs=4326).to_crs(9377); d["dist_ref"] = pts.distance(ref).to_numpy().round(0)
    XY = np.c_[pts.x, pts.y]; intac = (d.clase_final_v11 == "manglar_intacto").to_numpy(); dist = np.full(len(d), np.nan)
    for b in d.bloque12.unique():                                                  # puntos intactos de otros bloques: sin vecinos del propio bloque
        m = (d.bloque12 == b).to_numpy(); o = intac & ~m; dist[m] = cKDTree(XY[o]).query(XY[m])[0]
    d["dist_intacto"] = dist.round(0)
    dh = d[d.clase_final_v11.isin(["manglar_degradado", "humedal_herbaceo"])]; y = (dh.clase_final_v11 == "manglar_degradado").astype(int)
    p("== Distancias, degradado (n %d) frente a humedal (n %d), v1.1" % (y.sum(), (y == 0).sum()))
    for v in ("dist_ref", "dist_intacto"):
        a = roc_auc_score(y, dh[v]); p(v, "AUC %.3f" % max(a, 1 - a), "| mediana degradado %.0f m, humedal %.0f m" % (dh[y == 1][v].median(), dh[y == 0][v].median()))
    con = dh[dh.troncos_muertos_20261022.isin(["si", "no"])].copy(); t = con.troncos_muertos_20261022 == "si"; p("puntos con indicador de troncos:", len(con), "| con troncos", int(t.sum()))
    p("== Etiquetas con la regla (troncos y manglar a menos de D m = degradado*, resto = humedal*)")
    y11 = (con.clase_final_v11 == "manglar_degradado").astype(int).to_numpy(); r = {}
    p("RF binario v1.1: AUC %.3f" % roc_auc_score(y11, (pr0 := oof_bin(con, y11, X_COLS))), "| macro-F1 %.3f" % f1_score(y11, pr0 > 0.5, average="macro"))
    pr1 = oof_bin(con.assign(dist_ref_v=con.dist_ref), y11, X_COLS + ["dist_ref"]); p("RF binario v1.1 + distancia como variable: AUC %.3f" % roc_auc_score(y11, pr1), "| macro-F1 %.3f" % f1_score(y11, pr1 > 0.5, average="macro"))
    for D in (300, 500, 1000):
        yn = (t & (con.dist_ref <= D)).astype(int).to_numpy(); pr = oof_bin(con, yn, X_COLS)
        p("D %4d m: degradado* %d, humedal* %d, cambian %d de %d (%.0f %%) | RF AUC %.3f macro-F1 %.3f" % (D, yn.sum(), (yn == 0).sum(), (yn != y11).sum(), len(yn), 100 * (yn != y11).mean(), roc_auc_score(yn, pr), f1_score(yn, pr > 0.5, average="macro")))
    yt = t.astype(int).to_numpy(); pr = oof_bin(con, yt, X_COLS); p("Solo troncos: con %d, sin %d | RF AUC %.3f macro-F1 %.3f" % (yt.sum(), (yt == 0).sum(), roc_auc_score(yt, pr), f1_score(yt, pr > 0.5, average="macro")))
    p("== Dónde se equivoca el RF de seis clases, v1.1, 880 puntos")
    w = d.copy(); w["clase_final"] = w.clase_final_v11; o = abl.oof(w, X_COLS, 2600); w["pred"] = o; p("macro-F1 %.3f" % abl.macro(w.clase_final.to_numpy(), o, C6)); w.drop(columns=X_COLS).to_csv(AQUI / "definicion_contexto_puntos.csv", index=False)
    for c in ("manglar_degradado", "humedal_herbaceo"):
        q = w[w.clase_final == c]; p(c, "n", len(q), "acierto %.2f" % (q.pred == c).mean(), "| predicho:", q.pred.value_counts().to_dict())
        for nom, g in (("troncos", q.troncos_muertos_20261022), ("copa", q.fraccion_copa_20261022), ("dist_ref", pd.cut(q.dist_ref, [-1, 0, 300, 1000, 1e7], labels=["dentro", "<300 m", "300-1000 m", ">1 km"]))):
            p("  ", nom, {str(k): "%d/%d" % ((v.pred == c).sum(), len(v)) for k, v in q.groupby(g, observed=True)})
    (AQUI / "definicion_contexto_resumen.txt").write_text("\n".join(SAL), encoding="utf-8")


if __name__ == "__main__":
    main()
