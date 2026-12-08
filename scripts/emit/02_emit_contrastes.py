# -*- coding: utf-8 -*-
r"""Contrastes E1, E2 y E3 del preregistro EMIT (PREREGISTRO_emit_cgsm.md), sobre emit_puntos_2025.csv.
E1: Random Forest de tres clases (manglar intacto, manglar degradado, humedal herbáceo), pliegues de 12 km con exclusión de
    2,6 km (abl.oof de la cadena de la tesis), brazos EMIT (bandas válidas fuera de las ventanas de absorción), Sentinel-2 a
    60 m (9 rasgos) y unión; macro-F1 fuera de pliegue, permutación pareada por bloques (5.000) y McNemar; F1 por clase.
E2: AUC de CAI, NDLI y posición del borde rojo, degradado frente a intacto y frente a herbácea, con IC bootstrap (2.000) y
    p de permutación de etiquetas dentro de bloques (2.000).
E3: E1 con la media 3 x 3 de EMIT (180 m).
SALIDAS: emit_contrastes.csv, emit_resumen.json
USO: python -X utf8 02_emit_contrastes.py          (etiquetas v1.3, clase_final)
     python -X utf8 02_emit_contrastes.py --v11    (etiquetas v1.1, clase_final_v11; salidas con sufijo _v11)
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, roc_auc_score

AQUI = Path(__file__).resolve().parent; MU = AQUI.parents[2] / "AVANCE TESIS" / "MUESTRA_2025"
spec = importlib.util.spec_from_file_location("abl", MU / "40_ablacion_entradas.py"); abl = importlib.util.module_from_spec(spec); spec.loader.exec_module(abl)
CL3 = ["manglar_intacto", "manglar_degradado", "humedal_herbaceo"]; S2 = ["s2_B2", "s2_B3", "s2_B4", "s2_B8", "s2_B11", "s2_B12", "s2_NDVI", "s2_NDWI", "s2_CMRI"]
rng = np.random.default_rng(20261028); abl.N_REP = 5000
V11 = "--v11" in sys.argv; SUF = "_v11" if V11 else ""


def bandas_validas(wl, good):
    ok = good & ~((wl >= 1320) & (wl <= 1450)) & ~((wl >= 1780) & (wl <= 1960)) & (wl >= 400)
    return ok


def banda(d, pref, wl, objetivo):
    j = int(np.argmin(np.abs(wl - objetivo))); return d["%s_%d" % (pref, int(round(wl[j])))].to_numpy(float), float(wl[j])


def auc_boot(y, s, B=2000):
    r = roc_auc_score(y, s); n = len(y)
    bs = [roc_auc_score(y[i], s[i]) for i in (rng.integers(0, n, n) for _ in range(B)) if len(np.unique(y[i])) == 2]
    return float(r), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def p_perm_bloques(y, s, bl, B=2000):
    obs = roc_auc_score(y, s); cnt = 0; ub = np.unique(bl)
    for _ in range(B):
        yb = y.copy()
        for b in ub:
            m = bl == b; yb[m] = rng.permutation(yb[m])
        if len(np.unique(yb)) == 2 and abs(roc_auc_score(yb, s) - 0.5) >= abs(obs - 0.5) - 1e-12:
            cnt += 1
    return cnt / B


def main():
    d = pd.read_csv(AQUI / "emit_puntos_2025.csv")
    if V11:
        e = pd.read_csv(MU / "etiquetas_2025_ampliada3.csv")[["id", "clase_final_v11"]]
        d = d.drop(columns="clase_final").merge(e, on="id", validate="1:1").rename(columns={"clase_final_v11": "clase_final"})
    B =json.load(open(AQUI / "emit_bandas.json")); wl = np.array(B["wavelengths"]); good = np.array(B["good"], bool)
    ok = bandas_validas(wl, good); E = ["e_%d" % int(round(w)) for w in wl[ok]]; E3 = ["e3_%d" % int(round(w)) for w in wl[ok]]
    v = d[d.escena_emit.notna() & d["s2_B4"].notna() & d.clase_final.isin(CL3)].copy()
    v = v[v[E].notna().all(axis=1) & (v[E] > -0.01).all(axis=1)]
    v3 = v[v[E3].notna().all(axis=1)]
    print("puntos E1:", len(v), v.clase_final.value_counts().to_dict(), "| bandas EMIT válidas:", len(E), "| E3:", len(v3), flush=True)
    res = []; resumen = {"n": int(len(v)), "n_por_clase": v.clase_final.value_counts().to_dict(), "bandas_emit": int(len(E))}
    # E1 (y E3 con la media 3x3)
    for etiqueta, dd, cols_e in (("E1", v, E), ("E3", v3, E3)):
        pred = {}
        for brazo, cols in (("EMIT", cols_e), ("S2_60m", S2), ("union", cols_e + S2)):
            pred[brazo] = abl.oof(dd, cols, 2600)
        y = dd.clase_final.to_numpy(); bl = dd.bloque12.to_numpy()
        fila = {"contraste": etiqueta, "n": int(len(dd))}
        for brazo, p in pred.items():
            fila["macro_f1_" + brazo] = round(abl.macro(y, p, CL3), 4)
            for c, f in zip(CL3, f1_score(y, p, labels=CL3, average=None, zero_division=0)):
                fila["f1_%s_%s" % (c, brazo)] = round(float(f), 3)
        for a, b in (("EMIT", "S2_60m"), ("union", "S2_60m")):
            obs, pp = abl.permutacion_bloques(y, pred[a], pred[b], bl, CL3, rng); m1, m2, pm = abl.mcnemar(y, pred[a], pred[b])
            fila.update({"dif_%s_vs_%s" % (a, b): round(float(obs), 4), "p_perm_%s_vs_%s" % (a, b): round(float(pp), 4), "mcnemar_%s_vs_%s" % (a, b): "%d/%d p=%.3f" % (m1, m2, pm)})
        res.append(fila); print(etiqueta, {k: val for k, val in fila.items() if k.startswith(("macro", "dif", "p_perm", "mcnemar"))}, flush=True)
        if etiqueta == "E1":
            resumen["E1_por_pliegue"] = {int(k): {br: round(abl.macro(y[dd.pliegue == k], pred[br][dd.pliegue == k], CL3), 3) for br in pred} for k in sorted(dd.pliegue.unique())}
    # E2: índices hiperespectrales
    r2000, _ = banda(v, "e", wl, 2000); r2100, _ = banda(v, "e", wl, 2100); r2200, _ = banda(v, "e", wl, 2200); cai = 0.5 * (r2000 + r2200) - r2100
    r1754, _ = banda(v, "e", wl, 1754); r1680, _ = banda(v, "e", wl, 1680)
    with np.errstate(divide="ignore", invalid="ignore"):
        l1, l2 = np.log(1 / np.clip(r1754, 1e-4, None)), np.log(1 / np.clip(r1680, 1e-4, None)); ndli = (l1 - l2) / (l1 + l2)
    jre = np.where((wl >= 680) & (wl <= 750))[0]; esp = v[["e_%d" % int(round(w)) for w in wl[jre]]].to_numpy(float); der = np.diff(esp, axis=1) / np.diff(wl[jre]); rep = wl[jre][:-1][np.argmax(der, axis=1)]
    idx = {"CAI": cai, "NDLI": ndli, "borde_rojo_nm": rep}
    resumen["E2"] = {}
    for nombre, s in idx.items():
        for a, b in (("manglar_degradado", "manglar_intacto"), ("manglar_degradado", "humedal_herbaceo")):
            m = v.clase_final.isin([a, b]).to_numpy() & np.isfinite(s); y = (v.clase_final.to_numpy()[m] == a).astype(int); sc = s[m]; bl = v.bloque12.to_numpy()[m]
            r, lo, hi = auc_boot(y, sc); pv = p_perm_bloques(y, sc, bl)
            resumen["E2"]["%s: %s vs %s" % (nombre, a, b)] = {"auc": round(r, 3), "ic": [round(lo, 3), round(hi, 3)], "p_perm_bloques": round(pv, 4), "direccion": "%s mayor" % (a if r > 0.5 else b), "n": int(m.sum())}
            res.append({"contraste": "E2", "indice": nombre, "par": "%s vs %s" % (a, b), "auc": round(r, 3), "lo": round(lo, 3), "hi": round(hi, 3), "p_perm": round(pv, 4), "n": int(m.sum())})
            print("E2", nombre, a, "vs", b, "AUC %.3f [%.3f; %.3f] p %.3f" % (r, lo, hi, pv), flush=True)
    resumen["medianas_indices_por_clase"] = {c: {k: round(float(np.nanmedian(s[v.clase_final.to_numpy() == c])), 4) for k, s in idx.items()} for c in CL3}
    pd.DataFrame(res).to_csv(AQUI / f"emit_contrastes{SUF}.csv", index=False)
    (AQUI / f"emit_resumen{SUF}.json").write_text(json.dumps(resumen, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(resumen, indent=1, ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main()
