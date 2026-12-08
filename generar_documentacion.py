# -*- coding: utf-8 -*-
"""Escribe DOCUMENTACION_scripts.md: primero los detalles técnicos del repositorio (inventario,
figuras, datos, configuración y licencias) y después la cabecera (docstring) y los comentarios de
cada script, en el orden del flujo de trabajo.

USO: python generar_documentacion.py
"""
import ast
import io
import os
import tokenize

AQUI = os.path.dirname(os.path.abspath(__file__))
ORDEN = [
    ("1. Compuesto y variables por punto", ["00_compuesto_seco_2025.py", "01_variables_2025.py"]),
    ("2. Segmentación y agregación", ["02_segmentar.py", "13_felzenszwalb.py", "23_felz_embedding.py", "03_clasificar_segmentos.py"]),
    ("3. Familia de contrastes, mapas, voto y delimitación", ["05_pruebas_holm.py", "06_mapas.py", "04_transferencia.py"]),
    ("4. Leyenda de cinco clases", ["32_pixel_cinco_clases.py", "30_cinco_clases.py"]),
    ("5. Exploratorios", ["08_deeplab.py", "09_deeplab_corregido.py", "10_propagacion_alphaearth.py", "07_tessera_2025.py"]),
    ("6. Experimentos complementarios", ["12_filtro_mayoria.py", "14_sam_puntos.py", "15_cambio_objeto.py", "16_texto_langsam.py", "17_serie_temporal.py",
                                        "18_ecostress_entrada.py", "19a_compuestos_trimestrales.py", "19_prithvi.py", "68_prithvi_v11_reproduccion.py",
                                        "21_contexto_multiescala.py", "22_suavizado_prob.py"]),
    ("7. Ampliación de la muestra (820 puntos)", ["muestra_2025/50_puntos_dirigidos_2026-10.py", "muestra_2025/51_puntos_humedal_2026-10.py", "segunda_ronda/01_variables_2025.py",
                                                   "segunda_ronda/03_clasificar_segmentos.py", "segunda_ronda/05_pruebas_holm.py", "segunda_ronda/06_mapas.py", "segunda_ronda/12_filtro_mayoria.py",
                                                   "segunda_ronda/21_contexto_multiescala.py", "segunda_ronda/24_s1_entrada.py", "segunda_ronda/25_s1_brazo_completo.py",
                                                   "segunda_ronda/25_curva_humedal.py"]),
    ("8. Segmentación semántica a 3 m", ["redes_3m/02_cgsm_datos.py", "redes_3m/03_cgsm_entrenar.py", "redes_3m/04_cgsm_evaluar.py",
                                         "redes_3m/05_i2_etiquetas6.py", "redes_3m/06_i2_entrenar.py", "redes_3m/07_i2_evaluar.py"]),
    ("9. Eficiencia de etiquetado", ["27_eficiencia_etiquetas.py"]),
    ("10. Separabilidad histórica e hiperespectral", ["muestra_2025/72_fraccion_copa_resultado.py", "separabilidad_historica/13_lote_repetibilidad.py",
                                                      "separabilidad_historica/18_comparar_pasadas.py", "separabilidad_historica/02_landsat_historia.py",
                                                      "separabilidad_historica/03_contrastes_condicion.py", "separabilidad_historica/05_definicion_contexto.py",
                                                      "separabilidad_historica/06_historia_contexto.py", "emit/00_descargar_emit.py", "emit/01_emit_puntos.py",
                                                      "emit/02_emit_contrastes.py"]),
    ("11. Preentrenamiento autosupervisado", ["preentrenamiento/comun_ssl.py", "preentrenamiento/10_parches_cgsm.py", "preentrenamiento/11_pretexto.py",
                                              "preentrenamiento/12_ajuste.py", "preentrenamiento/13_pruebas.py"]),
    ("12. Análisis exploratorio de datos y tablas agregadas", ["33_eda.py", "36_tablas_agregadas.py"]),
    ("13. Figuras", ["35_fig_area_estudio.py", "34_figura_flujo.py", "11_figuras.py", "15b_fig8_cambio_objeto.py", "26_fig9_segunda_ronda.py",
                     "28_fig10_eficiencia.py", "31_fig11_historia.py", "coma_decimal.py", "_leyenda_mayus.py"]),
    ("Dependencia compartida de la muestra de 2025", ["muestra_2025/40_ablacion_entradas.py"]),
]


def cabecera_y_comentarios(ruta):
    src = open(ruta, encoding="utf-8").read()
    doc = ast.get_docstring(ast.parse(src)) or "(sin cabecera)"
    coms = []
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type == tokenize.COMMENT and not tok.string.startswith("# -*-"):
            coms.append((tok.start[0], tok.string.lstrip("# ").rstrip()))
    return doc, coms


def listar_py(base):
    out = []
    for raiz, _, archivos in os.walk(base):
        for a in archivos:
            if a.endswith(".py"):
                out.append(os.path.relpath(os.path.join(raiz, a), base).replace(os.sep, "/"))
    return sorted(out)


NO_DISTRIBUIDAS = {"fig1_muestra_5c.png", "fig_flujo_miniaturas.png"}  # ubican los puntos de la muestra


def contar(carpeta, ext=None):
    ruta = os.path.join(AQUI, carpeta)
    if not os.path.isdir(ruta):
        return 0
    return sum(1 for a in os.listdir(ruta) if os.path.isfile(os.path.join(ruta, a)) and a not in NO_DISTRIBUIDAS and (ext is None or a.endswith(ext)))


INVENTARIO = [
    ("scripts", ".py", "Cadena principal sobre 720 puntos, numerada en el orden del flujo: compuesto y variables, segmentación, clasificación por segmento, contrastes con Holm, mapas y delimitación, transferencia temporal, exploratorios, experimentos complementarios, leyenda de cinco clases (`30`, `32`), eficiencia de etiquetado (`27`), análisis exploratorio (`33`), tablas agregadas (`36`), reproducción de Prithvi con etiquetas v1.1 (`68`) y scripts de figuras (`11`, `15b`, `26`, `28`, `31`, `34`, `35`). `coma_decimal.py` y `_leyenda_mayus.py` son módulos de formato que importan los scripts de figuras."),
    ("scripts/segunda_ronda", ".py", "Copias de los scripts 01, 03, 05, 06, 12 y 21 ajustadas a la muestra de 820 puntos, Sentinel-1 como entrada (`24_s1_entrada.py`, `25_s1_brazo_completo.py`) y curva de aprendizaje del humedal herbáceo (`25_curva_humedal.py`)."),
    ("scripts/muestra_2025", ".py", "Módulo compartido de validación cruzada y pruebas (`40_ablacion_entradas.py`), sorteo de los puntos dirigidos y de los 60 puntos de transición con sus herramientas de etiquetado a ciegas en Earth Engine (`50`, `51`) y resumen del etiquetado de fracción de copa (`72_fraccion_copa_resultado.py`)."),
    ("scripts/redes_3m", ".py", "Mosaico PlanetScope y parches (`02`), sensibilidad binaria con UNet++ (`03`, `04`) y redes de seis clases con UNet++ y DeepLabV3+ (`05` a `07`)."),
    ("scripts/separabilidad_historica", ".py", "Prueba de repetibilidad de la interpretación (`13`, `18`), historia de NDVI de Landsat (`02`), contrastes prerregistrados de separabilidad (`03`) y análisis exploratorios de distancia a las referencias e historia (`05`, `06`)."),
    ("scripts/emit", ".py", "Descarga de las dos escenas EMIT L2A, extracción del espectro por punto y contrastes prerregistrados."),
    ("scripts/preentrenamiento", ".py", "Módulo común, parches y celdas por pliegue, preentrenamiento geocluster, ajuste con submuestras y pruebas."),
    ("resultados", None, "Resultados en seis clases con etiquetas v1.1 sobre 720 puntos: resúmenes por brazo, contrastes con p de permutación y de McNemar, F1 por clase, bordes e interior, voto por mayoría, delimitación, transferencia temporal, exploratorios, experimentos complementarios y calibración de Felzenszwalb. `resultados_informe2.md` reúne la lectura consolidada de la primera ronda en seis clases."),
    ("resultados/cinco_clases", None, "Los mismos productos en cinco clases (línea base, familia de 47 contrastes, bordes, voto y delimitación), la comparación entre leyendas por reentrenamiento y por reagrupación de predicciones (`cinco_clases_2025_*.csv`) y la nota `COMPARACION_5c_6c.md`."),
    ("resultados/segunda_ronda", None, "Muestra ampliada de 820 puntos, Sentinel-1 y curva de aprendizaje del humedal herbáceo."),
    ("resultados/redes_3m", None, "Resumen y contrastes de UNet++ y DeepLabV3+ a 3 m y resumen de la sensibilidad binaria."),
    ("resultados/eficiencia_etiquetas", None, "Curva por repetición, resumen por tamaño y pruebas por bloques, con etiquetas v1.1 y v1.3."),
    ("resultados/separabilidad_historica", None, "Prueba de repetibilidad, contrastes de AUC con intervalos por bloques y resúmenes de los análisis de distancia e historia."),
    ("resultados/emit", None, "Contrastes y resumen de EMIT con etiquetas v1.1 y lista de bandas conservadas."),
    ("resultados/preentrenamiento", None, "Resumen por tamaño y brazo, pruebas con Holm, F1 por clase, exactitud de la tarea pretextual y celdas por pliegue."),
    ("resultados/sensibilidad_v13", None, "Línea base por píxel en seis clases con etiquetas v1.3."),
    ("resultados/eda", None, "Composición de la muestra por clase, redundancia de los predictores y AUC univariado entre humedal herbáceo y manglar degradado."),
    ("resultados/agregados", None, "Tablas agregadas, sin datos por punto, que respaldan las cifras sin otro archivo de resultados, y `verificacion_agregados.csv`, que compara cada una con el valor reportado (`36_tablas_agregadas.py`)."),
    ("figuras", ".png", "Figuras en PNG, descritas en la tabla siguiente."),
    ("protocolos", None, "Plan declarado antes de la familia de contrastes, con la desviación a cinco clases; prerregistros de las redes a 3 m, la sensibilidad binaria, la eficiencia de etiquetado, la separabilidad histórica, EMIT y el preentrenamiento; protocolo de repetibilidad, definición de clases de esa prueba y `TRAZABILIDAD.md`, que vincula cada tabla y figura con su script y su archivo de resultados."),
]

FIGURAS = [
    ("fig_area_estudio.png", "Localización del área de estudio y compuesto seco de Sentinel-2 de 2025 con la cartografía de manglar de referencia.", "35_fig_area_estudio.py"),
    ("fig2_segmentaciones.png", "SAM grueso, SAM fino y SLIC de 16, 4, 1 y 0,25 ha en una ventana de 3 × 3 km.", "11_figuras.py"),
    ("fig3_diferencias_5c.png", "Diferencia de macro-F1 de cada brazo frente al píxel en cinco clases, por segmentador.", "11_figuras.py"),
    ("fig7_clases_5c.png", "F1 por clase del píxel y de los segmentos de SLIC de 0,25 y 1 ha y SAM fino en cinco clases.", "11_figuras.py"),
    ("fig4_bordes_5c.png", "Macro-F1 en puntos de borde e interiores en cinco clases.", "11_figuras.py"),
    ("fig5_delimitacion_5c.png", "Manglar intacto del mapa por píxel frente a INVEMAR, GMW y el corredor de 1 km.", "11_figuras.py"),
    ("fig6_exploratorios.png", "Macro-F1 en seis clases de los brazos principales y exploratorios con el rango entre pliegues.", "11_figuras.py"),
    ("fig8_cambio_objeto.png", "Cambio de 2021 a 2025 por píxel y por objeto de Felzenszwalb en una ventana de 10 × 10 km.", "15b_fig8_cambio_objeto.py"),
    ("fig9_segunda_ronda.png", "Curva de aprendizaje del humedal herbáceo y macro-F1 de las estrategias principales con 720 y 820 puntos.", "26_fig9_segunda_ronda.py"),
    ("fig10_eficiencia_etiquetas.png", "Curva de eficiencia de etiquetado de las tres entradas con etiquetas v1.1 y v1.3.", "28_fig10_eficiencia.py"),
    ("fig11_historia_ndvi.png", "NDVI de Landsat de diciembre a abril por lustro y clase en los 880 puntos.", "31_fig11_historia.py"),
    ("figB2_eda.png", "NDVI y MNDWI secos por clase y distribución de la correlación entre predictores.", "33_eda.py"),
]

TECNICO = """## Datos externos: detalle

### Cubo de datos en Earth Engine

Las variables espectrales se leen de un cubo mensual de Sentinel-2 (seis bandas, 10 m, 2025) y de Sentinel-1 (VV y VH en dB, 10 m, 2015 a 2025), publicado como activos privados en `projects/basic-buttress-338101/assets/cgsm_datacube_v1/`. Los scripts que los usan requieren acceso a ese proyecto o la sustitución de las rutas por un cubo equivalente construido desde `COPERNICUS/S2_SR_HARMONIZED` y `COPERNICUS/S1_GRD`. La extracción de variables por segmento se hace en Earth Engine y requiere `ee.Initialize(project=<proyecto>)` con un proyecto propio.

### Otras fuentes

- AlphaEarth: `GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL`, 2025.
- ESA WorldCover 2021 (`ESA/WorldCover/v200`), para las etiquetas débiles de la transferencia temporal.
- ECOSTRESS LST (`NASA/ECOSTRESS/L2T_LSTE/V2`), para la temperatura de superficie.
- Landsat Collection 2, para la historia de NDVI desde 1984.
- PlanetScope: mosaico del 16 de diciembre de 2025 con 14 escenas y máscaras UDM2, bajo licencia de Planet.
- EMIT L2A RFL (NASA): escenas del 19 de febrero y del 27 de marzo de 2025, descargadas con `earthaccess` y una cuenta de Earthdata.
- INVEMAR: cartografía del manglar de la CGSM a escala 1:25.000.
- Global Mangrove Watch v3, 2020.

### Modelos preentrenados y bibliotecas de terceros

- Segment Anything Model ViT-H (Meta).
- Prithvi-EO 2.0, 300M (IBM y NASA): `prithvi_mae.py`, `config.json` y `Prithvi_EO_V2_300M.pt` del repositorio de Hugging Face `ibm-nasa-geospatial/Prithvi-EO-2.0-300M`, colocados en `datos/prithvi/`.
- Grounding DINO tiny (IDEA Research), mediante `transformers`.
- DeepLabV3+ y UNet++ con ResNet-34 preentrenada en ImageNet, de `segmentation-models-pytorch`.
- geo-deep-learning (Natural Resources Canada), clonado desde su repositorio para las redes a 3 m.

### Muestra de referencia de 2025 (no distribuida)

Los 720 puntos de referencia, los 100 puntos dirigidos de la segunda ronda, los 60 puntos de transición, el esquema de validación por bloques y la reserva de validación no se distribuyen. Los scripts los leen de `AVANCE TESIS/MUESTRA_2025/` (`etiquetas_2025.csv`, `pliegues_cv.csv`, `etiquetas_2025_ampliada.csv`, `pliegues_cv_ampliada.csv`, `etiquetas_2025_ampliada3.csv`, `pliegues_cv_ampliada3.csv`, `reserva_validacion.geojson`), con las columnas `id, lon, lat, clase_final, borde_final` y `id, bloque12, pliegue`.

Tampoco se distribuyen los archivos por punto derivados de ella: variables extraídas, predicciones fuera de pliegue (`*_oof.csv`), agregados por segmento (`segmentos_puntos_*`), espectros de EMIT, historias de Landsat, fracción de copa y planillas de las pruebas de repetibilidad; ni las figuras que ubican los puntos (`figuras/fig1_muestra_5c.png` y `figuras/fig_flujo_miniaturas.png`), que `11_figuras.py` y `34_figura_flujo.py` regeneran; ni los rásteres de entrada y salida (`datos/`), los pesos de los modelos o los registros de ejecución con rutas locales.

## Configuración y ejecución

Los scripts localizan la muestra de referencia, el área de estudio y las carpetas de trabajo con rutas relativas a la ubicación de cada script, suponiendo que las carpetas `AVANCE TESIS`, `PROG_SIG`, `PERCEPCION REMOTA AVANZADA` y `RADAR` están junto a la carpeta que contiene el repositorio. Las etapas 3 en adelante trabajan sobre los CSV y los rásteres de las etapas 1 y 2. Con `INFORME2_LEYENDA=5`, los scripts 03, 05 y 06 leen y escriben en la subcarpeta `cinco_clases/`.

Variables de entorno (opcionales; sin ellas se usa el valor por defecto relativo al script):

- `CGSM_INVEMAR_GEOJSON`: GeoJSON `invemar_manglar_25k.geojson` de INVEMAR (por defecto `PROG_SIG/Docker_1/proyecto-cgsm/data/validation/`). Lo leen `06_mapas.py`, `11_figuras.py`, `12_filtro_mayoria.py`, `16_texto_langsam.py`, `35_fig_area_estudio.py` y los de `muestra_2025/`, `segunda_ronda/` y `separabilidad_historica/` que lo usan.
- `CGSM_NATURALEARTH_DIR`: carpeta con los shapefiles de Natural Earth `ne_50m_admin_0_countries` y `ne_10m_admin_1_states_provinces` (`35_fig_area_estudio.py`).
- `CGSM_EMIT_DIR`: carpeta con las escenas EMIT L2A RFL descargadas (`emit/`).
- `CGSM_NISAR_DIR`: carpeta `polsar_nisar` con los CSV de polarimetría de NISAR (`separabilidad_historica/03_contrastes_condicion.py`).
- `CGSM_GDL_REPO`: copia local de geo-deep-learning (`redes_3m/03_cgsm_entrenar.py` y `06_i2_entrenar.py`).
- `CGSM_PIXEL_OOF`: predicción fuera de pliegue del píxel (`pixel_2025_oof.csv`) que `16_texto_langsam.py` usa como referencia; por defecto, el archivo junto al script. Las cifras del informe usan la de las etiquetas v1.1 (`informe2/v11_respaldo/pixel_2025_oof.csv`).
- `36_tablas_agregadas.py` usa además `INFORME2_DIR`, `PRA_DIR`, `TESIS_DIR`, `INVEMAR_GEOJSON` y `AGREGADOS_DIR`, descritas en su cabecera.

Tiempos de referencia: SAM ViT-H sobre el dominio completo tarda cerca de 17 minutos en la configuración gruesa y 130 en la fina con una GPU de 8 GB. DeepLabV3+, UNet++, Prithvi, Grounding DINO y la ResNet18 del preentrenamiento también requieren GPU.

En Windows, una instalación paralela de PostGIS puede dejar en `PROJ_DATA` una base de datos de PROJ incompatible con la de `rasterio`; por eso los scripts fijan la ruta de PROJ del entorno de Python antes de importar `rasterio`.

## Licencias de terceros

- Copernicus Sentinel-1 y Sentinel-2: ESA.
- AlphaEarth Satellite Embedding: Google, CC BY 4.0.
- ESA WorldCover: CC BY 4.0.
- Global Mangrove Watch: CC BY 4.0.
- ECOSTRESS y EMIT: NASA.
- Landsat Collection 2: USGS.
- PlanetScope: licencia de Planet; las imágenes no se redistribuyen.
- INVEMAR: según las condiciones de su portal de datos.
- Segment Anything Model, Prithvi-EO 2.0 y Grounding DINO: Apache 2.0.
"""

salida = ["# Documentación técnica del repositorio", "",
          "Detalle del contenido, las figuras, los datos externos y la configuración, seguido de la cabecera y los comentarios de cada script, extraídos del código con `generar_documentacion.py` en el orden del flujo de trabajo.", "",
          "## Contenido por carpeta", "", "| Carpeta | Archivos | Contenido |", "|---|---|---|"]
for carpeta, ext, texto in INVENTARIO:
    salida.append("| `%s/` | %d | %s |" % (carpeta, contar(carpeta, ext), texto))
salida += ["", "## Figuras", "", "| Archivo | Contenido | Script |", "|---|---|---|"]
salida += ["| `%s` | %s | `%s` |" % f for f in FIGURAS]
salida += ["", TECNICO, "# Scripts", "", "Cada cabecera dice qué hace el script, qué lee, qué escribe y cómo se ejecuta.", ""]
vistos = set()
for etapa, lista in ORDEN:
    salida += ["## " + etapa, ""]
    for f in lista:
        ruta = os.path.join(AQUI, "scripts", f)
        if not os.path.exists(ruta):
            continue
        vistos.add(f)
        doc, coms = cabecera_y_comentarios(ruta)
        salida += ["### `%s`" % f, "", doc.strip(), ""]
        if coms:
            salida += ["Comentarios en el código:", ""] + ["- línea %d: %s" % (n, c) for n, c in coms] + [""]
faltan = [f for f in listar_py(os.path.join(AQUI, "scripts")) if f not in vistos]
if faltan:
    salida += ["## Otros", ""]
    for f in faltan:
        doc, coms = cabecera_y_comentarios(os.path.join(AQUI, "scripts", f))
        salida += ["### `%s`" % f, "", doc.strip(), ""] + (["Comentarios en el código:", ""] + ["- línea %d: %s" % (n, c) for n, c in coms] + [""] if coms else [])
open(os.path.join(AQUI, "DOCUMENTACION_scripts.md"), "w", encoding="utf-8", newline="\n").write("\n".join(salida))
print("DOCUMENTACION_scripts.md:", len(vistos) + len(faltan), "scripts,", sum(len(x.split()) for x in salida), "palabras")
