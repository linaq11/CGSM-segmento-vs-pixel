# -*- coding: utf-8 -*-
r"""Ajuste sobre los 720 puntos de la muestra 2025 con tres inicializaciones y el RF de referencia (PREREGISTRO_ssl_cgsm.md).

Por pliegue k, tamaño n y repetición: submuestra con la función y las semillas de informe2/27_eficiencia_etiquetas.py
(etiquetas v1.1, búfer 2,6 km); sobre ella se ajustan la ResNet18 preentrenada con geocluster, la barajada y la
aleatoria (30 épocas fijas, Adam 1e-3, lotes de 32, sin parada temprana) y el RF s2_multitemporal de 500 árboles.
Se predicen los puntos de prueba del pliegue. Normalización: media y desviación del conjunto de pretexto del pliegue,
igual para los tres brazos de red. Reanudable: un archivo por (k, n, rep) en ajuste_ckpt/.

SALIDA: oof_ssl_cgsm.csv (id, pliegue, n, n_real, rep, brazo, clase_final, pred)
USO: python -X utf8 12_ajuste.py [--pliegues 1,...] [--tamanos 25,50,100,200,todo] [--reps 5] [--sufijo _piloto]
"""
import importlib.util
import pickle
import sys
import time

import numpy as np
import pandas as pd
import torch
from pyproj import Transformer
from scipy.spatial import cKDTree
from sklearn.ensemble import RandomForestClassifier

from comun_ssl import AQUI, DATOS, DEV, MODELOS, SEMILLA_RED, a_gpu, entrenar, predecir, red

I2 = AQUI.parents[2] / "informe2"
spec = importlib.util.spec_from_file_location("efi", I2 / "27_eficiencia_etiquetas.py"); efi = importlib.util.module_from_spec(spec); spec.loader.exec_module(efi)


def arg(nombre, defecto):
    return sys.argv[sys.argv.index(nombre) + 1] if nombre in sys.argv else defecto


PLIEGUES = [int(x) for x in arg("--pliegues", "1,2,3,4,5").split(",")]
TAMANOS = [x if x == "todo" else int(x) for x in arg("--tamanos", "25,50,100,200,todo").split(",")]
REPS = int(arg("--reps", "5")); SUF = arg("--sufijo", ""); PRE_SUF = arg("--pre-sufijo", "")
EPOCAS, LOTE, LR = 30, 32, 1e-3
CK = AQUI / ("ajuste_ckpt" + SUF); CK.mkdir(exist_ok=True)


def main():
    V = pd.read_csv(I2 / "variables_2025_puntos.csv").drop(columns=["clase_final"])
    lab = pd.read_csv(efi.VERSIONES["v11"])[["id", "clase_final"]]
    d = V.merge(lab, on="id", validate="1:1"); assert len(d) == 720
    pu = pd.read_csv(DATOS / "puntos.csv"); assert (pu.id.to_numpy() == d.id.to_numpy()).all(), "orden de puntos distinto"
    P = np.load(DATOS / "puntos.npy", mmap_mode="r")
    x, yy = Transformer.from_crs(4326, 32618, always_xy=True).transform(d.lon.values, d.lat.values); XY = np.c_[x, yy]
    y = d.clase_final.to_numpy(); cod = np.array([efi.CLASES.index(c) for c in y]); Xrf = d[efi.F_S2].to_numpy()
    for k in PLIEGUES:
        te = (d.pliegue == k).to_numpy(); tr = (~te) & (cKDTree(XY[te]).query(XY)[0] >= efi.BUFER); idx_tr = np.where(tr)[0]
        pre = {b: torch.load(MODELOS / ("pre_%s_k%d%s.pt" % (b, k, PRE_SUF)), weights_only=False) for b in ("geo", "barajado")}
        Xp = a_gpu(P, np.arange(len(d)), pre["geo"]["media"].to(DEV), pre["geo"]["desv"].to(DEV))
        yt = torch.from_numpy(cod).long().to(DEV); te_t = torch.from_numpy(np.where(te)[0]).to(DEV)
        for n in TAMANOS:
            for rep in range(REPS):
                ck = CK / ("k%d_n%s_rep%d.pkl" % (k, n, rep))
                if ck.exists():
                    continue
                rng = np.random.default_rng([efi.SEMILLA, rep, int(k), 0 if n == "todo" else n])
                sub = efi.submuestra(idx_tr, y, len(idx_tr) if n == "todo" else n, rng); sub_t = torch.from_numpy(sub).to(DEV)
                filas, t0 = [], time.time()
                for brazo in ("geo", "barajado", "aleatorio"):
                    torch.manual_seed(SEMILLA_RED + rep); m = red(len(efi.CLASES))
                    if brazo != "aleatorio":
                        faltan = m.load_state_dict(pre[brazo]["pesos"], strict=False)
                        assert set(faltan.missing_keys) == {"fc.weight", "fc.bias"} and not faltan.unexpected_keys, faltan
                    m.to(DEV); entrenar(m, Xp[sub_t], yt[sub_t], EPOCAS, LOTE, LR, SEMILLA_RED + rep)
                    pred = np.array(efi.CLASES)[predecir(m, Xp[te_t])]
                    filas += [dict(id=i, pliegue=k, n=n, n_real=len(sub), rep=rep, brazo=brazo, clase_final=c, pred=p) for i, c, p in zip(d.id[te], y[te], pred)]
                rf = RandomForestClassifier(n_estimators=500, random_state=efi.SEMILLA + rep, n_jobs=4).fit(Xrf[sub], y[sub])
                filas += [dict(id=i, pliegue=k, n=n, n_real=len(sub), rep=rep, brazo="rf_s2_multitemporal", clase_final=c, pred=p) for i, c, p in zip(d.id[te], y[te], rf.predict(Xrf[te]))]
                pickle.dump(filas, open(ck, "wb"))
                acc = pd.DataFrame(filas).assign(ok=lambda f: f.clase_final == f.pred).groupby("brazo").ok.mean().round(3).to_dict()
                print("k%d n=%s (%d) rep%d %.0f s | exactitud en prueba %s" % (k, n, len(sub), rep, time.time() - t0, acc), flush=True)
        del Xp; torch.cuda.empty_cache()
    todo = [f for p in sorted(CK.glob("*.pkl")) for f in pickle.load(open(p, "rb"))]
    pd.DataFrame(todo).to_csv(AQUI / ("oof_ssl_cgsm%s.csv" % SUF), index=False)
    print("escrito oof_ssl_cgsm%s.csv con %d filas" % (SUF, len(todo)), flush=True)


if __name__ == "__main__":
    main()
