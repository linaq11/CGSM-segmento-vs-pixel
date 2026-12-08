# Segmento frente a píxel: familia de contrastes con Holm

Contraste primario declarado: slic_fino con la entrada s2_mas_alphaearth. Familia: 47 contrastes. DMD de la prueba: 0,016 de macro-F1 (potencia 0,80).

| Segmentador | Entrada | Contraste | macro-F1 píxel | macro-F1 brazo | Diferencia | p permutación | p Holm | Primario |
|---|---|---|---|---|---|---|---|---|
| slic_fino | s2_mas_alphaearth | segmento − pixel | 0.698 | 0.676 | -0.021 | 0.1865 | 1.0000 | sí |
| felz_025ha | alphaearth | segmento − pixel | 0.703 | 0.705 | +0.002 | 0.9135 | 1.0000 |  |
| felz_025ha | pixel_mas_segmento | pixel+segmento − pixel | 0.698 | 0.705 | +0.007 | 0.3295 | 1.0000 |  |
| felz_025ha | s2_mas_alphaearth | segmento − pixel | 0.698 | 0.702 | +0.005 | 0.6225 | 1.0000 |  |
| felz_025ha | s2_multitemporal | segmento − pixel | 0.645 | 0.645 | +0.000 | 1.0000 | 1.0000 |  |
| felz_1ha | alphaearth | segmento − pixel | 0.703 | 0.697 | -0.007 | 0.5150 | 1.0000 |  |
| felz_1ha | pixel_mas_segmento | pixel+segmento − pixel | 0.698 | 0.707 | +0.009 | 0.2530 | 1.0000 |  |
| felz_1ha | s2_mas_alphaearth | segmento − pixel | 0.698 | 0.690 | -0.007 | 0.6175 | 1.0000 |  |
| felz_1ha | s2_multitemporal | segmento − pixel | 0.645 | 0.640 | -0.005 | 0.7685 | 1.0000 |  |
| felz_ae_025ha | alphaearth | segmento − pixel | 0.703 | 0.686 | -0.017 | 0.1220 | 1.0000 |  |
| felz_ae_025ha | pixel_mas_segmento | pixel+segmento − pixel | 0.698 | 0.706 | +0.008 | 0.5270 | 1.0000 |  |
| felz_ae_025ha | s2_mas_alphaearth | segmento − pixel | 0.698 | 0.693 | -0.005 | 0.7250 | 1.0000 |  |
| felz_ae_025ha | s2_multitemporal | segmento − pixel | 0.645 | 0.659 | +0.014 | 0.3340 | 1.0000 |  |
| sam | alphaearth | segmento − pixel | 0.703 | 0.442 | -0.261 | 0.0000 | 0.0000 |  |
| sam | pixel_mas_segmento | pixel+segmento − pixel | 0.698 | 0.661 | -0.037 | 0.1295 | 1.0000 |  |
| sam | s2_mas_alphaearth | segmento − pixel | 0.698 | 0.464 | -0.234 | 0.0000 | 0.0000 |  |
| sam | s2_multitemporal | segmento − pixel | 0.645 | 0.381 | -0.265 | 0.0000 | 0.0000 |  |
| sam | voto_mayoria_union | voto por mayoria − pixel | 0.698 | 0.521 | -0.177 | 0.0000 | 0.0000 |  |
| sam_fino | alphaearth | segmento − pixel | 0.703 | 0.509 | -0.194 | 0.0000 | 0.0000 |  |
| sam_fino | pixel_mas_segmento | pixel+segmento − pixel | 0.698 | 0.676 | -0.021 | 0.2275 | 1.0000 |  |
| sam_fino | s2_mas_alphaearth | segmento − pixel | 0.698 | 0.509 | -0.189 | 0.0000 | 0.0000 |  |
| sam_fino | s2_multitemporal | segmento − pixel | 0.645 | 0.472 | -0.173 | 0.0000 | 0.0000 |  |
| sam_fino | voto_mayoria_union | voto por mayoria − pixel | 0.698 | 0.567 | -0.130 | 0.0000 | 0.0000 |  |
| slic | alphaearth | segmento − pixel | 0.703 | 0.478 | -0.225 | 0.0000 | 0.0000 |  |
| slic | pixel_mas_segmento | pixel+segmento − pixel | 0.698 | 0.707 | +0.010 | 0.5475 | 1.0000 |  |
| slic | s2_mas_alphaearth | segmento − pixel | 0.698 | 0.505 | -0.192 | 0.0000 | 0.0000 |  |
| slic | s2_multitemporal | segmento − pixel | 0.645 | 0.451 | -0.195 | 0.0005 | 0.0170 |  |
| slic | voto_mayoria_union | voto por mayoria − pixel | 0.698 | 0.487 | -0.210 | 0.0000 | 0.0000 |  |
| slic_025ha | alphaearth | segmento − pixel | 0.703 | 0.657 | -0.046 | 0.0015 | 0.0450 |  |
| slic_025ha | pixel_mas_segmento | pixel+segmento − pixel | 0.698 | 0.708 | +0.010 | 0.2585 | 1.0000 |  |
| slic_025ha | s2_mas_alphaearth | segmento − pixel | 0.698 | 0.681 | -0.017 | 0.2470 | 1.0000 |  |
| slic_025ha | s2_multitemporal | segmento − pixel | 0.645 | 0.626 | -0.020 | 0.2910 | 1.0000 |  |
| slic_025ha | voto_mayoria_union | voto por mayoria − pixel | 0.698 | 0.695 | -0.003 | 0.8065 | 1.0000 |  |
| slic_16ha | alphaearth | segmento − pixel | 0.703 | 0.585 | -0.118 | 0.0010 | 0.0310 |  |
| slic_16ha | pixel_mas_segmento | pixel+segmento − pixel | 0.698 | 0.696 | -0.002 | 0.9240 | 1.0000 |  |
| slic_16ha | s2_mas_alphaearth | segmento − pixel | 0.698 | 0.592 | -0.106 | 0.0005 | 0.0170 |  |
| slic_16ha | s2_multitemporal | segmento − pixel | 0.645 | 0.548 | -0.097 | 0.0020 | 0.0580 |  |
| slic_16ha | voto_mayoria_union | voto por mayoria − pixel | 0.698 | 0.597 | -0.101 | 0.0000 | 0.0000 |  |
| slic_4ha | alphaearth | segmento − pixel | 0.703 | 0.639 | -0.065 | 0.0005 | 0.0170 |  |
| slic_4ha | pixel_mas_segmento | pixel+segmento − pixel | 0.698 | 0.713 | +0.016 | 0.1960 | 1.0000 |  |
| slic_4ha | s2_mas_alphaearth | segmento − pixel | 0.698 | 0.658 | -0.039 | 0.0310 | 0.8370 |  |
| slic_4ha | s2_multitemporal | segmento − pixel | 0.645 | 0.608 | -0.038 | 0.1950 | 1.0000 |  |
| slic_4ha | voto_mayoria_union | voto por mayoria − pixel | 0.698 | 0.624 | -0.073 | 0.0000 | 0.0000 |  |
| slic_fino | alphaearth | segmento − pixel | 0.703 | 0.669 | -0.034 | 0.0665 | 1.0000 |  |
| slic_fino | pixel_mas_segmento | pixel+segmento − pixel | 0.698 | 0.696 | -0.002 | 0.8870 | 1.0000 |  |
| slic_fino | s2_multitemporal | segmento − pixel | 0.645 | 0.603 | -0.042 | 0.0775 | 1.0000 |  |
| slic_fino | voto_mayoria_union | voto por mayoria − pixel | 0.698 | 0.665 | -0.033 | 0.0050 | 0.1400 |  |
