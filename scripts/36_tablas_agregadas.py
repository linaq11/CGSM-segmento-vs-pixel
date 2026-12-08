r"""Tablas agregadas que respaldan las cifras del Informe 2 que no tenían archivo de resultados publicado.

Lee los archivos originales del proyecto (datos por punto, rásteres y capas de referencia, que NO se publican) y
escribe solo tablas agregadas en resultados/agregados/: conteos, porcentajes, medianas por clase, áreas totales.
Ninguna salida contiene coordenadas, identificadores, etiquetas, variables ni predicciones por punto.

Cada bloque corresponde a un grupo de cifras sin archivo publicado (ver protocolos/TRAZABILIDAD.md). Al final escribe
verificacion_agregados.csv, que compara cada cifra calculada con la del manuscrito al número de decimales con que el
manuscrito la muestra (redondeo half-up). Lo que no se puede recalcular con los archivos en disco queda como
"no_reproducida", sin valor inventado.

RUTAS (variables de entorno; por defecto, la convención del resto de scripts: el script se corre desde la copia de
la carpeta informe2):
    INFORME2_DIR     carpeta informe2 (datos/, v11_respaldo/, variables y salidas originales)
    PRA_DIR          carpeta del curso (por defecto, la madre de INFORME2_DIR)
    TESIS_DIR        carpeta AVANCE TESIS (por defecto, PRA_DIR/../AVANCE TESIS)
    INVEMAR_GEOJSON  capa INVEMAR 1:25.000 (por defecto, TESIS_DIR/../PROG_SIG/Docker_1/proyecto-cgsm/data/validation/...)
    AGREGADOS_DIR    salida (por defecto, resultados/agregados del repositorio)

USO: python -X utf8 36_tablas_agregadas.py            (todos los bloques)
     python -X utf8 36_tablas_agregadas.py g3 g6      (solo esos bloques)
"""
import importlib.util
import os
import re
import sys
import traceback
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

os.environ["PROJ_DATA"] = os.path.join(importlib.util.find_spec("rasterio").submodule_search_locations[0], "proj_data"); os.environ["PROJ_LIB"] = os.environ["PROJ_DATA"]
import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent
I2 = Path(os.environ.get("INFORME2_DIR", AQUI))
PRA = Path(os.environ.get("PRA_DIR", I2.parent))
TESIS = Path(os.environ.get("TESIS_DIR", PRA.parent / "AVANCE TESIS"))
AMP = PRA / "informe2_ampliada"
DL = PRA / "DEEP_LEARNING"
MU = TESIS / "MUESTRA_2025"
INVEMAR = Path(os.environ.get("INVEMAR_GEOJSON", TESIS.parent / "PROG_SIG" / "Docker_1" / "proyecto-cgsm" / "data" / "validation" / "invemar_manglar_25k.geojson"))
OUT = Path(os.environ.get("AGREGADOS_DIR", REPO / "resultados" / "agregados"))
DATOS, V11 = I2 / "datos", I2 / "v11_respaldo"
CLASES6 = ["agua", "humedal_herbaceo", "manglar_degradado", "manglar_intacto", "otro", "vegetacion_flotante"]
MANGLAR6 = ["manglar_intacto", "manglar_degradado"]

VER = []   # filas de verificacion


def rnd(x, dec):
    q = Decimal(1).scaleb(-dec)
    return float(Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP))


def chequear(grupo, cifra, manuscrito, calculado, dec, fuente):
    """Compara al numero de decimales del manuscrito. manuscrito None = sin cifra que comparar."""
    if calculado is None:
        est = "no_reproducida"
    elif manuscrito is None:
        est = "informativa"
    else:
        est = "ok" if rnd(calculado, dec) == manuscrito else "DISCREPA"
    VER.append(dict(grupo=grupo, cifra=cifra, manuscrito=manuscrito, calculado=None if calculado is None else round(float(calculado), 6),
                    decimales=dec, estado=est, fuente=fuente))
    print("  [%s] %-70s manuscrito %-10s calculado %-12s %s" % (grupo, cifra[:70], manuscrito, None if calculado is None else round(float(calculado), 4), est), flush=True)


def no_reproducida(grupo, cifra, manuscrito, motivo):
    VER.append(dict(grupo=grupo, cifra=cifra, manuscrito=manuscrito, calculado=None, decimales=None, estado="no_reproducida", fuente=motivo))
    print("  [%s] %-70s manuscrito %-10s NO REPRODUCIDA: %s" % (grupo, cifra[:70], manuscrito, motivo), flush=True)


def guardar(df, nombre):
    OUT.mkdir(parents=True, exist_ok=True); df.to_csv(OUT / nombre, index=False, lineterminator="\n"); print("  ->", nombre, df.shape, flush=True)


def de6(nombre):
    """Entrada v1.1 de seis clases: la copia de v11_respaldo/ si existe (la raiz fue sobrescrita con v1.3 el 2026-10-22)."""
    return V11 / nombre if (V11 / nombre).exists() else I2 / nombre


def wilson(k, n, z=1.959964):
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def a_filcol(trf, lon, lat):
    from pyproj import Transformer
    from rasterio.transform import rowcol
    x, y = Transformer.from_crs(4326, 9377, always_xy=True).transform(np.asarray(lon), np.asarray(lat))
    f, c = rowcol(trf, x, y); return np.asarray(f), np.asarray(c)


# ---------------------------------------------------------------- G1. segmentacion: objetos, ventana de la figura 4, PCA
def g1():
    import rasterio
    from rasterio.windows import Window
    from pyproj import Transformer
    filas = []
    for f in sorted(DATOS.glob("segmentos_*.tif")):
        with rasterio.open(f) as s:
            a = s.read(1)
        v = a[a > 0].astype(np.int64); cnt = np.bincount(v); cnt = cnt[cnt > 0]
        filas.append(dict(segmentador=f.stem.replace("segmentos_", ""), n_objetos=int(cnt.size), mediana_area_ha=round(float(np.median(cnt)) * 0.01, 2)))
    t = pd.DataFrame(filas); guardar(t, "segmentacion_objetos.csv")
    # conteos de la prosa del Anexo C (SLIC: 139, 16, 4, 1 y 0,25 ha = slic, slic_16ha, slic_4ha, slic_fino, slic_025ha)
    esp = {"sam": 1808, "sam_fino": 6962, "slic": 1712, "slic_16ha": 13554, "slic_4ha": 51425, "slic_fino": 204223, "slic_025ha": 821468}
    ti = t.set_index("segmentador")
    for s, n in ti.n_objetos.items():
        chequear("G1", "objetos %s" % s, esp.get(s), n, 0, "datos/segmentos_%s.tif" % s)
    chequear("G1", "mediana de superficie Felzenszwalb 0,25 ha (ha)", 0.21, ti.mediana_area_ha["felz_025ha"], 2, "datos/segmentos_felz_025ha.tif")
    chequear("G1", "mediana de superficie Felzenszwalb 1 ha (ha)", 1.08, ti.mediana_area_ha["felz_1ha"], 2, "datos/segmentos_felz_1ha.tif")
    # Figura 4: objetos en la ventana de 3 km (misma seleccion de punto que 11_figuras.fig2)
    e = pd.read_csv(de6("variables_2025_puntos.csv"))
    bb = e[(e.clase_final == "manglar_degradado") & (e.borde_final.astype(str).str.lower().isin(["si", "sí", "true", "1"]))]
    sel = bb[(bb.lon > -74.62) & (bb.lon < -74.48) & (bb.lat > 10.72) & (bb.lat < 10.90)]; p = sel.iloc[len(sel) // 2] if len(sel) else bb.iloc[0]
    x, y = Transformer.from_crs(4326, 9377, always_xy=True).transform(p.lon, p.lat)
    with rasterio.open(DATOS / "s2_2025_seca_8bit.tif") as src:
        r0, c0 = src.index(x, y)
    L = 150; win = Window(c0 - L, r0 - L, 2 * L, 2 * L)
    pan = [("a", "sam", 25), ("b", "sam_fino", 76), ("c", "slic_16ha", 81), ("d", "slic_4ha", 256), ("e", "slic_fino", 961), ("f", "slic_025ha", 3660)]
    fv = []
    for k, s, m in pan:
        with rasterio.open(DATOS / ("segmentos_%s.tif" % s)) as src:
            n = len(np.unique(src.read(1, window=win)))
        fv.append(dict(panel=k, segmentador=s, objetos_en_ventana_3km=n)); chequear("G1", "Figura 4 panel %s (%s), objetos en la ventana" % (k, s), m, n, 0, "datos/segmentos_%s.tif" % s)
    guardar(pd.DataFrame(fv), "fig4_objetos_ventana.csv")
    # PCA de AlphaEarth (misma cuenta que 23_felz_embedding.exportar_pca3)
    pool = pd.read_csv(I2 / "alphaearth_pool_2025.csv")[["A%02d" % i for i in range(64)]].to_numpy(np.float64)
    w = np.linalg.eigvalsh(np.cov((pool - pool.mean(0)).T)); w = np.sort(w)[::-1]; pv = 100 * w[:3].sum() / w.sum()
    guardar(pd.DataFrame([dict(n_pixeles_pool=len(pool), varianza_3_componentes_pct=round(pv, 2))]), "pca_alphaearth_varianza.csv")
    chequear("G1", "varianza explicada por 3 componentes de AlphaEarth (%)", 74, pv, 0, "alphaearth_pool_2025.csv")
    for c, m in [("SAM grueso: teselas", 116), ("SAM grueso: máscaras", 6483), ("SAM grueso: fusiones", 3727), ("SAM grueso: minutos", 17),
                 ("SAM fino: teselas", 407), ("SAM fino: máscaras", 26945), ("SAM fino: fusiones", 16029), ("SAM fino: minutos", 130)]:
        no_reproducida("G1", c, m, "estadística de ejecución impresa en consola por 02_segmentar.py; no hay registro en disco y rehacerla exige correr SAM ViT-H")


# ---------------------------------------------------------------- G2. referencias de delimitacion y cobertura de la muestra
def g2():
    import geopandas as gpd, rasterio
    from rasterio import features
    from scipy.ndimage import distance_transform_edt
    with rasterio.open(DATOS / "mapa_pixel_2025.tif") as src:
        dom = src.read(1) > 0; trf = src.transform; shp = dom.shape
    aoi = gpd.read_file(TESIS / "AOI" / "AOI_tesis_CGSM_v1.geojson").to_crs(4326)
    inv = gpd.read_file(INVEMAR).to_crs(9377)
    gmw = gpd.read_file("zip://" + str(TESIS / "PROYECTO" / "gmw_v3_2020_vec.zip"), bbox=tuple(aoi.total_bounds)).to_crs(9377)
    ras = lambda g: features.rasterize(((x, 1) for x in g.geometry), out_shape=shp, transform=trf, fill=0, dtype="uint8").astype(bool) & dom
    ri, rg = ras(inv), ras(gmw); union = ri | rg
    corredor = (distance_transform_edt(~union) * 10 <= 1000) & dom
    inter = (ri & rg).sum() * 1e-4; jac = (ri & rg).sum() / union.sum()
    guardar(pd.DataFrame([dict(invemar_km2=round(ri.sum() * 1e-4, 1), gmw_km2=round(rg.sum() * 1e-4, 1), interseccion_km2=round(inter, 1),
                               union_km2=round(union.sum() * 1e-4, 1), jaccard_invemar_gmw=round(jac, 3), corredor_1km_km2=round(corredor.sum() * 1e-4, 1))]),
           "referencias_invemar_gmw.csv")
    chequear("G2", "INVEMAR en el área de estudio (km²)", 319, ri.sum() * 1e-4, 0, "INVEMAR rasterizado sobre la malla del mapa")
    chequear("G2", "GMW 2020 en el área de estudio (km²)", 415, rg.sum() * 1e-4, 0, "GMW rasterizado sobre la malla del mapa")
    chequear("G2", "INVEMAR ∩ GMW (km²)", 248, inter, 0, "INVEMAR y GMW rasterizados")
    chequear("G2", "Jaccard INVEMAR frente a GMW", 0.51, jac, 2, "INVEMAR y GMW rasterizados")
    # cobertura de la muestra de 720 puntos (v1.1)
    e = pd.read_csv(de6("variables_2025_puntos.csv")); f, c = a_filcol(trf, e.lon, e.lat)
    f = np.clip(f, 0, shp[0] - 1); c = np.clip(c, 0, shp[1] - 1)
    en_inv = ri[f, c]; en_corr = corredor[f, c]; esm = e.clase_final.isin(MANGLAR6).to_numpy()
    # cobertura por poligono (sin rasterizar) como contraste
    pts = gpd.GeoSeries(gpd.points_from_xy(e.lon, e.lat), crs=4326).to_crs(9377)
    en_inv_pol = pts.within(inv.union_all() if hasattr(inv, "union_all") else inv.unary_union).to_numpy()
    oof = pd.read_csv(de6("pixel_2025_oof.csv")).set_index("id").loc[e.id]
    pred_man = oof["oof_s2_mas_alphaearth"].isin(MANGLAR6).to_numpy()
    # mapa del modelo completo v1.1 (datos/v11_mapas; el de datos/ fue regenerado con v1.3 el 2026-10-22). Codigos 3 y 4 = manglar
    with rasterio.open(DATOS / "v11_mapas" / "mapa_pixel_2025.tif") as src:
        m11 = src.read(1)
    mapa_man = np.isin(m11[f, c], [3, 4])
    cob = pd.DataFrame([
        dict(grupo="manglar (intacto + degradado)", n=int(esm.sum()), fuera_de_invemar_celda10m=int((esm & ~en_inv).sum()), fuera_de_invemar_poligono=int((esm & ~en_inv_pol).sum()), fuera_del_corredor=int((esm & ~en_corr).sum())),
        dict(grupo="otras clases", n=int((~esm).sum()), dentro_de_invemar_celda10m=int((~esm & en_inv).sum()), dentro_de_invemar_poligono=int((~esm & en_inv_pol).sum()), fuera_del_corredor=int((~esm & ~en_corr).sum()),
             fuera_del_corredor_manglar_en_mapa_v11=int((~esm & ~en_corr & mapa_man).sum()), fuera_del_corredor_manglar_en_oof_union=int((~esm & ~en_corr & pred_man).sum()))])
    guardar(cob, "cobertura_muestra_referencias.csv")
    chequear("G2", "puntos de manglar (total)", 262, esm.sum(), 0, "variables_2025_puntos.csv v1.1")
    chequear("G2", "puntos de manglar fuera de INVEMAR (de 262), celda de 10 m", 163, (esm & ~en_inv).sum(), 0, "variables v1.1 + INVEMAR rasterizado (como 06_mapas)")
    chequear("G2", "puntos de otras clases dentro de INVEMAR (de 458), celda de 10 m", 2, (~esm & en_inv).sum(), 0, "variables v1.1 + INVEMAR rasterizado")
    chequear("G2", "puntos de manglar fuera de INVEMAR, punto en polígono (contraste)", None, (esm & ~en_inv_pol).sum(), 0, "variables v1.1 + polígonos INVEMAR")
    chequear("G2", "puntos de otras clases dentro de INVEMAR, punto en polígono (contraste)", None, (~esm & en_inv_pol).sum(), 0, "variables v1.1 + polígonos INVEMAR")
    chequear("G2", "puntos de otras clases fuera del corredor", 116, (~esm & ~en_corr).sum(), 0, "variables v1.1 + corredor de 1 km")
    chequear("G2", "de esos, manglar en el mapa por píxel v1.1 (modelo completo)", 0, (~esm & ~en_corr & mapa_man).sum(), 0, "datos/v11_mapas/mapa_pixel_2025.tif")
    chequear("G2", "de esos, manglar en la predicción fuera de pliegue (unión)", None, (~esm & ~en_corr & pred_man).sum(), 0, "v11_respaldo/pixel_2025_oof.csv")
    # revision de los puntos de manglar lejanos
    pm = pd.read_csv(I2 / "puntos_manglar_revisar.csv"); rv = pd.read_csv(I2 / "revision_puntos_20261019.csv")
    t = pd.DataFrame([dict(n_manglar_a_mas_de_1km=int((pm.dist_ref_m > 1000).sum()), n_revisados=len(rv), confirmados_manglar=int((rv.decision == "manglar").sum()),
                           reclasificados=int(rv.cambia.astype(str).str.lower().eq("true").sum()), reclasificados_a_otro=int((rv.cambia.astype(str).str.lower().eq("true") & (rv.clase_nueva == "otro")).sum()))])
    guardar(t, "revision_manglar_lejano.csv")
    chequear("G2", "puntos de manglar a más de 1 km de ambas referencias", 19, t.n_manglar_a_mas_de_1km[0], 0, "puntos_manglar_revisar.csv")
    chequear("G2", "confirmados en la revisión visual", 17, t.confirmados_manglar[0], 0, "revision_puntos_20261019.csv")
    chequear("G2", "reclasificados como otro", 2, t.reclasificados_a_otro[0], 0, "revision_puntos_20261019.csv")


# ---------------------------------------------------------------- G3. muestreo dirigido (Tabla 4 y prosa)
def g3():
    d = pd.read_csv(MU / "puntos_dirigidos_2026-10_etiquetados.csv")
    nom = {"otro_fuera_corredor": "Mapa: manglar a más de 1 km de INVEMAR y GMW", "humedal_mapa": "Mapa: humedal herbáceo"}
    cols = ["manglar_intacto", "manglar_degradado", "humedal_herbaceo", "otro", "vegetacion_flotante", "agua"]
    t = pd.crosstab(d.estrato, d.clase_final).reindex(columns=cols, fill_value=0); t.insert(0, "n", t.sum(axis=1)); t.index = [nom.get(i, i) for i in t.index]
    t = t.rename_axis("estrato").reset_index(); guardar(t, "dirigidos_tabla4.csv")
    esp = {"Mapa: manglar a más de 1 km de INVEMAR y GMW": [60, 17, 9, 20, 10, 4, 0], "Mapa: humedal herbáceo": [40, 4, 7, 20, 4, 2, 3]}
    for _, r in t.iterrows():
        for col, m in zip(["n"] + cols, esp[r.estrato]):
            chequear("G3", "Tabla 4, %s, %s" % (r.estrato[:22], col), m, r[col], 0, "puntos_dirigidos_2026-10_etiquetados.csv")
    a = t.iloc[[i for i, s in enumerate(t.estrato) if "1 km" in s][0]]; k = int(a.manglar_intacto + a.manglar_degradado); lo, hi = wilson(k, int(a.n))
    guardar(pd.DataFrame([dict(estrato="manglar fuera del corredor", n=int(a.n), manglar=k, proporcion=round(k / a.n, 3), ic95_wilson_inf=round(lo, 3), ic95_wilson_sup=round(hi, 3))]), "dirigidos_wilson.csv")
    chequear("G3", "manglar en el estrato fuera del corredor (de 60)", 26, k, 0, "dirigidos"); chequear("G3", "porcentaje (%)", 43, 100 * k / a.n, 0, "dirigidos")
    chequear("G3", "IC Wilson inferior (%)", 32, 100 * lo, 0, "dirigidos"); chequear("G3", "IC Wilson superior (%)", 56, 100 * hi, 0, "dirigidos")
    chequear("G3", "otras coberturas en ese estrato (%)", 57, 100 * (1 - k / a.n), 0, "dirigidos")
    for c, m in [("píxel OOF sobre 820 puntos: aciertos en los 100 dirigidos", 38), ("humedales de referencia predichos como humedal", 18), ("humedales de referencia predichos como degradado", 17)]:
        no_reproducida("G3", c, m, "requiere el OOF v1.1 de 820 puntos, que no está en disco: informe2_ampliada/pixel_2025_oof.csv es la corrida v1.3 (89,6 % de etiquetas iguales a v1.1; da 35 aciertos con la unión). La cifra solo consta en resultados_informe2.md, línea 219")


# ---------------------------------------------------------------- G4. fraccion de copa y troncos
def g4():
    # la clase_final del archivo es la de la muestra al 2026-10-22; el manuscrito usa v1.1 (clase_final_v11 de la muestra
    # ampliada de 880 puntos), con la que las cifras coinciden
    f = pd.read_csv(MU / "revision" / "fraccion_copa_resultado_20261022.csv").drop(columns="clase_final")
    f = f.merge(pd.read_csv(MU / "etiquetas_2025_ampliada3.csv")[["id", "clase_final_v11"]].rename(columns={"clase_final_v11": "clase_final"}), on="id", how="left")
    assert f.clase_final.notna().all(), "puntos de fracción de copa sin etiqueta v1.1"
    fr = f.fraccion.astype(str).str.strip()
    filas = []
    for c in ["humedal_herbaceo", "manglar_degradado", "manglar_intacto"]:
        m = (f.clase_final == c).to_numpy(); n = int(m.sum())
        dist = fr[m].value_counts().to_dict()
        filas.append(dict(clase=c, n=n, sin_copa_pct=round(100 * (fr[m] == "0").mean(), 1), copa_1_20_pct=round(100 * fr[m].isin(["1-20", "1_20", "1 a 20"]).mean(), 1),
                          troncos_muertos_pct=round(100 * (f.muertos[m] == "si").sum() / f.muertos[m].notna().sum(), 1), troncos_sin_dato=int(f.muertos[m].isna().sum()),
                          categorias=";".join("%s:%d" % kv for kv in sorted(dist.items()))))
    t = pd.DataFrame(filas); guardar(t, "fraccion_copa_por_clase.csv")
    chequear("G4", "puntos con fracción de copa", 436, len(f), 0, "fraccion_copa_resultado_20261022.csv")
    h, g = t.set_index("clase").loc["humedal_herbaceo"], t.set_index("clase").loc["manglar_degradado"]
    chequear("G4", "humedal sin copa (%)", 58, h.sin_copa_pct, 0, "fraccion_copa"); chequear("G4", "degradado sin copa (%)", 58, g.sin_copa_pct, 0, "fraccion_copa")
    chequear("G4", "humedal con copa 1 a 20 % (%)", 37, h.copa_1_20_pct, 0, "fraccion_copa"); chequear("G4", "degradado con copa 1 a 20 % (%)", 32, g.copa_1_20_pct, 0, "fraccion_copa")
    chequear("G4", "humedal con troncos muertos (%)", 65, h.troncos_muertos_pct, 0, "fraccion_copa"); chequear("G4", "degradado con troncos muertos (%)", 79, g.troncos_muertos_pct, 0, "fraccion_copa")


# ---------------------------------------------------------------- G5. versiones de etiquetas
def g5():
    e = pd.read_csv(MU / "etiquetas_2025.csv")
    cinco = lambda s: s.replace({"humedal_herbaceo": "abierto", "manglar_degradado": "abierto"})
    n6 = int((e.clase_final != e.clase_final_v11).sum()); n5 = int((cinco(e.clase_final) != cinco(e.clase_final_v11)).sum())
    tr = pd.crosstab(e.clase_final_v11, e.clase_final).stack().rename("n").reset_index(); tr = tr[(tr.n > 0) & (tr.iloc[:, 0] != tr.iloc[:, 1])]
    tr.columns = ["clase_v11", "clase_v13", "n"]
    guardar(pd.concat([pd.DataFrame([dict(clase_v11="TOTAL seis clases", clase_v13="", n=n6), dict(clase_v11="TOTAL cinco clases", clase_v13="", n=n5)]), tr]), "cambios_v11_v13.csv")
    chequear("G5", "puntos modificados por v1.3, seis clases", 79, n6, 0, "etiquetas_2025.csv (clase_final frente a clase_final_v11)")
    chequear("G5", "puntos modificados por v1.3, cinco clases", 57, n5, 0, "etiquetas_2025.csv")
    for c, m in [("lote de repetibilidad: humedales", 14), ("lote de repetibilidad: degradados", 14), ("lote de repetibilidad: intactos", 12)]:
        no_reproducida("G5", c, m, "composición fijada en el diseño, publicada en protocolos/PROTOCOLO_repetibilidad.md (punto 2); recontarla exige abrir la clave cegada del lote, que AVANCE TESIS/CONDICION/PREREGISTRO_clase_latente.md prohíbe abrir")


# ---------------------------------------------------------------- G6. confusion en seis clases (v1.1)
def g6():
    from sklearn.metrics import f1_score, confusion_matrix
    o = pd.read_csv(de6("pixel_2025_oof.csv")); y = o.clase_final.to_numpy()
    filas, fb = [], []
    for col in ["oof_s2_multitemporal", "oof_alphaearth", "oof_s2_mas_alphaearth"]:
        cm = confusion_matrix(y, o[col], labels=CLASES6)
        for i, ci in enumerate(CLASES6):
            filas.append(dict(entrada=col.replace("oof_", ""), clase_referencia=ci, **{"pred_" + cj: int(cm[i, j]) for j, cj in enumerate(CLASES6)}))
        yb, pb = np.isin(y, MANGLAR6), np.isin(o[col], MANGLAR6)
        fb.append(dict(entrada=col.replace("oof_", ""), f1_manglar=round(f1_score(yb, pb), 3), n=len(o)))
    guardar(pd.DataFrame(filas), "confusion_pixel_6c_v11.csv"); guardar(pd.DataFrame(fb).set_index("entrada").loc[["s2_mas_alphaearth", "alphaearth", "s2_multitemporal"]].reset_index(), "texto_f1_manglar_pixel.csv")
    cm = pd.DataFrame(filas); u = cm[(cm.entrada == "s2_mas_alphaearth") & (cm.clase_referencia == "manglar_degradado")].iloc[0]
    chequear("G6", "degradados identificados por el píxel (unión) de 111", 60, u.pred_manglar_degradado, 0, "v11_respaldo/pixel_2025_oof.csv")
    chequear("G6", "F1 binario de manglar del píxel (unión), Tabla C2", 0.796, fb[2]["f1_manglar"], 3, "v11_respaldo/pixel_2025_oof.csv")
    chequear("G6", "F1 binario de manglar del píxel (unión), prosa", 0.80, fb[2]["f1_manglar"], 2, "v11_respaldo/pixel_2025_oof.csv")


# ---------------------------------------------------------------- G7. historia Landsat por clase
def g7():
    l = pd.read_csv(TESIS / "CONDICION" / "landsat_historia_puntos.csv"); e = pd.read_csv(MU / "etiquetas_2025_ampliada3.csv")[["id", "clase_final_v11"]]
    d = l.merge(e, on="id"); per = [c for c in l.columns if c.startswith("ndvi_")]
    filas = []
    for c in ["manglar_intacto", "manglar_degradado", "humedal_herbaceo"]:
        q = d[d.clase_final_v11 == c]
        for p in per:
            filas.append(dict(clase=c, periodo=p[5:], n_con_dato=int(q[p].notna().sum()), mediana_ndvi=round(float(q[p].median()), 3), p25=round(float(q[p].quantile(0.25)), 3), p75=round(float(q[p].quantile(0.75)), 3)))
    t = pd.DataFrame(filas); guardar(t, "historia_ndvi_por_clase.csv")
    nobs = float(l.n_1984_1990.median())
    guardar(pd.DataFrame([dict(n_puntos=len(l), n_unidos_a_etiquetas=len(d), mediana_observaciones_1984_1990=nobs)]), "historia_observaciones.csv")
    g = t.set_index(["clase", "periodo"]).mediana_ndvi
    for c, a, b in [("manglar_degradado", 0.32, 0.59), ("humedal_herbaceo", 0.58, 0.66), ("manglar_intacto", 0.64, 0.78)]:
        chequear("G7", "mediana NDVI 1984-1990, %s" % c, a, g[(c, "1984_1990")], 2, "landsat_historia_puntos.csv + etiquetas v1.1")
        chequear("G7", "mediana NDVI 2021-2025, %s" % c, b, g[(c, "2021_2025")], 2, "landsat_historia_puntos.csv + etiquetas v1.1")
    chequear("G7", "mediana de observaciones por punto en 1984-1990", 14, nobs, 0, "landsat_historia_puntos.csv")
    chequear("G7", "puntos con historia", 880, len(l), 0, "landsat_historia_puntos.csv")


# ---------------------------------------------------------------- G8. cambio 2021 a 2025
def g8():
    import rasterio
    from pyproj import Transformer
    from rasterio.transform import rowcol
    c = pd.read_csv(de6("cambio_2025_puntos.csv"))
    b = lambda s: s.astype(str).str.lower().isin(["true", "1", "si", "sí"]).to_numpy()
    cr, cp, co = b(c.cambio_ref), b(c.cambio_pixel), b(c.cambio_objeto)
    okp = (c.m21 == c.ref21).to_numpy() & (c.m25 == c.ref25).to_numpy(); oko = (c.o21 == c.ref21).to_numpy() & (c.o25 == c.ref25).to_numpy()
    t = pd.DataFrame([dict(metodo="pixel", n_evaluados=len(c), cambio_en_mapa_y_referencia=int((cr & cp).sum()), ambas_fechas_correctas=int((cr & cp & okp).sum())),
                      dict(metodo="objeto", n_evaluados=len(c), cambio_en_mapa_y_referencia=int((cr & co).sum()), ambas_fechas_correctas=int((cr & co & oko).sum()))])
    guardar(t, "cambio_acierto_en_cambio.csv")
    chequear("G8", "puntos evaluados con referencia débil", 591, len(c), 0, "v11_respaldo/cambio_2025_puntos.csv")
    chequear("G8", "cambio en mapa y referencia, objeto", 56, t.cambio_en_mapa_y_referencia[1], 0, "cambio_2025_puntos v1.1")
    chequear("G8", "ambas fechas correctas, objeto", 19, t.ambas_fechas_correctas[1], 0, "cambio_2025_puntos v1.1")
    chequear("G8", "cambio en mapa y referencia, píxel", 54, t.cambio_en_mapa_y_referencia[0], 0, "cambio_2025_puntos v1.1")
    chequear("G8", "ambas fechas correctas, píxel", 23, t.ambas_fechas_correctas[0], 0, "cambio_2025_puntos v1.1")
    # ventana de la Figura C2 (misma cuenta que 15b_fig8_cambio_objeto.main)
    with rasterio.open(DATOS / "mapa_2021_modelo2021.tif") as s:
        m21 = s.read(1); trf = s.transform
    with rasterio.open(DATOS / "mapa_2025_modelo2021.tif") as s:
        m25 = s.read(1)
    with rasterio.open(DATOS / "segmentos_felz_1ha.tif") as s:
        seg = s.read(1).astype(np.int64)
    x, y = Transformer.from_crs(4326, 9377, always_xy=True).transform(-74.55, 10.80); r0, c0 = rowcol(trf, x, y); L = 500
    w = (slice(r0 - L, r0 + L), slice(c0 - L, c0 + L)); a21, a25, sg = m21[w], m25[w], seg[w]
    dom = (a21 > 0) & (a25 > 0) & (sg > 0)

    def moda(seg, mapa):
        n = int(seg.max()) + 1; mejor = np.zeros(n, np.int64); cl = np.zeros(n, np.uint8)
        for k in range(1, 5):
            cnt = np.bincount(seg[(mapa == k) & (seg > 0)], minlength=n); g = cnt > mejor; cl[g] = k; mejor[g] = cnt[g]
        return cl
    o21, o25 = moda(sg, np.where(dom, a21, 0))[sg], moda(sg, np.where(dom, a25, 0))[sg]
    cpx = dom & (a21 != a25); cob = dom & (o21 != o25) & (o21 > 0) & (o25 > 0)
    pp, po = 100 * cpx.sum() / dom.sum(), 100 * cob.sum() / dom.sum()
    guardar(pd.DataFrame([dict(ventana_km=10, dominio_pct=round(100 * dom.mean(), 1), cambio_pixel_pct=round(pp, 1), cambio_objeto_pct=round(po, 1))]), "cambio_ventana_figC2.csv")
    chequear("G8", "Figura C2: cambio por píxel (% de la ventana)", 25.5, pp, 1, "mapas 2021/2025 + Felzenszwalb 1 ha")
    chequear("G8", "Figura C2: cambio por objeto (% de la ventana)", 22.7, po, 1, "mapas 2021/2025 + Felzenszwalb 1 ha")


# ---------------------------------------------------------------- G9. SAM con indicaciones y SAM por texto
def g9():
    import rasterio
    z = np.load(DATOS / "sam_puntos_mascaras_w1024.npz")
    am, an = float(np.median(z["area_mejor"])) * 0.01, float(np.median(z["area_menor"])) * 0.01
    with rasterio.open(DATOS / "mapa_pixel_2025.tif") as s:
        dom = s.read(1) > 0
    with rasterio.open(DATOS / "mapa_texto_mangrove.tif") as s:
        tx = s.read(1); nd = s.nodata
    valido = (tx != nd) if nd is not None else np.ones(tx.shape, bool)
    at, ad = float(((tx > 0) & valido & dom).sum()) * 0.01, float(dom.sum()) * 0.01
    vals = np.unique(tx);
    guardar(pd.DataFrame([dict(mascara="mayor puntaje", n_mascaras=int(z["area_mejor"].size), mediana_area_ha=round(am, 1)),
                          dict(mascara="menor tamaño", n_mascaras=int(z["area_menor"].size), mediana_area_ha=round(an, 1))]), "sam_puntos_area_mascaras.csv")
    guardar(pd.DataFrame([dict(area_texto_manglar_ha=round(at), area_dominio_ha=round(ad), fraccion_pct=round(100 * at / ad, 1), valores_raster=";".join(map(str, vals[:10])))]), "texto_area_manglar.csv")
    chequear("G9", "mediana de área, máscara de mayor puntaje (ha)", 4659, am, 0, "datos/sam_puntos_mascaras_w1024.npz")
    chequear("G9", "mediana de área, máscara de menor tamaño (ha)", 100, an, 0, "datos/sam_puntos_mascaras_w1024.npz")
    chequear("G9", "SAM por texto: fracción del área clasificada como manglar (%)", 92, 100 * at / ad, 0, "datos/mapa_texto_mangrove.tif")


# ---------------------------------------------------------------- G10. ECOSTRESS
def g10():
    e = pd.read_csv(I2 / "ecostress_2025_puntos.csv")
    n = e[["lstn_%02d" % m for m in range(1, 13)]].notna().sum(axis=1); dd = e[["lstd_%02d" % m for m in range(1, 13)]].notna().sum(axis=1)
    guardar(pd.DataFrame([dict(n_puntos=len(e), mediana_meses_nocturnos=float(n.median()), mediana_meses_diurnos=float(dd.median()), puntos_sin_noche=int((n == 0).sum()))]), "ecostress_meses_por_punto.csv")
    chequear("G10", "mediana de meses nocturnos por punto", 8, n.median(), 0, "ecostress_2025_puntos.csv")


# ---------------------------------------------------------------- G11. parametros de ejecucion
def g11():
    filas = []
    # DMD (interpolacion de 41_diferencia_minima_detectable.py)
    r = pd.read_csv(MU / "dmd_2025.csv"); dmd = float(np.interp(0.8, r.potencia.to_numpy(), r.delta_media.to_numpy()))
    filas.append(dict(experimento="diferencia mínima detectable", parametro="DMD interpolada a potencia 0,80", valor=round(dmd, 4), fuente="MUESTRA_2025/dmd_2025.csv"))
    chequear("G11", "diferencia mínima detectable (macro-F1)", 0.016, dmd, 3, "dmd_2025.csv, interpolación a potencia 0,80")
    # redes a 3 m
    p = pd.read_csv(DL / "gdl_replica" / "datos_cgsm" / "parches.csv")
    filas.append(dict(experimento="redes a 3 m", parametro="parches de 512 px", valor=len(p), fuente="DEEP_LEARNING/gdl_replica/datos_cgsm/parches.csv"))
    chequear("G11", "parches de 512 píxeles (redes a 3 m)", 771, len(p), 0, "gdl_replica/datos_cgsm/parches.csv")
    pr = (REPO / "protocolos" / "PREREGISTRO_redes_3m.md").read_text(encoding="utf-8"); m = re.search(r"(\d+,\d) % de la AO", pr)
    cv = float(m.group(1).replace(",", ".")) if m else None
    filas.append(dict(experimento="redes a 3 m", parametro="cobertura válida del mosaico PlanetScope (%)", valor=cv, fuente="protocolos/PREREGISTRO_redes_3m.md (declarada, no recalculada)"))
    chequear("G11", "cobertura válida del mosaico PlanetScope (%)", 40, cv, 0, "protocolos/PREREGISTRO_redes_3m.md")
    # preentrenamiento
    v = pd.read_csv(DL / "ssl_replica" / "cgsm" / "datos_cgsm" / "puntos.csv"); ni = int((v.valido < 1).sum())
    filas.append(dict(experimento="preentrenamiento", parametro="puntos con píxeles sin datos (imputados)", valor=ni, fuente="ssl_replica/cgsm/datos_cgsm/puntos.csv"))
    chequear("G11", "puntos con parche incompleto, imputados (de 720)", 42, ni, 0, "ssl_replica/cgsm/datos_cgsm/puntos.csv")
    src = (AQUI / "preentrenamiento" / "10_parches_cgsm.py").read_text(encoding="utf-8"); m = re.search(r"T, LADO, BUFER, K_GRUPOS, SEMILLA, MIN_VALIDO = ([^\n]+)", src)
    kg = int(m.group(1).split(",")[3]) if m else None
    filas.append(dict(experimento="preentrenamiento", parametro="grupos de la tarea pretextual (k-medias)", valor=kg, fuente="scripts/preentrenamiento/10_parches_cgsm.py, K_GRUPOS"))
    chequear("G11", "grupos de la tarea pretextual", 20, kg, 0, "10_parches_cgsm.py, K_GRUPOS")
    rp = (REPO / "protocolos" / "PREREGISTRO_ssl_replica.md").read_text(encoding="utf-8"); m = re.search(r"\| Media \| (\d,\d+) \| (\d,\d+) \|", rp)
    for i, (nm, esp) in enumerate([("ben-ge-800, exactitud media con preentrenamiento", 0.622), ("ben-ge-800, exactitud media con inicialización aleatoria", 0.486)]):
        val = float(m.group(i + 1).replace(",", ".")) if m else None
        filas.append(dict(experimento="preentrenamiento, réplica", parametro=nm, valor=val, fuente="protocolos/PREREGISTRO_ssl_replica.md (tabla de la réplica)"))
        chequear("G11", nm, esp, val, 3, "protocolos/PREREGISTRO_ssl_replica.md")
    # DeepLab exploratorio: declarado en resultados_informe2.md (publicado)
    md = (REPO / "resultados" / "resultados_informe2.md").read_text(encoding="utf-8")
    t371 = int(re.search(r"(\d+) teselas de 256 px por pliegue", md).group(1)) if re.search(r"(\d+) teselas de 256 px por pliegue", md) else None
    h131 = int(re.search(r"(\d+) ha pintadas por pliegue", md).group(1)) if re.search(r"(\d+) ha pintadas por pliegue", md) else None
    filas += [dict(experimento="DeepLabV3+ exploratorio", parametro="teselas por pliegue", valor=t371, fuente="resultados/resultados_informe2.md (registro de la corrida)"),
              dict(experimento="DeepLabV3+ exploratorio", parametro="ha pintadas por pliegue con etiquetas de referencia", valor=h131, fuente="resultados/resultados_informe2.md")]
    chequear("G11", "DeepLab: teselas por pliegue", 371, t371, 0, "resultados_informe2.md, línea 36")
    chequear("G11", "DeepLab: ha de etiquetas de referencia por pliegue", 131, h131, 0, "resultados_informe2.md, línea 43")
    no_reproducida("G11", "DeepLab: unos cinco minutos de entrenamiento por red", 5, "tiempo de ejecución; solo en AVANCE TESIS/BITACORA.md línea 466, que dice 'unos 5 minutos por pliegue', no por red")
    guardar(pd.DataFrame(filas), "parametros_ejecucion.csv")


# ---------------------------------------------------------------- G12. EMIT, aumentos de F1 por clase
def g12():
    c = pd.read_csv(REPO / "resultados" / "emit" / "emit_contrastes_v11.csv"); e1 = c[c.contraste == "E1"].iloc[0]
    for cl, m in [("manglar_degradado", 0.049), ("humedal_herbaceo", 0.040)]:
        dif = e1["f1_%s_union" % cl] - e1["f1_%s_S2_60m" % cl]
        chequear("G12", "EMIT: aumento del F1 de %s con la unión (desde F1 a 3 decimales)" % cl, m, dif, 3, "resultados/emit/emit_contrastes_v11.csv")
    no_reproducida("G12", "EMIT: aumentos 0,049 y 0,040 a partir de F1 sin redondear", None, "emit_contrastes_v11.csv guarda F1 a 3 decimales y 02_emit_contrastes.py no guarda las predicciones fuera de pliegue; con los valores redondeados la resta da 0,050 y 0,041")


BLOQUES = dict(g1=g1, g2=g2, g3=g3, g4=g4, g5=g5, g6=g6, g7=g7, g8=g8, g9=g9, g10=g10, g11=g11, g12=g12)

if __name__ == "__main__":
    pedidos = [a.lower() for a in sys.argv[1:]] or list(BLOQUES)
    print("INFORME2_DIR =", I2, "| TESIS_DIR =", TESIS, "| salida =", OUT, flush=True)
    for k in pedidos:
        print("\n==", k, flush=True)
        try:
            BLOQUES[k]()
        except Exception as ex:
            traceback.print_exc(); VER.append(dict(grupo=k.upper(), cifra="bloque completo", manuscrito=None, calculado=None, decimales=None, estado="ERROR", fuente=repr(ex)[:200]))
    v = pd.DataFrame(VER); nombre = "verificacion_agregados.csv" if not sys.argv[1:] else "verificacion_agregados_parcial.csv"
    guardar(v, nombre); print("\n", v.estado.value_counts().to_string())
