# -*- coding: utf-8 -*-
r"""Lee el etiquetado completo de fracción de copa (id, caja, troncos muertos) de los 436 puntos, lo une a la lista (clase v1.3 oculta
en la herramienta) y reporta: distribución de cajas, frecuencia de troncos muertos por clase, clase por la regla de dos
dimensiones (>= 70 intacto; 20-70 degradado; < 20 con troncos muertos degradado; < 20 sin troncos humedal u otro) frente a v1.3,
y guarda las dos variables como columnas nuevas en las etiquetas (sin tocar clase_final). Escribe la lista de 40 para consistencia.
USO: python 72_fraccion_copa_resultado.py <archivo_con_el_cuadro_pegado>
"""
import re
import sys
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).resolve().parent
CAJAS = ["0", "1-20", "20-50", "50-70", "70-80", "80-100", "no_se"]
txt = open(sys.argv[1], encoding="utf-8").read()
p = re.findall(r"(\d{1,3}),(0|1-20|20-50|50-70|70-80|80-100|no_se),(si|no)", txt); f = pd.DataFrame(p, columns=["id", "fraccion", "muertos"]); f["id"] = f.id.astype(int)
L = pd.read_csv(AQUI / "revision" / "fraccion_copa_lista_completo.csv").merge(f, on="id", how="left")
print("leídos %d de %d; sin estimar: %d; 'no sé': %d" % (f.id.nunique(), len(L), L.fraccion.isna().sum(), (L.fraccion == "no_se").sum()))
L = L[L.fraccion.notna() & (L.fraccion != "no_se")].copy()
print("\ndistribución de cajas:", L.fraccion.value_counts().reindex(CAJAS[:-1], fill_value=0).to_dict())
print("troncos muertos = sí: %d de %d (%.0f %%); por clase v1.3: %s" % ((L.muertos == "si").sum(), len(L), 100 * (L.muertos == "si").mean(), L.groupby("clase_final").muertos.apply(lambda s: "%d/%d" % ((s == "si").sum(), len(s))).to_dict()))
def regla(r):
    if r.fraccion in ("70-80", "80-100"): return "manglar_intacto"
    if r.fraccion in ("20-50", "50-70"): return "manglar_degradado"
    return "manglar_degradado" if r.muertos == "si" else "humedal_u_otro"
L["clase_regla"] = L.apply(regla, axis=1); L["v13"] = L.clase_final.replace({"humedal_herbaceo": "humedal_u_otro"})
print("\nacuerdo clase por regla (2 dimensiones) frente a v1.3: %d de %d = %.0f %%" % ((L.clase_regla == L.v13).sum(), len(L), 100 * (L.clase_regla == L.v13).mean()))
print(pd.crosstab(L.clase_final, L.clase_regla).to_string())
print("\ncajas por clase v1.3:"); print(pd.crosstab(L.clase_final, L.fraccion).reindex(columns=[c for c in CAJAS[:-1] if c in L.fraccion.unique()]).to_string())
solo_frac = L.fraccion.map(lambda c: "manglar_intacto" if c in ("70-80", "80-100") else ("manglar_degradado" if c in ("20-50", "50-70") else "humedal_u_otro"))
print("\nsin la dimensión de troncos (solo fracción) el acuerdo sería %d de %d = %.0f %%" % ((solo_frac == L.v13).sum(), len(L), 100 * (solo_frac == L.v13).mean()))
L.to_csv(AQUI / "revision" / "fraccion_copa_resultado_20261022.csv", index=False)
for nombre in ("etiquetas_2025.csv", "etiquetas_2025_ampliada.csv", "etiquetas_2025_ampliada3.csv"):
    e = pd.read_csv(AQUI / nombre); e["fraccion_copa_20261022"] = e.id.map(L.set_index("id").fraccion); e["troncos_muertos_20261022"] = e.id.map(L.set_index("id").muertos); e["clase_regla_copa_20261022"] = e.id.map(L.set_index("id").clase_regla)
    e.to_csv(AQUI / nombre, index=False, lineterminator="\n")
print("columnas fraccion_copa_20261022, troncos_muertos_20261022 y clase_regla_copa_20261022 añadidas a las tres tablas de etiquetas; clase_final intacta")
