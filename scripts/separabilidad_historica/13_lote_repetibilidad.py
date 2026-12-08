# -*- coding: utf-8 -*-
r"""Lote de repetibilidad antes de v2.0 (PROTOCOLO_repetibilidad.md): 40 puntos al azar de humedal, degradado e intacto v1.1, fuera
de la revisión de 65, sorteados con semilla fija, sin id ni clase. Dos pasadas con códigos y orden distintos.
SALIDAS: repetibilidad/pasada1.xlsx, pasada1.kml, pasada2.xlsx, pasada2.kml, clave_NO_ABRIR.csv
USO: python -X utf8 13_lote_repetibilidad.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

AQUI = Path(__file__).resolve().parent; S = AQUI / "repetibilidad"; S.mkdir(exist_ok=True); MU = AQUI.parent / "MUESTRA_2025"; SEM = 20261031
CL = ["agua", "humedal_herbaceo", "manglar_degradado", "manglar_intacto", "otro", "vegetacion_flotante"]; SN = ["si", "no", "no_se"]
COLS = [("codigo", "Código", 9), ("lat", "Latitud", 11), ("lon", "Longitud", 12), ("fecha_imagen", "Fecha de la imagen", 14), ("clase_lectura", "Clase que veo", 23), ("troncos", "¿Troncos muertos?", 11), ("vegetacion_rasa", "¿Vegetación rasa?", 12),
        ("copa_sana", "Copa sana (%)", 9), ("confianza", "Confianza", 11), ("nota", "Nota", 40)]
LISTAS = {"clase_lectura": CL, "troncos": SN, "vegetacion_rasa": SN, "confianza": ["alta", "media", "baja"], "copa_sana": [str(i) for i in range(0, 101, 10)]}


def planilla(t, nombre):
    wb = Workbook(); ws = wb.active; ws.title = "Lectura"
    for j, (c, ti, an) in enumerate(COLS, 1):
        x = ws.cell(1, j, ti); x.font = Font(bold=True, color="FFFFFF"); x.fill = PatternFill("solid", fgColor="1F5C4A"); x.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); ws.column_dimensions[x.column_letter].width = an
        if c in LISTAS:
            dv = DataValidation(type="list", formula1='"%s"' % ",".join(LISTAS[c]), allow_blank=True, showErrorMessage=True, error="Elige un valor de la lista."); ws.add_data_validation(dv); dv.add("%s2:%s%d" % (x.column_letter, x.column_letter, len(t) + 1))
    ws.row_dimensions[1].height = 42; ws.freeze_panes = "D2"
    for i, r in enumerate(t.itertuples(), 2):
        ws.cell(i, 1, r.codigo).font = Font(bold=True); ws.cell(i, 2, round(r.lat, 6)); ws.cell(i, 3, round(r.lon, 6)); ws.row_dimensions[i].height = 22
    wb.save(S / (nombre + ".xlsx"))
    m = "".join("<Placemark><name>%s</name><Point><coordinates>%.6f,%.6f,0</coordinates></Point></Placemark>\n" % (escape(r.codigo), r.lon, r.lat) for r in t.itertuples())
    (S / (nombre + ".kml")).write_text('<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>%s</name>\n%s</Document></kml>\n' % (nombre, m), encoding="utf-8")


def main():
    e = pd.read_csv(MU / "etiquetas_2025_ampliada3.csv")[["id", "lon", "lat", "clase_final_v11"]]; u = set(pd.read_csv(AQUI / "revision_contexto" / "clave_NO_ABRIR.csv").id)
    b = e[e.clase_final_v11.isin(["humedal_herbaceo", "manglar_degradado", "manglar_intacto"]) & ~e.id.isin(u)].reset_index(drop=True); rng = np.random.default_rng(SEM); cuota = {"humedal_herbaceo": 14, "manglar_degradado": 14, "manglar_intacto": 12}
    t = pd.concat([g.iloc[rng.choice(len(g), cuota[k], replace=False)] for k, g in b.groupby("clase_final_v11")]).reset_index(drop=True)      # estratificado: el azar dio 6 degradados
    a = t.sample(frac=1, random_state=SEM).reset_index(drop=True); a["codigo"] = ["A%02d" % (i + 1) for i in range(40)]; c = t.sample(frac=1, random_state=SEM + 1).reset_index(drop=True); c["codigo"] = ["B%02d" % (i + 1) for i in range(40)]
    planilla(a, "pasada1"); planilla(c, "pasada2")
    a[["codigo", "id", "clase_final_v11"]].merge(c[["codigo", "id"]], on="id", suffixes=("_p1", "_p2")).to_csv(S / "clave_NO_ABRIR.csv", index=False); print("puntos", len(t), t.clase_final_v11.value_counts().to_dict())


if __name__ == "__main__":
    main()
