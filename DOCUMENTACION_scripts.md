# Documentación técnica del repositorio

Detalle del contenido, las figuras, los datos externos y la configuración, seguido de la cabecera y los comentarios de cada script, extraídos del código con `generar_documentacion.py` en el orden del flujo de trabajo.

## Contenido por carpeta

| Carpeta | Archivos | Contenido |
|---|---|---|
| `scripts/` | 38 | Cadena principal sobre 720 puntos, numerada en el orden del flujo: compuesto y variables, segmentación, clasificación por segmento, contrastes con Holm, mapas y delimitación, transferencia temporal, exploratorios, experimentos complementarios, leyenda de cinco clases (`30`, `32`), eficiencia de etiquetado (`27`), análisis exploratorio (`33`), tablas agregadas (`36`), reproducción de Prithvi con etiquetas v1.1 (`68`) y scripts de figuras (`11`, `15b`, `26`, `28`, `31`, `34`, `35`). `coma_decimal.py` y `_leyenda_mayus.py` son módulos de formato que importan los scripts de figuras. |
| `scripts/segunda_ronda/` | 9 | Copias de los scripts 01, 03, 05, 06, 12 y 21 ajustadas a la muestra de 820 puntos, Sentinel-1 como entrada (`24_s1_entrada.py`, `25_s1_brazo_completo.py`) y curva de aprendizaje del humedal herbáceo (`25_curva_humedal.py`). |
| `scripts/muestra_2025/` | 4 | Módulo compartido de validación cruzada y pruebas (`40_ablacion_entradas.py`), sorteo de los puntos dirigidos y de los 60 puntos de transición con sus herramientas de etiquetado a ciegas en Earth Engine (`50`, `51`) y resumen del etiquetado de fracción de copa (`72_fraccion_copa_resultado.py`). |
| `scripts/redes_3m/` | 6 | Mosaico PlanetScope y parches (`02`), sensibilidad binaria con UNet++ (`03`, `04`) y redes de seis clases con UNet++ y DeepLabV3+ (`05` a `07`). |
| `scripts/separabilidad_historica/` | 6 | Prueba de repetibilidad de la interpretación (`13`, `18`), historia de NDVI de Landsat (`02`), contrastes prerregistrados de separabilidad (`03`) y análisis exploratorios de distancia a las referencias e historia (`05`, `06`). |
| `scripts/emit/` | 3 | Descarga de las dos escenas EMIT L2A, extracción del espectro por punto y contrastes prerregistrados. |
| `scripts/preentrenamiento/` | 5 | Módulo común, parches y celdas por pliegue, preentrenamiento geocluster, ajuste con submuestras y pruebas. |
| `resultados/` | 88 | Resultados en seis clases con etiquetas v1.1 sobre 720 puntos: resúmenes por brazo, contrastes con p de permutación y de McNemar, F1 por clase, bordes e interior, voto por mayoría, delimitación, transferencia temporal, exploratorios, experimentos complementarios y calibración de Felzenszwalb. `resultados_informe2.md` reúne la lectura consolidada de la primera ronda en seis clases. |
| `resultados/cinco_clases/` | 52 | Los mismos productos en cinco clases (línea base, familia de 47 contrastes, bordes, voto y delimitación), la comparación entre leyendas por reentrenamiento y por reagrupación de predicciones (`cinco_clases_2025_*.csv`) y la nota `COMPARACION_5c_6c.md`. |
| `resultados/segunda_ronda/` | 59 | Muestra ampliada de 820 puntos, Sentinel-1 y curva de aprendizaje del humedal herbáceo. |
| `resultados/redes_3m/` | 4 | Resumen y contrastes de UNet++ y DeepLabV3+ a 3 m y resumen de la sensibilidad binaria. |
| `resultados/eficiencia_etiquetas/` | 4 | Curva por repetición, resumen por tamaño y pruebas por bloques, con etiquetas v1.1 y v1.3. |
| `resultados/separabilidad_historica/` | 5 | Prueba de repetibilidad, contrastes de AUC con intervalos por bloques y resúmenes de los análisis de distancia e historia. |
| `resultados/emit/` | 3 | Contrastes y resumen de EMIT con etiquetas v1.1 y lista de bandas conservadas. |
| `resultados/preentrenamiento/` | 5 | Resumen por tamaño y brazo, pruebas con Holm, F1 por clase, exactitud de la tarea pretextual y celdas por pliegue. |
| `resultados/sensibilidad_v13/` | 3 | Línea base por píxel en seis clases con etiquetas v1.3. |
| `resultados/eda/` | 3 | Composición de la muestra por clase, redundancia de los predictores y AUC univariado entre humedal herbáceo y manglar degradado. |
| `resultados/agregados/` | 21 | Tablas agregadas, sin datos por punto, que respaldan las cifras sin otro archivo de resultados, y `verificacion_agregados.csv`, que compara cada una con el valor reportado (`36_tablas_agregadas.py`). |
| `figuras/` | 12 | Figuras en PNG, descritas en la tabla siguiente. |
| `protocolos/` | 11 | Plan declarado antes de la familia de contrastes, con la desviación a cinco clases; prerregistros de las redes a 3 m, la sensibilidad binaria, la eficiencia de etiquetado, la separabilidad histórica, EMIT y el preentrenamiento; protocolo de repetibilidad, definición de clases de esa prueba y `TRAZABILIDAD.md`, que vincula cada tabla y figura con su script y su archivo de resultados. |

## Figuras

| Archivo | Contenido | Script |
|---|---|---|
| `fig_area_estudio.png` | Localización del área de estudio y compuesto seco de Sentinel-2 de 2025 con la cartografía de manglar de referencia. | `35_fig_area_estudio.py` |
| `fig2_segmentaciones.png` | SAM grueso, SAM fino y SLIC de 16, 4, 1 y 0,25 ha en una ventana de 3 × 3 km. | `11_figuras.py` |
| `fig3_diferencias_5c.png` | Diferencia de macro-F1 de cada brazo frente al píxel en cinco clases, por segmentador. | `11_figuras.py` |
| `fig7_clases_5c.png` | F1 por clase del píxel y de los segmentos de SLIC de 0,25 y 1 ha y SAM fino en cinco clases. | `11_figuras.py` |
| `fig4_bordes_5c.png` | Macro-F1 en puntos de borde e interiores en cinco clases. | `11_figuras.py` |
| `fig5_delimitacion_5c.png` | Manglar intacto del mapa por píxel frente a INVEMAR, GMW y el corredor de 1 km. | `11_figuras.py` |
| `fig6_exploratorios.png` | Macro-F1 en seis clases de los brazos principales y exploratorios con el rango entre pliegues. | `11_figuras.py` |
| `fig8_cambio_objeto.png` | Cambio de 2021 a 2025 por píxel y por objeto de Felzenszwalb en una ventana de 10 × 10 km. | `15b_fig8_cambio_objeto.py` |
| `fig9_segunda_ronda.png` | Curva de aprendizaje del humedal herbáceo y macro-F1 de las estrategias principales con 720 y 820 puntos. | `26_fig9_segunda_ronda.py` |
| `fig10_eficiencia_etiquetas.png` | Curva de eficiencia de etiquetado de las tres entradas con etiquetas v1.1 y v1.3. | `28_fig10_eficiencia.py` |
| `fig11_historia_ndvi.png` | NDVI de Landsat de diciembre a abril por lustro y clase en los 880 puntos. | `31_fig11_historia.py` |
| `figB2_eda.png` | NDVI y MNDWI secos por clase y distribución de la correlación entre predictores. | `33_eda.py` |

## Datos externos: detalle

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

# Scripts

Cada cabecera dice qué hace el script, qué lee, qué escribe y cómo se ejecuta.

## 1. Compuesto y variables por punto

### `00_compuesto_seco_2025.py`

Compuesto de estacion seca 2025 del cubo, como GeoTIFF local, para segmentarlo con SAM.

Mediana de los compuestos mensuales de enero a marzo de 2025 de la coleccion s2 del cubo
(projects/basic-buttress-338101/assets/cgsm_datacube_v1/s2), bandas B4, B3, B2 y B8
(reflectancia x10000, uint16), en la malla exacta del cubo (EPSG:9377, 10 m, 7150 x 6022).
La estacion seca se elige porque es la de menor nubosidad y la misma que usan los
compuestos de clasificacion del contrato del cubo (epoca P2/P3).

Salida: datos/s2_2025_seca.tif (4 bandas) y datos/s2_2025_seca_rgb.tif (RGB uint8 con
estiramiento fijo 0-3000 y gamma 1/1,5, el mismo de las laminas del visor), que es lo que
entra a SAM.

USO: python 00_compuesto_seco_2025.py

### `01_variables_2025.py`

Variables por punto para el Informe 2: las mismas entradas del Informe 1, pero de 2025 y sobre la
muestra de referencia propia de 720 puntos, mas la linea base por pixel con el esquema de validacion
congelado de la muestra (PROTOCOLO, k = 5 por bloques de 12 km, bufer 2,6 km).

ENTRADAS
  MUESTRA_2025/etiquetas_2025.csv   id, lon, lat, clase_final, borde_final
  MUESTRA_2025/pliegues_cv.csv      bloque12 y pliegue (congelados)
  cubo s2 2025 (GEE)                12 compuestos mensuales, B2 B3 B4 B8 B11 B12 x10000
  GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL 2025   A00-A63

VARIABLES (identicas a linea_base_2021.py / representaciones_2021.py)
  seca   : mediana ene-mar por banda, 6 bandas + NDVI, NDWI, MNDWI recalculados  (9)
  humeda : mediana sep-nov                                                       (9)
  fenologia : min, max, amp, sd de NDVI, NDWI y MNDWI en los 12 meses             (12)
  alphaearth : A00-A63                                                           (64)
BRAZOS por pixel: s2_multitemporal (30), alphaearth (64), union (94). Motor: el de
MUESTRA_2025/40_ablacion_entradas.py (RF 500 arboles, semilla 20261007, OOF con bufer,
permutacion pareada por bloques, 2000 repeticiones).

SALIDAS (informe2/)
  variables_2025_puntos.csv      720 x (id, clase_final, borde_final, bloque12, pliegue, 94 variables)
  pixel_2025_resumen.csv         macro-F1 OOF por brazo, con minimo y maximo por pliegue
  pixel_2025_clases.csv          F1 por clase y brazo
  pixel_2025_pruebas.csv         contrastes pareados por bloques
  pixel_2025_oof.csv             predicciones OOF por brazo (para el analisis de bordes y de segmentos)
USO: python 01_variables_2025.py [--sin-gee]

Comentarios en el código:

- línea 45: oof, macro, permutacion_bloques, mcnemar
- línea 108: imputacion minima, declarada: mediana de la clase

## 2. Segmentación y agregación

### `02_segmentar.py`

Segmentacion del compuesto seco de 2025 con SAM (samgeo) y con SLIC (control), en la malla del cubo.

SAM. Segment Anything en modo automatico sobre el RGB del compuesto (datos/s2_2025_seca_rgb.tif),
teselado en ventanas de 1024 px (batch=True de samgeo), modelo vit_h por defecto (--modelo vit_b si la
GPU no alcanza). Cada objeto recibe un id unico; los pixeles que SAM no cubre quedan en 0 y se tratan
como "sin segmento" (en la clasificacion por segmento conservan la decision por pixel, y se cuenta cuantos
puntos de referencia caen ahi). Parametros de la generacion automatica fijados aqui y no ajustados a las
etiquetas: points_per_side 32, pred_iou_thresh 0,86, stability_score_thresh 0,92, min_mask_region_area 100
(1 ha a 10 m).

SLIC. Superpixeles de skimage sobre el mismo RGB, con n_segments igual al numero de objetos SAM dentro del
dominio (o el que se pase con --slic N), compactness 10. Es el control: si SLIC da lo mismo que SAM, el
aporte es del contexto, no del segmentador.

SALIDAS (datos/): segmentos_sam.tif, segmentos_slic.tif (int32, malla del cubo), segmentos_resumen.csv
(numero de segmentos, area mediana y cuartiles en ha, fraccion del dominio cubierta).

USO: python 02_segmentar.py [--sam] [--slic [N]] [--modelo vit_h|vit_b]

Comentarios en el código:

- línea 87: dentro de la tesela, de mayor a menor area con sobreescritura: la mascara mas pequena queda encima
- línea 88: (como samgeo), de modo que un objeto anidado no desaparece dentro del grande que lo contiene
- línea 94: fusion solo con el mismo objeto visto desde otra tesela. Se compara en la zona que las dos teselas
- línea 95: observaron: (1) de la parte de la mascara nueva ya pintada por teselas previas, mas de la mitad
- línea 96: pertenece al objeto i; y (2) de la parte del objeto i dentro de esta ventana, mas de la mitad cae en
- línea 97: la mascara nueva. Un objeto grande partido por la costura cumple las dos; un objeto anidado
- línea 98: (pequeno dentro de grande, en cualquier sentido) falla una de ellas y no se absorbe.
- línea 113: entre teselas manda la primera: solo se escriben los pixeles aun sin objeto
- línea 150: sin mascara: el SLIC enmascarado de skimage (maskSLIC) es un orden de magnitud mas lento; el vacio se
- línea 151: segmenta como fondo uniforme y se anula despues con el dominio
- línea 153: SLICO (slic_zero): compacidad adaptativa por superpixel, independiente de la escala; con compactness fija
- línea 154: y superpixeles de 1 ha el termino espacial dominaba y salia una rejilla regular (18-oct)

### `13_felzenszwalb.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): segmentador con bordes adaptativos a 0,25 y 1 ha.

SLICO produjo celdas casi regulares a todas las escalas (Figura 2 del informe), así que los brazos SLIC midieron escala
de agregación y no delimitación. Felzenszwalb y Huttenlocher (2004) construyen regiones por grafo cuyo tamaño sigue el
contraste local, con bordes que se adaptan a la imagen. Se corre por teselas de 1024 px sobre Lab del compuesto RGB de
estación seca (misma entrada que SLIC), con min_size igual al área objetivo en píxeles (25 y 100) y la escala calibrada
en una tesela de calibración para que la mediana del área de los segmentos quede cerca del objetivo. Después se clasifica
con 03 (--seg felz_025ha | felz_1ha) y se compara con píxel y con SLIC a la misma escala.

SALIDAS: datos/segmentos_felz_025ha.tif, datos/segmentos_felz_1ha.tif, felz_calibracion.csv
USO: python 13_felzenszwalb.py

Comentarios en el código:

- línea 32: píxeles de 10 m
- línea 34: la escala apenas mueve la mediana en Lab; el tamaño minimo sí (calibracion del 19-oct)

### `23_felz_embedding.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): segmentar sobre el embedding de AlphaEarth, no sobre el RGB.

Las tres primeras componentes principales de AlphaEarth 2025 (ejes calculados con los 20.000 píxeles sin etiqueta de
alphaearth_pool_2025.csv) se exportan desde Earth Engine como imagen de tres bandas de 8 bits en la malla del cubo, y sobre
ella se corre Felzenszwalb con el tamaño mínimo que dio 0,25 ha sobre el RGB (min_size 8). Los bordes siguen así el
significado temático del embedding y no el color. Después 03 clasifica por segmento (--seg felz_ae_025ha).

SALIDAS: datos/alphaearth_2025_pca3_8bit.tif, datos/segmentos_felz_ae_025ha.tif, y las salidas de 03 para felz_ae_025ha
USO: python 23_felz_embedding.py

### `03_clasificar_segmentos.py`

Clasificacion por segmento frente a por pixel, con las mismas entradas, puntos, pliegues y motor.

COMO. Para cada uno de los 720 puntos se toma el segmento que lo contiene (SAM o SLIC, datos/segmentos_*.tif),
se vectoriza ese segmento y se agregan dentro de el las 94 variables del Informe 1 (media y desviacion) desde
Earth Engine: los 12 compuestos mensuales de 2025 del cubo (de los que salen las 30 espectrales, calculadas
sobre las medias por segmento igual que 01 las calcula por pixel) y AlphaEarth 2025 (64). El clasificador
es el mismo Random Forest, con los mismos pliegues y bufer; la unidad de decision cambia porque las
variables describen el segmento y no el pixel. Un punto cuyo segmento es 0 (SAM no lo cubrio) conserva sus
variables por pixel y se cuenta.

BRAZOS: pixel (01) frente a segmento, para s2_multitemporal, alphaearth y union; dos segmentadores.
PRUEBAS (PLAN): permutacion pareada por bloques de la diferencia segmento − pixel con la misma entrada;
McNemar como cifra; F1 por clase; bordes (borde_final) frente a interior.

SALIDAS (informe2/): segmentos_puntos_<seg>.csv, segmento_2025_resumen.csv, segmento_2025_clases.csv,
segmento_2025_pruebas.csv, segmento_2025_bordes.csv, segmento_2025_oof.csv
USO: python 03_clasificar_segmentos.py [--seg sam|slic] [--sin-gee]

Comentarios en el código:

- línea 35: INFORME2_LEYENDA=5: lectura principal en cinco clases (PLAN, desviación del 2026-11-18); etiquetas, píxel y salidas en cinco_clases/
- línea 45: construir, F_S2, BRAZOS, CONTRASTES
- línea 103: heterogeneidad interna del segmento en la estacion seca
- línea 121: tabla por punto con variables de segmento; sin segmento -> variables de pixel y sd 0
- línea 135: contexto como rasgo (auditoría, punto 1): el pixel conserva sus 94 variables y anade las de su segmento
- línea 139: brazos por segmento (variables del segmento) y brazo pixel + segmento

## 3. Familia de contrastes, mapas, voto y delimitación

### `05_pruebas_holm.py`

Reúne los contrastes segmento − píxel de todos los segmentadores, marca el contraste primario declarado en el
PLAN (SLIC de 1 ha frente a píxel, entrada unión) y aplica Holm sobre la familia completa de contrastes.

ENTRADAS: segmento_2025_pruebas_<seg>.csv y segmento_2025_resumen_<seg>.csv (de 03), pixel_2025_resumen.csv (de 01).
SALIDAS: resumen_segmento_vs_pixel.csv (tabla maestra) y resumen_segmento_vs_pixel.md.
USO: python 05_pruebas_holm.py

Comentarios en el código:

- línea 16: INFORME2_LEYENDA=5: lectura principal en cinco clases (PLAN, desviación del 2026-11-18); entradas y salidas en cinco_clases/
- línea 19: SLIC de 1 ha, entrada union
- línea 40: brazo de voto por mayoria (06), si existe: entra a la misma familia

### `06_mapas.py`

Mapas de 2025 por pixel y por segmento (voto por mayoria) y medida de delimitacion (auditoria, puntos 1 y 3).

A. Mapas por pixel en Earth Engine. Entrada union (30 espectrales + 64 AlphaEarth de 2025) calculada sobre el
   AOI con las mismas formulas de 01; Random Forest de 500 arboles (smileRandomForest, semilla 20261007) con
   las variables de los 720 puntos tomadas de variables_2025_puntos.csv. Se exportan seis mapas uint8
   (clases 1 a 6 en orden alfabetico): uno por pliegue k, entrenado sin el pliegue k ni los puntos a menos de
   2,6 km de el (identico al OOF de 01), y uno con los 720 puntos para la delimitacion.
B. Voto por mayoria. Para cada raster de segmentos, la clase de cada segmento es la moda de los pixeles del mapa
   dentro de el. Brazo "voto OOF": a cada punto se le asigna la moda de su segmento en el mapa del pliegue al
   que pertenece (ningun punto ve un modelo entrenado con el). Se evalua con el motor de 01 (macro-F1, F1 por
   clase, permutacion por bloques frente al pixel, bordes).
C. Delimitacion del manglar (intacto + degradado) frente a Global Mangrove Watch v3 2020: Jaccard y distancia
   media de los pixeles de borde de cada mapa al borde de GMW (y a la inversa), para el mapa por pixel y los de
   voto. GMW es la unica capa de manglar independiente disponible en el proyecto; la de INVEMAR 1:25.000 no se
   encontro como archivo.

SALIDAS (datos/ y informe2/): mapa_pixel_2025_k<k>.tif, mapa_pixel_2025.tif, mapa_voto_<seg>.tif,
voto_2025_resumen.csv, voto_2025_pruebas.csv, voto_2025_bordes.csv, delimitacion_2025.csv
USO: python 06_mapas.py [--mapas] [--voto] [--delimitacion]   (sin argumentos: todo)

Comentarios en el código:

- línea 25: PostGIS deja un proj.db viejo en PROJ_DATA; rasterio necesita el suyo, fijado antes de importarlo (spec, reproducibilidad)
- línea 46: codigos del manglar delimitado (intacto + degradado)
- línea 48: INFORME2_LEYENDA=5: lectura principal en cinco clases (PLAN, desviacion del 2026-11-18). Etiquetas v1.1 con humedal y
- línea 49: degradado unidos en "abierto"; mapas en datos/cinco_clases/; el manglar delimitado es solo el intacto; tablas en cinco_clases/
- línea 57: ------------------------------------------------------------------ A. mapas por pixel
- línea 117: ------------------------------------------------------------------ B. voto por mayoria
- línea 154: sin segmento: decision por pixel del mismo mapa
- línea 156: mapa de voto con el modelo completo, para la delimitacion
- línea 174: ------------------------------------------------------------------ C. delimitacion frente a GMW 2020
- línea 175: corredor de evaluacion alrededor de la union de referencias
- línea 195: Corredor de evaluacion (regla anadida el 2026-10-19, ver PLAN): 1 km alrededor de la union INVEMAR + GMW, el mismo
- línea 196: margen con que la propuesta define el AOI. Fuera del corredor las referencias no tienen cobertura (INVEMAR no
- línea 197: cartografia la orilla oriental ni el sur), asi que el manglar del mapa alli se reporta aparte como sobreestimacion.

### `04_transferencia.py`

Transferencia temporal 2021 → 2025 por pixel: entrenar con las 600 etiquetas debiles de WorldCover 2021
(Informe 1) y evaluar sobre la muestra propia de 2025, con las mismas tres entradas.

CLASES. El Informe 1 tiene cuatro (manglar, agua, humedal_herbaceo, otro); la muestra 2025 tiene seis. Para
evaluar se agrupa la referencia 2025 a las cuatro de 2021: manglar_intacto y manglar_degradado → manglar;
agua, humedal_herbaceo y otro iguales. vegetacion_flotante no tiene clase en 2021 (en WorldCover es agua o
humedal) y se EXCLUYE de la evaluacion; se reporta aparte que clase le asigna el modelo de 2021.

COMPARACION. Para cada entrada: (a) modelo 2021 → 2025 (transferencia, sin reentrenar); (b) modelo 2025 con
validacion cruzada congelada, con las predicciones OOF de 01 agrupadas a cuatro clases (lo que se obtiene
entrenando en el mismo anio); la diferencia (a) − (b) es la degradacion por transferencia, que Ball et al.
(2026) situan entre 9 y 14 %.

SALIDAS: transferencia_2021_2025_resumen.csv, transferencia_2021_2025_clases.csv, transferencia_2021_2025_flotante.csv
USO: python 04_transferencia.py

Comentarios en el código:

- línea 43: prefijo de 2021 → el de 2025
- línea 50: las reflectancias de 2021 estan en 0-1 y las de 2025 en x10000 (asset del cubo): se igualan; los indices y la fenologia ya son adimensionales
- línea 59: predecir flotante en un punto no flotante cuenta como error

## 4. Leyenda de cinco clases

### `32_pixel_cinco_clases.py`

Lectura principal en cinco clases (desviación del 2026-11-18 en PLAN_informe2.md): línea base por píxel.
Etiquetas v1.1 (v11_respaldo/variables_2025_puntos.csv) con humedal herbáceo y manglar degradado unidos en "abierto".
Mismo motor que 01 y 30 (40_ablacion_entradas.py): Random Forest, pliegues de 12 km, búfer de 2.600 m, semilla.
SALIDAS (cinco_clases/): variables_2025_puntos.csv (v1.1 con la clase unida), pixel_2025_oof.csv, pixel_2025_resumen.csv,
pixel_2025_clases.csv, pixel_2025_pruebas.csv, con los mismos nombres de columnas que las de seis clases.
USO: python -X utf8 32_pixel_cinco_clases.py

### `30_cinco_clases.py`

Lectura de cinco clases del Informe 2 (análisis posterior declarado, 2026-10-30): humedal herbáceo y manglar degradado unidos.
Dos formas: (a) colapsar las predicciones de seis clases ya hechas; (b) reentrenar el Random Forest en cinco clases.
Mismas variables, pliegues y búfer de la Tabla 1, etiquetas v1.1 (principal) y v1.3 (sensibilidad). Contrastes por permutación
pareada por bloques.
SALIDAS: cinco_clases_2025_resumen.csv, cinco_clases_2025_pruebas.csv
USO: python -X utf8 30_cinco_clases.py

## 5. Exploratorios

### `08_deeplab.py`

Exploratorio DeepLabV3+ con etiquetas débiles (decisión de Lina, 2026-10-19; plantilla de geoai, Wu 2026).

Pregunta: ¿una red de segmentación semántica entrenada con el mapa por píxel como etiqueta débil (sin ver los
puntos) alcanza o supera al píxel en los 720 puntos? Para que la comparación sea OOF se entrenan cinco redes, una por
pliegue k, con el mapa mapa_pixel_2025_k<k>.tif (RF entrenado sin los puntos del pliegue k) como etiqueta, y cada red se
evalúa solo en los puntos del pliegue k. Mismo esquema de contraste que 03/06: permutación pareada por bloques de 12 km
y McNemar frente al píxel con entrada unión (pixel_2025_oof.csv).

Imagen: compuesto seco 2025 (B4, B3, B2, B8, uint16 reflectancia x10000) reescalado a uint8 (0-3000 -> 0-255) porque
geoai divide por 255. Teselas 256 px sin solape, etiqueta 0 = sin dato (clase extra, no se evalúa).

SALIDAS: datos/deeplab/mapa_deeplab_k<k>.tif, deeplab_2025_resumen.csv, deeplab_2025_pruebas.csv, deeplab_2025_clases.csv
USO: python 08_deeplab.py [--epocas 15]

Comentarios en el código:

- línea 35: pesos de clase inversos a la frecuencia en la etiqueta débil (sensibilidad IDL cap. 5)

### `09_deeplab_corregido.py`

Exploratorio DeepLabV3+ con etiquetas débiles CORREGIDAS por los puntos propios (decisión de Lina, 2026-10-19).

Igual que 08_deeplab.py, pero la etiqueta de cada pliegue k es el mapa RF del pliegue (mapa_pixel_2025_k<k>.tif) con el
segmento SLIC de 0,25 ha de cada punto de ENTRENAMIENTO (pliegue != k y a más de 2,6 km de los puntos de prueba, mismo
búfer que la CV congelada) pintado con la clase real del punto. Los puntos de prueba nunca se pintan. Pregunta: ¿720
parches limpios bastan para que la red corrija al maestro?

SALIDAS: datos/deeplab/etiqueta_corr_k<k>.tif, mapa_deeplab_kc<k>.tif, deeplab_corr_2025_{resumen,pruebas,oof}.csv
USO: python 09_deeplab_corregido.py [--epocas 15]

Comentarios en el código:

- línea 57: sin segmento: ventana 3x3

### `10_propagacion_alphaearth.py`

Exploratorio: propagación de etiquetas sobre el embedding AlphaEarth 2025 (semisupervisado), decisión de Lina 2026-10-19.

Pregunta: ¿el embedding fundacional, sin Random Forest, separa las clases cuando las 720 etiquetas se propagan a un
conjunto de píxeles sin etiqueta? Dos brazos, mismo esquema OOF que la CV congelada (k = 5 bloques de 12 km, búfer de
2,6 km, contraste de permutación por bloques y McNemar frente al píxel con entrada unión):
  - knn_alphaearth: k vecinos (k = 10) solo con los puntos etiquetados de entrenamiento (control sin propagación).
  - propagacion_alphaearth: LabelSpreading (kernel knn, 10 vecinos, alpha 0,2) con los puntos de entrenamiento como
    etiquetados y un conjunto de 20.000 píxeles del AOI muestreados en Earth Engine más los puntos de prueba como no
    etiquetados.
El conjunto sin etiqueta se descarga una vez (alphaearth_pool_2025.csv, 4 lotes de 5.000 con semillas fijas).

SALIDAS: alphaearth_pool_2025.csv, propagacion_2025_{resumen,pruebas,oof}.csv
USO: python 10_propagacion_alphaearth.py

### `07_tessera_2025.py`

TESSERA 2025 en los 720 puntos de la muestra (cuarta entrada del Informe 2, punto 5 de la auditoria).

Usa geotessera (sample_embeddings_at_points, 128 dimensiones, teselas de 0,1 grado a 10 m, descarga
automatica de las que falten). Si alguna tesela de 2025 no existe, los puntos que caen en ella quedan sin
valor y se reporta la cobertura: la entrada entra al informe solo si cubre los 720 puntos (si no, se
declara, como se hizo con 2021 en el Informe 1, donde cubria 305 de 600).

SALIDA: tessera_2025_puntos.csv (id, T000..T127) y tessera_2025_cobertura.txt
USO: python 07_tessera_2025.py

## 6. Experimentos complementarios

### `12_filtro_mayoria.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): filtro de mayoría de 5 x 5 píxeles sobre el mapa por píxel.

Pregunta: el aporte de SLIC 0,25 ha en los bordes (+0,05) ¿se obtiene con un filtro de mayoría de 5 x 5 (0,25 ha) sin
segmentador? Se filtra cada mapa por pliegue (mapa_pixel_2025_k<k>.tif, modelo sin los puntos del pliegue) y se evalúa en
los puntos del pliegue: OOF, bordes e interior, permutación por bloques y McNemar frente al píxel unión. El mapa completo
filtrado se compara contra INVEMAR y GMW en el corredor de 1 km (misma regla que 06).

SALIDAS: datos/mapa_pixel_2025_filtro5.tif, datos/mapa_pixel_2025_k<k>_filtro5.tif, filtro5_2025_{resumen,pruebas,bordes,oof}.csv,
         filtro5_2025_delimitacion.csv
USO: python 12_filtro_mayoria.py [--ventana 5]

Comentarios en el código:

- línea 93: delimitacion del mapa completo filtrado, misma regla del corredor de 06

### `14_sam_puntos.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): SAM con los puntos de referencia como indicaciones (one-shot,
Osco et al. 2023), evaluado fuera de pliegue con el esquema congelado.

Para cada uno de los 720 puntos se corre SamPredictor (ViT-H) sobre una ventana de 512 px del compuesto RGB de estación
seca centrada en el punto, con el punto como indicación positiva, y se guardan dos máscaras: la de mayor puntaje de SAM
("mejor") y la más pequeña de las tres ("menor"). Después, por pliegue k (entrenamiento = pliegue != k y a más de 2,6 km
de la prueba):
  - pintura_mejor / pintura_menor: las máscaras de los puntos de ENTRENAMIENTO se pintan con su clase, de mayor a menor
    área (la pequeña queda encima); el punto de prueba toma la clase pintada en su píxel. Sin pintura: decisión por
    píxel (OOF unión), y se reporta la cobertura.
  - objeto_propio: la máscara "mejor" del punto de PRUEBA (solo usa su posición, no su etiqueta) toma la clase
    mayoritaria de los puntos de entrenamiento que caen dentro; sin ninguno, decisión por píxel.
Contraste frente al píxel unión: permutación por bloques y McNemar, como en 03.

SALIDAS: datos/sam_puntos_mascaras.npz, sam_puntos_2025_{resumen,pruebas,oof,cobertura}.csv
Hallazgo del 19-oct: con ventana de 512 px (alcance 2,56 km) y búfer de 2,6 km ninguna máscara de entrenamiento puede
llegar a un punto de prueba (cobertura 4 %), así que la prueba se corre con ventana de 1024 px y, como sensibilidad
declarada en el protocolo, con búfer 0.

USO: python 14_sam_puntos.py [--ventana 1024] [--bufer 2600|0]

Comentarios en el código:

- línea 101: grandes primero, pequeñas encima
- línea 106: objeto propio: máscara del punto de prueba, clase mayoritaria de los puntos de entrenamiento dentro

### `15_cambio_objeto.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): cambio 2021 → 2025 por píxel frente a por objeto.

Un mismo clasificador (RF de 500 árboles en Earth Engine, entrenado con las 600 etiquetas débiles de WorldCover 2021 y
las 94 variables de 2021, cuatro clases: agua, humedal herbáceo, manglar, otro) se aplica a la pila de 2021 y a la de
2025 del cubo, de modo que la diferencia entre fechas no mezcla modelos. El cambio por píxel es el desacuerdo píxel a
píxel; el cambio por objeto usa los segmentos de Felzenszwalb de 1 ha de 2025 y la clase mayoritaria de cada objeto en
cada fecha. Se comparan: área cambiada, fragmentación del cambio (componentes conexas de 4 píxeles o menos, el ruido de
"sal y pimienta") y, en los 591 puntos de 2025 que no son vegetación flotante, el acuerdo con un cambio de referencia
débil: etiqueta WorldCover 2021 en el punto frente a la etiqueta propia de 2025 agrupada a cuatro clases.

SALIDAS: datos/mapa_2021_modelo2021.tif, datos/mapa_2025_modelo2021.tif, cambio_2025_{resumen,transiciones,puntos}.csv
USO: python 15_cambio_objeto.py           (etiquetas clase_final, v1.3; salidas en informe2/)
     python 15_cambio_objeto.py --v11     (etiquetas clase_final_v11; salidas cambio_2025_*.csv en informe2/v11_respaldo/)

Comentarios en el código:

- línea 39: resto de WorldCover → otro
- línea 73: reflectancias de 2021 en 0-1 → unidades del cubo (x10000), como la pila
- línea 101: WorldCover 2021 en los 720 puntos (referencia débil de 2021)
- línea 146: puntos: referencia debil de cambio
- línea 155: cada unidad con sus propias clases

### `16_texto_langsam.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): segmentación por texto, cero ejemplos, con LangSAM
(Grounding DINO 'tiny' de transformers para las cajas y SAM ViT-H para las máscaras; equivalente a LangSAM de samgeo, Wu y Osco 2023). Indicación "mangrove" sobre teselas de 1024 px del compuesto
RGB de estación seca 2025. No usa etiquetas, así que se evalúa en los 720 puntos sin pliegues: F1 de manglar (intacto +
degradado) frente a no manglar, y delimitación contra INVEMAR y GMW en el corredor de 1 km como los demás mapas.
La referencia del píxel es su predicción fuera de pliegue (brazo unión de pixel_2025_oof.csv, ruta en CGSM_PIXEL_OOF): el mapa
final por píxel se entrenó con estos mismos puntos y daba F1 = 1,0 por construcción (corregido el 2026-12-08). Sin la variable
lee pixel_2025_oof.csv junto al script; las cifras del Informe 2 usan el de las etiquetas v1.1 (informe2/v11_respaldo/).

SALIDAS: datos/mapa_texto_mangrove.tif (1 = manglar según el texto), texto_2025_resumen_<indicación>.csv, junto al script
USO: python 16_texto_langsam.py [--prompt mangrove] [--umbral 0.24]

Comentarios en el código:

- línea 40: samgeo.text_sam (groundingdino-py) no carga con transformers 5.x (BertModel sin get_extended_attention_mask, 19-oct);
- línea 41: se usa Grounding DINO de transformers para las cajas por texto y SamPredictor para las máscaras de cada caja.
- línea 97: etiquetas y prediccion del pixel salen del mismo archivo OOF, para que la version de etiquetas sea la de la corrida

### `17_serie_temporal.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): modelo temporal sobre la serie mensual de 2025.

El Random Forest del píxel resume la serie mensual en 30 variables (medianas de dos estaciones y 12 descriptores
fenológicos). Aquí la serie entra entera: 12 meses x 9 canales (B2, B3, B4, B8, B11, B12, NDVI, NDWI, MNDWI) más un
canal de máscara de mes sin dato (relleno con la mediana del punto). Dos brazos con la misma CV congelada (k = 5 por
bloques de 12 km, búfer 2,6 km) y contraste de permutación por bloques frente al píxel espectral (0,580) y al píxel
unión (0,591):
  - serie_cruda_rf: Random Forest sobre los 120 valores de la serie (control: ¿importa el modelo o la información?).
  - serie_cnn1d: red convolucional 1D (2 capas, 32 y 64 filtros, núcleo 3, agrupación global, capa densa), entropía
    cruzada ponderada por la inversa de la frecuencia, Adam 1e-3, 150 épocas, estandarización por canal con las
    estadísticas del entrenamiento del pliegue, semilla 20261007.

SALIDAS: serie_mensual_2025_puntos.csv (caché de GEE), serie_2025_{resumen,pruebas,oof}.csv
USO: python 17_serie_temporal.py [--epocas 150]

Comentarios en el código:

- línea 98: brazo 1: RF sobre la serie cruda (120 valores)

### `18_ecostress_entrada.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): temperatura de superficie nocturna de ECOSTRESS como entrada.

Para cada uno de los 720 puntos se toma, de NASA/ECOSTRESS/L2T_LSTE/V2 en Earth Engine (misma limpieza que el ejercicio
del curso: nube 0, QC bits 0-1 <= 1, 270 < LST < 340 K), la mediana mensual de 2025 de la temperatura de superficie
nocturna (hora local fuera de 06-18) y diurna, a 70 m. Variables: 12 medianas nocturnas, 12 diurnas, y por régimen la
mediana, el mínimo, el máximo, la amplitud y la desviación anual, más el número de meses con dato. Los meses sin dato se
rellenan con la mediana anual del punto y, si el punto no tiene ningún mes, con la mediana de su clase (declarado).
Brazos con la CV congelada: lst sola, espectral + lst, unión + lst; contraste de permutación frente al mismo brazo sin lst.

SALIDAS: ecostress_2025_puntos.csv (caché), ecostress_2025_{resumen,pruebas,oof}.csv
USO: python 18_ecostress_entrada.py

### `19a_compuestos_trimestrales.py`

Cuatro compuestos trimestrales de 2025 del cubo (B2, B3, B4, B8, B11, B12, uint16 x10000), en la malla exacta del cubo,
como entrada multitemporal de Prithvi-EO 2.0 (num_frames 4). Misma receta de exportación que 06_mapas.py (rectángulo
exacto contraído 1 m, WKT1_GDAL de 9377, máscara del AOI con imagen constante).

SALIDA: datos/s2_2025_q1.tif ... s2_2025_q4.tif
USO: python 19a_compuestos_trimestrales.py

### `19_prithvi.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): representaciones de Prithvi-EO 2.0 (300M) como entrada.

Prithvi-EO 2.0 (IBM y NASA, ViT-L preentrenado como autocodificador enmascarado sobre HLS) se usa como extractor de
rasgos congelado, en el mismo papel que AlphaEarth en el Informe 1: para cada uno de los 720 puntos se toma una ventana
de 224 x 224 píxeles del cubo con las seis bandas que el modelo espera (B2, B3, B4, B8, B11, B12, en el orden B02 B03 B04
B05 B06 B07 de HLS) y cuatro instantes temporales (compuestos trimestrales de 2025), normalizadas con la media y la
desviación del modelo, y se extraen dos representaciones del codificador sin enmascarar:
  - prithvi_centro: media sobre los cuatro instantes del token del parche central (16 x 16 m) donde cae el punto (1.024).
  - prithvi_contexto: media de todos los tokens de parche de la ventana (1.024), el contexto de 2,2 km.
Brazos con la CV congelada (RF 500 árboles, k = 5 bloques de 12 km, búfer 2,6 km): prithvi_centro, prithvi_contexto,
s2_mas_prithvi_centro, y contraste de permutación frente a alphaearth (0,595) y píxel unión (0,591). Desviación declarada:
la banda B8 (NIR ancho de Sentinel-2) ocupa el lugar de B05 (NIR estrecho de HLS), y el modelo no recibe coordenadas.

SALIDAS: prithvi_2025_puntos.npz (embeddings), prithvi_2025_{resumen,pruebas,oof}.csv
USO: python 19_prithvi.py

Comentarios en el código:

- línea 75: índice del parche central dentro de un instante
- línea 82: (6, W, W) x10000
- línea 87: (1 + T*196, 1024)
- línea 89: desplazamiento del punto dentro de la ventana cuando la ventana se recortó al borde

### `68_prithvi_v11_reproduccion.py`

Reproducción de la extensión Prithvi (19_prithvi.py) con las etiquetas v1.1, 2026-11-14.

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

Comentarios en el código:

- línea 43: misma main(), otra carpeta de trabajo
- línea 46: criterio 3: comparar con el respaldo v1.1
- línea 57: criterio 4: contraprueba de etiquetas

### `21_contexto_multiescala.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): contexto multiescala como rasgo.

Hasta ahora cada escala de contexto entró sola (píxel + medias de su segmento a una escala). Aquí el píxel recibe a la vez
las medias de sus celdas de 0,25, 1 y 4 ha (SLIC) o de sus objetos de Felzenszwalb de 0,25 y 1 ha más la celda SLIC de 4
ha, reutilizando las tablas por segmento ya agregadas en Earth Engine por 03 (segmentos_puntos_<seg>.csv). Misma CV
congelada, contraste de permutación frente al píxel unión (0,591), bordes e interior.

SALIDAS: multiescala_2025_{resumen,pruebas,bordes,oof}.csv
USO: python 21_contexto_multiescala.py

Comentarios en el código:

- línea 51: sin segmento o sin agregacion: la variable del pixel

### `22_suavizado_prob.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): suavizado de probabilidades dentro del objeto en vez de voto duro.

El voto por mayoría (06) pierde la información de las probabilidades. Aquí, para cada pliegue k, el Random Forest de Earth
Engine (mismos puntos de entrenamiento y variables que 06, salida MULTIPROBABILITY) produce las seis probabilidades por
píxel, y para cada punto de prueba se promedian dentro de su objeto (polígono del segmento, como en 03) y se decide por el
máximo. Segmentadores: Felzenszwalb 0,25 ha y SLIC 0,25 ha. Contraste frente al píxel unión (OOF sklearn) y bordes.

SALIDAS: suavizado_prob_<seg>_puntos.csv (probabilidades medias por punto y pliegue), suavizado_2025_{resumen,pruebas,bordes,oof}.csv
USO: python 22_suavizado_prob.py

## 7. Ampliación de la muestra (820 puntos)

### `muestra_2025/50_puntos_dirigidos_2026-10.py`

Puntos dirigidos de 2025 (decisión de Lina, 2026-10-19) para cubrir el hueco medido en el Informe 2: la muestra tiene 44
puntos de "otro" y ninguno en las manchas del sur donde el mapa por píxel pone manglar a más de 1 km de INVEMAR y GMW, y 73
de humedal herbáceo, la clase peor separada.

Dos estratos, sorteados con semilla fija, fuera de la reserva de validación, a 200 m o más entre sí y de los 720 puntos:
  - otro_fuera_corredor (60): píxeles donde el mapa 2025 dice manglar (intacto o degradado) a más de 1 km de la unión
    INVEMAR + GMW; es donde el mapa sobreestima y la muestra no mira.
  - humedal_mapa (40): píxeles donde el mapa 2025 dice humedal herbáceo, en cualquier parte del dominio.
El estrato y la clase del mapa NO se muestran en la herramienta de etiquetado (ciego). La etiqueta real la pone Lina con el
criterio v1. Los puntos entran con etapa "dirigida_2026-10" y no se mezclan con los 720 de los informes salvo como segunda
ronda declarada.

SALIDAS: puntos_dirigidos_2026-10.csv (id desde 721, lon, lat, estrato, clase_mapa, etapa), etiquetar_dirigidos_gee.js
USO: python 50_puntos_dirigidos_2026-10.py

Comentarios en el código:

- línea 71: herramienta de etiquetado en el Code Editor (ciega: solo id y posicion)

### `muestra_2025/51_puntos_humedal_2026-10.py`

Tercera ronda dirigida (decisión de Lina, 2026-10-19): 60 puntos más en la frontera humedal / manglar degradado.

La curva de aprendizaje sobre los 820 mostró que el F1 de humedal sube unos 7 puntos por cada 20 ejemplos y aún no llega a
meseta, pero que lo que se mueve es la frontera con degradado. Por eso el estrato no es "donde el mapa dice humedal" (ya
usado en la ronda 2) sino donde el mapa de 820 dice manglar degradado a 300 m o menos de un píxel que dice humedal: la
zona de confusión. Sorteo con semilla fija, fuera de la reserva de validación, a 200 m o más entre sí y de los 820 puntos.
El estrato y la clase del mapa NO se muestran en la herramienta de etiquetado (ciego). Criterio v1.1: troncos o estructura
leñosa en Google de alta resolución = degradado; vegetación lisa y continua = humedal.

SALIDAS: puntos_humedal_2026-10.csv (id desde 821, lon, lat, estrato, clase_mapa, etapa), etiquetar_humedal_gee.js
USO: python 51_puntos_humedal_2026-10.py

Comentarios en el código:

- línea 31: mapa entrenado con 820

### `segunda_ronda/01_variables_2025.py`

Variables por punto para el Informe 2: las mismas entradas del Informe 1, pero de 2025 y sobre la
muestra de referencia propia de 720 puntos, mas la linea base por pixel con el esquema de validacion
congelado de la muestra (PROTOCOLO, k = 5 por bloques de 12 km, bufer 2,6 km).

ENTRADAS
  MUESTRA_2025/etiquetas_2025.csv   id, lon, lat, clase_final, borde_final
  MUESTRA_2025/pliegues_cv.csv      bloque12 y pliegue (congelados)
  cubo s2 2025 (GEE)                12 compuestos mensuales, B2 B3 B4 B8 B11 B12 x10000
  GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL 2025   A00-A63

VARIABLES (identicas a linea_base_2021.py / representaciones_2021.py)
  seca   : mediana ene-mar por banda, 6 bandas + NDVI, NDWI, MNDWI recalculados  (9)
  humeda : mediana sep-nov                                                       (9)
  fenologia : min, max, amp, sd de NDVI, NDWI y MNDWI en los 12 meses             (12)
  alphaearth : A00-A63                                                           (64)
BRAZOS por pixel: s2_multitemporal (30), alphaearth (64), union (94). Motor: el de
MUESTRA_2025/40_ablacion_entradas.py (RF 500 arboles, semilla 20261007, OOF con bufer,
permutacion pareada por bloques, 2000 repeticiones).

SALIDAS (informe2/)
  variables_2025_puntos.csv      720 x (id, clase_final, borde_final, bloque12, pliegue, 94 variables)
  pixel_2025_resumen.csv         macro-F1 OOF por brazo, con minimo y maximo por pliegue
  pixel_2025_clases.csv          F1 por clase y brazo
  pixel_2025_pruebas.csv         contrastes pareados por bloques
  pixel_2025_oof.csv             predicciones OOF por brazo (para el analisis de bordes y de segmentos)
USO: python 01_variables_2025.py [--sin-gee]

Comentarios en el código:

- línea 45: oof, macro, permutacion_bloques, mcnemar
- línea 108: imputacion minima, declarada: mediana de la clase

### `segunda_ronda/03_clasificar_segmentos.py`

Clasificacion por segmento frente a por pixel, con las mismas entradas, puntos, pliegues y motor.

COMO. Para cada uno de los 720 puntos se toma el segmento que lo contiene (SAM o SLIC, datos/segmentos_*.tif),
se vectoriza ese segmento y se agregan dentro de el las 94 variables del Informe 1 (media y desviacion) desde
Earth Engine: los 12 compuestos mensuales de 2025 del cubo (de los que salen las 30 espectrales, calculadas
sobre las medias por segmento igual que 01 las calcula por pixel) y AlphaEarth 2025 (64). El clasificador
es el mismo Random Forest, con los mismos pliegues y bufer; la unidad de decision cambia porque las
variables describen el segmento y no el pixel. Un punto cuyo segmento es 0 (SAM no lo cubrio) conserva sus
variables por pixel y se cuenta.

BRAZOS: pixel (01) frente a segmento, para s2_multitemporal, alphaearth y union; dos segmentadores.
PRUEBAS (PLAN): permutacion pareada por bloques de la diferencia segmento − pixel con la misma entrada;
McNemar como cifra; F1 por clase; bordes (borde_final) frente a interior.

SALIDAS (informe2/): segmentos_puntos_<seg>.csv, segmento_2025_resumen.csv, segmento_2025_clases.csv,
segmento_2025_pruebas.csv, segmento_2025_bordes.csv, segmento_2025_oof.csv
USO: python 03_clasificar_segmentos.py [--seg sam|slic] [--sin-gee]

Comentarios en el código:

- línea 43: construir, F_S2, BRAZOS, CONTRASTES
- línea 101: heterogeneidad interna del segmento en la estacion seca
- línea 119: tabla por punto con variables de segmento; sin segmento -> variables de pixel y sd 0
- línea 132: contexto como rasgo (auditoría, punto 1): el pixel conserva sus 94 variables y anade las de su segmento
- línea 136: brazos por segmento (variables del segmento) y brazo pixel + segmento

### `segunda_ronda/05_pruebas_holm.py`

Reúne los contrastes segmento − píxel de todos los segmentadores, marca el contraste primario declarado en el
PLAN (SLIC de 1 ha frente a píxel, entrada unión) y aplica Holm sobre la familia completa de contrastes.

ENTRADAS: segmento_2025_pruebas_<seg>.csv y segmento_2025_resumen_<seg>.csv (de 03), pixel_2025_resumen.csv (de 01).
SALIDAS: resumen_segmento_vs_pixel.csv (tabla maestra) y resumen_segmento_vs_pixel.md.
USO: python 05_pruebas_holm.py

Comentarios en el código:

- línea 16: SLIC de 1 ha, entrada union
- línea 37: brazo de voto por mayoria (06), si existe: entra a la misma familia

### `segunda_ronda/06_mapas.py`

Mapas de 2025 por pixel y por segmento (voto por mayoria) y medida de delimitacion (auditoria, puntos 1 y 3).

A. Mapas por pixel en Earth Engine. Entrada union (30 espectrales + 64 AlphaEarth de 2025) calculada sobre el
   AOI con las mismas formulas de 01; Random Forest de 500 arboles (smileRandomForest, semilla 20261007) con
   las variables de los 720 puntos tomadas de variables_2025_puntos.csv. Se exportan seis mapas uint8
   (clases 1 a 6 en orden alfabetico): uno por pliegue k, entrenado sin el pliegue k ni los puntos a menos de
   2,6 km de el (identico al OOF de 01), y uno con los 720 puntos para la delimitacion.
B. Voto por mayoria. Para cada raster de segmentos, la clase de cada segmento es la moda de los pixeles del mapa
   dentro de el. Brazo "voto OOF": a cada punto se le asigna la moda de su segmento en el mapa del pliegue al
   que pertenece (ningun punto ve un modelo entrenado con el). Se evalua con el motor de 01 (macro-F1, F1 por
   clase, permutacion por bloques frente al pixel, bordes).
C. Delimitacion del manglar (intacto + degradado) frente a Global Mangrove Watch v3 2020: Jaccard y distancia
   media de los pixeles de borde de cada mapa al borde de GMW (y a la inversa), para el mapa por pixel y los de
   voto. GMW es la unica capa de manglar independiente disponible en el proyecto; la de INVEMAR 1:25.000 no se
   encontro como archivo.

SALIDAS (datos/ y informe2/): mapa_pixel_2025_k<k>.tif, mapa_pixel_2025.tif, mapa_voto_<seg>.tif,
voto_2025_resumen.csv, voto_2025_pruebas.csv, voto_2025_bordes.csv, delimitacion_2025.csv
USO: python 06_mapas.py [--mapas] [--voto] [--delimitacion]   (sin argumentos: todo)

Comentarios en el código:

- línea 25: PostGIS deja un proj.db viejo en PROJ_DATA; rasterio necesita el suyo, fijado antes de importarlo (spec, reproducibilidad)
- línea 48: ------------------------------------------------------------------ A. mapas por pixel
- línea 107: ------------------------------------------------------------------ B. voto por mayoria
- línea 143: sin segmento: decision por pixel del mismo mapa
- línea 145: mapa de voto con el modelo completo, para la delimitacion
- línea 163: ------------------------------------------------------------------ C. delimitacion frente a GMW 2020
- línea 164: corredor de evaluacion alrededor de la union de referencias
- línea 184: Corredor de evaluacion (regla anadida el 2026-10-19, ver PLAN): 1 km alrededor de la union INVEMAR + GMW, el mismo
- línea 185: margen con que la propuesta define el AOI. Fuera del corredor las referencias no tienen cobertura (INVEMAR no
- línea 186: cartografia la orilla oriental ni el sur), asi que el manglar del mapa alli se reporta aparte como sobreestimacion.

### `segunda_ronda/12_filtro_mayoria.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): filtro de mayoría de 5 x 5 píxeles sobre el mapa por píxel.

Pregunta: el aporte de SLIC 0,25 ha en los bordes (+0,05) ¿se obtiene con un filtro de mayoría de 5 x 5 (0,25 ha) sin
segmentador? Se filtra cada mapa por pliegue (mapa_pixel_2025_k<k>.tif, modelo sin los puntos del pliegue) y se evalúa en
los puntos del pliegue: OOF, bordes e interior, permutación por bloques y McNemar frente al píxel unión. El mapa completo
filtrado se compara contra INVEMAR y GMW en el corredor de 1 km (misma regla que 06).

SALIDAS: datos/mapa_pixel_2025_filtro5.tif, datos/mapa_pixel_2025_k<k>_filtro5.tif, filtro5_2025_{resumen,pruebas,bordes,oof}.csv,
         filtro5_2025_delimitacion.csv
USO: python 12_filtro_mayoria.py [--ventana 5]

Comentarios en el código:

- línea 93: delimitacion del mapa completo filtrado, misma regla del corredor de 06

### `segunda_ronda/21_contexto_multiescala.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): contexto multiescala como rasgo.

Hasta ahora cada escala de contexto entró sola (píxel + medias de su segmento a una escala). Aquí el píxel recibe a la vez
las medias de sus celdas de 0,25, 1 y 4 ha (SLIC) o de sus objetos de Felzenszwalb de 0,25 y 1 ha más la celda SLIC de 4
ha, reutilizando las tablas por segmento ya agregadas en Earth Engine por 03 (segmentos_puntos_<seg>.csv). Misma CV
congelada, contraste de permutación frente al píxel unión (0,591), bordes e interior.

SALIDAS: multiescala_2025_{resumen,pruebas,bordes,oof}.csv
USO: python 21_contexto_multiescala.py

Comentarios en el código:

- línea 51: sin segmento o sin agregacion: la variable del pixel

### `segunda_ronda/24_s1_entrada.py`

Extensión del Informe 2 (decisión de Lina, 2026-10-19): Sentinel-1 como entrada, por píxel y como media por objeto.

Humedal herbáceo inundado y manglar degradado comparten espacio espectral a 10 m (curva de aprendizaje: cada 20 puntos de
humedal suben su F1 y bajan el de degradado). La retrodispersión en banda C distingue vegetación herbácea sobre agua de
dosel leñoso abierto (doble rebote bajo dosel inundado), que la óptica no ve. Del cubo S1 (12 meses de 2025, VV y VH en dB,
10 m) se derivan 14 variables por punto: medianas de época seca (ene-mar) y húmeda (sep-nov) de VV, VH y VH−VV, y mínimo,
máximo, amplitud y desviación anual de VV y VH. Las mismas 14 se calculan con las medias mensuales dentro del objeto de
0,25 ha (SLIC y Felzenszwalb) de cada punto, con los polígonos de 03.

Brazos (misma CV congelada, muestra de 820; contraste frente al píxel unión y frente a píxel + contexto SLIC 0,25 ha):
  s1_solo, s2_mas_alphaearth_mas_s1, pixel_mas_slic025_mas_s1 (píxel + contexto óptico + S1 píxel + S1 objeto SLIC),
  pixel_mas_felz025_mas_s1. Se repite el resumen sobre el subconjunto de los 720 de la primera ronda.

SALIDAS: s1_2025_puntos.csv (12 x 2 bandas por punto, píxel y objeto), s1_2025_{resumen,pruebas,bordes,oof}.csv
USO: python 24_s1_entrada.py

### `segunda_ronda/25_s1_brazo_completo.py`

Sentinel-1 sobre el brazo de contexto completo de la Tabla 9 (decisión de Lina, 2026-12-04), con etiquetas v1.1.

24_s1_entrada.py midió Sentinel-1 contra el píxel + medias del objeto SLIC 0,25 ha (188 variables, 0,602). El brazo de
contexto de la Tabla 9 (03_clasificar_segmentos.py, pixel_mas_segmento) lleva además las desviaciones internas del objeto
(258 variables, 0,613). Este script arma los dos brazos como sus scripts de origen, sobre los 820 puntos con la etiqueta
clase_final_v11, les suma las mismas 28 variables S1 de 24 (píxel y media en el objeto SLIC, de s1_2025_puntos.csv) y
contrasta cada brazo con S1 frente a su base sin S1. Control: los brazos sin S1 deben reproducir 0,602 y 0,613, y el de
188 con S1, 0,607 (v11_respaldo/s1_2025_resumen.csv y segmento_2025_resumen_slic_025ha.csv).

SALIDAS: v11_respaldo/s1_completo_2025_{resumen,pruebas}.csv
USO: python 25_s1_brazo_completo.py

Comentarios en el código:

- línea 33: brazo de 24: píxel + medias del objeto (+ S1), con la misma imputación
- línea 44: brazo de 03: píxel + medias + desviaciones del objeto, con la misma construcción

### `segunda_ronda/25_curva_humedal.py`

Curva de aprendizaje de la clase humedal herbáceo sobre la muestra de 820 (Informe 2, segunda ronda).

Se quitan al azar puntos de humedal hasta dejar 40, 73 (ronda 1), 90 y 113 (todos), cinco sorteos por tamaño, y se repite
el píxel unión con la misma CV congelada. Se reporta el F1 de humedal, el de degradado y la macro-F1. Además la variante
con humedal y degradado fusionados (cinco clases).

SALIDAS: curva_humedal_820.csv, fusion_humedal_degradado_820.csv
USO: python 25_curva_humedal.py

## 8. Segmentación semántica a 3 m

### `redes_3m/02_cgsm_datos.py`

Variante CGSM del cuaderno UNet++ (preregistro PREREGISTRO_cgsm_unetpp.md): datos.
1. Mosaico PlanetScope 16-dic-2025 a 3 m (UTM 18N), RGB 8 bits, escena más despejada encima; máscara udm2 clear.
2. Etiquetas por pliegue desde mapa_pixel_2025_k<k>.tif (10 m, EPSG:9377): 0 sin dato, 1 no manglar, 2 manglar.
3. Parches 512 x 512 sobre la AOI (>= 50 % válidos): image/<id>.tif, label_k<k>/<id>.tif, y tabla parches.csv con el
   pliegue del bloque de 12 km de cada centro.
USO: python -X utf8 02_cgsm_datos.py

Comentarios en el código:

- línea 38: merge toma el primer dato válido: la más despejada primero
- línea 41: 1. mosaico RGB 8 bits: primero los píxeles despejados (udm2 clear = 1) de cualquier escena, en orden de clear_percent;
- línea 42: después, relleno con píxeles no despejados, que se marcan como sin dato. (Corrección del 2026-10-28: el mosaico por
- línea 43: escena entera dejaba sin tesela 388 de 720 puntos; esta regla es la misma que usó la extracción por punto.)
- línea 53: primer píxel despejado por orden de clear_percent
- línea 59: relleno visual; sigue siendo no válido (nube) para la etiqueta
- línea 67: 2. etiquetas por pliegue en la malla de 3 m
- línea 77: 3. parches sobre la AOI

### `redes_3m/03_cgsm_entrenar.py`

Variante CGSM del cuaderno UNet++: una red por pliegue k (preregistro PREREGISTRO_cgsm_unetpp.md).
Entrena con los parches de los demás pliegues y de los bloques sin puntos (10 % por bloque como validación), con la
etiqueta label_k<k>, y predice los parches del pliegue k. Mismo marco que la réplica (GDL, UNet++ ResNet-34 ImageNet,
SoftCrossEntropy 0,1 con ignore_index 0, Adam 3e-4, ReduceLROnPlateau). Diferencias declaradas: 3 clases, 10 épocas,
lote 8, precisión mixta 16 bits.
USO: python -X utf8 03_cgsm_entrenar.py --pliegue 1 [--epocas 10]

Comentarios en el código:

- línea 102: predicción de los parches del pliegue k

### `redes_3m/04_cgsm_evaluar.py`

Variante CGSM del cuaderno UNet++: evaluación fuera de pliegue (preregistro PREREGISTRO_cgsm_unetpp.md, punto 4).
1. Mosaico fuera de pliegue a 3 m con las predicciones de los cinco pliegues (salida_cgsm/k<k>/pred/*.tif).
2. En los 720 puntos de la cadena del Informe 2: clase de la red en el píxel de 3 m (principal) y por mayoría 3 x 3
   (sensibilidad); maestro = oof_s2_mas_alphaearth colapsado a manglar / no manglar; referencia = clase_final colapsada.
   Macro-F1 de dos clases, por pliegue, permutación pareada por bloques de 12 km y McNemar; quién corrige a quién.
3. Secundario: los 880 puntos v1.3 frente al mosaico.
SALIDAS: salida_cgsm/mapa_unetpp_oof_3m.tif, cgsm_unetpp_puntos.csv, cgsm_unetpp_resumen.json
USO: python -X utf8 04_cgsm_evaluar.py          (etiquetas v1.3)
     python -X utf8 04_cgsm_evaluar.py --v11    (etiquetas v1.1: lee informe2/v11_respaldo/ y clase_final_v11; salidas con sufijo _v11)

Comentarios en el código:

- línea 49: puntos
- línea 78: secundario: 880 puntos v1.3

### `redes_3m/05_i2_etiquetas6.py`

Tercera extensión del Informe 2 (PREREGISTRO_redes_3m.md): etiquetas de seis clases a 3 m por pliegue.
Reutiliza el mosaico y los parches de 02_cgsm_datos.py; escribe datos_cgsm/label6_k<k>/<id>.tif con los códigos del
mapa por píxel (1 agua, 2 humedal, 3 degradado, 4 intacto, 5 otro, 6 flotante; 0 sin dato, nube o fuera de la AOI).
USO: python -X utf8 05_i2_etiquetas6.py

### `redes_3m/06_i2_entrenar.py`

Tercera extensión del Informe 2 (PREREGISTRO_redes_3m.md): una red de seis clases por pliegue k y arquitectura.
Mismo marco que 03_cgsm_entrenar.py (GDL, ResNet-34 ImageNet, SoftCrossEntropy 0,1 con ignore_index 0, Adam 3e-4,
ReduceLROnPlateau, 10 épocas, lote 8, 16-mixed). --modelo unetpp usa smp.UnetPlusPlus (la clase de GDL);
--modelo deeplab reemplaza solo el modelo por smp.DeepLabV3Plus con el mismo codificador y pesos.
USO: python -X utf8 06_i2_entrenar.py --modelo unetpp|deeplab --pliegue 1 [--epocas 10]

Comentarios en el código:

- línea 77: El ASPP de DeepLabV3+ aplica BatchNorm al promedio global (1 x 1): un último lote de un solo parche (529 = 66 x 8 + 1 en el
- línea 78: pliegue 4) rompe el entrenamiento. Se descarta el lote incompleto (drop_last), un parche al azar por época; desviación declarada.

### `redes_3m/07_i2_evaluar.py`

Tercera extensión del Informe 2 (PREREGISTRO_redes_3m.md, punto 4): evaluación fuera de pliegue de seis clases.
1. Mosaico OOF a 3 m por arquitectura (salida_i2/<modelo>/k<k>/pred/*.tif -> salida_i2/mapa_<modelo>_oof_3m.tif).
2. En los 720 puntos de pixel_2025_oof.csv: clase de la red en el píxel de 3 m; macro-F1 de seis clases, por pliegue y
   por clase; contraste pareado red − píxel unión (permutación por bloques de 12 km, 5.000; McNemar) sobre los puntos
   con predicción; contraste UNet++ − DeepLabV3+. Reglas del preregistro.
SALIDAS en informe2/: redes3m_2025_resumen.csv, redes3m_2025_pruebas.csv, redes3m_2025_oof.csv, redes3m_2025_resumen.json
USO: python -X utf8 07_i2_evaluar.py          (etiquetas v1.3, informe2/)
     python -X utf8 07_i2_evaluar.py --v11    (etiquetas v1.1: lee y escribe en informe2/v11_respaldo/)

## 9. Eficiencia de etiquetado

### `27_eficiencia_etiquetas.py`

Curva de eficiencia de etiquetas sobre la muestra propia de 2025 (PREREGISTRO_eficiencia_etiquetas.md).
Para cada versión de etiquetas (v1.1 principal, v1.3 sensibilidad), pliegue k (bloques de 12 km, búfer 2,6 km),
tamaño n de entrenamiento y repetición: misma submuestra estratificada para las tres entradas, RF 500 árboles,
predicción del pliegue. Macro-F1 OOF por repetición, diferencias pareadas, permutación por bloques en n clave.
SALIDAS: eficiencia_etiquetas_2025_{curva,resumen,pruebas}.csv, eficiencia_etiquetas_2025_resumen.json
USO: python -X utf8 27_eficiencia_etiquetas.py [--reps 20] [--jobs 4]

Comentarios en el código:

- línea 60: reanudable: una repetición por archivo (WinError 1450 a las ~3.000 corridas)

## 10. Separabilidad histórica e hiperespectral

### `muestra_2025/72_fraccion_copa_resultado.py`

Lee el etiquetado completo de fracción de copa (id, caja, troncos muertos) de los 436 puntos, lo une a la lista (clase v1.3 oculta
en la herramienta) y reporta: distribución de cajas, frecuencia de troncos muertos por clase, clase por la regla de dos
dimensiones (>= 70 intacto; 20-70 degradado; < 20 con troncos muertos degradado; < 20 sin troncos humedal u otro) frente a v1.3,
y guarda las dos variables como columnas nuevas en las etiquetas (sin tocar clase_final). Escribe la lista de 40 para consistencia.
USO: python 72_fraccion_copa_resultado.py <archivo_con_el_cuadro_pegado>

### `separabilidad_historica/13_lote_repetibilidad.py`

Lote de repetibilidad antes de v2.0 (PROTOCOLO_repetibilidad.md): 40 puntos al azar de humedal, degradado e intacto v1.1, fuera
de la revisión de 65, sorteados con semilla fija, sin id ni clase. Dos pasadas con códigos y orden distintos.
SALIDAS: repetibilidad/pasada1.xlsx, pasada1.kml, pasada2.xlsx, pasada2.kml, clave_NO_ABRIR.csv
USO: python -X utf8 13_lote_repetibilidad.py

Comentarios en el código:

- línea 40: estratificado: el azar dio 6 degradados

### `separabilidad_historica/18_comparar_pasadas.py`

Regla de repetibilidad (PROTOCOLO_repetibilidad.md, punto 5): compara pasada 1 y pasada 2 por la clave.
Solo imprime agregados: completitud, fechas, acuerdo y kappa de clase, kappa de troncos, diferencia de copa y el
veredicto. No imprime ningun punto ni ninguna clase. Guarda una copia de la pasada 2 como pasada2_llena.xlsx.
USO: python -X utf8 18_comparar_pasadas.py

Comentarios en el código:

- línea 39: la pasada 1 usa el nombre largo, la 2 el corto

### `separabilidad_historica/02_landsat_historia.py`

Historia Landsat de los puntos de la muestra (PREREGISTRO_coherencia_trayectoria.md, punto 4).
Mediana de NDVI de diciembre a abril por lustro, Collection 2 L2 (TM, ETM+ y OLI), nubes por QA_PIXEL, en los 880 puntos.
SALIDA: landsat_historia_puntos.csv (id, ndvi_<periodo>, n_<periodo>)
USO: python -X utf8 02_landsat_historia.py

Comentarios en el código:

- línea 34: reanudable: los periodos ya extraídos se saltan

### `separabilidad_historica/03_contrastes_condicion.py`

Contrastes del preregistro (PREREGISTRO_coherencia_trayectoria.md, punto 5): AUC orientado con IC bootstrap por bloques
(2.000) en G1 (muerto frente a herbácea, regla de P1), G2 (degradado frente a humedal v1.1) y G3 (intacto frente a clase unida
v1.1); diferencia pareada frente a DpRVI 3 x 3 del 16-dic-2025 y reglas.
SALIDAS: condicion_contrastes.csv, condicion_resumen.json
USO: python -X utf8 03_contrastes_condicion.py

### `separabilidad_historica/05_definicion_contexto.py`

Exploratorio, no preregistrado (2026-10-30, pregunta de la intérprete): ¿una definición por estructura y contexto separa mejor?
Regla propuesta: degradado si hay troncos o estructura leñosa Y manglar cerca; humedal si es cobertura rasa o no hay manglar cerca.
1. Distancia de cada punto a la unión INVEMAR 1:25.000 + GMW 2020 (referencias independientes) y al punto intacto más cercano.
2. AUC de esas distancias entre degradado y humedal v1.1.
3. Etiquetas nuevas con la regla, en los puntos con indicador de troncos, para D = 300, 500 y 1.000 m: cuántos puntos cambian.
4. ¿Se aprende? RF binario (bloques de 12 km, búfer 2,6 km, 94 variables) con la etiqueta v1.1 y con las etiquetas nuevas, sin
   usar la distancia como variable; y con v1.1 añadiendo la distancia como variable.
5. Dónde se equivoca el modelo: acierto de seis clases por troncos, copa y distancia.
SALIDAS: definicion_contexto_puntos.csv, definicion_contexto_resumen.txt
USO: python -X utf8 05_definicion_contexto.py

Comentarios en el código:

- línea 57: puntos intactos de otros bloques: sin vecinos del propio bloque

### `separabilidad_historica/06_historia_contexto.py`

Exploratorio, no preregistrado (2026-10-30): dos ideas de la intérprete.
A. "Solo leñoso" frente a "con vegetación rasa": ¿cuántos puntos tienen NDVI bajo en el óptico de 2025, y cómo se reparten?
B. Temporal: ¿en la zona indecisa hubo dosel antes o después? Descriptores de la serie Landsat por lustro: máximo, mínimo, rango,
   pendiente, último menos primero, y lustros con NDVI >= 0,70. AUC entre degradado y humedal v1.1, global y solo en los puntos
   donde el RF duda (probabilidad fuera de pliegue entre 0,35 y 0,65).
C. RF binario degradado-humedal: 94 variables; más distancia; más historia; más ambas.
SALIDA: historia_contexto_resumen.txt
USO: python -X utf8 06_historia_contexto.py

### `emit/00_descargar_emit.py`

Descarga las dos escenas EMIT L2A RFL del preregistro (reflectancia e incertidumbre no; solo RFL y MASK) a la carpeta indicada en CGSM_EMIT_DIR.
Requiere ~/.netrc de Earthdata. Reanudable: no vuelve a bajar lo que ya existe con tamaño completo.
USO: python -X utf8 00_descargar_emit.py

### `emit/01_emit_puntos.py`

E0 del preregistro EMIT: espectros EMIT en los 880 puntos v1.3 y Sentinel-2 de la cadena a 60 m.

EMIT: para cada punto, el píxel de 60 m cuyo centro está más cerca (archivos L2A RFL del 19-feb-2025 y 27-mar-2025 en
la carpeta CGSM_EMIT_DIR); se usa el 19 de febrero y, si allí falta o tiene nube, cirro o nube dilatada, el 27 de marzo. Bandas: las
285, con la marca good_wavelengths del producto; las ventanas de absorción atmosférica se descartan en los contrastes.
Media 3 x 3 (180 m) como sensibilidad (E3).
Sentinel-2: medianas anuales 2025 del cubo de la cadena (B2, B3, B4, B8, B11, B12, NDVI, NDWI, CMRI) promediadas en el
cuadrado de 60 m centrado en el píxel EMIT del punto (reduceRegions, escala 10 m), por tandas de 100 puntos en GEE.
SALIDA: emit_puntos_2025.csv (una fila por punto: clase, bloque, pliegue, escena, lon/lat del píxel EMIT, e_<nm> x 285,
        e3_<nm> x 285, s2_<banda> x 9, validez).
USO: python -X utf8 01_emit_puntos.py

Comentarios en el código:

- línea 41: nube, cirro, nube dilatada
- línea 43: distancia en metros aproximada: escala la longitud por cos(lat)
- línea 48: ya asignado, o el centro más cercano está a más de 45 m (fuera de la escena)
- línea 73: Sentinel-2 a 60 m en GEE, centrado en el píxel EMIT (sin crs explícito: GEE no tiene EPSG:9377 en su base; usa la proyección del cubo)

### `emit/02_emit_contrastes.py`

Contrastes E1, E2 y E3 del preregistro EMIT (PREREGISTRO_emit_cgsm.md), sobre emit_puntos_2025.csv.
E1: Random Forest de tres clases (manglar intacto, manglar degradado, humedal herbáceo), pliegues de 12 km con exclusión de
    2,6 km (abl.oof de la cadena de la tesis), brazos EMIT (bandas válidas fuera de las ventanas de absorción), Sentinel-2 a
    60 m (9 rasgos) y unión; macro-F1 fuera de pliegue, permutación pareada por bloques (5.000) y McNemar; F1 por clase.
E2: AUC de CAI, NDLI y posición del borde rojo, degradado frente a intacto y frente a herbácea, con IC bootstrap (2.000) y
    p de permutación de etiquetas dentro de bloques (2.000).
E3: E1 con la media 3 x 3 de EMIT (180 m).
SALIDAS: emit_contrastes.csv, emit_resumen.json
USO: python -X utf8 02_emit_contrastes.py          (etiquetas v1.3, clase_final)
     python -X utf8 02_emit_contrastes.py --v11    (etiquetas v1.1, clase_final_v11; salidas con sufijo _v11)

Comentarios en el código:

- línea 67: E1 (y E3 con la media 3x3)
- línea 84: E2: índices hiperespectrales

## 11. Preentrenamiento autosupervisado

### `preentrenamiento/comun_ssl.py`

Piezas comunes de 11_pretexto.py y 12_ajuste.py (PREREGISTRO_ssl_cgsm.md): red, normalización, aumentos y bucle.

Comentarios en el código:

- línea 60: BatchNorm no admite un lote de 1 en entrenamiento

### `preentrenamiento/10_parches_cgsm.py`

Parches de la CGSM para el preentrenamiento geocluster (PREREGISTRO_ssl_cgsm.md).

1. Rejilla regular de celdas de 24 x 24 px sobre la malla del cubo (EPSG:9377, 10 m) con los cuatro trimestres de 2025
   apilados (q1..q4 x B2,B3,B4,B8,B11,B12 = 24 canales); se guardan las celdas con >= 90 % de píxeles válidos.
2. Conjunto de pretexto por pliegue k: fuera de la reserva de validación de la tesis, fuera de los bloques de 12 km
   con puntos de prueba del pliegue k y a >= 2,6 km de esos puntos; k-medias k = 20 sobre los centros; 10 % reservado.
3. Parches de 24 x 24 px centrados en los 720 puntos (píxel central en la posición 12, 12).
Contraprueba (c): el bloque de 12 km se reconstruye con la regla de 32_esquema_cv.py y debe coincidir con bloque12.

SALIDAS en datos_cgsm/: celdas.npy (uint16, N x 24 x 24 x 24, memmap), celdas.csv (fila, col, x9377, y9377,
bloque12, en_reserva, valido), puntos.npy (720 x 24 x 24 x 24), puntos.csv, pretexto_k<k>.npz (indices, grupo,
reservada), resumen_parches.json
USO: python -X utf8 10_parches_cgsm.py

Comentarios en el código:

- línea 21: el PROJ de PostGIS vuelve lenta la apertura de TIFF; se usa el de rasterio
- línea 33: ...\PERCEPCION REMOTA AVANZADA
- línea 48: la contraprueba debe fallar si la rejilla se corre 1 km
- línea 59: 1. celdas válidas, leídas por franjas de 24 filas para no cargar 2 GB en memoria
- línea 66: 24 x T x nc*T
- línea 67: nc x 24 x T x T
- línea 89: 3. parches de los puntos
- línea 100: 2. conjunto de pretexto por pliegue

### `preentrenamiento/11_pretexto.py`

Preentrenamiento geocluster (y su control con grupos barajados) por pliegue (PREREGISTRO_ssl_cgsm.md).

Por pliegue k: celdas del conjunto de pretexto de 10_parches_cgsm.py, normalizadas con media y desviación del 90 % de
entrenamiento; ResNet18 de 24 canales que predice el grupo de k-medias (20); 50 épocas, Adam 1e-3, lotes de 256,
giros y rotaciones. El brazo "barajado" permuta los grupos entre celdas (mismas imágenes y pasos, sin información
geográfica). Exactitud del pretexto en el 10 % reservado: contraprueba (a); en el barajado debe quedar cerca de 1/20.

SALIDAS: modelos/pre_{geo,barajado}_k<k>.pt (pesos sin la capa final, media, desv, curva, exactitud reservada)
USO: python -X utf8 11_pretexto.py [--pliegues 1,2,3,4,5] [--brazos geo,barajado] [--epocas 50]

### `preentrenamiento/12_ajuste.py`

Ajuste sobre los 720 puntos de la muestra 2025 con tres inicializaciones y el RF de referencia (PREREGISTRO_ssl_cgsm.md).

Por pliegue k, tamaño n y repetición: submuestra con la función y las semillas de informe2/27_eficiencia_etiquetas.py
(etiquetas v1.1, búfer 2,6 km); sobre ella se ajustan la ResNet18 preentrenada con geocluster, la barajada y la
aleatoria (30 épocas fijas, Adam 1e-3, lotes de 32, sin parada temprana) y el RF s2_multitemporal de 500 árboles.
Se predicen los puntos de prueba del pliegue. Normalización: media y desviación del conjunto de pretexto del pliegue,
igual para los tres brazos de red. Reanudable: un archivo por (k, n, rep) en ajuste_ckpt/.

SALIDA: oof_ssl_cgsm.csv (id, pliegue, n, n_real, rep, brazo, clase_final, pred)
USO: python -X utf8 12_ajuste.py [--pliegues 1,...] [--tamanos 25,50,100,200,todo] [--reps 5] [--sufijo _piloto]

### `preentrenamiento/13_pruebas.py`

Reglas de decisión del PREREGISTRO_ssl_cgsm.md sobre oof_ssl_cgsm.csv.

Principal (n = 50, 100 y todo): geocluster − aleatorio; "ayuda" si diferencia media > 0,03, gana en >= 4 de 5
repeticiones y la permutación por bloques de 12 km sobre la repetición mediana da p < 0,05 tras Holm (3 pruebas).
Atribución: geocluster − barajado con la misma regla. Secundaria: geocluster frente al RF con el total (p >= 0,05 iguala).
SALIDAS: ssl_cgsm_{resumen,pruebas,clases}.csv, ssl_cgsm_resultado.json
USO: python -X utf8 13_pruebas.py [--sufijo _piloto]

Comentarios en el código:

- línea 63: secundaria: geo frente al RF con el total

## 12. Análisis exploratorio de datos y tablas agregadas

### `33_eda.py`

Análisis exploratorio de datos del Informe 2 (Anexo B): la muestra y las entradas, descriptivo y posterior.

ENTRADA: v11_respaldo/variables_2025_puntos.csv (720 puntos, etiquetas v1.1, 30 variables espectrales y 64 de AlphaEarth).
SALIDAS: eda_2025_clases.csv (por clase: n, bordes, medianas y rango intercuartílico de tres índices),
         eda_2025_redundancia.csv (|rho| de Spearman por grupo de pares y componentes principales para el 90 %),
         eda_2025_auc_humedal_degradado.csv (AUC univariada humedal frente a degradado, sin orientar),
         figuras/figB2_eda.png
USO: python -X utf8 33_eda.py
No cambia ningún resultado del informe: no hay prueba ni regla, solo descripción.

Comentarios en el código:

- línea 46: 1. por clase
- línea 57: 2. redundancia entre variables
- línea 70: 3. separación univariada humedal frente a degradado
- línea 77: figura

### `36_tablas_agregadas.py`

Tablas agregadas que respaldan las cifras del Informe 2 que no tenían archivo de resultados publicado.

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

Comentarios en el código:

- línea 49: filas de verificacion
- línea 96: ---------------------------------------------------------------- G1. segmentacion: objetos, ventana de la figura 4, PCA
- línea 108: conteos de la prosa del Anexo C (SLIC: 139, 16, 4, 1 y 0,25 ha = slic, slic_16ha, slic_4ha, slic_fino, slic_025ha)
- línea 115: Figura 4: objetos en la ventana de 3 km (misma seleccion de punto que 11_figuras.fig2)
- línea 130: PCA de AlphaEarth (misma cuenta que 23_felz_embedding.exportar_pca3)
- línea 140: ---------------------------------------------------------------- G2. referencias de delimitacion y cobertura de la muestra
- línea 161: cobertura de la muestra de 720 puntos (v1.1)
- línea 165: cobertura por poligono (sin rasterizar) como contraste
- línea 170: mapa del modelo completo v1.1 (datos/v11_mapas; el de datos/ fue regenerado con v1.3 el 2026-10-22). Codigos 3 y 4 = manglar
- línea 187: revision de los puntos de manglar lejanos
- línea 197: ---------------------------------------------------------------- G3. muestreo dirigido (Tabla 4 y prosa)
- línea 217: ---------------------------------------------------------------- G4. fraccion de copa y troncos
- línea 219: la clase_final del archivo es la de la muestra al 2026-10-22; el manuscrito usa v1.1 (clase_final_v11 de la muestra
- línea 220: ampliada de 880 puntos), con la que las cifras coinciden
- línea 240: ---------------------------------------------------------------- G5. versiones de etiquetas
- línea 254: ---------------------------------------------------------------- G6. confusion en seis clases (v1.1)
- línea 272: ---------------------------------------------------------------- G7. historia Landsat por clase
- línea 292: ---------------------------------------------------------------- G8. cambio 2021 a 2025
- línea 309: ventana de la Figura C2 (misma cuenta que 15b_fig8_cambio_objeto.main)
- línea 333: ---------------------------------------------------------------- G9. SAM con indicaciones y SAM por texto
- línea 353: ---------------------------------------------------------------- G10. ECOSTRESS
- línea 361: ---------------------------------------------------------------- G11. parametros de ejecucion
- línea 364: DMD (interpolacion de 41_diferencia_minima_detectable.py)
- línea 368: redes a 3 m
- línea 376: preentrenamiento
- línea 389: DeepLab exploratorio: declarado en resultados_informe2.md (publicado)
- línea 401: ---------------------------------------------------------------- G12. EMIT, aumentos de F1 por clase

## 13. Figuras

### `35_fig_area_estudio.py`

Figura 1 del Informe 2: área de estudio (estilo artículo: sin título, leyenda fuera del mapa).

a) Localización: Colombia y el departamento del Magdalena (Natural Earth 1:50 m y 1:10 m, en disco).
b) Dominio analítico (AOI_tesis_CGSM_v1, 2.042 km²) sobre el compuesto seco de Sentinel-2 de 2025
   (datos/s2_2025_seca_8bit.tif, EPSG:9377 reproyectado a EPSG:4326) y la capa de manglar 1:25.000 del INVEMAR.
Leyenda con mayúscula inicial en cada palabra (pedido de Lina, 2026-12-08).
SALIDA: figuras/fig_area_estudio.png
USO: python 35_fig_area_estudio.py

Comentarios en el código:

- línea 54: Compuesto Sentinel-2 (B4, B3, B2) reproyectado a geográficas, con 1/4 de la resolución
- línea 80: a) Localización
- línea 95: b) Dominio analítico
- línea 96: mar
- línea 97: tierra; el límite oeste del Magdalena es el río
- línea 112: Escala de 10 km y norte
- línea 124: Leyenda fuera de los mapas, mayúscula inicial en cada palabra

### `34_figura_flujo.py`

Figura 2 del Informe 2 (Diseño experimental): flujo de trabajo en ocho etapas con sus productos.

Diseño propio, distinto del de la figura de flujo del informe de radar: dos filas. Arriba, las tres etapas de
preparación en secuencia, unidas por flechas horizontales; abajo, los cinco bloques de análisis, que parten de la
muestra y de los segmentos y no dependen entre sí. Cada tarjeta lleva un número en círculo, dos o tres frases cortas
y, al pie, una banda con el producto de la etapa. Dos colores: uno para preparación y otro para análisis.
Variante con miniaturas (argumento "miniaturas"): una imagen en cada etapa de preparación: el área completa de
datos/s2_2025_seca_rgb.tif (compuesto seco), el panel a completo de figuras/fig1_muestra_5c.png (puntos) y el panel b
de figuras/fig2_segmentaciones.png (SAM fino, ventana de 3 km). Solo la fila de arriba: abajo las tarjetas son demasiado angostas.
DATOS: ninguno más; los textos resumen el diseño del Informe 2 (2026-12-08). fig_flujo_miniaturas.png no se
distribuye, porque su miniatura de la muestra ubica los puntos.
SALIDA: figuras/fig_flujo.png o figuras/fig_flujo_miniaturas.png
USO: python -X utf8 34_figura_flujo.py [miniaturas]

Comentarios en el código:

- línea 29: alto de la miniatura, pulgadas
- línea 34: color fuerte (barra, círculo) y tinte (banda de productos)
- línea 39: (número, título, frases cortas, producto). Como en los flujos publicados, la banda nombra el producto, no tablas ni figuras.
- línea 75: aire entre frases
- línea 120: misma cabecera en toda la fila, para que los textos empiecen a la misma altura
- línea 149: fuera del área de estudio el raster y la figura 1 son negros; se pasa a blanco
- línea 152: área de estudio y muestra completas; la segmentación en su ventana de 3 km, porque a escala de toda el área
- línea 153: los segmentos de 0,25 a 1 ha no se verían
- línea 161: alturas de arriba hacia abajo, en pulgadas (1 unidad = 1 pulgada)
- línea 162: rótulo de fila
- línea 163: zona entre filas: rótulo, bus y flechas
- línea 188: imagen completa, centrada, sin deformar
- línea 210: fila de preparación
- línea 221: conexión: de la segmentación a los cinco bloques

### `11_figuras.py`

Figuras del Informe 2 (segmento frente a píxel, CGSM 2025). Todas se leen de las salidas reales de 01 a 10.

SALIDA: figuras/fig1_muestra.png, fig2_segmentaciones.png, fig3_diferencias.png, fig4_bordes.png,
        fig5_delimitacion.png, fig6_exploratorios.png, fig7_clases.png; con la leyenda de cinco clases, las
        figuras 1, 3, 4, 5 y 7 llevan el sufijo _5c. fig1_muestra_5c.png no se distribuye: ubica los puntos.
USO: python 11_figuras.py

Comentarios en el código:

- línea 18: noqa: F401  primera letra en mayúscula en las leyendas
- línea 35: INFORME2_LEYENDA=5: lectura principal en cinco clases (PLAN, desviación del 2026-11-18). Lee de cinco_clases/ y escribe
- línea 36: figuras con sufijo _5c; las de seis clases no se tocan. Las figuras 1, 2 y 6 no dependen de la leyenda principal.
- línea 41: códigos del mapa: índice en CLASES de 06_mapas.py + 1
- línea 89: el amarillo claro no se ve sobre fondo blanco
- línea 98: etiquetas v1.1, con lon y lat
- línea 103: 3 km x 3 km
- línea 136: el voto por mayoría solo existe para SAM y SLIC
- línea 144: sin parametros de SAM: las etiquetas se pisaban
- línea 169: 1 acuerdo, 2 mapa fuera de ref en corredor, 3 mapa fuera del corredor, 4 ref sin mapa
- línea 215: la red exploratoria solo existe en seis clases
- línea 224: en seis clases solo se rehacen 1, 2 y 6: las 3, 4, 5 y 7 de seis clases pasan al anexo como tablas, y el mapa de
- línea 225: datos/mapa_pixel_2025.tif ya es de v1.3

### `15b_fig8_cambio_objeto.py`

Figura 8 del Informe 2: cambio 2021 a 2025 por píxel y por objeto en una ventana de 10 km x 10 km del complejo occidental.
Reproduce la figura hecha el 2026-10-19 en línea (sin script) a partir de las salidas de 15_cambio_objeto.py: misma ventana
(1.000 x 1.000 píxeles de 10 m centrados en 74,55 O, 10,80 N), mismos colores y misma regla de cambio por objeto (clase
mayoritaria de cada objeto de Felzenszwalb de 1 ha en cada fecha). Estilo de revista: sin título dentro, letras de panel,
leyenda fuera de los mapas. Las fracciones de cambio de la ventana se imprimen para el pie de figura.
ENTRADAS: datos/mapa_2021_modelo2021.tif, datos/mapa_2025_modelo2021.tif, datos/segmentos_felz_1ha.tif
SALIDA: figuras/fig8_cambio_objeto.png
USO: python 15b_fig8_cambio_objeto.py

Comentarios en el código:

- línea 20: noqa: F401  primera letra en mayúscula en las leyendas
- línea 30: lon, lat
- línea 31: semilado en píxeles de 10 m: ventana de 10 km
- línea 74: barra de escala de 2 km en el panel a (1 px = 10 m)

### `26_fig9_segunda_ronda.py`

Figura 9 del Informe 2: segunda ronda, etiquetas v1.1 (las de la Tabla 9).
a) curva de aprendizaje de humedal sobre los 820 puntos; b) macro-F1 de los brazos principales en las dos rondas.
FUENTES (v1.1): 720 en informe2/v11_respaldo/, 820 en informe2_ampliada/v11_respaldo/ (copia del 2026-12-04 de los
resultados del 19-20 oct, ver ORIGEN.txt). Las carpetas raíz de informe2/ e informe2_ampliada/ son v1.3 desde el 22-23 oct
y no reproducen la Tabla 9; por eso la figura no las lee.
Estilo de revista: sin título dentro, letras de panel, leyenda fuera de los ejes.
SALIDA: figuras/fig9_segunda_ronda.png
USO: python 26_fig9_segunda_ronda.py

Comentarios en el código:

- línea 16: noqa: F401  primera letra en mayúscula en las leyendas

### `28_fig10_eficiencia.py`

Figura 10 del Informe 2: curva de eficiencia de etiquetas (PREREGISTRO_eficiencia_etiquetas.md).
Lee eficiencia_etiquetas_2025_resumen.csv (mediana y percentiles 2,5 y 97,5 entre 20 repeticiones por tamaño y entrada)
y dibuja dos paneles, v1.1 (principal) y v1.3 (sensibilidad), con el total de entrenamiento como último punto.
SALIDA: figuras/fig10_eficiencia_etiquetas.png
USO: python -X utf8 28_fig10_eficiencia.py

Comentarios en el código:

- línea 13: noqa: F401  primera letra en mayúscula en las leyendas
- línea 31: etiquetas finales a menos de 0,006: una baja y otra sube

### `31_fig11_historia.py`

Figura 11 del Informe 2: mediana de NDVI de época seca por lustro y clase v1.1 en los 880 puntos (Landsat Collection 2).
Entrada: AVANCE TESIS/CONDICION/landsat_historia_puntos.csv. SALIDA: figuras/fig11_historia_ndvi.png
USO: python -X utf8 31_fig11_historia.py

Comentarios en el código:

- línea 11: noqa: F401  primera letra en mayúscula en las leyendas

### `coma_decimal.py`

Coma decimal en las figuras del Informe 2, para que coincidan con el texto en español.

activar() pone los ejes de matplotlib con el separador del español (coma decimal, punto de miles);
num(x, d) da el mismo formato para los rótulos escritos a mano.

### `_leyenda_mayus.py`

Primera letra en mayúscula en las entradas de toda leyenda de matplotlib.
Se importa una vez en cada script de figuras; no toca los títulos de leyenda
(empiezan con letras de panel, como "a, b: clase").

## Dependencia compartida de la muestra de 2025

### `muestra_2025/40_ablacion_entradas.py`

Ablacion de entradas con la muestra 2025 bajo el esquema de CV aprobado (PROTOCOLO,
"Validacion cruzada, puntos dirigidos y reporte", 20-sep-2026).

PREGUNTA. Que aporta cada fuente al clasificador de seis clases: optico de Sentinel-2
(cubo 2025), banda C de Sentinel-1 (orbita 142) y banda L de NISAR (traza 083). La
ablacion principal de la tesis es la de NISAR: O+C+L frente a O+C.

ENTRADAS
  etiquetas_2025.csv            clase_final, lon, lat (720 puntos)
  pliegues_cv.csv               pliegue 1-5 y bloque de 12 km por id (congelado, hash en PROTOCOLO)
  ../../RADAR/clave_muestra2025_puntos.csv   VV, VH (mediana de 61 pasadas S1) y HH, HV
                                (mediana de 12 escenas NISAR), extraidos por clave_vs_muestra2025.py
  cubo s2 2025 en GEE           medianas anuales de B2, B3, B4, B8, B11, B12, NDVI, NDWI, CMRI
                                y minimo, maximo y amplitud de NDVI (12 imagenes mensuales)

ESQUEMA. k = 5 pliegues por bloques de 12 km; al evaluar un pliegue se retiran del
entrenamiento los puntos a menos de BUFER m de cualquier punto de prueba (2,6 km por
defecto; --bufer 0|2600|5200 para la sensibilidad declarada). Random Forest de 500 arboles
con hiperparametros fijos (sin ajuste interno: la pregunta es sobre las entradas, no sobre
el modelo). Predicciones fuera de pliegue (OOF) para cada brazo.

REPORTE (segun el protocolo)
  - macro-F1 OOF por brazo, y pliegue a pliegue (minimo, maximo)
  - F1 por clase con intervalo por remuestreo de bloques (24 bloques, 2000 repeticiones),
    con la proporcion de repeticiones sin la clase
  - prueba principal entre brazos: permutacion pareada en el nivel de bloque sobre la
    diferencia de macro-F1 OOF (2000 permutaciones); McNemar solo como cifra de comparacion
  - manglar_degradado: su F1 se declara de potencia muy baja (protocolo); se reporta igual

SENSIBILIDAD (protocolo): --bufer 0|2600|5200 y --k 10. Con --k 10 los 24 bloques se reparten
en diez pliegues con la misma regla determinista de 32_esquema_cv.py (de mayor a menor numero
de puntos, cada bloque al pliegue mas vacio).

SERIE TEMPORAL (--serie): brazo Os = las 6 bandas medianas mas NDVI y NDWI de cada uno de los
12 meses de 2025 (24 variables; un mes sin dato en un punto se rellena con la mediana anual
de ese punto, y se reporta cuantos). Brazos Os, Os+C, Os+L, Os+C+L; contrastes Os vs O,
Os+C+L vs Os+C, Os+C vs Os.

USO: python 40_ablacion_entradas.py [--bufer 2600] [--k 5] [--serie] [--sin-gee]
Salidas: ablacion_2025_rasgos.csv (cache de rasgos), ablacion_2025_oof.csv,
         ablacion_2025_resumen.csv, ablacion_2025_clases.csv, ablacion_2025_pruebas.csv
         (con sufijo _bufer0, _bufer5200, _k10 o _serie segun la corrida)
