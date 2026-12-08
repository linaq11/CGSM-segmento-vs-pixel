# -*- coding: utf-8 -*-
r"""Preentrenamiento geocluster (y su control con grupos barajados) por pliegue (PREREGISTRO_ssl_cgsm.md).

Por pliegue k: celdas del conjunto de pretexto de 10_parches_cgsm.py, normalizadas con media y desviación del 90 % de
entrenamiento; ResNet18 de 24 canales que predice el grupo de k-medias (20); 50 épocas, Adam 1e-3, lotes de 256,
giros y rotaciones. El brazo "barajado" permuta los grupos entre celdas (mismas imágenes y pasos, sin información
geográfica). Exactitud del pretexto en el 10 % reservado: contraprueba (a); en el barajado debe quedar cerca de 1/20.

SALIDAS: modelos/pre_{geo,barajado}_k<k>.pt (pesos sin la capa final, media, desv, curva, exactitud reservada)
USO: python -X utf8 11_pretexto.py [--pliegues 1,2,3,4,5] [--brazos geo,barajado] [--epocas 50]
"""
import sys
import time

import numpy as np
import torch

from comun_ssl import DATOS, DEV, MODELOS, SEMILLA_RED, a_gpu, entrenar, estadisticos, predecir, red


def arg(nombre, defecto):
    return sys.argv[sys.argv.index(nombre) + 1] if nombre in sys.argv else defecto


PLIEGUES = [int(x) for x in arg("--pliegues", "1,2,3,4,5").split(",")]
BRAZOS = arg("--brazos", "geo,barajado").split(",")
EPOCAS = int(arg("--epocas", "50"))
SUF = arg("--sufijo", "")


def main():
    cel = np.load(DATOS / "celdas.npy", mmap_mode="r")
    for k in PLIEGUES:
        z = np.load(DATOS / ("pretexto_k%d.npz" % k)); idx, grupo, res = z["indices"], z["grupo"], z["reservada"]
        media, desv = estadisticos(cel, idx[~res])
        X = a_gpu(cel, idx, media, desv)
        for brazo in BRAZOS:
            sal = MODELOS / ("pre_%s_k%d%s.pt" % (brazo, k, SUF))
            if sal.exists():
                print("ya existe", sal.name, flush=True); continue
            g = grupo.copy()
            if brazo == "barajado":
                np.random.default_rng([SEMILLA_RED, k, 1]).shuffle(g)
            y = torch.from_numpy(g).long().to(DEV); tr_i = torch.from_numpy(np.where(~res)[0]).to(DEV); te_i = torch.from_numpy(np.where(res)[0]).to(DEV)
            torch.manual_seed(SEMILLA_RED + k); m = red(20).to(DEV)
            ev = lambda: dict(exactitud_reservada=float((predecir(m, X[te_i]) == g[res]).mean()))
            t0 = time.time()
            curva = entrenar(m, X[tr_i], y[tr_i], EPOCAS, 256, 1e-3, SEMILLA_RED + k, eval_fn=ev)
            acc = curva[-1]["exactitud_reservada"]
            estado = {n: v.cpu() for n, v in m.state_dict().items() if not n.startswith("fc.")}
            torch.save(dict(pesos=estado, media=media.cpu(), desv=desv.cpu(), curva=curva, exactitud_reservada=acc, epocas=EPOCAS,
                            n_entrenamiento=int((~res).sum()), n_reservada=int(res.sum())), sal)
            print("pliegue %d %-9s %d celdas, %d épocas en %.0f s | pérdida %.3f -> %.3f | exactitud reservada %.3f (azar 0,05)"
                  % (k, brazo, len(idx), EPOCAS, time.time() - t0, curva[0]["perdida"], curva[-1]["perdida"], acc), flush=True)
        del X; torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
