# Preregistro: preentrenamiento autosupervisado geocluster en la CGSM (paso 3 del Lab 3)

Escrito el 2026-11-06, antes de construir los parches y de entrenar. Destino: Informe 2 de Percepción Remota Avanzada, como extensión. No toca la tesis.

**Pregunta.** En la réplica, el preentrenamiento geocluster mejoró el ajuste de cobertura en ben-ge-800 (0,622 frente a 0,486, 4 de 5 semillas). Aquí se pregunta si un preentrenamiento del mismo tipo, hecho solo con parches sin etiqueta de la propia Ciénaga, mejora la clasificación de los 720 puntos de la muestra 2025 frente a la misma red inicializada al azar, en particular cuando hay pocas etiquetas. La pregunta secundaria es si la red preentrenada se acerca al Random Forest por píxel del Informe 2.

## Las cinco líneas

1. **Contraste principal:** red preentrenada con geocluster frente a la misma red al azar, con el mismo ajuste y los mismos puntos de entrenamiento. Los tamaños principales son n = 50, n = 100 y el total.
2. **Muestra y etiquetas:** 720 puntos de la muestra 2025 con `clase_final` v1.1 (`informe2/v11_respaldo/pixel_2025_oof.csv`), 6 clases. Los pliegues son los de `pliegue` (bloques de 12 km, k = 5) y el búfer es de 2,6 km. La v1.3 no se corre. La v2.0 se correrá como sensibilidad cuando esté congelada.
3. **Modelos:** ResNet18 con entrada de 24 canales en los dos brazos de red. La referencia es el Random Forest `s2_multitemporal` de 500 árboles de `27_eficiencia_etiquetas.py`, con las mismas submuestras.
4. **Estadístico:** macro-F1 fuera de pliegue sobre los 720 puntos, por repetición. La prueba es la permutación pareada por bloques de 12 km sobre la repetición mediana, con 2.000 permutaciones, y corrección de Holm sobre las tres pruebas principales.
5. **Contrapruebas:** (a) la exactitud del pretexto en parches reservados debe superar claramente el azar (1/20); (b) un brazo de control se preentrena con las etiquetas de grupo barajadas; (c) la definición de bloques se reconstruye y tiene que devolver el `bloque12` de los 720 puntos sin un solo desacuerdo.

## Datos

- **Imagen:** los cuatro compuestos trimestrales de 2025 del cubo (`informe2/datos/s2_2025_q1.tif` a `q4.tif`), con las bandas B2, B3, B4, B8, B11 y B12. Se apilan en 24 canales, en EPSG:9377 a 10 m. La normalización usa media y desviación por canal calculadas en los parches de preentrenamiento de cada pliegue.
- **Parche:** 24 × 24 píxeles, es decir 240 m, centrado en el punto o en la celda. La etiqueta del punto corresponde al píxel central.
- **Conjunto de pretexto por pliegue k:** todas las celdas de una rejilla regular de 24 píxeles sobre la malla del cubo, con al menos el 90 % de píxeles válidos en los cuatro trimestres. Se excluyen tres grupos de celdas:
  1. Las celdas cuyo centro cae dentro de la reserva de validación de la tesis (`AVANCE TESIS/MUESTRA_2025/reserva_validacion.geojson`), en todos los pliegues.
  2. Las celdas cuyo centro cae en un bloque de 12 km que contenga puntos de prueba del pliegue k.
  3. Las celdas a menos de 2,6 km de cualquier punto de prueba del pliegue k.

  De este modo, el pretexto nunca ve la zona de prueba. Así se evita la posible fuga que quedó abierta en la réplica con ben-ge-s.
- **Pretexto geocluster:** k-medias con k = 20 sobre las coordenadas del centro de las celdas del conjunto de cada pliegue, con semilla 20261106. La red aprende a predecir el grupo. El 10 % de las celdas, sorteado, se reserva para medir la exactitud del pretexto.

## Entrenamiento

- **Arquitectura:** `torchvision.models.resnet18` con `conv1` cambiado a 24 → 64 canales, núcleo 3, paso 1 y relleno 1. El resto queda igual. La misma arquitectura sirve a los tres brazos de red.
- **Preentrenamiento:** 50 épocas, Adam con lr 1e-3, lotes de 256, giros y rotaciones de 90°. Uno por pliegue.
- **Control con etiquetas barajadas:** el mismo preentrenamiento, pero con los identificadores de grupo permutados entre celdas con la misma semilla. Así la red ve las mismas imágenes y el mismo número de pasos sin información geográfica. Si este brazo ayuda tanto como el geocluster, la ganancia se atribuye a la exposición a la imagen o a la normalización, no al pretexto.
- **Ajuste:** se reemplaza la capa final por una de 6 clases y se entrena toda la red durante 30 épocas fijas, con Adam lr 1e-3, lotes de 32, entropía cruzada sin pesos y las mismas rotaciones. No hay parada temprana: no se usa ningún dato del pliegue de prueba para decidir nada.
- **Submuestras:** la función `submuestra` y las semillas `[20261007, rep, k, n]` de `27_eficiencia_etiquetas.py`. Los tamaños son n = 25, 50, 100, 200 y el total, con 5 repeticiones. El RF `s2_multitemporal` se vuelve a entrenar dentro del mismo guion con esas submuestras, porque en `_eficiencia_ckpt/` no quedaron guardadas las repeticiones de la v1.1. Así la comparación con el RF es pareada.
- **Semillas de red:** `torch.manual_seed(20261106 + rep)` en el ajuste. El preentrenamiento usa una semilla por pliegue y se comparte entre repeticiones.

## Reglas de decisión, fijadas antes de ver resultados

En cada n principal (50, 100 y el total), la diferencia es geocluster menos aleatorio:

- **"El preentrenamiento ayuda en n"** si la diferencia media de macro-F1 entre repeticiones es mayor que 0,03, el geocluster supera al aleatorio en al menos 4 de 5 repeticiones y la permutación por bloques de la repetición mediana da p < 0,05 después de Holm.
- **"Sin ventaja"** si no se cumple alguna de las tres condiciones.
- **Lectura conjunta:** el preentrenamiento es "más eficiente en etiquetas" si ayuda en 50 o 100 y no en el total; es "ventaja persistente" si ayuda también en el total.
- **Atribución al pretexto:** la ventaja se atribuye a la información geográfica solo si el geocluster supera además al control barajado con la misma regla. Si no lo supera, se escribe que la ganancia viene de preentrenar con imágenes de la zona y no del pretexto.
- **Frente al RF (secundaria, sin corrección):** con el total de etiquetas, la red preentrenada "iguala" al RF si la permutación por bloques da p ≥ 0,05, y queda "por debajo" o "por encima" según el signo cuando p < 0,05. Es la misma regla de la tercera extensión del Informe 2.

Se informan el macro-F1 por brazo y n, con mediana y rango de las 5 repeticiones, el F1 por clase con el total, y la exactitud del pretexto por pliegue.

## Expectativa y límites, declarados antes

- **Expectativa:** en el Informe 2 las redes quedaron por debajo del píxel. DeepLabV3+ dio 0,454 y 0,518 (`deeplab_2025_resumen*.csv`). A 3 m, sobre 538 puntos, UNet++ dio 0,509 frente a 0,572 del píxel (`redes3m_2025_resumen.csv`). No hay razón para esperar que esta red supere al RF. La pregunta principal es entre las dos inicializaciones.
- **Potencia:** con 5 repeticiones, la regla de 4 de 5 es una condición mínima (6/32 ≈ 0,19 por azar si la dirección está fijada). Por eso la decisión exige además la permutación por bloques.
- **Alcance del pretexto:** un geocluster dentro de 2.042 km² separa regiones de unos 100 km². Puede aprender diferencias de paisaje entre sectores más que rasgos de cobertura. Ese riesgo es justamente lo que mide el control barajado.
- **Ventana:** un parche de 240 m mezcla coberturas en los bordes. La ventana no se ajusta después de ver resultados. Si se quiere probar otra, va en un preregistro aparte.

## Implementación prevista

Carpeta `ssl_replica/cgsm/`:
- `10_parches_cgsm.py`: rejilla, exclusiones, k-medias y parches de puntos. Incluye la contraprueba (c).
- `11_pretexto.py`: preentrenamiento geocluster y barajado por pliegue, con su exactitud reservada.
- `12_ajuste.py`: los tres brazos de red por pliegue, n y repetición. Es reanudable.
- `13_pruebas.py`: reglas, Holm y comparación con el RF.

**Notas del 2026-11-06, escritas antes de la corrida completa y sin ver resultados:**
- Los parches de 3 de los 720 puntos tienen el píxel central sin dato en algún trimestre, y 42 tienen el parche incompleto (fracción válida mínima 0,02). Se conservan los 720. Los píxeles sin dato quedan en 0 después de normalizar, es decir, en la media del canal. La decisión no se tomó después de mirar resultados. El RF usa sus propias variables y no se ve afectado.
- En el ajuste se omite un lote cuando queda con un solo ejemplo, porque BatchNorm no admite lotes de 1.
- Hay 34.863 celdas válidas, de las cuales 5.203 están en la reserva. El conjunto de pretexto por pliegue tiene entre 18.811 y 24.356 celdas, con distancia mínima a la prueba de 2.600 m. La contraprueba (c) dio 0 desacuerdos; con la rejilla corrida 1 km dio 46, así que la comprobación falla cuando debe.
- El piloto tomó 5 épocas de pretexto. La exactitud reservada fue 0,782 en el geocluster y 0,054 en el barajado, con azar en 0,05. El piloto no entra en el resultado: sus modelos llevan el sufijo `_piloto`.

## Resultado (2026-11-06)

**Corrida.** Los 10 preentrenamientos se completaron. El ajuste se cayó dos veces por falta de memoria del equipo: una vez en el arranque del pretexto y otra en el pliegue 3, ambas con la RAM libre por debajo de 1 GB. Como el guion es reanudable, se retomó sin repetir lo ya guardado, y el procedimiento no cambió. `oof_ssl_cgsm.csv` tiene 72.000 filas: 720 puntos × 5 tamaños × 5 repeticiones × 4 brazos. Las salidas son `cgsm/ssl_cgsm_{resumen,pruebas,clases}.csv` y `ssl_cgsm_resultado.json`.

**Contrapruebas.**
- (a) Exactitud del pretexto en las celdas reservadas: geocluster 0,858 a 0,905, barajado 0,051 a 0,067, con azar en 0,05.
- (c) Definición de bloques: 0 desacuerdos en los 720 puntos.
- RF de referencia: reproduce la curva de `27_eficiencia_etiquetas.py` con v1.1 (5 frente a 20 repeticiones):

  | n | Aquí | Curva de 27 |
  |---|---|---|
  | 25 | 0,434 | 0,440 |
  | 50 | 0,504 | 0,482 |
  | 100 | 0,534 | 0,521 |
  | 200 | 0,533 | 0,532 |
  | Total | 0,578 | 0,577 |

  Todos los valores de aquí caen dentro del intervalo del 95 % de la curva.

**Macro-F1 fuera de pliegue (mediana de 5 repeticiones, entre paréntesis el mínimo y el máximo).**

| n | Geocluster | Barajado | Aleatorio | RF s2_multitemporal |
|---|---|---|---|---|
| 25 | 0,343 (0,302–0,408) | 0,364 | 0,367 | 0,434 |
| 50 | 0,364 (0,350–0,415) | 0,391 | 0,371 | 0,504 |
| 100 | 0,417 (0,385–0,433) | 0,412 | 0,473 | 0,534 |
| 200 | 0,444 (0,381–0,500) | 0,443 | 0,485 | 0,533 |
| Total (≈ 500) | 0,487 (0,473–0,504) | 0,489 | 0,489 | 0,578 |

**Reglas preregistradas.**
- Contraste principal, geocluster − aleatorio:
  - n = 50: +0,006, 2 de 5 a favor, p de Holm 1,00.
  - n = 100: −0,056, 0 de 5 a favor, p 0,14 y p de Holm 0,42.
  - Total: −0,010, 2 de 5 a favor, p de Holm 1,00.
- Ninguno cumple, de modo que la lectura es **"sin ventaja"**: el preentrenamiento geocluster con parches de la CGSM no mejoró la clasificación de los 720 puntos con ningún número de etiquetas.
- Atribución, geocluster − barajado: −0,008, −0,011 y −0,002. Tampoco cumple, así que el pretexto geográfico no agrega nada sobre preentrenar con imágenes de la zona sin información de lugar.
- Secundaria, geocluster frente al RF con todas las etiquetas: −0,090, 0 de 5 a favor, p 0,003. La red queda **por debajo** del RF, en la misma dirección que las redes de la tercera extensión del Informe 2.

**F1 por clase con todas las etiquetas (media de las repeticiones).** El RF supera a los tres brazos de red en las seis clases. En humedal herbáceo ningún brazo pasa de 0,26.

**Lectura.** El pretexto se aprendió bien: la red reconoce el sector de la Ciénaga con exactitud de 0,86 a 0,90. Sin embargo, esa capacidad no se traslada a la cobertura. Esto es compatible con el riesgo declarado antes de correr: dentro de 2.042 km², el geocluster aprende diferencias de paisaje entre sectores, y esas diferencias no separan las clases de la muestra. Con n = 100 el brazo preentrenado quedó por debajo del aleatorio en las 5 repeticiones (−0,056). Puede tratarse de transferencia negativa, pero la prueba no lo sostiene (p de Holm 0,42) y no se afirma. La conclusión de ben-ge-800, donde el preentrenamiento ayudaba, no se transfiere a la CGSM con este pretexto, esta ventana de 240 m y esta muestra.

Antes de la corrida completa se hizo un piloto con un pliegue, n = 100 y una repetición, para medir tiempos y revisar que la exactitud del pretexto no sea la del azar. El piloto no se usa en el resultado.
