# -*- coding: utf-8 -*-
r"""Curva de eficiencia de etiquetas sobre la muestra propia de 2025 (PREREGISTRO_eficiencia_etiquetas.md).
Para cada versión de etiquetas (v1.1 principal, v1.3 sensibilidad), pliegue k (bloques de 12 km, búfer 2,6 km),
tamaño n de entrenamiento y repetición: misma submuestra estratificada para las tres entradas, RF 500 árboles,
predicción del pliegue. Macro-F1 OOF por repetición, diferencias pareadas, permutación por bloques en n clave.
SALIDAS: eficiencia_etiquetas_2025_{curva,resumen,pruebas}.csv, eficiencia_etiquetas_2025_resumen.json
USO: python -X utf8 27_eficiencia_etiquetas.py [--reps 20] [--jobs 4]
"""
import importlib.util
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.spatial import cKDTree
from sklearn.ensemble import RandomForestClassifier

AQUI = Path(__file__).resolve().parent; MU = AQUI.parent.parent / "AVANCE TESIS" / "MUESTRA_2025"
spec = importlib.util.spec_from_file_location("abl", MU / "40_ablacion_entradas.py"); abl = importlib.util.module_from_spec(spec); spec.loader.exec_module(abl)
BANDAS = ["B2", "B3", "B4", "B8", "B11", "B12"]
F_S2 = ["%s_%s" % (e, b) for e in ("seca", "humeda") for b in BANDAS + ["NDVI", "NDWI", "MNDWI"]] + ["fen_%s_%s" % (c, s) for c in ("NDVI", "NDWI", "MNDWI") for s in ("min", "max", "amp", "sd")]
F_AE = ["A%02d" % i for i in range(64)]
ENTRADAS = {"s2_multitemporal": F_S2, "alphaearth": F_AE, "s2_mas_alphaearth": F_S2 + F_AE}
CLASES = ["agua", "humedal_herbaceo", "manglar_degradado", "manglar_intacto", "otro", "vegetacion_flotante"]
TAMANOS = [25, 50, 100, 200, 400]; BUFER = 2600; SEMILLA = abl.SEMILLA
REPS = int(sys.argv[sys.argv.index("--reps") + 1]) if "--reps" in sys.argv else 20
JOBS = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
VERSIONES = {"v11": AQUI / "v11_respaldo" / "pixel_2025_oof.csv", "v13": AQUI / "pixel_2025_oof.csv"}
N_CLAVE = [50, 100, 200]; CK = AQUI / "_eficiencia_ckpt"; CK.mkdir(exist_ok=True)


def submuestra(idx_tr, y, n, rng):
    """n índices de idx_tr estratificados por clase en proporción a su frecuencia, mínimo uno por clase."""
    if n >= len(idx_tr):
        return idx_tr
    clases, cuentas = np.unique(y[idx_tr], return_counts=True)
    cuota = np.maximum(1, np.floor(cuentas / cuentas.sum() * n).astype(int))
    while cuota.sum() < n:
        cuota[np.argmax(cuentas / cuota)] += 1
    while cuota.sum() > n:
        cuota[np.argmax(cuota)] -= 1
    out = []
    for c, q in zip(clases, cuota):
        cand = idx_tr[y[idx_tr] == c]; out.append(rng.choice(cand, size=min(q, len(cand)), replace=False))
    return np.concatenate(out)


def main():
    V = pd.read_csv(AQUI / "variables_2025_puntos.csv").drop(columns=["clase_final"])
    x, yy = Transformer.from_crs(4326, 32618, always_xy=True).transform(V.lon.values, V.lat.values); XY = np.c_[x, yy]
    filas = []; oofs = {}
    for ver, f in VERSIONES.items():
        lab = pd.read_csv(f)[["id", "clase_final"]]; d = V.merge(lab, on="id", validate="1:1"); assert len(d) == 720
        y = d.clase_final.to_numpy(); bl = d.bloque12.to_numpy(); X = {e: d[c].to_numpy() for e, c in ENTRADAS.items()}
        tamanos = TAMANOS + ["todo"]
        for rep in range(REPS):
            ck = CK / f"{ver}_rep{rep:02d}.pkl"                       # reanudable: una repetición por archivo (WinError 1450 a las ~3.000 corridas)
            if ck.exists():
                guardado = pickle.load(open(ck, "rb")); filas.extend(guardado["filas"]); oofs.update(guardado["oofs"]); continue
            pred = {(n, e): np.empty(len(d), dtype=object) for n in tamanos for e in ENTRADAS}; n_real = {}
            for k in sorted(d.pliegue.unique()):
                te = (d.pliegue == k).to_numpy(); tr = (~te) & (cKDTree(XY[te]).query(XY)[0] >= BUFER); idx_tr = np.where(tr)[0]
                for n in tamanos:
                    rng = np.random.default_rng([SEMILLA, rep, int(k), 0 if n == "todo" else n])
                    sub = submuestra(idx_tr, y, len(idx_tr) if n == "todo" else n, rng); n_real.setdefault(n, []).append(len(sub))
                    for e in ENTRADAS:
                        rf = RandomForestClassifier(n_estimators=500, random_state=SEMILLA + rep, n_jobs=JOBS); rf.fit(X[e][sub], y[sub]); pred[(n, e)][te] = rf.predict(X[e][te])
            nuevas = []
            for n in tamanos:
                for e in ENTRADAS:
                    nuevas.append(dict(version=ver, n=n, n_medio=round(float(np.mean(n_real[n])), 1), entrada=e, rep=rep, macro_f1=round(abl.macro(y, pred[(n, e)], CLASES), 4)))
                    oofs[(ver, n, e, rep)] = pred[(n, e)]
            filas.extend(nuevas); pickle.dump({"filas": nuevas, "oofs": {(ver, n, e, rep): pred[(n, e)] for n in tamanos for e in ENTRADAS}}, open(ck, "wb"))
            print(ver, "rep", rep, {n: round(float(np.mean([f["macro_f1"] for f in filas if f["version"] == ver and f["n"] == n and f["entrada"] == "alphaearth"])), 3) for n in tamanos}, flush=True)
        oofs[(ver, "y")] = y; oofs[(ver, "bl")] = bl
    curva = pd.DataFrame(filas); curva.to_csv(AQUI / "eficiencia_etiquetas_2025_curva.csv", index=False)

    res, pr = [], []; rng = np.random.default_rng(SEMILLA); abl.N_REP = 2000
    for ver in VERSIONES:
        c = curva[curva.version == ver]
        for n in TAMANOS + ["todo"]:
            for e in ENTRADAS:
                v = c[(c.n == n) & (c.entrada == e)].macro_f1.to_numpy()
                res.append(dict(version=ver, n=n, n_medio=c[(c.n == n)].n_medio.iloc[0], entrada=e, mediana=round(float(np.median(v)), 3), p2_5=round(float(np.percentile(v, 2.5)), 3), p97_5=round(float(np.percentile(v, 97.5)), 3)))
            w = c[c.n == n].pivot(index="rep", columns="entrada", values="macro_f1")
            for a in ("alphaearth", "s2_mas_alphaearth"):
                dif = (w[a] - w["s2_multitemporal"]).to_numpy(); fila = dict(version=ver, n=n, contraste=f"{a} − s2_multitemporal", dif_mediana=round(float(np.median(dif)), 3),
                                                                          p2_5=round(float(np.percentile(dif, 2.5)), 3), p97_5=round(float(np.percentile(dif, 97.5)), 3), frac_rep_positiva=round(float((dif > 0).mean()), 2))
                if n in N_CLAVE or n == "todo":
                    rep_med = int(w.index[np.argsort(dif)[len(dif) // 2]]); y = oofs[(ver, "y")]
                    obs, p = abl.permutacion_bloques(y, oofs[(ver, n, a, rep_med)], oofs[(ver, n, "s2_multitemporal", rep_med)], oofs[(ver, "bl")], CLASES, rng)
                    fila.update(rep_mediana=rep_med, dif_rep_mediana=round(float(obs), 3), p_permutacion_bloques=round(float(p), 4))
                pr.append(fila)
    R = pd.DataFrame(res); P = pd.DataFrame(pr); R.to_csv(AQUI / "eficiencia_etiquetas_2025_resumen.csv", index=False); P.to_csv(AQUI / "eficiencia_etiquetas_2025_pruebas.csv", index=False)
    reglas, equiv = {}, {}
    for ver in VERSIONES:
        q = P[(P.version == ver) & (P.contraste == "alphaearth − s2_multitemporal")]
        chico = q[q.n.isin([25, 50, 100])]; total = q[q.n == "todo"].iloc[0]
        gana_chico = bool(((chico.dif_mediana > 0.03) & (chico.p2_5 > 0)).any()); gana_total = bool(total.dif_mediana > 0.03 and total.p2_5 > 0)
        reglas[ver] = "ventaja_persistente" if gana_chico and gana_total else "mas_eficiente_en_etiquetas" if gana_chico else "ventaja_solo_total" if gana_total else "sin_ventaja"
        for e in ENTRADAS:
            r = R[(R.version == ver) & (R.entrada == e)]; meta = 0.95 * float(r[r.n == "todo"].mediana.iloc[0]); ok = r[(r.n != "todo") & (r.mediana >= meta)]
            equiv[f"{ver}_{e}"] = int(ok.n.min()) if len(ok) else "solo_total"
    out = {"reps": REPS, "tamanos": TAMANOS, "regla": reglas, "n_equivalente_95pct": equiv, "resumen": res, "pruebas": pr}
    json.dump(out, open(AQUI / "eficiencia_etiquetas_2025_resumen.json", "w"), indent=1, ensure_ascii=False)
    print(R.to_string(index=False)); print(P.to_string(index=False)); print("regla", reglas); print("n equivalente 95 %", equiv)


if __name__ == "__main__":
    main()
