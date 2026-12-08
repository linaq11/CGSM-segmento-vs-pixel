# -*- coding: utf-8 -*-
r"""Reglas de decisión del PREREGISTRO_ssl_cgsm.md sobre oof_ssl_cgsm.csv.

Principal (n = 50, 100 y todo): geocluster − aleatorio; "ayuda" si diferencia media > 0,03, gana en >= 4 de 5
repeticiones y la permutación por bloques de 12 km sobre la repetición mediana da p < 0,05 tras Holm (3 pruebas).
Atribución: geocluster − barajado con la misma regla. Secundaria: geocluster frente al RF con el total (p >= 0,05 iguala).
SALIDAS: ssl_cgsm_{resumen,pruebas,clases}.csv, ssl_cgsm_resultado.json
USO: python -X utf8 13_pruebas.py [--sufijo _piloto]
"""
import importlib.util
import json
import sys

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import f1_score

from comun_ssl import AQUI, MODELOS

I2 = AQUI.parents[2] / "informe2"
spec = importlib.util.spec_from_file_location("efi", I2 / "27_eficiencia_etiquetas.py"); efi = importlib.util.module_from_spec(spec); spec.loader.exec_module(efi)
abl = efi.abl; abl.N_REP = 2000
SUF = sys.argv[sys.argv.index("--sufijo") + 1] if "--sufijo" in sys.argv else ""
N_PRINCIPAL, UMBRAL = ["50", "100", "todo"], 0.03


def holm(p):
    orden = np.argsort(p); m = len(p); aj = np.empty(m); prev = 0.0
    for r, i in enumerate(orden):
        prev = max(prev, min(1.0, (m - r) * p[i])); aj[i] = prev
    return aj


def main():
    o = pd.read_csv(AQUI / ("oof_ssl_cgsm%s.csv" % SUF), dtype={"n": str})
    bl = pd.read_csv(I2 / "variables_2025_puntos.csv")[["id", "bloque12"]]
    o = o.merge(bl, on="id", validate="m:1")
    piv = o.pivot_table(index=["n", "rep", "id"], columns="brazo", values="pred", aggfunc="first").reset_index()
    piv = piv.merge(o.drop_duplicates("id")[["id", "clase_final", "bloque12"]], on="id")
    assert piv.groupby(["n", "rep"]).size().eq(720).all() or SUF, "cada (n, rep) debe cubrir los 720 puntos"
    brazos = [b for b in ("geo", "barajado", "aleatorio", "rf_s2_multitemporal") if b in piv]
    M = pd.DataFrame([dict(n=n, rep=r, brazo=b, macro_f1=abl.macro(g.clase_final.to_numpy(), g[b].to_numpy(), efi.CLASES))
                      for (n, r), g in piv.groupby(["n", "rep"]) for b in brazos])
    R = M.groupby(["n", "brazo"]).macro_f1.agg(["median", "min", "max", "count"]).round(3).reset_index()
    R.to_csv(AQUI / ("ssl_cgsm_resumen%s.csv" % SUF), index=False); print(R.to_string(index=False))

    rng = np.random.default_rng(20261106); pruebas = []
    for a, b, familia in [("geo", "aleatorio", "principal"), ("geo", "barajado", "atribucion")]:
        for n in N_PRINCIPAL:
            w = M[M.n == n].pivot(index="rep", columns="brazo", values="macro_f1")
            if w.empty or a not in w or b not in w:
                continue
            dif = (w[a] - w[b]).to_numpy(); rep_med = int(w.index[np.argsort(dif)[len(dif) // 2]])
            g = piv[(piv.n == n) & (piv.rep == rep_med)]
            obs, p = abl.permutacion_bloques(g.clase_final.to_numpy(), g[a].to_numpy(), g[b].to_numpy(), g.bloque12.to_numpy(), efi.CLASES, rng)
            pruebas.append(dict(familia=familia, contraste="%s − %s" % (a, b), n=n, dif_media=round(float(dif.mean()), 4), reps_a_favor=int((dif > 0).sum()),
                                reps=len(dif), rep_mediana=rep_med, dif_rep_mediana=round(float(obs), 4), p=round(float(p), 4)))
    P = pd.DataFrame(pruebas)
    for fam in P.familia.unique():
        s = P.familia == fam; P.loc[s, "p_holm"] = holm(P.loc[s, "p"].to_numpy()).round(4)
    P["cumple"] = (P.dif_media > UMBRAL) & (P.reps_a_favor >= 4) & (P.p_holm < 0.05)
    # secundaria: geo frente al RF con el total
    g_todo = M[M.n == "todo"].pivot(index="rep", columns="brazo", values="macro_f1")
    if "rf_s2_multitemporal" in g_todo:
        dif = (g_todo["geo"] - g_todo["rf_s2_multitemporal"]).to_numpy(); rep_med = int(g_todo.index[np.argsort(dif)[len(dif) // 2]])
        g = piv[(piv.n == "todo") & (piv.rep == rep_med)]
        obs, p = abl.permutacion_bloques(g.clase_final.to_numpy(), g.geo.to_numpy(), g.rf_s2_multitemporal.to_numpy(), g.bloque12.to_numpy(), efi.CLASES, rng)
        P = pd.concat([P, pd.DataFrame([dict(familia="secundaria", contraste="geo − rf_s2_multitemporal", n="todo", dif_media=round(float(dif.mean()), 4),
                                             reps_a_favor=int((dif > 0).sum()), reps=len(dif), rep_mediana=rep_med, dif_rep_mediana=round(float(obs), 4), p=round(float(p), 4),
                                             p_holm=np.nan, cumple=np.nan, lectura="iguala" if p >= 0.05 else ("por encima" if obs > 0 else "por debajo"))])])
    P.to_csv(AQUI / ("ssl_cgsm_pruebas%s.csv" % SUF), index=False); print(P.to_string(index=False))

    cl = piv[piv.n == "todo"]
    C = pd.DataFrame([dict(brazo=b, clase=c, f1_medio=round(float(np.mean([f1_score(g.clase_final, g[b], labels=efi.CLASES, average=None, zero_division=0)[i]
                                                                         for _, g in cl.groupby("rep")])), 3)) for b in brazos for i, c in enumerate(efi.CLASES)])
    C.pivot(index="clase", columns="brazo", values="f1_medio").to_csv(AQUI / ("ssl_cgsm_clases%s.csv" % SUF))
    pre = {f.stem: round(float(torch.load(f, weights_only=False)["exactitud_reservada"]), 3) for f in sorted(MODELOS.glob("pre_*.pt"))}
    pr = P[P.familia == "principal"].set_index("n").cumple.to_dict(); at = P[P.familia == "atribucion"].set_index("n").cumple.to_dict()
    chico, total = any(pr.get(n, False) for n in ("50", "100")), bool(pr.get("todo", False))
    lectura = "ventaja persistente" if chico and total else "más eficiente en etiquetas" if chico else "ventaja solo con el total" if total else "sin ventaja"
    atrib = {n: ("pretexto geográfico" if at.get(n) else "imágenes de la zona, no el pretexto") for n, v in pr.items() if v}
    out = dict(lectura=lectura, atribucion=atrib, exactitud_pretexto=pre, pruebas=P.to_dict("records"))
    json.dump(out, open(AQUI / ("ssl_cgsm_resultado%s.json" % SUF), "w"), indent=1, ensure_ascii=False, default=str)
    print("lectura:", lectura, "| atribución:", atrib, "| pretexto:", pre)


if __name__ == "__main__":
    main()
