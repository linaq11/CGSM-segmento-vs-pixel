# -*- coding: utf-8 -*-
r"""Reproducción de la extensión Prithvi (19_prithvi.py) con las etiquetas v1.1, 2026-11-14.

PRERREGISTRO (escrito antes de correr):
  1. Pregunta: ¿las cifras v1.1 de Prithvi del Informe 2 (centro 0,407; contexto 0,440; −0,188 y −0,155 frente a
     AlphaEarth) se reproducen desde los insumos v1.1 respaldados?
  2. Insumos: v11_respaldo/variables_2025_puntos.csv y v11_respaldo/pixel_2025_oof.csv (18 oct), embeddings congelados
     prithvi_2025_puntos.npz (19 oct). Código: main() de 19_prithvi.py sin cambios, solo con otra carpeta de trabajo.
  3. Criterio: se reproduce si macro-F1, pliegues, exactitud y F1 por clase de los tres brazos coinciden con
     v11_respaldo/prithvi_2025_resumen.csv a 3 decimales y las diferencias frente a AlphaEarth a 3 decimales.
  4. Contraprueba: las etiquetas de la salida deben diferir de v1.3 (caché actual) en 79 puntos y en 0 de v1.1.
  5. No se sobrescribe ningún archivo existente: todo va a v11_reproduccion/.

SALIDA: v11_reproduccion/prithvi_2025_{resumen,pruebas,oof}.csv
USO: python 68_prithvi_v11_reproduccion.py
"""
import hashlib
import importlib.util
import shutil
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).resolve().parent
RESP = AQUI / "v11_respaldo"
OUT = AQUI / "v11_reproduccion"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16].upper()


def main():
    OUT.mkdir(exist_ok=True)
    for f in ("prithvi_2025_resumen.csv", "prithvi_2025_pruebas.csv", "prithvi_2025_oof.csv"):
        assert not (OUT / f).exists(), "ya existe %s; no se sobrescribe" % (OUT / f)
    for src in (RESP / "variables_2025_puntos.csv", RESP / "pixel_2025_oof.csv", AQUI / "prithvi_2025_puntos.npz"):
        shutil.copy2(src, OUT / src.name)
        print("insumo %-28s sha %s  (de %s)" % (src.name, sha(OUT / src.name), src.parent.name))

    spec = importlib.util.spec_from_file_location("prithvi19", AQUI / "19_prithvi.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.AQUI = OUT                                   # misma main(), otra carpeta de trabajo
    m.main()

    # criterio 3: comparar con el respaldo v1.1
    a = pd.read_csv(RESP / "prithvi_2025_resumen.csv").set_index("brazo")
    b = pd.read_csv(OUT / "prithvi_2025_resumen.csv").set_index("brazo")
    dif = (a - b).abs().max().max()
    print("\nresumen: diferencia máxima con el respaldo v1.1 = %.4f" % dif)
    pa = pd.read_csv(RESP / "prithvi_2025_pruebas.csv"); pb = pd.read_csv(OUT / "prithvi_2025_pruebas.csv")
    print("pruebas: diferencia máxima en dif_macro_f1 = %.4f" % (pa.dif_macro_f1 - pb.dif_macro_f1).abs().max())
    oa = pd.read_csv(RESP / "prithvi_2025_oof.csv"); ob = pd.read_csv(OUT / "prithvi_2025_oof.csv")
    for c in [c for c in oa.columns if c.startswith("oof_")]:
        print("oof %-26s predicciones distintas del respaldo: %d de %d" % (c, (oa[c] != ob[c]).sum(), len(oa)))

    # criterio 4: contraprueba de etiquetas
    v13 = pd.read_csv(AQUI / "variables_2025_puntos.csv")[["id", "clase_final"]]
    v11 = pd.read_csv(RESP / "variables_2025_puntos.csv")[["id", "clase_final"]]
    e = ob[["id", "clase_final"]]
    print("etiquetas de la salida distintas de v1.3: %d | de v1.1: %d" % (
        (e.merge(v13, on="id").pipe(lambda t: t.clase_final_x != t.clase_final_y)).sum(),
        (e.merge(v11, on="id").pipe(lambda t: t.clase_final_x != t.clase_final_y)).sum()))
    print("\n" + b[["macro_f1_oof", "min_pliegue", "max_pliegue", "exactitud"]].to_string())
    print(pb[["contraste", "dif_macro_f1", "p_permutacion_bloques"]].to_string(index=False))


if __name__ == "__main__":
    main()
