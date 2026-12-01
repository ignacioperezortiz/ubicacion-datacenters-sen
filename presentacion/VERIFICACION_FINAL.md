# Verificación independiente de la presentación final

30-nov-2026. Deck: `Presentacion final - Ubicacion de data centers en el SEN.pptx` (20:38) y su `.pdf` (20:39), 33 láminas. Versión verificada: horizonte 2025–2035 en 4 períodos (2025, 2027, 2030 y 2033), 12 días típicos, 2025–2026 fijo con la flota real, inversión desde 2027, flota real desde 2024 como costo hundido y sensibilidad con ubicación libre desde 2027. Corridas de `casos\corrida_2035.txt` (19:45–20:34): SIN_DC más 4 escenarios × {base, libre, libre_desde2027} = 13.

Fuentes del recálculo:

- `casos\<CASO>\outputs_{base,libre,libre_desde2027}\`: `total_cost.txt`, `cost_components.csv`, `costs_itemized.csv`, `BuildGen.csv`, `BuildTx.csv`, `dc_ubicacion.csv`, `emissions.csv`, `electricity_cost.csv`, `precios_zonales_anuales.csv` y `dual_dc_total.csv`.
- `casos\<CASO>\inputs\`: `periods.csv`, `timeseries.csv`, `timepoints.csv`, `loads.csv`, `dc_base.csv`, `dc_libre.csv`, `dc_fijo.csv`, `dc_candidatas.csv`, `load_zones.csv`, `gen_info.csv`, `gen_build_costs.csv`, `gen_build_predetermined.csv`, `transmission_lines.csv`, `trans_build_limits.csv`, `trans_params.csv`, `carbon_policies.csv`, `reserva_requerimiento.csv`, `reserva_elegibles.csv` y `lost_load_cost.csv`.
- `presentacion\fuente\datos\`: `flota_real_2024_2026.csv`, `bess_ameba_quitadas.csv`, `campus_escenario_propio.csv` e `inversion_ameba_hasta_2025.csv` (datos, no código).
- Los `log_*.txt` de cada caso y `casos\corrida_2035.txt`.

No se usaron `cifras.json` ni el código que arma el deck; solo se buscó en él, después del recálculo, la línea de origen de cada error. Las tablas de `resultados\tablas\` se usaron solo para comparar y coinciden con el recálculo.

Método:

- **Valor presente.** Se usa el factor de Switch: anualidad de fin de año de los años del período × descuento al inicio, base 2025, 6 %. Da 1,8334 / 2,3790 / 1,9974 / 1,6771. Con él, Σ costo anual × factor reproduce `total_cost.txt` al dólar.
- **Energía en valor presente.** MW medios × 8.760 h × factor. Cada período tiene 288 timepoints que suman 8.760 h por año.
- **Energía reubicable.** En 2030 y 2033, lo que excede el nivel ubicable de 2027 (`dc_libre[p] − dc_libre[2027]`).
- **Capacidad nueva.** Σ `BuildGen` de los años 2027–2033, menos lo predeterminado.
- **Transmisión.** Σ `BuildTx`.
- **Trayectorias de CEN y Propio.** Se reconstruyeron desde los datos primarios y reproducen `dc_libre.csv`, `dc_base.csv` y `dc_fijo.csv` a 10⁻³ MW:
  - **CEN:** 398…1.381 MW, × 1,03^(año − 2030) desde 2031, × 0,5 × reparto 1.225/1.381 + 155/1.381, − 99.
  - **Propio:** campus por año de conexión × 0,5 más el llenado con rampa de 20 %; desde 2033, 2.119,7 × 1,03^(año − 2032) − 214,2.

## Cifras y afirmaciones

| Cifra o afirmación | Lámina | Resultado | Valor recalculado |
|---|---|---|---|
| 26 barras y 5 polos (31 zonas), 34 corredores, transporte sin pérdidas | 9, 27 | OK | `load_zones.csv` 31 (5 PDGE); `transmission_lines.csv` 34 = 29 de red + 5 PDGE; eficiencia 1,0 |
| 2025–2026 fijo con la flota real; el modelo invierte desde 2027 | 9, 31, 32 | OK | En las 13 corridas, `BuildGen` de 2025–2026 es igual a lo predeterminado y `BuildTx` de 2025 es 0 |
| Flota real: 10,3 GW de BESS y 5,1 GW FV | 9, 23, 24 | OK | Lista (agregar + reemplaza_candidato): BESS 10.289,7 MW y FV 5.090,4 MW, iguales a los `*_real`/`FV_REAL` de `gen_build_predetermined.csv` |
| Demanda 110 TWh (2030) y 135 TWh (2033–2035) | 9 | OK | 110,48 y 134,83 TWh (`loads.csv` × pesos = `electricity_cost.csv`) |
| 4 períodos 2025–2026 / 2027–2029 / 2030–2032 / 2033–2035; 12 días típicos × 24 h | 9, 6, 31, 32 | OK | `periods.csv`; 288 timepoints por período (288 h/año) |
| 1,70 M restricciones; Gurobi (barrera), 5–6 min por corrida | 9 | OK (ver obs. 5) | 1.702.127 filas. Reloj: 5,3–6,0 min en base y libre; 7,0–7,7 min en libre desde 2027 |
| Trayectorias de MW medios (16 puntos del gráfico) | 10 | OK | E2 0/99/211/252; CEN 138/382/612/678; N1 38/324/661/927; Propio 20/460/1.818/2.150 (`dc_libre` + `dc_fijo`) |
| Ubicación proyectada en 2033 por región (12 valores) | 10 | OK | RM 214/605/214/1.723; Valparaíso 38/72/38/427; Antofagasta 0/0/675/0 |
| Data centers que ya operan, ~100 MW medios | 10, 28 | OK | 99 = 84,15 (Polpaico) + 14,85 (Quillota) |
| «3 % anual: CEN desde 2031 y Propio desde 2033; la PELP trae su crecimiento» | 10, 28, 30, 31 | OK | Reconstruido: CEN 677,83 y Propio 2.035,24 (+ 115,2 fijo) en 2033–2035 |
| **Notas: «La PELP 2028–2032 ya crece después de 2030 (E2 ~1,4 % anual; N1 ~0,4 % anual desde 2035)»** | **10 (notas)** | **ERROR** | **Son las tasas 2030–2050 de la versión anterior. En el horizonte, E2 pasa de 297 a 364 MW medios entre 2030 y 2035 (4,2 %/año) y N1 de 672 a 1.114 (10,6 %/año). «Desde 2035» queda fuera del horizonte** |
| Notas: ubicación proyectada El Salto → Polpaico 500, Torquemada → Quillota 500, Kimal 220 → Kimal 220; Propio también Alto Jahuel 500 | 10 (notas) | OK | `dc_base.csv` de los 4 escenarios |
| Sistema sin data centers: 14.516 MMUSD | 11 | OK | 14.515,65 |
| Extra base 332 / 1.277 / 1.101 / 2.617 | 11 | OK | 332,24 / 1.276,91 / 1.101,39 / 2.616,93 |
| Extra libre (barras) 301 / 1.211 / 983 / 2.222 | 11 | OK | 301,37 / 1.211,33 / 982,81 / 2.222,01 |
| Ahorro 31 / 66 / 119 / 395 | 11, 14, 15, 16 | OK | 30,87 / 65,58 / 118,59 / 394,92 |
| % del extra 9 / 5 / 11 / 15; «entre el 5 % y el 15 %» | 11, 16 | OK | 9,29 / 5,14 / 10,77 / 15,09 |
| Desde 2027: 89 a 632 MMUSD (17–27 % del costo extra) | 11, 15, 16 | OK | 89,39 / 217,82 / 202,83 / 631,95; 26,9 / 17,1 / 18,4 / 24,1 % |
| Ahorro por MWh reubicado 7,3 a 8,4 USD/MWh; «estable entre escenarios» | 11, 16 | OK | 7,34 / 7,83 / 8,04 / 8,38. Energía reubicable en VP: 4,21 / 8,38 / 14,76 / 47,10 TWh |
| Notas: reubicable en 2033 61 / 44 / 65 / 76 % | 11 (notas) | OK | 60,7 / 43,7 / 65,0 / 76,4 % (Propio sobre el total, con lo fijo) |
| Notas: extra por MWh 34–41 (proyectada) y 30–39 (óptima) | 11 (notas) | OK | Base 35,1 / 41,4 / 33,8 / 35,7. Libre 31,9 / 39,3 / 30,2 / 30,3. Energía DC en VP 9,46 / 30,84 / 32,54 / 73,32 TWh |
| Mapa: 28 etiquetas, capacidad = MW medios / 0,5 en 2033 | 12 | OK | E2 75/428 → 30/168/305; CEN 145/1.211 → 78/685/592; N1 1.350/75/428 → 450/30/168/97/98/1.010; Propio 854/3.446 → 296/200/813/16/843/406/1.726 |
| Pie: «La ubicación óptima mantiene lo conectado antes de 2030» | 12 | OK | En libre, Polpaico, Quillota, Alto Jahuel y Kimal 220 quedan en su nivel de 2027 (más lo fijo de Propio) |
| **Notas: «Lo que queda en la RM, Valparaíso y Antofagasta en la ubicación óptima es lo conectado antes de 2030»** | **12 (notas)** | **ERROR** | **En Propio, Antofagasta recibe 148,2 MW medios nuevos en Parinas 500 desde 2030. La misma nota dice antes «en Propio, también en el norte grande»** |
| Tabla 2033 proyectada → óptima (23 pares, 46 valores) | 13 | OK | Kimal 675→225. Parinas 0→148. Quillota 38→15, 72→39, 38→15, 427→100. Polpaico 214→84, 605→343, 214→84, 974→310. A. Jahuel 749→96. Mulchén 0→8. R. Malleco 0→49, 0→422. Pichirropulli 0→49, 0→203. N. P. Montt 0→2, 0→58, 0→273. N. Ancud 0→150, 0→296, 0→447, 0→590 |
| Precio de 1 MW plano en 2033, sin data centers: 20,9–22,3 en el sur, 25,3 en el norte grande y 31,4 en las zonas proyectadas | 13 | OK (ver obs. 1) | N. Ancud 20,91; N. P. Montt 21,12; Pichirropulli 21,84; R. Malleco 22,28 (Mulchén 22,45). Parinas 25,31. Polpaico, Quillota, A. Jahuel y Kimal 220: 31,40 |
| Ancoa 500 – N. Charrúa 500 y N. Charrúa 500 – Mulchén 500 en su tope en los 9 casos | 13 | OK | 500 de 500 MW en 2033 en los 9 casos y también en las 4 de sensibilidad; N. Charrúa – Mulchén está en el tope desde 2030 |
| «La ubicación óptima está en el sur en los cuatro escenarios; en Propio, también en el norte grande» | 12 (notas), 13, 15, 16 | OK (ver obs. 2) | N. Ancud recibe carga en los 4 escenarios. Fuera del sur, solo Propio en Parinas 500 (148,2). En las otras zonas proyectadas queda solo lo anterior a 2030 |
| Condición de optimalidad de la ubicación | 13 (fundamento), 33 (notas) | OK | En los 4 casos libres, las zonas elegidas tienen el menor costo acumulado de abastecer 1 MW plano (2030 + 2033, y 2033). Es igual al dual de `dual_dc_total.csv`, con diferencia < 1 USD/MW |
| **Notas: «Lo que se ve en Santiago, Valparaíso y Antofagasta en el caso libre es lo conectado antes de 2030 (fijo)…»** | **13 (notas)** | **ERROR** | **Igual que en la lámina 12: Parinas (Antofagasta) 0 → 148 en Propio es carga nueva, y aparece en la misma tabla** |
| Cambio de capacidad al 2033, óptima − proyectada (20 barras) | 14 | OK | E2 +94/−8/0/0/−170. CEN +242/−131/0/−76/−152. N1 +588/−439/0/−223/−566. Propio +1.609/−1.711/0/−1.076/−1.158 (eólica/FV/baterías/bombeo/transmisión, MW) |
| Ahorro por tipo de costo (16 segmentos) y totales entre paréntesis | 14 | OK | Inversión gen. + alm. −10,3 / −5,0 / 20,6 / 186,6. Combustible 33,3 / 56,0 / 81,4 / 158,8. Transmisión 1,8 / 2,8 / 2,1 / 11,1. CO₂ + O&M var. 6,1 / 11,8 / 14,5 / 38,4. ENS y costo DC 0 |
| «En los cuatro escenarios, más eólica y menos solar FV y transmisión» | 14, 16 | OK | Los tres signos se cumplen en los 4. Solo cambia además el bombeo (0 / −76 / −223 / −1.076); el resto, < 0,1 MW |
| Emisiones acumuladas 2025–2035 bajan entre 0,6 y 3,1 Mt CO₂ | 14 | OK | 0,57 / 0,98 / 1,26 / 3,08 Mt (emisión anual × años del período) |
| Viñeta 1: 31–395 MMUSD (89–632 desde 2027); el óptimo en el sur (en Propio, también en el norte grande) | 15 | OK (ver obs. 2) | Ver las filas de las láminas 11 y 13 |
| Viñetas 2 a 5 | 15 | No se verifican | Texto del equipo, por instrucción |
| Japón 16–20 % (Onodera et al., 2026), «comparable» con 17–27 % | 16 | OK (coherencia) | Igual que la lámina 5 y sus notas (FLEX 16,3 / 19,7 / 17,9 %). Los rangos se solapan en 17–20 %. No se verificó el paper |
| **«Las proyecciones, en cambio, concentran los data centers en la RM»** | **16** | **ERROR** | **No vale para PELP N1: en 2033 tiene 675 de 927 MW medios (73 %) en Kimal 220 (Antofagasta) y 214 (23 %) en la RM. Sí vale para E2 (85 %), CEN (89 %) y Propio (80 %)** |
| Propio llega a 2.150 MW medios en 2033–2035 | 16, 28, 30 | OK | 2.150,44 = 2.035,24 ubicable + 115,2 fijo (sobre los ~99 ya en la demanda) |
| Tecnologías candidatas: zonas, potencial y año desde (14 filas) | 20 | OK | FV 27 / 661.389 / 2027. Eólica 20 / 53.877. CSP 13 / 51.875 (13 h desde 2030; 6 y 9 h desde 2033). Hidro pasada 8 / 6.313 / 2033. Geotermia 8 / 1.682. Biomasa 5 / 201. GNL CC 10, CA 10, CCS 3, diésel 4 (10.000 MW por sitio). Baterías 26 / 85.000. Bombeo 13 / 42.278 / 2030. CAES 26 / 52.000. Carnot 2 / 1.242 |
| Costo 2030 y 2033 (28 celdas) | 20 | OK | FV 628–794 / 594–750. Eólica 1.020–1.408 / 970–1.342. CSP 4.800 / 3.675–4.893. Hidro — / 3.250. Geotermia 5.689 / 5.580. Biomasa 2.948 / 2.916. CC 1.053; CA 791; CCS 2.370 / 2.228; diésel 470. Baterías 413–1.524 / 398–1.468. Bombeo 1.605. CAES 1.014 / 957. Carnot 796–1.433 |
| Notas: baterías de 6 y 8 h con topes de 100 a 700 MW; conversiones de 2026 y Guacolda no candidatas; baterías «ley» quitadas | 20–22 (notas) | OK | Topes 100–700; las conversiones son predeterminadas; ninguna «ley» en `gen_info.csv` |
| Potencial candidato por zona (27 filas × 12 columnas) | 21, 22 | OK | Las 324 celdas coinciden, con «✓», «+ CCS» y «—». Redondeo mitad al par (obs. 8) |
| Notas: polos PDGE uno a uno | 21, 22 (notas) | OK | A1 816; A2 2.460 + 1.413; B1 4.174 + 2.047; B2 2.291; B3 4.108 + 2.282 |
| Flota real por tecnología y estado (18 celdas + totales) | 23 | OK | FV 245/4.155 y 19/935. Eólica 8/310. BESS 21/2.924/14.448,5; 25/2.917/11.589; 74/4.448/19.127. Total 392/15.690/45.164 |
| Período de entrada (regla del punto medio, 10 celdas) | 23 | OK | Con «posterior» estricto: FV 2.870/2.220; eólica 310; BESS 737/9.278/274 MW y 2.895/39.246/1.180 MWh, igual a `gen_build_predetermined.csv`. Con «≥» no cuadra |
| Quitadas de AMEBA: baterías 1.019 MW y 3 «ley» de 2.000 MW; 17 proyectos ya en AMEBA (949 MW) | 23 | OK | 1.019,4 MW en 4 barras (año 2026) y 500 + 1.000 + 500, ninguna en las entradas. Ya en AMEBA: 12 BESS (562,5) + 5 FV (386,5) |
| Nominal × 0,9592 = 43.322 MWh | 23, 24 | OK | 43.321,7 (√0,92 = 0,9592) |
| Notas: 951,8 MW de baterías AMEBA hasta 2024; O&M 8.424 USD/MW-año (0 en FV y eólica); FV descontados (Willka 98,0; Taira 200,2; Quillagua II 105,0; Buenaventura 9,0) | 23 (notas) | OK | `gen_build_predetermined.csv`, `gen_build_costs.csv` y la lista |
| Flota por barra (22 barras × 4 columnas + totales) | 24 | OK | Totales 5.090 / 310 / 10.290 / 43.322. Notas: hasta 5 duraciones por barra; sin flota nueva en Concepción, R. Malleco, N. P. Montt y N. Ancud |
| Corredores: existente, obra comprometida y tope 2033 (29 filas) | 25, 26 | OK | `transmission_lines.csv` y `trans_build_limits.csv`; Kimal 220 – Los Changos 220 sin ampliación |
| Existente de los 29 corredores: 38.519 MW | 25, 26 | OK | 38.519 |
| Enlaces PDGE: 5, desde 0 MW, sin tope efectivo, 1 USD/MW | 25 | OK | Tope 99.999 y multiplicador 1 |
| Notas: lo que AMEBA construyó en 2025, 2.672 MW en 7 corredores, sigue como candidato | 25 (notas) | OK | `inversion_ameba_hasta_2025.csv`: 2.672,1 MW, 7 corredores |
| HVDC 2.000 MW y R. Malleco – Pichirropulli 660 MW forzados en 2030; tope 1.160 = 660 + 500 | 26, 27, 9 (notas) | OK | `min_build_mw` de 2030 = 2.000 y 660 |
| Costo 17.950–625.600 USD/MW; factor 0,0665; anualidad 1.193–41.578 USD/MW-año | 27 | OK | 0,06646 × 17.950 = 1.193; × 625.600 = 41.578 |
| Topes acumulados: HVDC 0/0/2.000/2.000; típico 0/500/500/500; 24 de 28 | 27 | OK | Las 4 excepciones son el HVDC, Kimal 500–220 y Los Changos 500–220 (300) y R. Malleco – Pichirropulli (1.160) |
| Tabla de MW medios agregados (20 celdas) | 28 | OK | Igual a `dc_libre` + `dc_fijo` en las 20 celdas |
| E2 85 % / 15 %; CEN 1.225 / 155 MW; N1 +75 MW medios por año | 28 | OK | 84,15/99; reparto CEN reconstruido; Kimal 37,5/225/450/675 |
| Notas: E2 99 / 297 / 364; N1 hasta 750 en 2035; CEN 398…1.381 y 1.601 MW en 2035; Propio 2.119,7 | 28 (notas) | OK | La interpolación lineal reproduce los promedios; 1.381 × 1,03⁵ = 1.601,0 |
| 16 campus: MW, estado, fecha y zona; totales 1.648 y 3.811 | 29, 30 | OK | `campus_escenario_propio.csv` más SAN2 (20 MW, fuera del CEN, como dice la lámina) |
| Excluidas: 12 hasta 2025 (428,4 MW), 2 repetidas (14 MW), 2 sin MW; notas: 35 solicitudes, 4.233,4 MW | 29 | OK | 12 «existente» = 428,4; 428,4 + 3.791 + 14 = 4.233,4 |
| 1.905,5 MW medios (824 / 681,5 / 400); llenado 115,2 (93,7 / 21,5) con rampa de 20 % | 30 | OK | Reproduce `dc_base` y `dc_fijo` por zona y período (p. ej. Polpaico 8,0 / 216,7 / 724,0) |
| Notas: 8,0 / 391,3 / 1.703,0 / 2.035,2; 2.150,4; 2.896 MW en 2030; 214,2 frente a ~99 | 30 (notas) | OK | 8,0 / 391,33 / 1.703,0 / 2.035,24; 2.896 acumulados a 2030 |
| Decisiones: VOLL 650; CO₂ 0 / 3,33 / 9 / 12,93; reserva 551/407 y 113 elegibles; 34 corredores; 12 días; 26 barras | 31 | OK | `lost_load_cost`, `carbon_policies`, `reserva_requerimiento`, `reserva_elegibles` (113 filas) |
| Adaptaciones: 4 h → 3,84 h; 551/407 = 331 + 220 / 85 + 322; CSP existente 110 MW (Cerro Dominador) | 32 | OK | Razón E/P de BESS 4 h = 3,8368; `CSP_EX_9h_Kimal500` 110 MW |
| Notas: CO₂ de AMEBA (0; 5 en 2028–2029; 8 en 2030 a 15,8 en 2035) | 32 (notas) | OK (aritmética) | (0 + 5 + 5)/3 = 3,33. El promedio de 2033 implica 12 USD/t en 2034; sin datos anuales en el repo |
| Cómputo: 1,70 millones de restricciones; los cinco casos base del mismo tamaño | 33 | OK | 1.702.127 filas en los cinco |
| **«1,48 millones de variables y 6,94 millones de coeficientes»** | **33** | **ERROR** | **1.487.733 columnas (1,49 M) y 6.959.286 no ceros (6,96 M), iguales en los cinco casos base** |
| «Gurobi, barrera y crossover: unos 6 min por corrida» | 33 | OK (ver obs. 5) | Reloj total de 5,3–6,0 min; Gurobi solo, 2,5–3,0 min |
| Sin textos de versiones anteriores: horizonte 2050/2054, 6 días típicos, «presentación de avance», «inversión desde 2025», 5 % u 8 % | todo el deck, notas y PDF | OK, salvo las notas de la lámina 10 (error 1) | «2050» solo en la lámina 5 (Onodera) y en la 33. «6 días típicos» solo en las notas de la 33. En la 33, las dos menciones describen la validación hecha con la versión anterior, y la lámina lo declara. «2046» es el nombre de la proyección del CEN. «desde 2025» solo se refiere a baterías y obras de AMEBA que se quitan. Sin «avance», «5 % anual» ni «8 %» |
| Lámina 5: tercera columna vacía | 5 | OK | Vacía a propósito; la completa otra persona |
| PDF = pptx | 1–33 | OK | El texto del PDF tiene las mismas cifras que el pptx en las 33 láminas |

Cifras comprobadas: unas 1.000 (≈ 75 ítems). Entre ellas: 324 celdas de potencial por zona, 92 de flota por barra, 87 de corredores, 70 de tecnologías candidatas, 46 de la tabla por zona, 28 etiquetas del mapa, 36 del gráfico de expansión y 16 puntos de trayectoria.

No recalculables con el repo, por depender de datos crudos de AMEBA o fuentes externas:

- 161 líneas de AMEBA;
- factor 1,031 de la demanda;
- servicios auxiliares 2,0–2,6 %;
- 17 de 38 tramos con reactancia por omisión;
- fecha de R. Malleco – Pichirropulli;
- 20–40 % de flujo extra del modelo de transporte;
- empate de El Salto;
- 16,6 MW de ODATA sin fecha;
- tabla de validación y réplica de AMEBA, de la versión anterior;
- ejemplo de la Clase 8;
- 25 casos mínimos y 63 comprobaciones.

## Errores

1. **Lámina 10, notas.** Dice «La PELP 2028–2032 ya crece después de 2030 (E2 ~1,4 % anual; N1 ~0,4 % anual desde 2035)». Son las tasas 2030–2050 del horizonte anterior. En 2030–2035, E2 crece de 297 a 364 MW medios (4,2 %/año) y N1 de 672 a 1.114 (10,6 %/año). Sugerido: «La PELP 2028–2032 trae su propio crecimiento: E2 pasa de 297 MW medios en 2030 a 364 en 2035; N1 agrega además 75 MW medios por año en Kimal hasta 750 en 2035». Origen: `presentacion\fuente\build.js`, línea 466.
2. **Láminas 12 y 13, notas.** Las dos notas dicen que lo que queda o se ve en Antofagasta con la ubicación óptima es lo conectado antes de 2030. Pero en Propio, Parinas 500 (Antofagasta) recibe 148,2 MW medios nuevos desde 2030. Es la carga «en el norte grande» de la misma nota y de la tabla de la lámina 13. Sugerido: «Lo que queda en Polpaico, Quillota, Alto Jahuel y Kimal en la ubicación óptima es lo conectado antes de 2030; en Propio, Parinas (Antofagasta) recibe además 148 MW medios nuevos». Origen: `build.js`, líneas 508–509 y 533.
3. **Lámina 16, viñeta 4.** «Las proyecciones, en cambio, concentran los data centers en la RM» no vale para PELP N1. En 2033, N1 tiene el 73 % en Kimal 220 (Antofagasta) y el 23 % en la RM. Sugerido: «concentran los data centers en la RM (en PELP N1, en Antofagasta)». Origen: `build.js`, línea 584.
4. **Lámina 33, cómputo.** Dice «1,48 millones de variables y 6,94 millones de coeficientes». El registro de Gurobi de los cinco casos base da 1.487.733 columnas y 6.959.286 no ceros, es decir, 1,49 y 6,96 millones. Origen: `presentacion\fuente\anexos\40_modelo.js`, línea 163, con las cifras escritas a mano.

## Observaciones (no son errores numéricos)

1. **Lámina 13, precios.**
   - «20,9–22,3 USD/MWh en el sur» cubre N. Ancud, N. P. Montt, Pichirropulli y R. Malleco, pero deja fuera Mulchén (22,45), que aparece en la tabla (Propio 0 → 8). Con Mulchén, el rango es 20,9–22,5.
   - «25,3 USD/MWh en el norte grande» es solo Parinas. Las demás zonas del norte grande cuestan 31,0–31,4. Sugerido: «25,3 en Parinas (norte grande)».
2. **Sensibilidad desde 2027.** Las láminas 11, 15 y 16 dan bien el ahorro (89–632), pero la ubicación cambia:
   - Con la ubicación libre desde 2027, el tramo 2027–2029 va a Parinas 500 (norte grande) en los cuatro escenarios: 99 / 243 / 286,5 / 383 MW medios, antes del HVDC y de R. Malleco – Pichirropulli.
   - En CEN, la transmisión sube 22 MW en vez de bajar.
   - La viñeta 1 de la lámina 15 junta las dos cosas en una frase («31–395 MMUSD (89–632 si se decide desde 2027); el óptimo está en el sur (en Propio, también en el norte grande)»). La ubicación descrita vale solo para el caso desde 2030.
3. **Lámina 14, gráfico de capacidad.** La categoría «Baterías» queda vacía: ninguna batería candidata se construye en ningún caso, porque la flota real de 10,3 GW la cubre. Lo único nuevo de almacenamiento es bombeo. Se puede quitar la fila o indicar «0 en los cuatro».
4. **Lámina 14, notas.** Explican la «capacidad nueva por MW medio de data center», una cifra que ya no está en la lámina. Recalculada:
   - base 2,15 / 2,95 / 3,09 / 3,66;
   - libre 2,49 / 3,00 / 3,01 / 3,11 MW por MW medio.

   Con el horizonte 2035, en E2 y CEN la óptima pide algo más de capacidad que la proyectada. La idea de la versión anterior («pide menos MW») ya no vale en los cuatro escenarios. Sugerido: quitar esa frase de las notas.
5. **Tiempo de cómputo (láminas 9 y 33).**
   - «5–6 min por corrida» vale para base y libre (5,3–6,0 min de reloj).
   - Las 4 corridas desde 2027 tardan 7,0–7,7 min.
   - En la lámina 33, «Gurobi, barrera y crossover: unos 6 min» mezcla las dos cosas: Gurobi tarda 2,5–3,0 min y el resto es lectura, construcción y posproceso de Switch.
6. **Lámina 33, notas.** Dicen que la condición de optimalidad de la ubicación «no [se verificó] todavía con horizonte 2035». En esta verificación se comprobó con las salidas de 2035 y se cumple (ver la tabla). La frase puede actualizarse.
7. **Lámina 33, tabla de validación.** «343 candidatos y 1.880 pares proyecto-período» son de la versión anterior, lo que la lámina declara. Hoy hay 391 candidatos y 962 pares (2027, 2030 y 2033).
8. **Redondeo.** Las tablas redondean a la mitad al par:
   - 14.448,5 → 14.448;
   - R. Malleco eólica 5.734,5 → 5.734;
   - N. P. Montt eólica 2.604,5 → 2.604;
   - Alto Jahuel eólica 6,5 → 6;
   - Quillota baterías 122,5 → 122.

   No cambia nada, pero un lector que sume a mano puede ver ±1.
9. **Lámina 29.** «12 solicitudes con conexión hasta 2025 (428,4 MW, ya en la demanda)»: en la demanda de la PELP solo están ~99 MW medios. Los otros 115,2 entran como llenado fijo, como explica la lámina 30. Sugerido: «ya conectadas».
10. **Lámina 16, viñeta 6.** Los 2.150 MW medios son la carga agregada sobre los ~99 ya en la demanda. El total de data centers de Propio en 2033–2035 es 2.249 MW medios. Es coherente con la lámina 10 («agregada al modelo»).
11. **Lámina 28.** El reparto CEN 1.225 + 155 suma 1.380, no 1.381 (0,07 %). Es irrelevante y ya estaba observado.
12. **Fuera del deck, en los datos de entrada.** El candidato `ESS_AltoJahuel500_6h` (BESS_6h) tiene razón energía/potencia 2,8776 (3 h × 0,9592). Los otros 15 BESS_6h tienen 5,7552. Probablemente viene así de AMEBA. Sin efecto visible: ninguna batería candidata se construye en ningún caso.

## Diagramación (PNG a 110 dpi del PDF, 33 láminas; mapa a 300 dpi)

- **Sin rótulos tapados, textos fuera de la lámina ni gráficos vacíos.** La búsqueda automática de textos que se superponen o se salen de la página (láminas 1–5 y 9–33) no encontró nada.
- **Lámina 12, mapa.** Las 28 etiquetas se leen y los círculos no se superponen. El de Antofagasta va en el centroide de la región, no en Parinas, lo que es correcto para un mapa por región.
- **Lámina 11.** Los segmentos de ahorro de E2, CEN y N1 no tienen etiqueta; solo Propio (395). La tabla de la derecha da las cifras.
- **Lámina 14.** Fila «Baterías» vacía (obs. 3). La barra de FV de E2 (−8 MW) casi no se ve, como es esperable.
- **Lámina 5.** En la primera columna, «20 %» y «12–14 %» se parten entre líneas («…16 % y 20 / % el costo…», «(12– / 14 %…»). Faltan espacios no separables. Es cosmético.

## Correcciones aplicadas después de esta verificación (30-nov-2026)

- **Error 1 (lámina 10, notas).** Ahora dice: «entre 2030 y 2035, E2 sube de 297 a 364 MW medios y N1 de 672 a 1.114».
- **Error 2 (láminas 12 y 13, notas).** Lo que queda fijo es lo de las zonas de la proyección: RM, Valparaíso y Kimal. Parinas, en Antofagasta, recibe carga nueva en Propio.
- **Error 3 (lámina 16, viñeta 4).** Ahora se calcula de `ubicacion_proyectada_region`: «los concentran en la RM (en PELP N1, en Antofagasta)».
- **Error 4 (lámina 33).** Ahora dice 1,49 millones de variables y 6,96 millones de coeficientes. La nota de optimalidad dice que se verificó con horizonte 2035.
- **Observación 2 (sensibilidad).** La lámina 15 la muestra en una viñeta propia: lo de 2027–2029 va al norte grande (Parinas 500) y, desde 2030, al sur. Sale de `cifras.json`, clave `sensibilidad_destino`, que calcula `extraer_cifras.py` desde las salidas.
- **Observación 3 (lámina 14).** El gráfico muestra solo las tecnologías que cambian; Baterías sale porque no cambia. La nota de capacidad nueva por MW de data center sigue la misma condición que su viñeta.
- **Observación 6 (lámina 29).** Ahora dice «428,4 MW ya conectados: su consumo está en la demanda o en el llenado».
- **Sin cambios, por ser menores o estar declaradas:**
  - observaciones 1, 4, 5 y 8 a 12;
  - observación 7 (razón energía/potencia de un candidato de BESS que nunca se construye): queda anotada para el trabajo futuro.

## Segunda ronda (30-nov-2026, noche): matriz de costos, focos del ahorro y sensibilidad de CAPEX eólico +10 %

Dos agentes independientes, con código propio y desde las salidas crudas de Switch (no desde `cifras.json`).

**Deck (láminas 11, 13–16, 18 y anexo «ubicación por zona»).** Sin errores numéricos.
- Lámina 13: las 63 celdas. Inversión + O&M fijo = TotalGenFixedCosts en las 22 corridas (< 0,005 MMUSD), y la suma de los componentes = `total_cost.txt`.
- Lámina 14: las 40 celdas; el combustible recalculado coincide con FuelCostsPerTP.
- Lámina 16: tabla, regiones y los tres paneles. El insumo de la sensibilidad solo cambia `gen_build_costs.csv`: 137 filas eólicas candidatas × 1,10.
- Lámina 18: 30–372 MMUSD, 5–14 %, 100/100/100/87 % al sur, Parinas 148 → 214 MW medios.

Correcciones aplicadas:
- el gas desplazado está «en el centro y el norte grande» (en PELP E2, el 78 % del ahorro de gas está en el norte grande);
- notas de la lámina 16 con el porcentaje al sur por escenario;
- categoría «Inversión y O&M fijo»;
- signo «−» en los gráficos;
- ejes con límites redondos;
- rangos con raya.

**Documentación y scripts.** Todas las cifras de README, ANALISIS (secciones 1, 5, 7.1 y 7.2), CAMBIOS_2035 y DATOS (4.2) coinciden con las tablas. `resultados.py` y `analisis.py`, con y sin `--casos`/`--salida`, y `extraer_cifras.py` reproducen byte a byte las tablas y `cifras.json`. `preparar_capex_eolica.py` reproduce las entradas de la sensibilidad.

Correcciones aplicadas:
- se borró una frase de ANALISIS 5.4 que quedó obsoleta tras el arreglo de `analisis.py` (co-combustión 2040/2050);
- `correr_casos.py --casos` escribía su registro en `casos/` y habría mezclado los tiempos de la sensibilidad con los de la referencia; ahora lo escribe en la carpeta de casos que corre;
- «desde 2030, sobre todo al sur» (en PROPIO libre desde 2027, el 8,5 % va a Mulchén y el 3,7 % a Parinas);
- 90 % al sur en la referencia de PROPIO;
- corridas «hasta 3 a la vez, lanzadas cada ~3 minutos»;
- 44,5 % en PELP E2;
- lista de gráficos nativos;
- detalles de `sensibilidad.py`, `analisis.py` y `resultados.py`.
