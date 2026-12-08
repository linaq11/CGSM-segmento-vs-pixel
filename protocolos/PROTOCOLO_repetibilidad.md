# Protocolo: repetibilidad de la lectura antes de v2.0 (2026-10-31, antes de leer)

1. **Pregunta.** La revisión de 65 puntos no se repitió frente a las lecturas anteriores, con imágenes distintas. ¿Con una imagen fija y la definición v2.0, la lectura se repite? Sin esa condición, reetiquetar unos 410 puntos no sirve.

2. **Lote.** 40 puntos sorteados con semilla fija y por estrato entre humedal (14), degradado (14) e intacto (12) v1.1, fuera de los 65 ya revisados, sin id ni clase. El primer sorteo sin estratos dio solo 6 degradados y se repitió con estratos antes de cualquier lectura. Dos pasadas con códigos y orden distintos, separadas por al menos 3 días.

3. **Imagen base.** Imagen de 2025 si existe en Google Earth; si no, la de 2023. En cada punto se usa la misma imagen en las dos pasadas: la fecha de la pasada 1 se copia a la pasada 2.

4. **Lectura.** Planet no se usa para troncos, porque a 3 m no los resuelve. Según `PROTOCOLO_lectura_v2.md`, sobre la imagen base: clase, troncos, vegetación rasa, copa sana en tramos de 10 %, confianza. La historia no se usa para la clase; solo se miran otras fechas para la prueba visual de verdeo, y esas fechas se anotan en `nota`. El asistente no comenta puntos.

5. **Regla, fijada ahora.** La lectura es suficiente para reetiquetar si el acuerdo entre pasadas de la clase es ≥ 80 % con kappa ≥ 0,70, el de troncos tiene kappa ≥ 0,70, y `copa_sana` difiere en 10 puntos o menos en al menos 80 % de los puntos. Si no se cumple, no se reetiqueta con esa definición: se simplifica o se reporta que la clase no es repetible. Con 40 puntos el intervalo es amplio, de modo que el resultado es indicativo.
