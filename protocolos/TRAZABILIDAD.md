# Trazabilidad de las cifras del Informe 2

Este documento enlaza cada tabla, cada figura y cada cifra de resultado en la prosa del Informe 2 con el script que la produce y con el archivo de resultados que la respalda. Las etiquetas corresponden a la versión del manuscrito del 8 de diciembre de 2026 con anexos A a D; la versión entregada ese mismo día reunió los anexos en tres (A a C), renumeró sus tablas y figuras y retiró de la prosa parámetros de implementación que están en este repositorio. Por eso cada elemento se identifica también por el inicio de su leyenda.

Las cifras de las tablas se compararon una por una con su archivo, al número de decimales que muestra el manuscrito y con redondeo half-up: 876 coinciden y una queda en el límite de redondeo (Tabla D6). Esa comparación se hizo con un script que no se publica; la de las cifras de la prosa queda registrada en `verificacion_agregados.csv`. Las cifras de la prosa que no tenían archivo publicado se agruparon por experimento en doce grupos; para ellos, `scripts/36_tablas_agregadas.py` lee los archivos originales del proyecto y escribe tablas agregadas en `resultados/agregados/`, junto con `verificacion_agregados.csv`, que registra cada comparación con el manuscrito.

Las rutas de archivos de resultados son relativas a `resultados/`, y las de scripts, a `scripts/`; en la tabla de grupos (G1 a G12) los archivos están en `resultados/agregados/`.

Estados usados:

- **publicado**: el script y el archivo de resultados están en el repositorio.
- **agregado nuevo**: la cifra se respalda con una tabla de `resultados/agregados/`, producida por `36_tablas_agregadas.py`.
- **no reproducida**: no hay archivo en disco que permita recalcular la cifra; se indica dónde consta.
- **no distribuida**: el script está en el repositorio, pero su salida no se publica porque muestra datos por punto.
- **discrepancia**: el valor del manuscrito no coincide con su fuente; se reporta sin corregir el manuscrito.

## Tablas y figuras

### Cuerpo

| Elemento | Script | Archivo de resultados | Estado |
|---|---|---|---|
| Figura 1. Área de estudio... | `35_fig_area_estudio.py` | `figuras/fig_area_estudio.png` | publicado |
| Figura 2. Muestra de referencia... | `11_figuras.py` (fig1) | `figuras/fig1_muestra_5c.png`, no distribuida porque ubica los puntos; el script sí se publica | no distribuida |
| Figura 3. Flujo de trabajo... | `34_figura_flujo.py` | `figuras/fig_flujo_miniaturas.png`, no distribuida porque su miniatura ubica los puntos; el script sí se publica | no distribuida |
| Figura 4. Segmentaciones en una ventana de 3 km (25, 76, 81, 256, 961 y 3.660 objetos) | `11_figuras.py` (fig2); conteos con `36_tablas_agregadas.py` | `figuras/fig2_segmentaciones.png`; `agregados/fig4_objetos_ventana.csv` | agregado nuevo |
| Tabla 1. Línea base por píxel, cinco clases | `32_pixel_cinco_clases.py` | `cinco_clases/pixel_2025_resumen.csv`, `cinco_clases/pixel_2025_pruebas.csv` | publicado |
| Tabla 2. Diferencia de macro-F1 en cinco clases | `03_clasificar_segmentos.py`, `06_mapas.py` y `05_pruebas_holm.py` con `INFORME2_LEYENDA=5` | `cinco_clases/resumen_segmento_vs_pixel.csv` | publicado |
| Figura 5. Diferencia de macro-F1 fuera de pliegue en cinco clases... | `11_figuras.py` (fig3) | `figuras/fig3_diferencias_5c.png`; `cinco_clases/resumen_segmento_vs_pixel.csv` | publicado |
| Figura 6. Bordes e interior en cinco clases... | `11_figuras.py` (fig4) | `figuras/fig4_bordes_5c.png`; `cinco_clases/segmento_2025_bordes_*.csv`, `cinco_clases/voto_2025_bordes.csv` | publicado |
| Tabla 3. Delimitación del manglar intacto en cinco clases... | `06_mapas.py` con leyenda de cinco clases | `cinco_clases/delimitacion_2025.csv` | publicado |
| Figura 7. Delimitación en cinco clases... | `11_figuras.py` (fig5) | `figuras/fig5_delimitacion_5c.png` | publicado |
| Tabla 4. Etiquetas a ciegas de los 100 puntos dirigidos por estrato | `muestra_2025/50_puntos_dirigidos_2026-10.py` (sorteo); `36_tablas_agregadas.py` (conteos) | `agregados/dirigidos_tabla4.csv`, `agregados/dirigidos_wilson.csv` | agregado nuevo |
| Figura 8. Curva del humedal y estrategias con 720 y 820 puntos | `26_fig9_segunda_ronda.py` | `figuras/fig9_segunda_ronda.png`; `segunda_ronda/curva_humedal_820.csv` y `segunda_ronda/*_resumen.csv` | publicado |

### Anexo A

| Elemento | Script | Archivo de resultados | Estado |
|---|---|---|---|
| Tabla A1. Línea base por píxel, seis clases | `01_variables_2025.py` | `pixel_2025_resumen.csv`, `pixel_2025_pruebas.csv` | publicado |
| Tabla A2. Diferencia de macro-F1 en seis clases | `03`, `06`, `05_pruebas_holm.py` | `resumen_segmento_vs_pixel.csv`; Felzenszwalb en `segmento_2025_pruebas_felz_*.csv` | publicado |
| Tabla A3. Seis clases, bordes e interior... | `03`, `06` | `segmento_2025_bordes_*.csv`, `voto_2025_bordes.csv` | publicado |
| Tabla A4. Delimitación del manglar (intacto más degradado)... | `06_mapas.py` | `delimitacion_2025.csv` | publicado |
| Tabla A5. Lectura de cinco clases... | `30_cinco_clases.py`, `32_pixel_cinco_clases.py` | `cinco_clases/cinco_clases_2025_*.csv`, `sensibilidad_v13/pixel_2025_*.csv`, `pixel_2025_*.csv` | publicado |
| Tabla A6. Muestra inicial frente a ampliada... | `segunda_ronda/*` | `segunda_ronda/*.csv` | publicado |
| Figura A1. NDVI de Landsat por lustro y clase... | `31_fig11_historia.py`; medianas con `36_tablas_agregadas.py` | `figuras/fig11_historia_ndvi.png`; `agregados/historia_ndvi_por_clase.csv` | agregado nuevo |

### Anexo B

| Elemento | Script | Archivo de resultados | Estado |
|---|---|---|---|
| Tabla B1. Composición de la muestra por clase y medianas... | `33_eda.py` | `eda/eda_2025_clases.csv` | publicado |
| Figura B1. Análisis exploratorio de los 720 puntos... | `33_eda.py` | `figuras/figB2_eda.png`; `eda/eda_2025_redundancia.csv` | publicado |

### Anexo C

| Elemento | Script | Archivo de resultados | Estado |
|---|---|---|---|
| Figura C1. F1 por clase en cinco clases... | `11_figuras.py` (fig7) | `figuras/fig7_clases_5c.png`; `cinco_clases/pixel_2025_clases.csv`, `cinco_clases/segmento_2025_clases_*.csv` | publicado |
| Tabla C1. Cinco clases, bordes e interior... | `03`, `06` con leyenda de cinco clases | `cinco_clases/segmento_2025_bordes_*.csv`, `cinco_clases/voto_2025_bordes.csv` | publicado |
| Tabla C2. Experimentos complementarios de segmentación y agregación espacial en seis clases | `12`, `13`, `14`, `15`, `16`, `21`, `22`, `23` | `filtro5_2025_*`, `segmento_2025_*_felz_*`, `sam_puntos_2025_*`, `texto_2025_resumen_mangrove.csv`, `cambio_2025_resumen.csv`, `multiescala_2025_*`, `suavizado_2025_*` | publicado; la celda "píxel 0,796" de la fila Texto pasa a `agregados/texto_f1_manglar_pixel.csv` (agregado nuevo), y `texto_2025_resumen_mangrove.csv`, corregido el 2026-12-08, da el mismo 0,796 (nota 4) |
| Figura C2. Cambio 2021 a 2025 en una ventana de 10 km... (25,5 % y 22,7 %) | `15b_fig8_cambio_objeto.py`; porcentajes con `36_tablas_agregadas.py` | `figuras/fig8_cambio_objeto.png`; `agregados/cambio_ventana_figC2.csv` | agregado nuevo |

### Anexo D

| Elemento | Script | Archivo de resultados | Estado |
|---|---|---|---|
| Tabla D1. Transferencia temporal... | `04_transferencia.py` | `transferencia_2021_2025_*.csv` | publicado; la frase sobre la vegetación flotante es discrepancia (ver abajo) |
| Tabla D2. Exploratorios... | `08_deeplab.py`, `09_deeplab_corregido.py`, `10_propagacion_alphaearth.py` | `deeplab_2025_*`, `deeplab_corr_2025_*`, `propagacion_2025_*` | publicado |
| Figura D1. Macro-F1 de los brazos principales y exploratorios... | `11_figuras.py` (fig6) | `figuras/fig6_exploratorios.png` | publicado |
| Tabla D3. Entradas y arquitecturas alternativas... | `08_deeplab.py` (tasa 1e-4 con pesos), `17_serie_temporal.py`, `18_ecostress_entrada.py`, `19_prithvi.py` y `68_prithvi_v11_reproduccion.py`, `segunda_ronda/24_s1_entrada.py` y `25_s1_brazo_completo.py` | `deeplab_2025_*_lr0.0001_pesos.csv`, `serie_2025_*`, `ecostress_2025_*`, `prithvi_2025_*`, `segunda_ronda/s1_*` | publicado |
| Tabla D4. Segmentación semántica a 3 m... | `redes_3m/07_i2_evaluar.py` | `redes_3m/redes3m_2025_*.csv`, `redes_3m/redes3m_2025_resumen.json` | publicado |
| Tabla D5. Eficiencia de etiquetado... | `27_eficiencia_etiquetas.py` | `eficiencia_etiquetas/*` | publicado |
| Figura D2. Curva de eficiencia de etiquetado... | `28_fig10_eficiencia.py` | `figuras/fig10_eficiencia_etiquetas.png` | publicado |
| Tabla D6. Preentrenamiento autosupervisado... | `preentrenamiento/13_pruebas.py` | `preentrenamiento/ssl_cgsm_*.csv` | publicado; Geocluster − RF en el límite de redondeo |

## Cifras de la prosa sin archivo publicado

Cada fila resume un grupo. El detalle, cifra por cifra, está en `resultados/agregados/verificacion_agregados.csv` (111 comparaciones: 87 coinciden, 16 no reproducidas, 6 informativas y 2 discrepancias).

| Grupo | Cifras del manuscrito | Script | Archivo de resultados | Estado |
|---|---|---|---|---|
| G1. Segmentación | objetos de SAM y SLIC (1.808, 6.962, 1.712, 13.554, 51.425, 204.223, 821.468); medianas de Felzenszwalb 0,21 y 1,08 ha; objetos de la Figura 4; 74 % de varianza de las tres componentes de AlphaEarth | `36_tablas_agregadas.py` | `segmentacion_objetos.csv`, `fig4_objetos_ventana.csv`, `pca_alphaearth_varianza.csv` | agregado nuevo |
| G1. Ejecución de SAM | 116 teselas, 6.483 máscaras, 3.727 fusiones, 17 min; 407, 26.945, 16.029, 130 min | `02_segmentar.py` (línea 125, salida de consola) | ninguno | no reproducida |
| G2. Referencias y cobertura | 319 y 415 km², 248 km² compartidos, Jaccard 0,51; 163 de 262 y 2 de 458 puntos; 116 puntos de otras clases fuera del corredor, ninguno manglar en el mapa; 19 puntos lejanos, 17 confirmados y 2 reclasificados | `36_tablas_agregadas.py` | `referencias_invemar_gmw.csv`, `cobertura_muestra_referencias.csv`, `revision_manglar_lejano.csv` | agregado nuevo |
| G3. Muestreo dirigido | Tabla 4; 26 de 60, 43 %, IC de Wilson de 32 a 56 %, 57 %; 20 de 40 humedales y 7 degradados | `36_tablas_agregadas.py` | `dirigidos_tabla4.csv`, `dirigidos_wilson.csv` | agregado nuevo |
| G3. Píxel sobre los dirigidos | 38 de 100; 18 humedales como humedal y 17 como degradado | ninguno en disco | solo `resultados_informe2.md`, línea 219 | no reproducida |
| G4. Indicadores estructurales | 436 puntos con fracción de copa en el archivo de origen, que no se publica (el agregado trae las 423 de las tres clases comparadas); 58 % sin copa en ambas clases; 37 y 32 % con 1 a 20 %; troncos en 65 y 79 % | `36_tablas_agregadas.py` (etiquetas v1.1) | `fraccion_copa_por_clase.csv` | agregado nuevo |
| G5. Versiones de etiquetas | v1.3 cambia 79 puntos en seis clases y 57 en cinco | `36_tablas_agregadas.py` | `cambios_v11_v13.csv` | agregado nuevo |
| G5. Lote de repetibilidad | 14 humedales, 14 degradados y 12 intactos | diseño del lote | `protocolos/PROTOCOLO_repetibilidad.md`, punto 2 | no reproducida desde datos (contarla exige abrir la clave cegada) |
| G6. Confusión en seis clases | 60 de 111 degradados; F1 binario de manglar del píxel 0,796 (0,80 en prosa) | `36_tablas_agregadas.py` | `confusion_pixel_6c_v11.csv`, `texto_f1_manglar_pixel.csv` | agregado nuevo |
| G7. Historia Landsat | medianas de 1984-1990 a 2021-2025: 0,32 a 0,59, 0,58 a 0,66, 0,64 a 0,78; mediana de 14 observaciones; 880 puntos | `36_tablas_agregadas.py` | `historia_ndvi_por_clase.csv`, `historia_observaciones.csv` | agregado nuevo |
| G8. Cambio 2021 a 2025 | 591 puntos; 19 de 56 por objeto y 23 de 54 por píxel; 25,5 y 22,7 % de la ventana | `36_tablas_agregadas.py` | `cambio_acierto_en_cambio.csv`, `cambio_ventana_figC2.csv` | agregado nuevo |
| G9. SAM con indicaciones y por texto | medianas de 4.659 y 100 ha; 92 % del área como manglar | `36_tablas_agregadas.py` | `sam_puntos_area_mascaras.csv`, `texto_area_manglar.csv` | agregado nuevo |
| G10. ECOSTRESS | mediana de ocho meses nocturnos por punto | `36_tablas_agregadas.py` | `ecostress_meses_por_punto.csv` | agregado nuevo |
| G11. Parámetros de ejecución | DMD 0,016; 771 parches y 40 % de cobertura; 42 de 720 puntos imputados; 20 grupos; ben-ge-800 0,622 y 0,486; DeepLab 371 teselas y 131 ha por pliegue | `36_tablas_agregadas.py` | `parametros_ejecucion.csv` | agregado nuevo (cobertura, ben-ge y DeepLab leídos de `PREREGISTRO_redes_3m.md`, `PREREGISTRO_ssl_replica.md` y `resultados_informe2.md`) |
| G11. Duración de DeepLab | unos cinco minutos por red | ninguno | solo la bitácora de la tesis, que dice 5 minutos por pliegue | no reproducida |
| G12. EMIT | aumentos de F1 de 0,049 (degradado) y 0,040 (humedal) con la unión | `emit/02_emit_contrastes.py` | `emit/emit_contrastes_v11.csv` | discrepancia de redondeo: con los F1 publicados a tres decimales las restas dan 0,050 y 0,041; las predicciones sin redondear no están en disco |

El resto de las cifras de la prosa de Resultados, Discusión y anexos coincide con archivos ya publicados, entre ellos `delimitacion_2025.csv` y `cinco_clases/delimitacion_2025.csv` (534, 478 y 56 km²; 817 y 142 km²; recuperación del 98 al 91 % y del 92 al 78 %), `segunda_ronda/curva_humedal_820.csv` (F1 del humedal de 0,20 a 0,36 al pasar de 73 a 113 ejemplos), `separabilidad_historica/*` (AUC de 0,527 y 0,626; acuerdo de 52,5 %, κ = 0,40), `emit/*`, `redes_3m/*`, `eficiencia_etiquetas/*`, `preentrenamiento/*` y `cambio_2025_*`.

## Discrepancias encontradas

Se reportan sin modificar el manuscrito.

1. **EMIT** (Anexo A y Resultados): el manuscrito dice que el F1 del degradado aumentó 0,049 (de 0,516 a 0,566) y el del humedal 0,040 (de 0,393 a 0,434). Con los valores de `emit/emit_contrastes_v11.csv` las restas dan 0,050 y 0,041. Las cifras pueden provenir de los F1 sin redondear, pero `02_emit_contrastes.py` no guarda las predicciones y no es posible comprobarlo.
2. **Repetibilidad de troncos y copa** (Anexo A): el texto dice que no se evaluó la repetibilidad de los troncos ni de la fracción de copa porque no se registraron en las lecturas. `separabilidad_historica/resultado_repetibilidad.json` sí la registra: acuerdo de troncos 0,625 con κ = 0,045, y 40 pares de copa con diferencia mediana de 10 puntos y 65 % de pares dentro de 10 puntos.
3. **Vegetación flotante en la transferencia** (Anexo D): el texto dice que los 129 puntos de vegetación flotante se clasificaron como agua o humedal. Según `transferencia_2021_2025_flotante.csv`, con la entrada espectral 14 fueron a manglar y 3 a otro; con AlphaEarth, 7 y 2; con la unión, 8 y 1.
4. **Archivo del modo texto (corregido el 2026-12-08)**: `texto_2025_resumen_mangrove.csv` traía `f1_pixel_manglar = 1.0`, `precision_pixel = 1.0` y `recall_pixel = 1.0`, porque `16_texto_langsam.py` comparaba con el mapa final por píxel, entrenado con los mismos 720 puntos. El script ahora usa la predicción fuera de pliegue del brazo unión, con las etiquetas del mismo archivo; para las cifras del manuscrito, `CGSM_PIXEL_OOF` apunta a `informe2/v11_respaldo/pixel_2025_oof.csv` (etiquetas v1.1), y sin la variable lee el archivo junto al script y el CSV regenerado da 0,796, 0,775 y 0,817, igual que `agregados/texto_f1_manglar_pixel.csv` y el manuscrito; las columnas del texto y de la delimitación no cambiaron.
5. **Tabla D6**: la diferencia Geocluster − RF aparece como −0,090 y el archivo da −0,0905, que con half-up se redondea a −0,091.
6. **Duración de DeepLab** (Anexo D): el texto dice "unos cinco minutos por red"; la única fuente, la bitácora de la tesis, dice "unos 5 minutos por pliegue".

## Observaciones sobre el método de algunas cifras

- **Cobertura de INVEMAR**: 163 de 262 y 2 de 458 se obtienen consultando la celda de 10 m de INVEMAR rasterizado sobre la malla del mapa, como en `06_mapas.py`. Con la prueba de punto en polígono resultan 160 y 4.
- **Puntos fuera del corredor**: ninguno de los 116 puntos de otras clases fuera del corredor es manglar en el mapa por píxel v1.1 del modelo completo (`datos/v11_mapas/mapa_pixel_2025.tif`), que se entrenó con esos mismos puntos. En la predicción fuera de pliegue con la unión, 11 de los 116 se predicen como manglar.
- **Fracción de copa**: las cifras coinciden con las etiquetas v1.1 de la muestra ampliada (113 humedales y 131 degradados entre los 436 puntos). Con la clase guardada en `fraccion_copa_resultado_20261022.csv` (120 y 134) los porcentajes son 58,3 y 56,7 % sin copa, 36,7 y 34,3 % con 1 a 20 %, y 67,5 y 76,1 % con troncos.

## SLIC de 139 ha: 1.712 frente a 1.474 segmentos

El valor que corresponde a los segmentos usados es 1.712. La evidencia, en la carpeta informe2 del proyecto (sus `datos/` no se distribuyen), es la siguiente:

- `datos/segmentos_slic.tif` (2026-10-19 09:03:49) contiene 1.712 identificadores distintos de cero, con mediana de 129,47 ha (`agregados/segmentacion_objetos.csv`).
- `datos/segmentos_resumen.csv` (2026-10-18 20:50:49) es anterior al ráster. Su fila `segmentos_slic.tif,1474` (mediana de 136,17 ha) corresponde a la versión previa de SLIC, antes del cambio a SLICO que documenta el comentario de `02_segmentar.py`, línea 153. El resumen no se regeneró después, como confirma la ausencia de la fila de `slic_fino`.
- La caché que consumió la clasificación, `segmentos_puntos_slic.csv` (2026-10-19 09:17:29, 14 minutos después del ráster), contiene 519 segmentos con identificador máximo 1.710, mayor que 1.474, y sus 519 áreas coinciden con el ráster de 1.712 (diferencia máxima de 0,00 ha). La lee `03_clasificar_segmentos.py`, líneas 115 a 117, y `06_mapas.py`, línea 144, abre `segmentos_slic.tif` para el voto.
- "139 ha" es la escala objetivo: el dominio del mapa, de 204.320 ha (`agregados/texto_area_manglar.csv`), dividido entre 1.474 da 139 ha. Con 1.712 segmentos, el área media es de unos 119 ha y la mediana de 129 ha.

## Cifras no reproducidas

| Cifra | Dónde consta | Motivo |
|---|---|---|
| Estadística de las corridas de SAM (teselas, máscaras, fusiones, minutos) | solo en el manuscrito | salida de consola de `02_segmentar.py`; no hay registro en disco |
| 38 de 100 dirigidos bien clasificados; 18 y 17 humedales | `resultados/resultados_informe2.md`, línea 219 | el OOF v1.1 de 820 puntos no está en disco: `informe2_ampliada/pixel_2025_oof.csv` es la corrida v1.3 (89,6 % de etiquetas iguales a v1.1) y da 35 aciertos con la unión |
| Composición del lote de repetibilidad (14, 14, 12) | `protocolos/PROTOCOLO_repetibilidad.md` | recontarla exige abrir la clave cegada del lote |
| Unos cinco minutos por red en DeepLab | bitácora de la tesis (por pliegue) | tiempo de ejecución sin registro |
| F1 de EMIT sin redondear | ninguno | las predicciones fuera de pliegue no se guardaron |

## Regenerar las tablas agregadas

```
set INFORME2_DIR=<carpeta informe2>
python -X utf8 scripts/36_tablas_agregadas.py
```

`TESIS_DIR`, `PRA_DIR`, `INVEMAR_GEOJSON` y `AGREGADOS_DIR` permiten cambiar las demás rutas. El script necesita los datos por punto y los rásteres del proyecto, que no se distribuyen; publica solo conteos, porcentajes, medianas por clase y áreas totales. Con una etiqueta alterada a propósito en la copia de los puntos dirigidos, el bloque G3 marca siete comparaciones como `DISCREPA`.
