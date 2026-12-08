# Preregistro: réplica del Lab 3 (aprendizaje autosupervisado) del tutorial IGARSS 2023

Escrito el 2026-11-04, antes de ejecutar el cuaderno.

**Fuente.** `original/lab_ssl.ipynb`, del repositorio HSG-AIML/IGARSS2023_EfficientDeepLearningEO (licencia BSD-3, `original/LICENSE`). Datos: ben-ge-800, con 800 parches de 120 x 120 px de Sentinel-2, Sentinel-1, ESA WorldCover y metadatos, partidos en 600 de entrenamiento, 100 de validación y 100 de prueba con semilla 42.

**Valores de referencia.** Son las salidas guardadas en el propio cuaderno. Las salidas incluyen la prueba con 100 parches, salvo el contraste, que con `drop_last` deja 96.

| Paso | Exactitud publicada |
|---|---|
| Pretexto geocluster (20 clases) desde cero, 5 épocas | 0,13 |
| Checkpoint geocluster de 50 épocas (`geocluster_50ep_ben-ge-s.ckpt`) | 0,52 |
| Cobertura (11 clases WorldCover) ajustando desde el checkpoint geocluster, 5 épocas | 0,70 |
| Cobertura por sondeo lineal sobre el codificador S2 del contraste S1/S2 | 0,427 |

El inpainting y el MAE no publican métrica de prueba. Se comparan solo de forma cualitativa: la reconstrucción tiene que verse.

**Criterio de reproducción.** Un valor se da por reproducido si la réplica queda a 0,10 o menos del publicado. Ese margen equivale a unos dos errores estándar binomiales con n = 100 y p cercano a 0,5. Cualquier otro resultado se reporta como no reproducido, con la diferencia.

**Limitaciones declaradas de antemano.**

1. Con torch 2.14 y la misma semilla, la partición puede no coincidir con la de Colab (torch 2.0). Se guardan los `patch_id` de prueba de la réplica para documentarlo.
2. El checkpoint geocluster se entrenó en ben-ge-s, un conjunto mayor. Si ben-ge-s contiene parches de la prueba de ben-ge-800, el 0,52 y el 0,70 estarían inflados. Sin la lista de ben-ge-s no se puede verificar.

**Enmienda del 2026-11-04, antes de ejecutar.** El Drive del tutorial ya no entrega `ben-ge-800.tar.gz`. Se toma de Zenodo (registro 12941231, autor M. Mommert, CC-BY-4.0, md5 09d98ea227377a0372921ce68ae9dff4). Antes de correr se comprueba que sus 800 `patch_id` coincidan con los del CSV de geoclusters del tutorial. Si no coinciden, la réplica se declara no comparable. Los tres checkpoints del Lab 3 sí bajaron del Drive original.

**Resultado de la réplica (2026-11-04).** El cuaderno se ejecutó completo en la RTX 4060 (`replica/lab_ssl_ejecutado.ipynb`, 0 celdas con error), con los parches listados en `replica/lab_ssl_ejecutado_parches.txt`. La comparación está en `replica/comparacion_lab3.csv`, generada por `01_comparar.py`, que se probó antes contra el original consigo mismo (diferencia 0) y contra una copia con una cifra alterada (la marcó como no reproducida).

| Paso | Publicado | Réplica | Diferencia |
|---|---|---|---|
| Geocluster desde cero, 5 épocas | 0,13 | 0,14 | +0,01 |
| Checkpoint geocluster | 0,52 | 0,52 | 0,00 |
| Cobertura ajustada desde geocluster, 5 épocas | 0,70 | 0,63 | −0,07 |
| Sondeo lineal del contraste S1/S2 | 0,427 | 0,427 | 0,000 |

Los cuatro valores quedan dentro de ±0,10, así que se reproducen 4 de 4. El checkpoint y el sondeo lineal dan la cifra exacta, y eso indica que las particiones de prueba coinciden con las de Colab, porque la primera solo depende de la partición y la segunda del checkpoint más 5 épocas de una capa lineal. La figura del MAE muestra el mismo parche de prueba que la publicada, lo que confirma la partición inicial.

Se agregaron dos parches durante la ejecución, documentados en `00_ejecutar_notebook.py`. El primero quita PROJ_LIB del entorno del kernel, solo por velocidad. El segundo es para el MAE. El cuaderno publicado no se ejecutó de arriba abajo: la sección MAE tiene contadores 13 a 16 y 58 a 69. En orden lineal, el MAE heredaba el data_module del sondeo lineal, con 13 bandas, y fallaba. Antes del MAE se rehace la partición inicial del cuaderno. La primera ejecución, con ese error, quedó como `replica/*_corrida1*`.

El MAE no tiene métrica publicada, así que la comparación es cualitativa. En las dos figuras, después de 15 épocas los parches tapados se rellenan con un fondo casi uniforme, sin reconstruir la escena. Las curvas de MSE terminan en el mismo orden: 0,0085 la publicada y unos 0,011 la réplica. Sin embargo, la publicada empieza en 0,04 y la réplica en 0,30. Eso es compatible con que el MAE publicado se hubiera entrenado antes en la misma sesión, como sugieren los contadores repetidos, pero no se puede verificar.

**Extensión posterior (paso 2).** Se corre después de la réplica y no forma parte de ella. Compara la cobertura ajustada desde el checkpoint geocluster contra la misma ResNet18 inicializada al azar, con el mismo presupuesto de 5 épocas y 5 semillas (42, 0, 1, 2, 3). La frase "el preentrenamiento ayuda" solo se escribe si la diferencia media es mayor que cero y aparece en al menos 4 de las 5 semillas. Si no se cumple, se reporta que la diferencia es indistinguible del ruido de semilla.

**Diseño concreto del paso 2, fijado el 2026-11-04 antes de correrlo.** Los dos brazos ejecutan las mismas celdas del cuaderno original, con `REPLICA_SOLO`: preparación de datos y clases (9 a 16, 22 y 23), el modelo de la celda 24 (ResNet18 con `conv1` de 12 bandas y stride 3) y el ajuste de cobertura (37 a 39 y 41). La única diferencia es que el brazo "geocluster" ejecuta además la celda 32, que carga el checkpoint, y el brazo "aleatorio" no la ejecuta. No se usa la variante aleatoria comentada de la celda 36, porque cambia la arquitectura de `conv1` (stride 2, padding 3) y mezclaría el efecto del preentrenamiento con el de la arquitectura. Las celdas 25 a 29, que entrenan el pretexto 5 épocas, se omiten en los dos brazos. Por eso el brazo geocluster con semilla 42 no tiene por qué dar exactamente el 0,63 de la réplica: las barajadas del entrenamiento consumen otra secuencia aleatoria. Las semillas son 42, 0, 1, 2 y 3, y la semilla cambia la partición y la inicialización.

**Resultado del paso 2 (2026-11-05).** Las 10 corridas están en `extension/lulc_{geocluster,aleatorio}_semilla_{42,0,1,2,3}.ipynb` y terminaron con 0 celdas con error. Se comprobó en los cuadernos ejecutados que los dos brazos difieren solo en la carga del checkpoint: los cinco del brazo geocluster tienen 17 celdas de código y nombran `geocluster_50ep`, y los cinco del brazo aleatorio tienen 16 y no lo nombran. La métrica es la exactitud de prueba de la celda 41, con 100 parches.

| Semilla | Geocluster | Aleatorio | Diferencia |
|---|---|---|---|
| 42 | 0,65 | 0,36 | +0,29 |
| 0 | 0,63 | 0,42 | +0,21 |
| 1 | 0,66 | 0,60 | +0,06 |
| 2 | 0,59 | 0,60 | −0,01 |
| 3 | 0,58 | 0,45 | +0,13 |
| Media | 0,622 | 0,486 | +0,136 |

La diferencia media es positiva y el brazo geocluster supera al aleatorio en 4 de las 5 semillas, de modo que se cumple el criterio preregistrado y puede escribirse que el preentrenamiento geocluster ayuda en esta tarea. El efecto es estable en el brazo preentrenado, que varía entre 0,58 y 0,66, mientras que el brazo aleatorio va de 0,36 a 0,60. Por eso el tamaño de la ventaja depende mucho de la semilla y va de −0,01 a +0,29.

La afirmación tiene tres límites. En primer lugar, la dirección se fijó de antemano, pero 4 de 5 semillas a favor ocurrirían por azar con probabilidad 6/32 ≈ 0,19 si los dos brazos fueran equivalentes; el criterio es una condición mínima y no una prueba de significancia. En segundo lugar, sigue abierta la limitación 2: el checkpoint se entrenó en ben-ge-s, y si ese conjunto contiene parches de la prueba de ben-ge-800, parte de la ventaja sería fuga y no generalización. Sin la lista de ben-ge-s no se puede descartar. En tercer lugar, la comparación vale para 5 épocas de ajuste y 600 parches de entrenamiento; con más épocas o más datos, la distancia entre los dos brazos podría reducirse.
