# Análisis de resultados

¿Cuánto se ahorra en la planificación del SEN si el modelo elige dónde van los data centers, frente a ubicarlos donde dicen las proyecciones? Switch 2.0.9 sobre la red de 31 zonas de la PELP 2023–2027 (Carbono Neutralidad), 4 períodos (2025–2035) y 12 días típicos de 24 horas. El período 2025 no tiene inversión, y la flota real desde 2024 (10,3 GW de baterías y 5,1 GW de solar FV) entra como costo hundido ([DATOS_Y_SUPUESTOS.md, sección 4.4](DATOS_Y_SUPUESTOS.md#44-flota-real-desde-2024); [FORMULACION.md, sección 4.9](FORMULACION.md#49-primer-período-sin-inversión)). Costos en valor presente (VP) a 2025 con tasa de 6 %, en millones de USD (MMUSD).

Cada cifra sale de una tabla de `resultados/tablas/`, indicada en cada sección. El modelo está en [FORMULACION.md](FORMULACION.md) y las entradas en [DATOS_Y_SUPUESTOS.md](DATOS_Y_SUPUESTOS.md).

**Casos.** `SIN_DC` es Carbono Neutralidad sin data centers proyectados. Cada uno de los 4 escenarios de data centers se resuelve dos veces:

- **Base:** los data centers en las zonas que indica la proyección.
- **Libre:** los mismos MW en los mismos períodos; el modelo elige la zona de lo que se agrega desde 2030 entre las 26 barras candidatas. Lo de los períodos 2025 y 2027 queda en su zona proyectada y un data center no se traslada. La sección 7 deja elegir desde 2027.

**Definiciones.** *Costo extra* = costo del caso − costo de `SIN_DC`. *Ahorro* = costo base − costo libre. *Reubicable* = la demanda que se agrega después de 2027, el último período antes de 2030; es la única que el caso libre puede mover.

---

## 1. Resumen de hallazgos

1. **Ubicar bien ahorra 30,9, 65,6, 118,6 y 394,9 MMUSD** en PELP E2, CEN, PELP N1 y PROPIO. Es entre el 5,1 % y el 15,1 % del costo extra que agregan los data centers, y entre el 0,21 % y el 2,31 % del costo total del sistema.
2. **El ahorro por MWh reubicado es de 7,3 a 8,4 USD/MWh en los 4 escenarios.** El ahorro relativo sigue a la parte reubicable de la energía de data centers en VP: CEN, PELP E2, PELP N1 y PROPIO, con el 27 %, el 44,5 %, el 45,4 % y el 64 %, ahorran el 5,1 %, el 9,3 %, el 10,8 % y el 15,1 % del costo extra.
3. **Lo reubicable va al sur:** todo en PELP E2, CEN y PELP N1, sobre todo a Nueva Ancud, y el 90 % en PROPIO, que pone el 9 % en Parinas (norte grande) y el 0,5 % en Mulchén. En 2033, sin data centers, abastecer 1 MW plano cuesta 20,9–22,3 USD/MWh en el sur y 31,4 en las zonas proyectadas.
4. **El ahorro es sobre todo combustible:** del 69 % al 108 % en PELP E2, CEN y PELP N1, y el 40 % en PROPIO, donde el 47 % es menor inversión. Con la ubicación óptima se construye más eólica, menos solar FV y bombeo, y entre 0,15 y 1,16 GW menos de transmisión.
5. **La expansión eficiente es eólica y solar sobre la flota real de baterías.** Sin data centers, en 2033 eólica y solar dan el 84,9 % de la generación y las renovables el 97,5 %. En los 9 casos el modelo invierte solo en eólica, solar FV y bombeo; no agrega baterías.
6. **La ubicación óptima reduce las emisiones acumuladas 2025–2035 entre 0,6 y 3,1 Mt CO₂.** Vertimiento solar y eólico en 2033: 3,5–3,7 % en PELP E2, CEN y PELP N1, con o sin reubicación; en PROPIO baja de 4,4 % a 4,2 %.
7. **Con la ubicación libre desde 2027, el ahorro sube a 89,4, 217,8, 202,8 y 632,0 MMUSD** (17,1–26,9 % del costo extra): lo de 2027 va a Parinas y lo de 2030 en adelante, sobre todo al sur.
8. **Con la eólica candidata 10 % más cara, el ahorro baja a 29,6, 62,2, 112,5 y 371,8 MMUSD** (4,8–13,8 % del costo extra) y lo reubicable sigue yendo al sur.
9. **Cada corrida tarda entre 5,3 y 6,0 minutos;** entre el 45 % y el 49 % es Gurobi (presolve, barrera y crossover).

---

## 2. Escenarios de data centers

Demanda de data centers que se agrega al modelo, en MW medios: carga plana, el mismo valor en todas las horas de cada período. Los data centers que ya operan están dentro de la demanda de la PELP y no se agregan. El origen de cada escenario está en [DATOS_Y_SUPUESTOS.md, sección 8](DATOS_Y_SUPUESTOS.md#8-data-centers).

| Escenario | Fuente | Zonas de la proyección |
|---|---|---|
| PELP E2 | PELP 2028–2032, escenario E2 | Polpaico 500, Quillota 500 |
| CEN | Proyección de Demanda 2026–2046 del Coordinador | Polpaico 500, Quillota 500 |
| PELP N1 | PELP 2028–2032, escenario N1 | Polpaico 500, Quillota 500, Kimal 220 |
| PROPIO | Solicitudes de conexión vigentes ante el Coordinador | Polpaico 500, Alto Jahuel 500, Quillota 500 |

| Escenario | 2025 | 2027 | 2030 | 2033 | GWh/año en 2033 | Reubicable en 2033 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| PELP E2 | 0 | 99 | 211 | 252 | 2.204 | 153 MW (61 %) |
| CEN | 138 | 382 | 612 | 678 | 5.938 | 296 MW (44 %) |
| PELP N1 | 38 | 324 | 661 | 927 | 8.117 | 603 MW (65 %) |
| PROPIO | 20 | 460 | 1.818 | 2.150 | 18.838 | 1.644 MW (76 %) |

Tablas: `escenarios_dc.csv`, `escenarios_dc_resumen.csv`. Desde 2031, la capacidad de CEN crece 3 % anual. Desde 2033, la demanda total de data centers de PROPIO crece 3 % anual, y ese crecimiento es reubicable. PELP E2 y PELP N1 siguen la trayectoria de la PELP. PROPIO incluye carga fija (llenado de campus ya conectados en Polpaico y Alto Jahuel), que no se mueve en ningún caso: 12 MW medios en 2025, 69 en 2027 y 115 desde 2030.

![Trayectorias de demanda de data centers](../resultados/figuras/i_demanda_dc.png)

Lo de los períodos 2025 y 2027 queda comprometido en las zonas proyectadas: 382 de los 678 MW de 2033 en CEN, 99 de 252 en PELP E2, 324 de 927 en PELP N1 y 507 de 2.150 en PROPIO (con la carga fija). CEN tiene la menor parte reubicable, el 44 %, y PROPIO la mayor, el 76 %.

---

## 3. Costo extra y ahorro

El sistema sin data centers cuesta **14.515,7 MMUSD**.

| Escenario | Costo base | Costo libre | Extra base | Extra libre | Ahorro | Ahorro / extra | Ahorro / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PELP E2 | 14.847,9 | 14.817,0 | 332,2 | 301,4 | 30,9 | 9,3 % | 0,21 % |
| CEN | 15.792,6 | 15.727,0 | 1.276,9 | 1.211,3 | 65,6 | 5,1 % | 0,42 % |
| PELP N1 | 15.617,0 | 15.498,5 | 1.101,4 | 982,8 | 118,6 | 10,8 % | 0,76 % |
| PROPIO | 17.132,6 | 16.737,7 | 2.616,9 | 2.222,0 | 394,9 | 15,1 % | 2,31 % |

![Costo extra y ahorro por escenario](../resultados/figuras/a_costo_extra_y_ahorro.png)

Por MWh, con la energía también en VP 2025:

| Escenario | Energía DC (TWh VP) | Extra base (USD/MWh) | Extra libre (USD/MWh) | Energía reubicable (TWh VP) | Ahorro por MWh DC | Ahorro por MWh reubicado |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| PELP E2 | 9,5 | 35,1 | 31,9 | 4,2 | 3,3 | 7,3 |
| CEN | 30,8 | 41,4 | 39,3 | 8,4 | 2,1 | 7,8 |
| PELP N1 | 32,5 | 33,8 | 30,2 | 14,8 | 3,6 | 8,0 |
| PROPIO | 73,3 | 35,7 | 30,3 | 47,1 | 5,4 | 8,4 |

Tablas: `costos.csv`, `escenarios_dc_resumen.csv`, `costos_anuales.csv` (por período).

![Ahorro relativo y por MWh](../resultados/figuras/b_ahorro_relativo.png)

- **Abastecer un data center cuesta al sistema 33,8–41,4 USD/MWh con la ubicación proyectada** y 30,2–39,3 USD/MWh con la óptima.
- **El ahorro escala con lo que se puede mover.** Por MWh reubicado es de 7,3 a 8,4 USD/MWh en los 4 escenarios, aunque su demanda de 2033 va de 252 a 2.150 MW.
- **El ahorro se concentra en 2033** (77–86 %): en 2030 el sur y el centro tienen precios parecidos (sección 6).
- **Es también un umbral.** Ubicar un data center en la zona elegida conviene mientras lo que cuesta llevarlo allá (conexión, terreno, fibra, latencia), que el modelo no incluye, sea menor que unos 7 a 8 USD por MWh reubicado.

---

## 4. De dónde sale el ahorro

Ahorro (base − libre) por componente del costo total, en MMUSD y en % del ahorro:

| Componente | PELP E2 | CEN | PELP N1 | PROPIO |
| --- | ---: | ---: | ---: | ---: |
| Inversión y O&M fijo de generación y almacenamiento | −10,3 (−33,3 %) | −5,0 (−7,7 %) | 20,6 (17,4 %) | 186,6 (47,3 %) |
| Combustible | 33,3 (107,9 %) | 56,0 (85,5 %) | 81,3 (68,6 %) | 158,8 (40,2 %) |
| Transmisión (inversión y O&M fijo) | 1,8 (5,7 %) | 2,8 (4,2 %) | 2,1 (1,8 %) | 11,1 (2,8 %) |
| Impuesto al CO₂ | 3,8 (12,4 %) | 6,9 (10,5 %) | 9,0 (7,6 %) | 22,4 (5,7 %) |
| O&M variable | 2,2 (7,2 %) | 4,9 (7,5 %) | 5,5 (4,7 %) | 15,9 (4,0 %) |
| **Total** | **30,9** | **65,6** | **118,6** | **394,9** |

Tabla: `costos_por_componente.csv` (columnas `base - libre`). Energía no suministrada: 0 en los 9 casos.

![Ahorro por tipo de costo](../resultados/figuras/c_ahorro_por_tipo_de_costo.png)

- **Combustible:** la eólica nueva del centro-sur y el sur reemplaza gas; en 2033, el caso libre genera entre 265 y 1.232 GWh menos con gas (`matriz_generacion.csv`).
- **Inversión en generación y almacenamiento:** baja en PROPIO y PELP N1 (menos solar FV y bombeo); en PELP E2 y CEN sube, por la eólica, y se recupera en combustible. Con la ubicación proyectada, esta inversión es entre el 42 % y el 69 % del costo extra.
- **Transmisión:** con la ubicación proyectada, su costo extra va de −7,0 a 15,6 MMUSD, menos del 1 % del costo extra.

---

## 5. Expansión eficiente

### 5.1 Matriz de capacidad y generación

Capacidad instalada sin data centers, en GW, y participación en la generación de 2033:

| Familia (GW) | 2025 | 2027 | 2030 | 2033 | Generación 2033 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hidro | 7,9 | 7,9 | 7,9 | 7,9 | 10,4 % |
| Gas | 4,6 | 4,9 | 4,9 | 4,9 | 1,9 % |
| Eólica | 4,2 | 9,1 | 14,4 | 19,8 | 50,7 % |
| Solar | 10,7 | 16,6 | 16,6 | 19,3 | 34,2 % |
| Almacenamiento | 1,7 | 11,0 | 11,2 | 11,2 | – |
| Biomasa y otras | 0,8 | 1,0 | 1,0 | 1,0 | 2,3 % |
| Carbón | 3,7 | 1,6 | 1,6 | 1,2 | < 0,1 % |
| Diésel | 3,3 | 3,3 | 3,3 | 3,3 | 0,4 % |
| **Total** | **36,9** | **55,4** | **60,9** | **68,7** | 100 % |

Tabla: `matriz_generacion.csv` (por grupo de tecnología, en los 9 casos). Solar incluye la CSP; biomasa y otras incluye biogás, geotermia y cogeneración; el carbón de 2033 son Cochrane y Petropower (492 MW) y la co-combustión con amoníaco de Guacolda (701 MW). La participación excluye la descarga del almacenamiento.

La generación sin data centers pasa de 97.781 GWh en 2025 a 137.414 GWh en 2033. La solar es la primera fuente en 2025 y 2027, y la eólica desde 2030. El almacenamiento son las baterías existentes y reales, 11,2 GW y 46,6 GWh desde 2030.

![Matriz de capacidad por caso](../resultados/figuras/d_matriz_capacidad.png)

Capacidad adicional en 2033 frente a `SIN_DC`, en GW. Las demás tecnologías no cambian:

| Caso | Eólica | Solar | Almacenamiento | Total | MW por MW de DC |
| --- | ---: | ---: | ---: | ---: | ---: |
| PELP E2 · base | 0,26 | 0,29 | 0,00 | 0,54 | 2,2 |
| PELP E2 · libre | 0,35 | 0,28 | 0,00 | 0,63 | 2,5 |
| CEN · base | 0,84 | 1,03 | 0,13 | 2,00 | 2,9 |
| CEN · libre | 1,08 | 0,90 | 0,05 | 2,03 | 3,0 |
| PELP N1 · base | 1,15 | 1,43 | 0,28 | 2,86 | 3,1 |
| PELP N1 · libre | 1,74 | 0,99 | 0,05 | 2,79 | 3,0 |
| PROPIO · base | 2,50 | 4,11 | 1,26 | 7,87 | 3,7 |
| PROPIO · libre | 4,10 | 2,40 | 0,18 | 6,69 | 3,1 |

![Capacidad que agregan los data centers en 2033](../resultados/figuras/d2_capacidad_extra_final.png)

Con la ubicación proyectada, los data centers se abastecen sobre todo con solar, y en CEN, PELP N1 y PROPIO también con bombeo. Con la óptima, la eólica del centro-sur y el sur (sección 5.4) pasa a ser la mayor parte en los 4 escenarios y el bombeo baja; por esa eólica, PELP E2 y CEN instalan algo más de capacidad por MW de data center.

### 5.2 Inversiones nuevas por tecnología

MW construidos entre 2025 y 2033 sin data centers. Comprometidos son las obras fijas en las entradas: la flota real desde 2024 y las obras de AMEBA con fecha, sin ninguna inversión decidida por AMEBA:

| Grupo | MW construidos | Comprometidos | Decididos por el modelo | MWh de almacenamiento |
| --- | ---: | ---: | ---: | ---: |
| Baterías | 10.290 | 10.290 | 0 | 43.322 |
| Biomasa y biogás | 200 | 200 | 0 | – |
| Carbón con co-combustión de amoníaco | 977 | 977 | 0 | – |
| Eólica | 15.870 | 310 | 15.560 | – |
| Gas ciclo abierto y motores | 300 | 300 | 0 | – |
| Solar FV | 11.517 | 5.090 | 6.427 | – |

Los topes de AMEBA a la FV y la eólica nuevas (150.000 MW por período desde 2027) no restringen: lo más que se decide en un período son 8.703 MW eólicos. En los 9 casos, el modelo decide invertir solo en eólica, solar FV y bombeo.

MW construidos 2025–2033, libre − base, en PELP E2, CEN, PELP N1 y PROPIO: eólica +94, +242, +588 y +1.609; solar FV −8, −131, −439 y −1.711; bombeo 0, −76, −223 y −1.076. Las baterías no cambian.

Tablas: `inversiones_por_tecnologia.csv`, `inversiones_libre_menos_base.csv` (con la diferencia por período).

![Cambios en inversión, libre − base](../resultados/figuras/e_inversion_libre_menos_base.png)

La ubicación de 2027 es la misma en ambos modos, pero su inversión cambia porque el caso libre anticipa dónde irá la carga desde 2030: en 2027, PROPIO libre construye 159 MW menos de solar FV; PELP N1 libre, 72 MW menos de FV y 37 MW más de eólica, y PELP E2 libre, 25 MW más de FV.

### 5.3 Transmisión

MW agregados a los corredores entre 2025 y 2033 (incluye las obras comprometidas) e inversión overnight, sin descontar, en MMUSD:

| Escenario | Ampliado base (GW) | Ampliado libre (GW) | Libre − base (GW) | Inversión base | Inversión libre | Libre − base |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| PELP E2 | 14,3 | 14,1 | −0,17 | 1.804 | 1.790 | −14 |
| CEN | 14,1 | 14,0 | −0,15 | 1.793 | 1.771 | −22 |
| PELP N1 | 15,0 | 14,4 | −0,57 | 1.805 | 1.786 | −18 |
| PROPIO | 16,4 | 15,3 | −1,16 | 1.835 | 1.839 | +4 |

Sin data centers se amplían 14,2 GW. Las obras comprometidas son 2.660 MW: el HVDC Kimal–Lo Aguirre (2.000 MW, corredor Kimal 500 – Alto Jahuel 500) y Río Malleco–Pichirropulli (660 MW), ambas en 2030. Lo que AMEBA construyó hasta 2025 lo decide el modelo. Dentro del horizonte, cada corredor de la red se amplía a lo más 500 MW (300 en dos).

Tablas: `transmision_ampliaciones.csv` (por corredor y período), `transmision_libre_menos_base.csv` (por corredor: totales, tope y diferencia por período).

![Transmisión ampliada por corredor](../resultados/figuras/f_transmision_por_corredor.png)

- **Menos transmisión hacia el centro y desde los polos del norte.** Alto Jahuel 500 – Ancoa 500, por donde la energía del centro-sur llega a Santiago, se amplía entre 76 y 150 MW menos en los 4 escenarios, y Nueva Puerto Montt 500 – Nueva Ancud 500 deja de ampliarse (−31 a −33 MW). Bajan los enlaces de los polos donde se construye menos solar: Polo Tocopilla A1 en PELP N1 (−381 MW) y Polo Antofagasta B1 en PROPIO (−973 MW). En PROPIO suben Pichirropulli 500 – Nueva Puerto Montt 500 (+273 MW) y Río Malleco 500 – Pichirropulli 500 (+116 MW), entre zonas del sur que reciben carga. Por eso la inversión overnight de PROPIO sube 4 MMUSD: lo que deja de ampliarse es sobre todo el enlace de un polo, de costo casi nulo.
- **7 corredores llegan a su tope de ampliación en los 9 casos:** los tres de Parinas 500 (hacia Los Changos 500, Nueva Zaldívar 220 y Cumbre 500), Cumbre 500 – Nueva Cardones 500, Nueva Pan de Azúcar 500 – Polpaico 500, Ancoa 500 – Nueva Charrúa 500 y Nueva Charrúa 500 – Mulchén 500. Nueva Cardones 500 – Nueva Maitencillo 500 llega en los 7 casos que no son PROPIO.

### 5.4 Expansión por zona

MW nuevos 2025–2033 de generación y almacenamiento (con la flota real y las obras comprometidas) por macrozona sin data centers, en GW, y diferencia libre − base:

| Macrozona | Sin DC (GW nuevos) | PELP E2 | CEN | PELP N1 | PROPIO |
| --- | ---: | ---: | ---: | ---: | ---: |
| Norte Grande | 21,0 | −0,03 | −0,27 | −0,91 | −3,26 |
| Norte Chico | 6,9 | 0,00 | −0,11 | −0,19 | +0,01 |
| Centro | 2,7 | +0,02 | 0,00 | +0,06 | −0,10 |
| Centro-Sur | 5,8 | −0,09 | +0,03 | +0,17 | +0,62 |
| Sur | 2,8 | +0,18 | +0,39 | +0,79 | +1,55 |

Tablas: `expansion_por_zona.csv` (por zona, período y tecnología), `expansion_zona_libre_menos_base.csv` (por zona), `expansion_por_macrozona.csv`.

- **El norte grande concentra la expansión** (21,0 de los 39,2 GW nuevos sin data centers). Con la ubicación óptima, se mueve al sur en los 4 escenarios, y también al centro-sur en CEN, PELP N1 y PROPIO. Capacidad nueva del sur: 2,8 GW sin data centers y 4,5 GW en PROPIO libre.
- **Zonas que más cambian, libre − base.** En PROPIO, suben Nueva Charrúa (+1,68 GW), Nueva Ancud (+0,61 GW) y Nueva Puerto Montt (+0,60 GW), y bajan Parinas (−1,64 GW, 1,08 de ellos de bombeo), Polo Antofagasta B1 (−1,31 GW) y Concepción (−1,06 GW).

**Orden norte → sur.** `zonas.csv` asigna a cada zona la latitud aproximada de su subestación (a 0,1°), su región y una macrozona: Norte Grande (Arica a Antofagasta), Norte Chico (Atacama y Coquimbo), Centro (Valparaíso a O'Higgins), Centro-Sur (Maule a Biobío) y Sur (Araucanía a Los Lagos). Los polos PDGE van junto a la subestación a la que se conectan.

---

## 6. Ubicación y precios

Data centers por zona en 2033, en MW medios:

| Zona | PELP E2 base | PELP E2 libre | CEN base | CEN libre | PELP N1 base | PELP N1 libre | PROPIO base | PROPIO libre |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Kimal 220 (22,3° S) |  |  |  |  | 675 | 225 |  |  |
| Parinas 500 (25,0° S) |  |  |  |  |  |  |  | 148 |
| Quillota 500 (32,9° S) | 38 | 15 | 72 | 39 | 38 | 15 | 427 | 100 |
| Polpaico 500 (33,1° S) | 214 | 84 | 605 | 343 | 214 | 84 | 974 | 310 |
| Alto Jahuel 500 (33,7° S) |  |  |  |  |  |  | 749 | 96 |
| Mulchén 500 (37,7° S) |  |  |  |  |  |  |  | 8 |
| Río Malleco 500 (38,0° S) |  |  |  |  |  | 49 |  | 422 |
| Pichirropulli 500 (40,0° S) |  |  |  |  |  | 49 |  | 203 |
| Nueva Puerto Montt 500 (41,4° S) |  | 2 |  |  |  | 58 |  | 273 |
| Nueva Ancud 500 (41,9° S) |  | 150 |  | 296 |  | 447 |  | 590 |

Tabla: `ubicacion_dc.csv`. En el caso libre, lo que queda en Polpaico, Quillota, Alto Jahuel y Kimal es lo de 2025 y 2027 (más la carga fija de PROPIO). De lo reubicable, Nueva Ancud recibe el 100 % en CEN, el 98 % en PELP E2 y el 74 % en PELP N1; el resto va a otras zonas del sur. PROPIO pone el 90 % en el sur (Nueva Ancud 36 %, Río Malleco 26 %, Nueva Puerto Montt 17 % y Pichirropulli 12 %), el 9 % en Parinas y el 0,5 % en Mulchén.

![Ubicación de los data centers por zona](../resultados/figuras/g_ubicacion_dc_por_zona.png)

**Por qué el sur.** El precio de una carga plana es el promedio horario del costo marginal de la zona, el dual de su balance. Como el modelo es de expansión, incluye la inversión que exige abastecer 1 MW más. Sin data centers, en las 26 barras candidatas, en USD/MWh:

| Macrozona | 2025 | 2027 | 2030 | 2033 |
| --- | ---: | ---: | ---: | ---: |
| Norte Grande | 88,6 | 35,2–35,7 | 22,6–24,6 | 25,3–31,4 |
| Norte Chico | 88,6 | 48,1–52,9 | 24,6 | 30,8–31,4 |
| Centro | 88,6–91,0 | 57,2–58,4 | 24,6 | 31,4 |
| Centro-Sur | 91,0 | 58,4–58,7 | 22,5–24,8 | 22,5–30,4 |
| Sur | 91,0 | 58,4 | 21,9–22,5 | 20,9–22,3 |

Tabla: `precios_zonales.csv` (por zona, período y caso).

![Precio de una carga plana por zona en 2033](../resultados/figuras/h_precio_carga_plana.png)

Balance de energía por macrozona sin data centers, en 2033:

| Macrozona | Generación neta (TWh) | Demanda (TWh) | Exportación neta (TWh) | Exporta (% de su generación) |
| --- | ---: | ---: | ---: | ---: |
| Norte Grande | 56,2 | 46,0 | 10,2 | 18 % |
| Norte Chico | 20,5 | 16,1 | 4,4 | 22 % |
| Centro | 11,9 | 48,7 | −36,8 | – |
| Centro-Sur | 33,2 | 16,0 | 17,3 | 52 % |
| Sur | 12,9 | 8,1 | 4,9 | 38 % |

Tabla: `balance_por_macrozona.csv`. Generación neta = inyección − carga del almacenamiento.

- **El sur es lo más barato desde 2030.** En 2025 el sistema opera lo existente, con 18 % de gas y 13 % de carbón en la generación. En 2027, sin el HVDC Kimal–Alto Jahuel, que entra en 2030, lo más barato es el norte grande. En 2030 el sur está apenas bajo el centro (21,9–22,5 frente a 24,6 USD/MWh); en 2033, unos 10 USD/MWh bajo él.
- **La energía del sur no puede subir más al centro.** El centro-sur y el sur exportan el 52 % y el 38 % de lo que generan, y Nueva Charrúa 500 – Mulchén 500 y Ancoa 500 – Nueva Charrúa 500 están en su tope de ampliación. En 2033 el precio sube de 22,5 USD/MWh en Mulchén a 27,2 en Nueva Charrúa y a 30,4 en Ancoa.
- **Un data center en el sur consume esa energía donde se produce,** sin la solar y el bombeo del norte ni la transmisión hacia el centro. En PROPIO, el sur pasa de exportar 5,3 TWh en 2033 (base) a importar 1,9 TWh (libre) y sigue siendo lo más barato: 26,3–26,8 USD/MWh, frente a 27,9–34,9 en el norte grande y 35,3 en el centro. Parinas es un bolsón barato del norte grande (25,3 USD/MWh en 2033 sin data centers), con sus tres corredores en su tope.

Precio medio de una carga plana en las zonas donde están los data centers, ponderado por sus MW, en USD/MWh:

| Escenario | Base 2027 | Libre 2027 | Base 2030 | Libre 2030 | Base 2033 | Libre 2033 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| PELP E2 | 58,0 | 57,9 | 24,9 | 23,7 | 33,8 | 26,3 |
| CEN | 61,4 | 61,4 | 26,2 | 24,8 | 34,8 | 29,2 |
| PELP N1 | 43,4 | 43,7 | 26,4 | 24,8 | 35,1 | 27,8 |
| PROPIO | 60,2 | 61,1 | 30,8 | 25,5 | 41,2 | 28,7 |

Tabla: `precio_dc.csv` (incluye el precio de las mismas zonas sin data centers).

---

## 7. Sensibilidades

### 7.1 Ubicación libre desde 2027

Con `--dc-libre-desde 2030`, la ubicación libre rige en 2 de los 4 períodos: en los 4 casos libres, la de 2025 y 2027 es igual a la base, zona por zona, y solo cambia en 2030 y 2033 (`ubicacion_dc.csv`). Esos dos períodos son el 47 % del peso en VP del horizonte (factores 1,997 y 1,677, de 7,887). Desde 2027, el 77 %.

| Escenario | Ahorro desde 2030 | % del extra | Ahorro desde 2027 | % del extra | Reubicable (% de la energía DC en VP) | Ahorro por MWh reubicado |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| PELP E2 | 30,9 | 9,3 % | 89,4 | 26,9 % | 45 % → 100 % | 7,3 → 9,5 |
| CEN | 65,6 | 5,1 % | 217,8 | 17,1 % | 27 % → 69 % | 7,8 → 10,2 |
| PELP N1 | 118,6 | 10,8 % | 202,8 | 18,4 % | 45 % → 92 % | 8,0 → 6,8 |
| PROPIO | 394,9 | 15,1 % | 632,0 | 24,1 % | 64 % → 92 % | 8,4 → 9,4 |

Tablas: `sensibilidad_libre_desde.csv`; la ubicación, en `casos/<CASO>/outputs_libre_desde2027/dc_ubicacion.csv`.

- **Más energía reubicable.** Se suma el crecimiento de 2027, el período de mayor peso en VP (factor 2,379), y el ahorro se multiplica por 1,6 (PROPIO) a 3,3 (CEN).
- **En 2027 lo barato es el norte grande.** El crecimiento de 2027 va entero a Parinas (99, 243, 287 y 383 MW medios en PELP E2, CEN, PELP N1 y PROPIO) y se queda ahí: sin data centers, ese período Parinas cuesta 35,2 USD/MWh y Polpaico, 57,2. Desde 2030 el crecimiento sigue yendo sobre todo al sur (en PROPIO, el 87,7 % de lo reubicable de 2030–2033; el 8,5 % va a Mulchén, en el centro-sur, y el 3,7 % a Parinas); en 2033, Parinas tiene entre el 22 % (PROPIO) y el 45 % (CEN) de lo reubicable.
- **El período 2027–2029 no tiene el HVDC Kimal–Alto Jahuel**, que en los datos entra en enero de 2029. Es el norte desacoplado por el que el caso principal fija la ubicación antes de 2030 ([FORMULACION.md, sección 5](FORMULACION.md#5-data-centers)).

### 7.2 CAPEX eólico +10 %

Juego de casos completo con el costo de inversión de los candidatos eólicos multiplicado por 1,10 en todos los períodos; la flota existente y la real no cambian. Tiene su propio caso sin data centers, que cuesta 14.933,9 MMUSD (+418,2, un 2,9 % más que la referencia). Por qué +10 %: [DATOS_Y_SUPUESTOS.md, sección 4.2](DATOS_Y_SUPUESTOS.md#42-solar-fv-y-eólica).

| Escenario | Extra base, referencia | Extra base, +10 % | Ahorro, referencia | Ahorro, +10 % | % del extra, referencia | % del extra, +10 % | Ahorro por MWh reubicado, referencia → +10 % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PELP E2 | 332,2 | 340,3 | 30,9 | 29,6 | 9,3 % | 8,7 % | 7,3 → 7,0 |
| CEN | 1.276,9 | 1.300,8 | 65,6 | 62,2 | 5,1 % | 4,8 % | 7,8 → 7,4 |
| PELP N1 | 1.101,4 | 1.133,6 | 118,6 | 112,5 | 10,8 % | 9,9 % | 8,0 → 7,6 |
| PROPIO | 2.616,9 | 2.693,2 | 394,9 | 371,8 | 15,1 % | 13,8 % | 8,4 → 7,9 |

Tablas: `sensibilidad_libre_desde.csv` (filas `capex_eolica_10`) y `resultados/sensibilidad/capex_eolica_10/tablas/`, con las tablas de `resultados.py` y `analisis.py` para este juego de casos.

- **El ahorro baja entre un 4 % y un 6 %** (de 1,3 a 23,1 MMUSD) y el costo extra sube entre un 2 % y un 3 %. La conclusión no cambia: ubicar bien evita entre el 4,8 % y el 13,8 % del costo extra.
- **La eólica sigue siendo la expansión principal.** Sin data centers, la eólica instalada en 2033 baja de 19.809 a 19.400 MW y la solar sube de 19.326 a 19.523 MW.
- **Lo reubicable sigue yendo al sur:** todo en PELP E2, CEN y PELP N1, y el 87 % en PROPIO (en la referencia, el 90 % en las cuatro zonas del sur y el 0,5 % en Mulchén, en el centro-sur). En PROPIO, Parinas (norte grande) pasa de 148 a 214 MW medios en 2033.
- **En PROPIO, el ahorro pasa de inversión a combustible.** Con la ubicación óptima se construyen 1.258 MW más de eólica (1.609 en la referencia), 1.460 MW menos de solar FV (1.711), 945 MW menos de bombeo (1.076) y 946 MW menos de transmisión (1.158). El ahorro en inversión de generación y almacenamiento baja de 187 a 108 MMUSD y el de combustible sube de 159 a 212.

---

## 8. Emisiones y vertimiento

| Caso | Emisiones 2025–2035 (Mt CO₂) | 2025 (Mt/año) | 2027 (Mt/año) | 2030 (Mt/año) | 2033 (Mt/año) | Renovable 2033 | Vertimiento solar y eólico 2033 | Vertimiento acumulado (TWh) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sin data centers | 78,0 | 25,08 | 6,11 | 1,28 | 1,91 | 97,5 % | 3,6 % | 27,8 |
| PELP E2 · base | 80,6 | 25,08 | 6,55 | 1,33 | 2,27 | 97,1 % | 3,5 % | 28,6 |
| PELP E2 · libre | 80,0 | 25,08 | 6,52 | 1,35 | 2,08 | 97,3 % | 3,5 % | 28,1 |
| CEN · base | 86,8 | 26,08 | 7,31 | 1,57 | 2,67 | 96,8 % | 3,6 % | 30,3 |
| CEN · libre | 85,8 | 26,08 | 7,31 | 1,52 | 2,38 | 97,1 % | 3,7 % | 30,2 |
| PELP N1 · base | 83,7 | 25,35 | 6,69 | 1,57 | 2,74 | 96,7 % | 3,6 % | 30,8 |
| PELP N1 · libre | 82,4 | 25,35 | 6,68 | 1,58 | 2,32 | 97,2 % | 3,7 % | 30,1 |
| PROPIO · base | 89,1 | 25,22 | 7,04 | 2,47 | 3,36 | 96,3 % | 4,4 % | 37,9 |
| PROPIO · libre | 86,0 | 25,22 | 7,18 | 2,01 | 2,66 | 97,1 % | 4,2 % | 35,8 |

Tablas: `emisiones_vertimiento.csv` (por período), `resumen_casos.csv`. Emisiones acumuladas = emisiones anuales × años de cada período. Vertimiento = energía disponible (capacidad × disponibilidad × factor de planta horario, el mismo límite de despacho de Switch) − energía despachada.

- **Emisiones.** Los períodos 2025, con 3,7 GW de carbón, y 2027 aportan entre el 80 % y el 88 % de las acumuladas; desde 2030 quedan entre 1,3 y 3,4 Mt/año. La ubicación óptima cambia las acumuladas en −0,6 (PELP E2), −1,0 (CEN), −1,3 (PELP N1) y −3,1 Mt (PROPIO), sobre todo en 2033. En 2027, PROPIO libre emite 0,13 Mt/año más que el base, porque construye menos solar FV (sección 5.2).
- **Vertimiento.** El de solar y eólica es de 3,5–4,4 % en 2033; la ubicación lo cambia a lo más 0,07 puntos en PELP E2, CEN y PELP N1, y en PROPIO lo baja de 4,4 % a 4,2 % (de 37,9 a 35,8 TWh acumulados). El vertimiento hídrico no supera 53 GWh/año.

---

## 9. Tiempos de cómputo

| Caso | Hilos | Lectura y construcción (s) | Iteraciones de barrera | Barrera (s) | Crossover (s) | Solver según Switch (s) | Posproceso (s) | Reloj (min) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sin data centers | 5 | 22,4 | 76 | 145,8 | 8,8 | 238,3 | 46,4 | 5,3 |
| PELP E2 · base | 5 | 26,4 | 84 | 154,5 | 7,5 | 258,1 | 46,2 | 5,8 |
| PELP E2 · libre | 5 | 26,9 | 74 | 141,8 | 7,4 | 245,7 | 45,2 | 5,5 |
| CEN · base | 5 | 26,6 | 82 | 151,7 | 7,9 | 253,5 | 47,4 | 5,8 |
| CEN · libre | 5 | 27,3 | 84 | 159,9 | 10,3 | 268,4 | 46,8 | 6,0 |
| PELP N1 · base | 5 | 26,1 | 73 | 141,7 | 8,5 | 246,8 | 46,0 | 5,5 |
| PELP N1 · libre | 5 | 26,5 | 81 | 167,6 | 8,9 | 273,0 | 46,2 | 6,0 |
| PROPIO · base | 5 | 28,5 | 87 | 157,6 | 8,0 | 264,4 | 47,6 | 6,0 |
| PROPIO · libre | 5 | 26,6 | 66 | 146,3 | 12,3 | 254,4 | 45,5 | 5,7 |

Tablas: `tiempos_computo.csv`, `entorno_computo.csv`; la sensibilidad, en `casos/corrida_2035.txt`.

![Tiempos de cómputo por etapa](../resultados/figuras/j_tiempos_computo.png)

- **Tamaño.** Cada caso es un programa lineal de 1.702.127 restricciones (1.702.079 en modo libre), 1.487.733 variables y 6,96 millones de coeficientes; tras el presolve quedan unas 801 mil filas y 1,08 millones de columnas. Intel Core Ultra 9 185H y Gurobi 13.0.3 con barrera (`Method=2`): Gurobi es entre el 45 % y el 49 % del reloj, de 150 a 177 s, y pasar el modelo de Pyomo a Gurobi y leer la solución toma otros 83 a 98 s.
- **Las 13 corridas** se lanzaron cada unos 3 minutos, con 5 hilos y hasta 3 a la vez (en la práctica, casi siempre 2), y se resolvieron en 49 minutos de reloj; las de sensibilidad tardan entre 7,0 y 7,7 minutos. El ordenamiento de la barrera tiene un pico de unos 45 GB en el primer minuto, así que las corridas simultáneas se inician desfasadas.

---

## 10. Limitaciones

Las del modelo y los datos están en [DATOS_Y_SUPUESTOS.md, sección 9](DATOS_Y_SUPUESTOS.md#9-limitaciones). Las que más pesan en estos resultados:

- **Sin costos de ubicación de los data centers.** El caso libre no paga conexión, terreno, fibra ni latencia, ni tiene tope por zona. El ahorro es el del sistema eléctrico; los 7 a 8 USD por MWh reubicado son el máximo que esos costos podrían sumar para que reubicar siga conviniendo.
- **Ahorro de 2025 a 2035.** No cuenta la operación de los data centers reubicados después de 2035.
- **El sur barato depende de los topes de transmisión** (Ancoa 500 – Nueva Charrúa 500 y Nueva Charrúa 500 – Mulchén 500, en su tope en los 9 casos), que vienen de los candidatos de la PELP. Si esos corredores pudieran ampliarse más, la diferencia de precio entre el sur y el centro, y con ella el ahorro, sería menor.
- **Modelo de transporte.** Sin leyes de Kirchhoff ni pérdidas, abastecer el centro desde el norte sale más barato de lo que es: por este lado, el ahorro está subestimado.
- **El destino es una región, no una subestación.** En los casos libres, abastecer Nueva Ancud o Nueva Puerto Montt desde 2030 cuesta lo mismo, y en PELP N1 y PROPIO empatan también otras zonas del sur ([VALIDACION.md, sección 9](VALIDACION.md#9-horizonte-2035-entradas-y-flota-real)).
- **Previsión perfecta, carga plana, 12 días típicos por período y sin compromiso de unidades.** El caso libre elige la zona con los precios futuros que el propio modelo produce, y los data centers no tienen flexibilidad horaria.
- **Salidas de AMEBA como entrada.** La energía hidro por día típico, el perfil del consumo de H₂/NH₃ y el factor 1,031 de la demanda siguen saliendo de la solución de AMEBA.
- **PROPIO con carga fija** no tiene la verificación independiente de costos que tuvieron los otros escenarios ([VALIDACION.md, sección 10](VALIDACION.md#10-lo-que-no-está-validado)).

---

## Reproducción

Desde la raíz del repositorio, con las salidas ya incluidas (no hace falta volver a resolver):

```bash
python scripts/resultados.py
python scripts/tiempos_computo.py
python scripts/analisis.py
python scripts/resultados.py --casos casos_sensibilidad/capex_eolica_10 --salida resultados/sensibilidad/capex_eolica_10/tablas
python scripts/analisis.py --casos casos_sensibilidad/capex_eolica_10 --salida resultados/sensibilidad/capex_eolica_10/tablas
python scripts/sensibilidad.py
python scripts/graficos.py
```

`graficos.py` lee las tablas de los tres primeros. Las figuras quedan en `resultados/figuras/` en PNG (150 dpi) y SVG.
