# Segmento frente a píxel en la clasificación del manglar de la Ciénaga Grande de Santa Marta: qué aporta el contexto espacial a 10 m

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23709970.svg)](https://doi.org/10.5281/zenodo.23709970)

Código, resultados experimentales, figuras y protocolos de un trabajo académico desarrollado en la asignatura Percepción Remota Avanzada de la Maestría en Geomática de la Universidad Nacional de Colombia (2026).

**Autora:** Lina María Quintero Fonseca

**Cómo citar:**

Quintero Fonseca, L. M. (2026). *Segmento frente a píxel en la clasificación del manglar de la Ciénaga Grande de Santa Marta: qué aporta el contexto espacial a 10 m* [Repositorio de código y resultados de un trabajo académico]. Universidad Nacional de Colombia. https://github.com/linaq11/CGSM-segmento-vs-pixel

## Descripción

El trabajo examina los límites de la cartografía de ecosistemas heterogéneos mediante percepción remota, con los manglares de la Ciénaga Grande de Santa Marta (CGSM), Colombia, como caso de estudio. Evalúa cómo la escala espacial, la unidad de decisión, la definición de las clases y la incertidumbre de las referencias condicionan el desempeño de la clasificación por píxel y por segmento.

El diseño principal compara la decisión por píxel con la decisión por segmento de SAM, SLIC y Felzenszwalb, sobre 720 puntos de referencia de 2025, con Random Forest de 500 árboles y validación cruzada por bloques espaciales de 12 km con búfer de 2,6 km. Se evalúan tres entradas:

- 30 variables espectrales multitemporales de Sentinel-2.
- 64 dimensiones de AlphaEarth.
- Su unión, con 94 predictores.

Para separar el efecto del contexto del de la unidad de decisión, se comparan la clasificación por segmento, el contexto del segmento como predictor del píxel y el voto por mayoría dentro del segmento. Los experimentos complementarios amplían ese diseño con otras muestras (820 y 880 puntos), otras fuentes de datos y otras arquitecturas, descritas en `protocolos/`.

La leyenda principal tiene cinco clases: agua, manglar intacto, clase abierta, vegetación flotante y otro. La clase abierta agrupa el humedal herbáceo y el manglar degradado, después de evaluar la repetibilidad de la interpretación visual y el solapamiento estructural entre ambas coberturas; la agrupación se adoptó antes de repetir la familia de contrastes. La leyenda original de seis clases se conserva como análisis de sensibilidad.

## Resultados principales

- La segmentación no mejoró significativamente la clasificación por píxel. En cinco clases, los 18 contrastes significativos de la familia de 47, corregida por Holm, favorecieron al píxel.
- Las pérdidas crecieron con el tamaño de los segmentos; las mayores correspondieron a SAM grueso y a SLIC de 139 ha.
- El contexto del segmento como predictor no produjo mejoras significativas, aunque con objetos pequeños se observaron ganancias descriptivas en los puntos de borde.
- La detección de cambios por objeto redujo la fragmentación espacial, sin una mejora demostrada de la exactitud temática.
- De 60 puntos donde el mapa identificó manglar fuera del corredor de 1 km de las referencias cartográficas, 26 correspondieron a manglar: el desacuerdo incluye tanto errores del mapa como omisiones de las referencias.
- La información histórica de Landsat, la hiperespectral de EMIT y los predictores adicionales no resolvieron la confusión entre humedal herbáceo y manglar degradado en las condiciones evaluadas.

## Flujo de trabajo

| Etapa | Análisis |
|---|---|
| 1 | Compuestos de Sentinel-2, AlphaEarth y clasificación por píxel |
| 2 | Segmentación con SAM, SLIC y Felzenszwalb |
| 3 | Contrastes estadísticos, mapas, voto por mayoría y delimitación |
| 4 | Sensibilidad a la leyenda de cinco y seis clases |
| 5 | Aprendizaje débilmente supervisado, k vecinos y propagación de etiquetas |
| 6 | Experimentos complementarios de segmentación, predictores y arquitecturas |
| 7 | Ampliación de la muestra a 820 puntos y curva de aprendizaje del humedal |
| 8 | Segmentación semántica a 3 m con PlanetScope |
| 9 | Eficiencia de etiquetado de las tres entradas |
| 10 | Separabilidad temática con Landsat, EMIT e indicadores estructurales |
| 11 | Preentrenamiento autosupervisado con geocluster |
| 12 | Análisis exploratorio, tablas agregadas y figuras |

Los protocolos distinguen los contrastes definidos antes de su ejecución, los análisis exploratorios y las modificaciones posteriores a los resultados.

## Estructura del repositorio

| Ruta | Contenido |
|---|---|
| `scripts/` | Procesamiento, segmentación, clasificación, validación y análisis estadístico |
| `scripts/muestra_2025/` | Diseño muestral, etiquetado y funciones compartidas de validación |
| `scripts/segunda_ronda/` | Muestra ampliada y Sentinel-1 |
| `scripts/redes_3m/` | Segmentación semántica con UNet++ y DeepLabV3+ |
| `scripts/separabilidad_historica/` | Repetibilidad, NDVI histórico y separabilidad temática |
| `scripts/emit/` | Procesamiento y evaluación de EMIT |
| `scripts/preentrenamiento/` | Aprendizaje autosupervisado con geocluster |
| `resultados/` | Resultados tabulados y análisis de sensibilidad |
| `resultados/agregados/` | Tablas agregadas que respaldan cifras sin otro archivo de resultados |
| `figuras/` | Figuras en PNG |
| `protocolos/` | Diseño experimental, prerregistros, desviaciones documentadas y trazabilidad de tablas y figuras |
| `DOCUMENTACION_scripts.md` | Documentación detallada de los scripts, las figuras, los datos y la configuración |
| `requirements.txt` | Dependencias de Python |

## Datos externos

| Fuente | Uso |
|---|---|
| Sentinel-2 L2A | Variables espectrales y compuestos multitemporales a 10 m |
| Sentinel-1 GRD | Retrodispersión VV y VH |
| AlphaEarth | Embeddings anuales de 2025 |
| ESA WorldCover 2021 | Etiquetas débiles y transferencia temporal |
| ECOSTRESS | Temperatura superficial diurna y nocturna |
| Landsat Collection 2 | Trayectorias de NDVI desde 1984 |
| PlanetScope | Segmentación semántica a 3 m |
| EMIT L2A | Separabilidad hiperespectral a 60 m |
| INVEMAR 1:25.000 | Cartografía de referencia del manglar |
| Global Mangrove Watch v3 | Extensión de manglar de 2020 |

Las variables de Sentinel-2 y Sentinel-1 se leen de un cubo de datos propio en Google Earth Engine, publicado como activos privados; pueden sustituirse por un cubo equivalente construido desde `COPERNICUS/S2_SR_HARMONIZED` y `COPERNICUS/S1_GRD`. Las demás fuentes de Earth Engine son `GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL`, `ESA/WorldCover/v200` y `NASA/ECOSTRESS/L2T_LSTE/V2`.

El mosaico de PlanetScope es del 16 de diciembre de 2025 y se construyó con 14 escenas y sus máscaras UDM2. Las escenas de EMIT son del 19 de febrero y del 27 de marzo de 2025.

Los modelos preentrenados son Segment Anything Model (ViT-H), Prithvi-EO 2.0 (300M), Grounding DINO, y DeepLabV3+ y UNet++ con ResNet-34 preentrenada en ImageNet.

## Instalación y ejecución

Se recomienda Python 3.12 o superior.

```bash
git clone https://github.com/linaq11/CGSM-segmento-vs-pixel.git
cd CGSM-segmento-vs-pixel
pip install -r requirements.txt
```

Los scripts se ejecutan desde `scripts/`, en el orden del flujo de trabajo. La lectura en cinco clases se activa con la variable de entorno `INFORME2_LEYENDA=5` en los scripts que la admiten. La extracción de variables requiere autenticación en Google Earth Engine, y los modelos de aprendizaje profundo, una GPU.

Las rutas de los datos externos se configuran con estas variables de entorno, todas opcionales:

| Variable | Contenido |
|---|---|
| `CGSM_INVEMAR_GEOJSON` | Cartografía de manglar de INVEMAR |
| `CGSM_NATURALEARTH_DIR` | Capas administrativas de Natural Earth |
| `CGSM_EMIT_DIR` | Escenas EMIT L2A RFL |
| `CGSM_NISAR_DIR` | CSV de polarimetría de NISAR |
| `CGSM_GDL_REPO` | Copia local de geo-deep-learning |
| `CGSM_PIXEL_OOF` | Predicción fuera de pliegue del píxel que usa `16_texto_langsam.py` (para las cifras del informe, la de las etiquetas v1.1) |

Los valores por defecto, los scripts que usa cada variable, los tiempos de ejecución y las particularidades de instalación en Windows se detallan en `DOCUMENTACION_scripts.md`.

## Disponibilidad de datos y reproducibilidad

El repositorio contiene el código, los resultados tabulados y agregados, las figuras y los protocolos. Las semillas, las particiones espaciales, los criterios estadísticos y las decisiones metodológicas están fijados en los scripts y en `protocolos/`.

No se distribuyen los datos por punto de la muestra de referencia (coordenadas, etiquetas, predicciones y variables extraídas) ni la reserva de validación independiente, ni las figuras que ubican los puntos (`figuras/fig1_muestra_5c.png` y `figuras/fig_flujo_miniaturas.png`, que `11_figuras.py` y `34_figura_flujo.py` regeneran), porque son un producto propio de una investigación en curso. Tampoco se incluyen los rásteres, las imágenes de PlanetScope, los pesos de los modelos ni las escenas originales de EMIT.

Con los resultados experimentales disponibles en el repositorio se pueden consultar y recalcular las tablas y las figuras de resumen. La reproducción completa de los experimentos, y de las figuras que parten de observaciones individuales, requiere la muestra de referencia y los datos externos.

## Licencia

El código se distribuye bajo licencia MIT (`LICENSE`). Los datos, las imágenes y los modelos de terceros conservan las condiciones de uso de sus fuentes, detalladas en `DOCUMENTACION_scripts.md`. Las imágenes de PlanetScope no se redistribuyen.
