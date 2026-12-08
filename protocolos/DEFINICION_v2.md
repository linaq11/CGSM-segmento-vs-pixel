# Definición v2.0 de la muestra 2025 (fijada por la intérprete, 2026-10-31)

Los 65 puntos de la revisión pasan a ser el lote de calibración de esta definición (decisión de Lina, 2026-10-31): se puede ajustar con ellos. **Superado por `PROTOCOLO_lectura_v2.md`, congelado el 2026-11-01.** Ante cualquier diferencia manda ese protocolo. Este archivo se conserva por la sección de alcance del reetiquetado. No modifica v1.1 ni v1.3: va en una columna aparte. Seis clases.

**Unidad.** Cuadrado de 10 m centrado en el punto, sobre imagen submétrica.
**Fecha de referencia.** 2025: la imagen útil más cercana a ese año. Las imágenes anteriores sirven para las columnas históricas.
**Imagen útil.** Una fecha con sombra de nube sobre el cuadrado no es útil. Si es la única, `no_se`.

## Definiciones

**Manglar intacto.** 70 % o más de copa verde sana en el cuadrado.

**Manglar degradado.** Menos de 70 % de copa sana, con estructura leñosa de manglar visible en la fecha de referencia: copas ralas, copas defoliadas o troncos.

**Humedal herbáceo.** Cubierta verde baja, continua, a ras del suelo, de textura fina y uniforme, sin copas, sin sombras y sin troncos.

**Regla práctica.** Si algo sobresale del suelo, sea copa, tronco o la sombra de un árbol que está dentro del cuadrado, hay estructura. Si es una cubierta continua a ras del suelo, no la hay.

**Historia (decisión de la intérprete, 2026-10-31).** La clase se decide solo por lo que se ve en la fecha de referencia. La historia queda como atributo aparte (`dosel_antes`, `dosel_despues`) y no cambia la clase, porque no todas las series alcanzan la mortalidad y los sensores de 2025 no ven la historia. Un claro sin estructura leñosa en la fecha de referencia se clasifica por su cobertura actual, aunque antes haya tenido copas.

## Lista de decisión

1. Agua abierta o vegetación flotante, sin estructura leñosa: se aplica el criterio vigente.
2. Copa sana de 70 % o más: `manglar_intacto`.
3. Con estructura leñosa dentro de una matriz de manglar: `manglar_degradado`, también si hay verde bajo debajo.
4. Con estructura leñosa fuera de una matriz de manglar: `otro`. Incluye potrero, borde de bosque seco y cultivo con árboles.
5. Sin estructura leñosa: la cobertura que domine (`humedal_herbaceo`, `agua` u `otro`).
6. Si no se puede decidir si es manglar: la clase más probable, `confianza` baja y nota que explique la duda.

## Precisiones

**Matriz de manglar.** Hay manglar en el entorno inmediato, unos 100 m, y el punto está en la zona inundable.

**Troncos.** `si`: en el cuadrado de 10 m hay 3 o más trazos gris-blancos ramificados que se distinguen uno por uno, sea un rodal denso o trazos sueltos. No basta uno: a 0,6 m son 2 o 3 píxeles que se confunden con raíz, tocón o ruido, y un tronco no cambia la firma de un píxel de 10 m. `no_se`: hay motas, puntos claros, textura granular o 1 o 2 trazos dudosos, pero no se distinguen trazos ramificados; va con `confianza` baja. Si `troncos` es `no_se` y no hay copas ralas, la clase es la de la cobertura que domina el cuadrado (`humedal_herbaceo`, `agua` u `otro`). Los troncos se leen en imagen submétrica, no en Planet.

**Prueba de verdeo (filtro de `si`).** Antes de dejar `si`, se mira el mismo sitio en otras fechas, solo para comprobar qué es la textura; la clase sigue saliendo de la fecha de referencia. La prueba solo puede bajar un `si`, nunca crear uno.

1. Si la textura se ve verde en una fecha posterior a la referencia, o en una fecha de los dos años anteriores, en otra estación: es vegetación viva. Va a `no` o `no_se`.
2. El verde en fechas más antiguas no descarta troncos: puede ser el mismo manglar antes de morir.
3. Si está sobre suelo seco, fuera de la zona inundable: `no_se` con `confianza` baja.

La elevación no se usa en esta prueba: GLO-30 es de 2011 a 2015 e incluye el dosel, de modo que un rodal que murió después sale alto, y en la muestra solo 122 de 316 puntos de manglar están entre 0,4 y 3 m.

**Sombras.** Cuenta solo la de un árbol dentro del cuadrado. No cuentan la de un árbol vecino ni la de una nube.

## Alcance del reetiquetado

Sin ver predicciones del modelo.

**Humedal y degradado v1.1:** todos los puntos.

**Intacto v1.1 (179 puntos, todos con fracción de copa):**

1. Cajas por debajo de 70 % (0, 1-20, 20-50 y 50-70): los 61 puntos.
2. Caja 70-80: los 31 puntos, porque está junto al corte. Las cajas de copa no permiten aplicar exactamente la franja de 55 a 85 %; estas dos últimas son su equivalente.
3. Caja 80-100: muestra aleatoria de 40 de los 87 puntos, con semilla fija. Con 0 cambios de clase, el resto se conserva. Con 1 o más, se revisan todos.

Límite declarado: si 4 de los 87 puntos estuvieran mal (5 %), una muestra de 40 hallaría al menos uno con probabilidad cercana a 92 %, frente a 65 % con 20. Con 0 de 40, el límite superior aproximado de la tasa es 7 %. Además, la fracción de copa registrada es total y v2.0 pide copa sana, de modo que una caja alta puede esconder copa defoliada.

**Columna `copa_sana`.** En cada punto revisado se anota el porcentaje de copa verde sana en tramos de 10 %, además de la clase. Si el corte de 70 % cambia por sensibilidad o revisión, se recalcula en la tabla sin volver a interpretar.

De 244 puntos de humedal y degradado con indicador, 176 tienen troncos y 68 no. Ese indicador no pedía un mínimo de tres, así que estas cifras son orientativas. El sorteo de puntos nuevos se define antes de reetiquetar, fuera de la reserva de validación, y debe asegurar suficientes humedales.

La repetición de 40 puntos mostró que la fracción de copa es estable a una caja de distancia y que el umbral de 70 % corta donde la lectura es menos estable. Los puntos cerca de ese corte llevan `confianza` media o baja.
