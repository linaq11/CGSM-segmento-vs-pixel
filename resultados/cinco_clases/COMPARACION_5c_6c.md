# Cinco clases frente a seis clases, etiquetas v1.1 (2026-11-19)

Fuentes: cinco clases en `cinco_clases/` (corridas 32, 03, 05 y 06 del 2026-11-18 y 19); seis clases en `v11_respaldo/` (las cifras que reporta el Informe). Los archivos de seis clases de la raíz de `informe2/` son de v1.3 y no entran en esta comparación.

## Línea base por píxel (macro-F1 fuera de pliegue)

| Entrada | 5 clases | 6 clases |
|---|---|---|
| Espectral multitemporal | 0,645 | 0,580 |
| AlphaEarth 2025 | 0,703 | 0,595 |
| Unión | 0,698 | 0,591 |

AlphaEarth − espectral: +0,058 (p = 0,006) en cinco clases; +0,015 (p = 0,46) en seis.

## Segmento frente a píxel

| | 5 clases | 6 clases |
|---|---|---|
| Contraste primario, SLIC 1 ha, unión | −0,021 (p = 0,19; Holm 1,0) | −0,012 (p = 0,48) |
| Familia declarada | 47 contrastes (10 segmentadores + voto) | 35 contrastes (7 segmentadores + voto) |
| Significativos tras Holm, familia declarada | 18, todos con el segmento por debajo | 19, todos con el segmento por debajo |
| Significativos tras Holm, mismos 35 contrastes | 19 | 19 |
| Mayor diferencia a favor del segmento | +0,016 (no significativa) | +0,020 (no significativa) |
| Voto por mayoría frente a píxel | −0,210 a −0,003 | −0,197 a +0,001 |

## Borde e interior, SLIC 1 ha, entrada unión (macro-F1 píxel → segmento)

| Grupo | 5 clases | 6 clases |
|---|---|---|
| Borde (n = 208) | 0,538 → 0,487 (−0,051) | 0,453 → 0,413 (−0,040) |
| Interior (n = 512) | 0,739 → 0,728 (−0,011) | 0,626 → 0,634 (+0,008) |

## Delimitación del mapa por píxel frente a INVEMAR, corredor de 1 km

En cinco clases el manglar es solo el intacto; en seis, intacto + degradado.

| | 5 clases | 6 clases |
|---|---|---|
| Manglar del mapa en el corredor | 47.797 ha | 67.521 ha |
| Manglar del mapa fuera del corredor | 5.635 ha | 14.191 ha |
| Jaccard en el corredor | 0,576 | 0,461 |
| Manglar de INVEMAR recuperado | 0,913 | 0,983 |
| Mediana de distancia mapa → INVEMAR | 42 m | 122 m |

Frente a GMW 2020 en el corredor: Jaccard 0,571 (5 clases) y 0,538 (6 clases); manglar de GMW recuperado 0,782 y 0,919.

## Lectura

El veredicto del informe no cambia con la leyenda: el segmento nunca supera al píxel, y las pérdidas significativas son las mismas en número. La delimitación mejora en Jaccard y en distancia, pero a costa de recuperar menos manglar de referencia (INVEMAR 0,913 frente a 0,983; GMW 0,782 frente a 0,919), porque el mapa de cinco clases deja fuera el manglar abierto. Parte de la mejora es esperable por definición: INVEMAR y GMW cartografían sobre todo el manglar con dosel.
