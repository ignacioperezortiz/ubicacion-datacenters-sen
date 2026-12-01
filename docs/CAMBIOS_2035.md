# Cambios de la versión final: horizonte 2035

La versión anterior ([CAMBIOS_2025.md](CAMBIOS_2025.md)) partía en 2025 y llegaba a 2054, con siete períodos y 6 días típicos, y Switch decidía toda la expansión desde 2025. La versión final llega a 2035, con cuatro períodos y 12 días típicos. El período 2025–2026 queda fijo con la flota real y Switch decide desde 2027.

**Por qué.** Se decidió el 30-nov-2026, a partir de los comentarios del profesor a la presentación de avance: el estudio se centra en el mediano plazo, y el período 2025–2026 ya ocurrió, así que el modelo no debe decidir lo que se construyó en él. Desde 2024 entraron en operación, están en pruebas o se declararon en construcción 15,7 GW de FV, eólica y BESS. La versión anterior solo tenía una parte: las BESS que los datos de AMEBA traían con fecha.

## Decisiones

1. **Horizonte 2035.** Cuatro períodos: 2025 (2025–2026), 2027 (2027–2029), 2030 (2030–2032) y 2033 (2033–2035). Valor presente a 2025, tasa de 6 %. Cada período usa los datos de AMEBA de su año de inicio.
2. **12 días típicos por período,** uno por mes, como AMEBA. Con siete períodos se usaban 6, uno por mes impar, porque con 12 la barrera de Gurobi se quedaba sin memoria. Con cuatro períodos, cada caso tiene 1,70 millones de restricciones y 1,49 millones de variables, y una corrida tarda entre 5 y 8 minutos. La demanda y la energía hidro de cada período son las de AMEBA.
3. **Primer período fijo con la realidad.** En 2025–2026 el modelo no invierte en generación, almacenamiento ni transmisión: opera la flota de AMEBA en servicio el 1-ene-2025 y la flota real de ese período. Decide desde 2027. En los datos se quitan las 212 opciones de construcción de 2025, y el tope de transmisión de 2025 queda en el mínimo comprometido, que es 0 ([FORMULACION.md, sección 4.9](FORMULACION.md#49-primer-período-sin-inversión)).
4. **Flota real desde 2024 como costo hundido,** cada proyecto en su barra:
   - FV que entró en operación desde ene-2024 o está en pruebas: 5.090 MW;
   - eólica que entró en 2024: 310 MW; la de 2025–2026 la decide el modelo, desde 2027;
   - BESS en operación desde 2024, en pruebas o declaradas en construcción a oct-2026: 10.290 MW.

   Inversión 0 y O&M fijo de la flota existente. Cada proyecto entra en el primer período cuyo punto medio es posterior a su fecha. Detalle en [DATOS_Y_SUPUESTOS.md, sección 4.4](DATOS_Y_SUPUESTOS.md#44-flota-real-desde-2024).
5. **BESS de AMEBA.** Se quitan las 8 unidades con entrada en 2025 o después (1.019 MW, todas con su par en la flota real) y las 3 BESS «ley» (2.000 MW candidatas a costo 0): en sus barras, las BESS reales suman más.
6. **Candidatos de AMEBA ya construidos** (Willka, Taira, Quillagua II y Buenaventura): su potencial se descuenta en lo construido, a lo más en los MW de la unidad de AMEBA.
7. **Impuesto al CO₂.** Promedio de los años de cada período, con la misma regla: 0; 3,33; 9 y 12,93 USD/t.
8. **Candidatos dentro del horizonte.** FV, eólica con nombre, BESS, CAES, baterías Carnot y biomasa desde 2027; térmicas a gas y diésel, geotermia, bombeo, eólica genérica y CSP de los polos desde 2030; CSP del resto e hidro de pasada desde 2033. En transmisión quedan los candidatos de AMEBA de 2025 (500 MW por corredor de la red, 300 MW en dos) y las obras comprometidas de 2030; los de 2035 en adelante quedan fuera.
9. **Se mantienen** los escenarios de data centers, con 3 % anual después del horizonte de CEN y PROPIO, ahora promediados en los cuatro períodos; la ubicación libre desde 2030; y las salidas de AMEBA usadas como dato (energía hidro por día típico, perfil del H₂ y NH₃ y factor 1,031), que siguen como limitación.
10. **Sensibilidad nueva: ubicación libre desde 2027** (`--dc-libre-desde 2027`). Solo queda comprometido lo del período 2025. Salidas en `casos/<CASO>/outputs_libre_desde2027/`; la tabla la arma `scripts/sensibilidad.py`.
11. **Sensibilidad de CAPEX eólico +10 %** (pedido del profesor, 30-nov-2026): juego de casos completo con el costo de inversión de los candidatos eólicos × 1,10, en `casos_sensibilidad/capex_eolica_10/` (entradas de `scripts/preparar_capex_eolica.py`; tablas en `resultados/sensibilidad/capex_eolica_10/tablas/`). El 10 % sale de comparar los candidatos eólicos de la PELP 2028–2032 con los de la 2023–2027 ([DATOS_Y_SUPUESTOS.md, sección 4.2](DATOS_Y_SUPUESTOS.md#42-solar-fv-y-eólica)).
12. **Presentación final.** Láminas nuevas: «de dónde sale el ahorro» (por foco), «costos del sistema por tipo» (costo total y costo extra de cada caso por componente del objetivo de Switch, con inversión y O&M fijo separados) y «sensibilidades» (costo extra y ahorro de cada variante, y el escenario propio con y sin CAPEX +10 %). La tabla de ubicación por zona pasó a los anexos, y el 1-dic-2026 se sacó la lámina de trabajo futuro (con ella, la referencia a Newbery, que solo se citaba ahí).
13. **Verificación.** Dos analistas armaron la flota real por separado y se concilió con reglas. Un agente independiente verificó las entradas: encontró un error de bajo impacto y tres observaciones, que se corrigieron ([VALIDACION.md, sección 9](VALIDACION.md#9-horizonte-2035-entradas-y-flota-real)).

## Qué se descartó

Para esta versión; quedan como trabajo futuro o como limitación:

- flujo DC: el modelo sigue siendo de transporte;
- fibra óptica;
- otros escenarios de la PELP 2023–2027 (Recuperación Lenta y Transición Acelerada);
- red de 234 nodos de la PELP 2028–2032;
- tarifas;
- sensibilidad a la utilización de los data centers;
- contraste del escenario propio con los desarrolladores;
- reemplazar las salidas de AMEBA que se usan como dato.

## Resultados principales, antes y después

Ubicar bien ahorra entre 30,9 y 394,9 MMUSD, del 5,1 % al 15,1 % del costo extra, frente a 179,1–2.401,9 MMUSD y 14,3–24,7 % con el horizonte 2054. Por MWh reubicado, el ahorro baja de 11,9–14,0 a 7,3–8,4 USD/MWh. La ubicación libre rige ahora en dos de los cuatro períodos (antes, en cinco de siete), y sin data centers la diferencia de precio de una carga plana entre Nueva Ancud y Polpaico es de 2,7 USD/MWh en 2030 y 10,5 en 2033; con el horizonte 2054 era de 15,1 en 2040 y 19,6 en 2045. El detalle está en [ANALISIS.md](ANALISIS.md).

Costos en MMUSD, valor presente a 2025. El horizonte pasó de 2054 a 2035, así que los costos totales no se comparan uno a uno.

Costo del sistema sin data centers: 42.618,8 MMUSD con el horizonte 2054 y 14.515,7 MMUSD con el horizonte 2035.

| Escenario | Versión | DC en el último período (MW) | Reubicable en el último período | Extra base | Extra libre | Ahorro | Ahorro / extra | Extra por MWh, base → libre (USD/MWh) | Ahorro por MWh reubicado (USD/MWh) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PELP E2 | Horizonte 2054 | 331 | 232 MW (70 %) | 1.039,9 | 860,8 | 179,1 | 17,2 % | 41,9 → 34,7 | 12,4 |
| | Horizonte 2035 | 252 | 153 MW (61 %) | 332,2 | 301,4 | 30,9 | 9,3 % | 35,1 → 31,9 | 7,3 |
| CEN | Horizonte 2054 | 1.224 | 843 MW (69 %) | 3.496,2 | 2.996,6 | 499,7 | 14,3 % | 44,1 → 37,8 | 13,4 |
| | Horizonte 2035 | 678 | 296 MW (44 %) | 1.276,9 | 1.211,3 | 65,6 | 5,1 % | 41,4 → 39,3 | 7,8 |
| PELP N1 | Horizonte 2054 | 1.081 | 757 MW (70 %) | 3.502,8 | 2.883,2 | 619,7 | 17,7 % | 40,4 → 33,3 | 11,9 |
| | Horizonte 2035 | 927 | 603 MW (65 %) | 1.101,4 | 982,8 | 118,6 | 10,8 % | 33,8 → 30,2 | 8,0 |
| PROPIO | Horizonte 2054 | 3.733 | 3.226 MW (86 %) | 9.724,4 | 7.322,5 | 2.401,9 | 24,7 % | 43,5 → 32,8 | 14,0 |
| | Horizonte 2035 | 2.150 | 1.644 MW (76 %) | 2.616,9 | 2.222,0 | 394,9 | 15,1 % | 35,7 → 30,3 | 8,4 |

El último período es 2050 (2050–2054) con el horizonte 2054 y 2033 (2033–2035) con el horizonte 2035.

Zonas que elige el modelo para lo reubicable:

- **Horizonte 2054:** Nueva Ancud, con el 100 % en PELP E2, CEN y PELP N1; en PROPIO, también Río Malleco, Pichirropulli y Nueva Puerto Montt.
- **Horizonte 2035:** el sur. Nueva Ancud recibe el 100 % en CEN, el 98 % en PELP E2 y el 74 % en PELP N1, y el resto va a Nueva Puerto Montt, Pichirropulli y Río Malleco. PROPIO pone el 90 % en esas cuatro zonas del sur, el 9 % en Parinas (norte grande) y el 0,5 % en Mulchén.

Sensibilidad de CAPEX eólico +10 %: el ahorro baja a 29,6 (PELP E2), 62,2 (CEN), 112,5 (PELP N1) y 371,8 MMUSD (PROPIO), del 4,8 % al 13,8 % del costo extra, y lo reubicable sigue yendo al sur ([ANALISIS.md, sección 7.2](ANALISIS.md#72-capex-eólico-10-)).

Sensibilidad con la ubicación libre desde 2027: el ahorro sube a 89,4 (PELP E2), 217,8 (CEN), 202,8 (PELP N1) y 632,0 MMUSD (PROPIO), del 17,1 % al 26,9 % del costo extra y entre 1,6 y 3,3 veces el ahorro con la ubicación libre desde 2030. Lo que se agrega en 2027 va a Parinas, la zona más barata de ese período, sin el HVDC Kimal–Lo Aguirre; desde 2030, el crecimiento sigue yendo sobre todo al sur ([ANALISIS.md, sección 7](ANALISIS.md#71-ubicación-libre-desde-2027)).
