# -*- coding: utf-8 -*-
r"""Regla de repetibilidad (PROTOCOLO_repetibilidad.md, punto 5): compara pasada 1 y pasada 2 por la clave.
Solo imprime agregados: completitud, fechas, acuerdo y kappa de clase, kappa de troncos, diferencia de copa y el
veredicto. No imprime ningun punto ni ninguna clase. Guarda una copia de la pasada 2 como pasada2_llena.xlsx.
USO: python -X utf8 18_comparar_pasadas.py
"""
import json
import shutil
import unicodedata
from math import sqrt
from pathlib import Path

import pandas as pd
from sklearn.metrics import cohen_kappa_score

S = Path(__file__).resolve().parent / "repetibilidad"
shutil.copy2(S / "pasada2.xlsx", S / "pasada2_llena.xlsx")

def leer(p):
    t = pd.read_excel(p, dtype=str); t.columns = [c.strip() for c in t.columns]
    ren = {t.columns[0]: "codigo"}
    for c in t.columns:
        b = c.lower()
        if "fecha" in b: ren[c] = "fecha_imagen"
        elif "clase" in b: ren[c] = "clase"
        elif "tronco" in b: ren[c] = "troncos"
        elif "rasa" in b: ren[c] = "rasa"
        elif "copa" in b: ren[c] = "copa"
        elif "confianza" in b: ren[c] = "confianza"
        elif "nota" in b: ren[c] = "nota"
    t = t.rename(columns=ren)
    t = t[t.codigo.notna() & (t.codigo.str.strip() != "")]
    return t

def norm(x):
    if not isinstance(x, str): return None
    x = unicodedata.normalize("NFKD", x.strip().lower()); x = "".join(ch for ch in x if not unicodedata.combining(ch))
    x = " ".join(x.split())
    return {"vegetacion_flotante": "flotante"}.get(x, x)   # la pasada 1 usa el nombre largo, la 2 el corto

def num(x):
    if not isinstance(x, str): return None
    d = "".join(ch for ch in x if ch.isdigit() or ch == ".")
    return float(d) if d else None

p1, p2 = leer(S / "pasada1_llena.xlsx"), leer(S / "pasada2.xlsx")
k = pd.read_csv(S / "clave_NO_ABRIR.csv")
campos = ["fecha_imagen", "clase", "troncos", "rasa", "copa", "confianza"]
print("archivos leidos:", S / "pasada1_llena.xlsx", "|", S / "pasada2.xlsx", "|", S / "clave_NO_ABRIR.csv")
print("filas pasada 1:", len(p1), "| pasada 2:", len(p2), "| clave:", len(k))
print("vacias pasada 2:", {c: int(p2[c].isna().sum()) for c in campos if c in p2})

m = k.merge(p1.add_suffix("_1"), left_on="codigo_p1", right_on="codigo_1").merge(p2.add_suffix("_2"), left_on="codigo_p2", right_on="codigo_2")
print("pares unidos por la clave:", len(m))
fechas_iguales = int((m.fecha_imagen_1.astype(str).str[:7] == m.fecha_imagen_2.astype(str).str[:7]).sum())
print("fecha de imagen igual en las dos pasadas:", fechas_iguales, "de", len(m))

c1, c2 = m.clase_1.map(norm), m.clase_2.map(norm)
t1, t2 = m.troncos_1.map(norm), m.troncos_2.map(norm)
v1, v2 = m.copa_1.map(num), m.copa_2.map(num)
print("valores distintos de clase (conteo de categorias, no cuales):", c1.nunique(), "y", c2.nunique(),
      "| troncos:", sorted(set(t1.dropna()) | set(t2.dropna())))

n = len(m)
acuerdo = float((c1 == c2).mean())
z = 1.96; lo = (acuerdo + z*z/(2*n) - z*sqrt(acuerdo*(1-acuerdo)/n + z*z/(4*n*n))) / (1 + z*z/n)
hi = (acuerdo + z*z/(2*n) + z*sqrt(acuerdo*(1-acuerdo)/n + z*z/(4*n*n))) / (1 + z*z/n)
kappa_c = float(cohen_kappa_score(c1, c2))
kappa_t = float(cohen_kappa_score(t1, t2))
acuerdo_t = float((t1 == t2).mean())
ok = v1.notna() & v2.notna()
dif = (v1[ok] - v2[ok]).abs()
copa_10 = float((dif <= 10).mean())

regla = {"clase_acuerdo>=0.80": acuerdo >= 0.80, "clase_kappa>=0.70": kappa_c >= 0.70,
         "troncos_kappa>=0.70": kappa_t >= 0.70, "copa_dif<=10_en>=80%": copa_10 >= 0.80}
res = {"n": n, "fechas_iguales": fechas_iguales,
       "clase_acuerdo": round(acuerdo, 3), "clase_acuerdo_ic95_wilson": [round(lo, 3), round(hi, 3)], "clase_kappa": round(kappa_c, 3),
       "troncos_acuerdo": round(acuerdo_t, 3), "troncos_kappa": round(kappa_t, 3),
       "copa_n_pares": int(ok.sum()), "copa_dif_mediana": float(dif.median()), "copa_dif<=10": round(copa_10, 3),
       "regla": regla, "cumple": all(regla.values())}
print(json.dumps(res, indent=1, ensure_ascii=False))
(S / "resultado_repetibilidad.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
