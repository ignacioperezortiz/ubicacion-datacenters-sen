# Datos y supuestos

De dónde sale cada entrada de `casos/*/inputs/` y por qué se tomó cada supuesto. La formulación está en [FORMULACION.md](FORMULACION.md); la validación de estos datos, en [VALIDACION.md](VALIDACION.md).

Siglas: PELP, Planificación Energética de Largo Plazo; AMEBA, modelo de optimización con que el Ministerio de Energía hizo la PELP 2023–2027; CEN, Coordinador Eléctrico Nacional; CNE, Comisión Nacional de Energía; SEIA, Sistema de Evaluación de Impacto Ambiental; PDGE, polos de desarrollo de generación eléctrica; FV, fotovoltaica; CSP, concentración solar de potencia; BESS, baterías; CAES, aire comprimido; HVDC, enlace de corriente continua en alta tensión; ENS, energía no suministrada; VOLL, valor de la carga perdida; FOR, tasa de falla forzada; O&M, operación y mantenimiento; FP, factor de planta; MW medios, potencia media anual.

---

## 1. Fuentes

| Fuente | Qué se toma | Dónde |
|---|---|---|
| Ministerio de Energía, PELP 2023–2027, Informe Definitivo (22-abr-2025), escenario Carbono Neutralidad: entradas y salidas del modelo eléctrico AMEBA | Todo el sistema eléctrico: red, demanda, generación, almacenamiento, costos, reserva, impuesto al CO₂ | https://energia.gob.cl/pelp |
| Ministerio de Energía, PELP 2028–2032, Informe Preliminar (jul-2026): datos de entrada del modelo eléctrico (PyPSA-CL, red de 234 nodos) | Trayectorias de data centers de los escenarios E2 y N1, y la red de 234 nodos para asignarlas a zonas; costos de inversión eólicos, solo para fijar la sensibilidad de +10 % (sección 4.2) | https://energia.gob.cl/pelp |
| CEN, *Proyección de Demanda de Largo Plazo SEN 2026–2046* (oct-2026), sección 5.7.2 y figura 5-13 | Capacidad de data centers identificada al 2030 | https://www.coordinador.cl/wp-content/uploads/2026/10/20261007-INF-proy-demanda-26-46-v01.pdf |
| Catastro de data centers de Raúl Ugarte (CENTRA UAI), con datos al 13-nov-2026: solicitudes de conexión al CEN (plataforma de Acceso Abierto) y proyectos del SEIA | Escenario `PROPIO` | https://accesoabierto.coordinador.cl/ y https://seia.sea.gob.cl/busqueda/buscarProyecto.php |
| Catálogo propio de data centers en Chile (SEIA, prensa y empresas) | Contraste del catastro; un proyecto adicional (Cirion SAN2) | SEIA; Cirion: https://press.ciriontechnologies.com/en/2026/04/29/tier-iii-design-certification-san2-data-center/ |
| Ministerio de Energía, *Reporte de proyectos en construcción e inversión en el sector energía*, 34 reportes mensuales (ene-2024 a oct-2026) | Flota real desde 2024: FV, eólica y BESS, con estado, fecha, MW y MWh (sección 4.4) | `https://energia.gob.cl/sites/default/files/documentos/reporte_de_proyectos_-_<mes>_<año>.pdf` |
| CNE, Resolución Exenta N° 603/2026, declaración en construcción (oct-2026) | BESS declaradas en construcción y su punto de conexión (sección 4.4) | https://www.cne.cl/wp-content/uploads/2026/10/Tablas-Declaracion-Construccion-octubre-2026.xlsx y https://www.cne.cl/wp-content/uploads/2026/10/Resolucion-Exenta-603-2026.pdf |

**Por qué AMEBA.** Es el último informe definitivo de la PELP y publica las entradas y las salidas completas de su modelo eléctrico. Eso permitió traducir los datos a Switch y verificar la traducción contra la propia solución de AMEBA, barra por barra y hora por hora. La PELP 2028–2032 todavía es preliminar; de ella solo se usan las cargas de data centers y su red de 234 nodos para ubicarlas.

**Variantes de los datos AMEBA** (Carbono Neutralidad): demanda `rumbo_CN`; precios de combustibles `PComb_Ref`; costos de inversión `Medio`; perfiles renovables `climate_change_projections`; hidrología MIROC-ESM-CHEM.

**Unidades.** Los CSV de AMEBA no declaran unidades; se determinaron con evidencia:

- **Inversión** (`gen_inv_cost`, `branch_inv_cost`): USD/kW, es decir, miles de USD por MW. En la salida `Transmision_anual.csv`, el costo de inversión en millones de USD es exactamente capacidad (MW) × `branch_inv_cost` / 1.000 en las 402 obras del escenario. Las curvas de costo de baterías del Informe Definitivo (figuras 21 y 22, en USD/kW) coinciden con la variante `Medio`: BESS 4 h, 1.114 USD/kW en 2026 y 667 en 2050. Los órdenes de magnitud calzan: FV 662, eólica 1.173 y ciclo combinado a gas 1.053 USD/kW en 2030. En Switch se multiplican por 1.000.
- **O&M fijo** (`fom_cost`): USD/kW-año, por orden de magnitud (confianza media; ninguna salida lo reporta). Se multiplica por 1.000.
- **Costo variable**: USD/MWh. La identidad precio × tasa de calor + O&M variable reproduce el costo variable de la salida de AMEBA en las 285 térmicas y los cuatro años de datos.

**Entradas y salidas de AMEBA.** Las entradas del modelo eléctrico (unidades, fechas, costos, perfiles, demanda) son datos. Las salidas (lo que AMEBA decidió construir y cómo operó) se usan solo para validar la traducción, salvo tres excepciones documentadas como pendientes en la sección 10.

---

## 2. Red y tiempo

**Por qué esta red.** Se usa la red de la PELP 2023–2027, por recomendación del ayudante del curso, y no la de 234 nodos de la PELP 2028–2032. Es un modelo simplificado acorde al curso, y con 31 zonas cada caso se resuelve en minutos.

**Zonas: 31.** Son las 26 barras eléctricas de AMEBA (500 kV y algunas de 220 kV en el norte) y los 5 polos PDGE. Las 6 barras auxiliares de hidrógeno y amoníaco (`*_H2`, `*_NH3`) no son zonas: su consumo se carga en la barra eléctrica que las alimenta.

**Períodos: 4.** 2025 (2025–2026), 2027 (2027–2029), 2030 (2030–2032) y 2033 (2033–2035): el mediano plazo. El modelo parte en 2025, como AMEBA. Cada período usa los datos AMEBA de su año de inicio, el «año de datos»; AMEBA tiene datos anuales hasta 2035. Hay dos excepciones, que usan el promedio de los años del período: el impuesto al CO₂ (sección 7) y los data centers (sección 8).

**Primer período fijo.** En 2025–2026 el modelo no invierte: opera la flota de AMEBA en servicio el 1-ene-2025 y la flota real de ese período (sección 4.4). Decide las inversiones en generación, almacenamiento y transmisión desde 2027 ([FORMULACION.md, sección 4.9](FORMULACION.md#49-primer-período-sin-inversión)).

**Regla del 1 de enero.** Una unidad, existente o comprometida en los datos de entrada, opera en un período si está en servicio el 1 de enero de su año de inicio. Una entrada a mitad de año cuenta desde el año siguiente. La misma regla fija el primer período de cada candidato: el primero cuyo año de inicio es mayor o igual que el año de su `start_time`, y nunca antes de 2027. La flota real usa otra regla, la del punto medio del período (sección 4.4).

**Días típicos: 12 por período**, uno por mes, como AMEBA, que representa cada mes con un día de 24 bloques horarios. El peso de cada día es días del mes × años del período. Febrero tiene siempre 28 días, como en AMEBA, y cada período suma 8.760 h por año. Son 288 horas por año, y la demanda y la energía hidro de cada año de datos son las de AMEBA.

**Por qué 12 días.** La versión hasta 2054 usaba 6, uno por mes impar: con 12 días y seis o siete períodos, la barrera de Gurobi se quedaba sin memoria en un equipo de 63 GB. Con cuatro períodos, cada caso tiene 1,70 millones de restricciones, 1,49 millones de variables y 6,96 millones de coeficientes, y se resuelve en unos 5 minutos.

---

## 3. Demanda

$$
D_{z,t}=1{,}031\times\sum(\text{cargas eléctricas conectadas de }z)+\sum(\text{flujo AMEBA de }z\text{ hacia sus barras de H}_2\text{ y NH}_3)
$$

- **Cargas incluidas.** Todas las conectadas: nodales, clientes regulados y no regulados, y electromovilidad (138 cargas con serie). Los factores de `factor.csv` no se aplican: las series ya traen el crecimiento, y la solución de AMEBA abastece exactamente 1,031 × la serie en todas las barras.
- **Factor 1,031.** Es uniforme en todas las barras y bloques de los años de datos; se encontró rehaciendo el balance de cada barra en la solución de AMEBA (generación neta de servicios auxiliares, almacenamiento, flujos y ENS). No figura en ningún archivo de entrada. Como AMEBA resuelve la red con pérdidas nulas, se interpreta como un margen de pérdidas (hipótesis). Con él, Switch, sin pérdidas, abastece la misma energía que AMEBA. Sale de una salida de AMEBA (sección 10).
- **Hidrógeno y amoníaco.** Tres barras (LosChangos500, Polpaico500 y NuevaCharrua500) alimentan cada una una barra auxiliar de H₂ y otra de NH₃. Su consumo entra como carga fija en la barra eléctrica, igual al flujo que AMEBA mandó por cada enlace en cada hora. Así se conservan la energía y la forma horaria (el H₂ sigue un perfil solar) que dimensionaron la red y la generación de AMEBA. Las cargas planas desconectadas `L_*_H2_ESS` y `L_*_NH3_ESS` son una copia de la misma energía y no se incluyen. El flujo por los enlaces es una salida de AMEBA (sección 10).
- **Energía resultante** (TWh/año): 97,6 (2025), 102,9 (2027), 110,5 (2030) y 134,8 (2033). H₂ y NH₃ son 0,6 TWh en 2025, 2,6 en 2027, 5,9 en 2030 y 21,2 en 2033 (16 %). Sumar todas las columnas del archivo de demanda da 151,3 TWh en 2033, pero eso cuenta el hidrógeno dos veces; AMEBA abastece 134,8 TWh.
- La demanda **ya incluye los data centers que operan hoy** (sección 8.1).

---

## 4. Generación

**Regla común: servicios auxiliares descontados.** El balance de AMEBA solo cierra con generación neta de servicios auxiliares (entre 2,0 y 2,6 % de la bruta en los años de datos). Switch trabaja en neto:

- térmicas: la disponibilidad incluye $(1-\text{auxserv})$, y la tasa de calor y el O&M variable se dividen por $(1-\text{auxserv})$, para que el costo y las emisiones por MWh neto sean los de AMEBA;
- FV, eólica y CSP: el perfil de cada central se multiplica por $(1-\text{auxserv})$ antes de agregar;
- hidro: la energía de cada día es la generación AMEBA neta.

Potencias, límites y costos por MW quedan en bruto.

**Ninguna inversión de AMEBA entra como dato.** Lo existente son las unidades de los datos de entrada de AMEBA en servicio el 1 de enero de 2025 (regla de la sección 2) y la flota real desde 2024 (sección 4.4). Lo que AMEBA decidió construir es una salida de su optimización y no se usa: vuelve al potencial candidato y lo decide Switch desde 2027. Son:

- 3.000 MW FV y 1.000 MW eólicos construidos en 2025;
- 92,1 MW de BESS `ESS_NuevaPozoAlmonte220_8h` construidos en 2024 (el tope del candidato vuelve a 600 MW);
- 2.672 MW de transmisión en 7 corredores (sección 6).

**Topes de inversión.** Los datos de entrada de AMEBA limitan los MW nuevos de FV y eólica de cada año en todo el sistema (`max_pv_penetration`, `max_wind_penetration`): 0 hasta 2024, 3.000 y 1.000 MW en 2025 y 50.000 MW desde 2026. El tope de un período es la suma de los topes anuales de sus años. El período 2025 no tiene inversión, y desde 2027 el tope es 150.000 MW por período: no restringe, así que el módulo `topes_tecnologia.py` queda disponible pero no se carga.

### 4.1 Térmica

- **Proyectos.** 285 centrales individuales: 235 existentes o comprometidas y 50 candidatas.
- **Entradas y retiros.** Una central opera en un período si está en servicio el 1 de enero de su año de inicio. El retiro es la fecha más temprana entre `end_time` y la fecha en que la serie de potencia máxima (`pmax.zip`) la lleva a 0. Esa serie trae el cierre del carbón: 3.690 MW en 2025, 1.573 MW en 2027, 1.297 MW en 2030 y 492 MW en 2033 (Cochrane y Petropower, que cierran el 1-ene-2035); Guacolda pasa por etapas de co-combustión con amoníaco (275 MW en 2030 y 701 MW en 2033). Las 9 unidades a carbón que `pmax.zip` cierra el 1-ene-2026 (2.117 MW) operan en el período 2025 y no en el 2027.
- **Reconversiones comprometidas.** IEM a gas (300 MW) y Hornitos y Andina a biomasa (100 + 100 MW) tienen fecha 1-ene-2026 en los datos de entrada; operan desde el período 2027.
- **Capacidad existente:** 12.363 MW en 2025, 10.747 MW en 2027 y 2030 y 10.367 MW en 2033, igual a AMEBA en los cuatro años.
- **Disponibilidad.** Una tasa de falla equivalente que combina la falla forzada, el mantenimiento promedio del año y los servicios auxiliares. La capacidad disponible neta queda a ±0,1 % de la de AMEBA.
- **Combustibles.** Uno por central, con su precio por año de datos y su intensidad de CO₂, de modo que las emisiones de Switch dan generación bruta × emisión de AMEBA. 28 centrales sin costo de combustible ni emisiones (geotermia, biomasa residual, calor residual) van sin combustible.
- **Candidatos.** Gas natural licuado (ciclo combinado, ciclo abierto, con captura de carbono), diésel y geotermia desde 2030; biomasa desde 2027, porque su `start_time` es 2026. Ninguna térmica candidata se puede construir en el período 2025. Los de gas y diésel tienen 10.000 MW por sitio: en la práctica, sin límite. AMEBA no construyó térmicas en este escenario.
- **Excluidas.** 14 unidades fuera de servicio el 1-ene-2025 (carbón cerrado entre 2019 y marzo de 2024 y diésel con `end_time` en 2021) y 5 desconectadas en AMEBA (dos condensadores síncronos y la reconversión de Santa María a amoníaco, que el informe no menciona).

### 4.2 Solar FV y eólica

- **Existentes.** Un proyecto por zona y tecnología, con el perfil ponderado por capacidad disponible: 7.699 MW FV y 3.939 MW eólicos de los datos de AMEBA, que llegan a diciembre de 2023. Lo que entró desde 2024 es la flota real (sección 4.4). Se excluyen 1.582 MW de unidades desconectadas que AMEBA lista pero no despacha. AMEBA no retira ninguna central, así que llevan vida de 100 años.
- **Candidatos.** Se agrupan por zona, tecnología, clase de costo y primer período permitido: FV y eólicos con nombre desde 2027 (su fecha permitiría 2025, que no tiene inversión), eólicos genéricos desde 2030 y CSP desde 2030 (polos) o 2033 (resto). Dentro de cada grupo se parten en **clases de recurso**: las unidades se ordenan por FP y una clase se divide mientras su rango de FP supere el 12 % (FV) o el 15 % (eólica) de su FP medio. La regla usa solo datos de entrada. Sin clases, el grupo promediaba los mejores sitios con los peores, y la energía de lo que AMEBA construyó quedaba hasta 7,5 % bajo AMEBA en eólica (2030); con clases queda dentro de ±1 % en todos los años, salvo la eólica de 2025 (−5,2 %): lo construido ese año es casi solo Pampa Fidelia (915 MW), un sitio con FP 0,484 dentro de un grupo con FP 0,459.
- **Costos.** Inversión `Medio` del año de datos de cada período; O&M fijo 0 y vida eólica de 50 años, como en AMEBA.
- **Sensibilidad del costo de inversión eólico (+10 %).** Se escucha que la PELP 2023–2027 subestima el costo de la eólica, así que se comparó con la PELP 2028–2032 (Informe Preliminar, jul-2026). Sus series `Eolica_*` son idénticas a las de la 2023–2027: vienen heredadas y su modelo no las usa. Sus candidatos propios («onshore wind», trayectoria Media), frente a los de la 2023–2027 (variante `Medio`), tienen:
  - un costo mínimo 25 % mayor en 2027, 9 % en 2030, 12 % en 2033 y 13 % en 2035;
  - una mediana parecida: +8 %, −5 %, −3 % y −2 %;
  - en la trayectoria Alta, entre +18 % y +22 % en 2030–2035.

  Ningún informe dice el año de los dólares, así que la comparación va sin ajuste por inflación. La sensibilidad multiplica por 1,10 el costo de inversión de los candidatos eólicos en todos los períodos; la flota existente y la real no cambian (costo hundido). Es un juego de casos completo, con su propio caso sin data centers (`casos_sensibilidad/capex_eolica_10/`, entradas de `scripts/preparar_capex_eolica.py`).

### 4.3 CSP: perfil fijo

AMEBA modela la CSP con campo solar, almacenamiento térmico y turbina. En Switch es un generador variable cuyo perfil es la salida de una regla fija: de día el campo alimenta la turbina y el excedente llena el almacenamiento; desde la puesta de sol se descarga a plena potencia hasta vaciarse. Es la representación más simple que respeta el recurso, el múltiplo solar, el tamaño del almacenamiento y la turbina, y escala con la capacidad construida. Un almacenamiento de Switch cargaría desde la red y no desde su propio campo. Se pierde la flexibilidad horaria: Switch solo puede recortar. AMEBA no construye CSP en este escenario; la única existente es Cerro Dominador (110 MW).

### 4.4 Flota real desde 2024

Lo que se construyó o se está construyendo desde 2024 entra como costo hundido, cada proyecto en su barra. La flota existente de AMEBA llega a diciembre de 2023 en FV y eólica; en BESS trae las unidades hasta 2024 y unas pocas comprometidas con fecha.

**Alcance:**

- **FV:** la que entró en operación entre ene-2024 y oct-2026, y la que está en pruebas a oct-2026;
- **eólica:** solo la que entró en 2024; la de 2025–2026 no está, y desde 2027 la decide el modelo;
- **BESS:** las que entraron en operación desde ene-2024 y las que están en pruebas o declaradas en construcción a oct-2026.

**Fuentes.** Los 34 reportes mensuales del Ministerio de Energía (*Reporte de proyectos en construcción e inversión en el sector energía*, ene-2024 a oct-2026) y las tablas de la Resolución Exenta N° 603/2026 de la CNE (declaración en construcción, oct-2026), que traen el punto de conexión de cada BESS. La barra se asignó con Infotécnica del CEN, la red de 234 nodos de la PELP 2028–2032 y las unidades de AMEBA.

**Dos analistas independientes** armaron la lista. Coinciden en los 409 proyectos, su estado y sus MW, salvo dos filas, y difieren en la barra de 84 proyectos (3,9 GW). La conciliación aplica estas reglas, en orden:

1. Una BESS que es una unidad de AMEBA va a la barra de AMEBA. Si la unidad es de hasta 2024, no se suma otra vez (`ya_en_ameba`).
2. Una BESS de una planta que AMEBA ya tiene va a la barra de esa planta.
3. En los demás casos, la barra de la subestación de conexión según la red del CEN (analista B). Si B solo tenía la comuna y A tenía el nodo de la propia planta en la PELP 2028–2032, manda A (38 proyectos). BESS Arenales (300 MW, Mejillones) va a mano a LosChangos220, la barra de la S/E Los Changos.
4. FV y BESS de un mismo híbrido (mismo nombre y región) van a la misma barra.
5. Plantas que AMEBA ya tiene con otro nombre (CEME1, El Trébol, Encino, Loma Los Colorados y UTFSM Vitacura): no se suman.
6. Candidatos de AMEBA que ya se construyeron (Willka, Taira, Quillagua II y Buenaventura): se descuenta de su potencial lo construido, a lo más los MW de la unidad de AMEBA.

Proyectos por regla: 1 (20), 2 (26), 3 (32), 3a (38) y a mano (1). Los otros 292 tienen la misma barra en ambas listas y no les aplica la regla 1 ni la 2.

**Cómo entra al modelo:**

- **Período.** El primero cuyo punto medio es posterior a la fecha del proyecto: entrada en operación, inicio de pruebas o fecha estimada de la construcción. El punto medio de 2025–2026 es el 1-ene-2026, así que lo que entró en 2026 queda en el período 2027; el de 2027–2029 es julio de 2028. La fecha más tardía es abril de 2029, así que ningún proyecto queda fuera del horizonte.
- **Costo.** Inversión 0 (costo hundido) y el O&M fijo de la flota existente de su tecnología.
- **Proyectos de Switch.** Uno por barra y tecnología, y en BESS también por duración (horas redondeadas): 56 BESS (`ESS_<barra>_<h>h_real`), 20 FV (`FV_REAL_<barra>`) y 4 eólicos (`EOL_REAL_<barra>`), en `gen_build_predetermined.csv`.
- **Energía de las BESS.** La entregable, como en AMEBA: MWh nominal × eficiencia de descarga (0,9592). Son 43.322 MWh.
- **Perfiles.** Los de la flota existente de la barra. Dos barras no tienen flota de esa tecnología: la eólica de LosChangos500 usa el perfil de Kimal500, y la FV de Pichirropulli500, el de Mulchen500.
- **Lo que se quita de AMEBA.** Las BESS con entrada en 2025 o después (8 unidades, 1.019 MW, todas con su par en la lista real) y las 3 BESS «ley» (2.000 MW candidatas a costo 0; en sus barras, las BESS reales suman 1.103, 697 y 530 MW).

**Totales que se agregan** (MWh nominales):

| Tecnología | Estado | Proyectos | MW | MWh |
|---|---|---:|---:|---:|
| BESS | En operación | 21 | 2.924 | 14.448 |
| BESS | En pruebas | 25 | 2.917 | 11.589 |
| BESS | En construcción | 74 | 4.448 | 19.127 |
| Eólica | En operación (2024) | 8 | 310 | — |
| FV | En operación | 245 | 4.155 | — |
| FV | En pruebas | 19 | 935 | — |
| **Total** | | **392** | **15.690** | **45.164** |

No se agregan, por estar ya en AMEBA, 12 BESS (562,5 MW) y 5 FV (386,5 MW).

**Por período**, con la regla del punto medio (MW; BESS también en MWh entregables):

| Período | FV | Eólica | BESS | BESS (MWh) |
|---|---:|---:|---:|---:|
| 2025 | 2.870 | 310 | 737 | 2.895 |
| 2027 | 2.220 | — | 9.278 | 39.246 |
| 2030 | — | — | 274 | 1.180 |

Con las BESS de AMEBA de hasta 2024 (951,8 MW), el período 2025 tiene 1.689 MW de BESS: lo que había a fines de 2025 (el Ministerio informa 1.584 MW operativos a dic-2025). A oct-2026 ya operaban 3.880 MW, que el modelo tiene desde 2027.

**Por barra** (MW):

| Barra | FV | Eólica | BESS | Total |
|---|---:|---:|---:|---:|
| Kimal220 | 656 | 0 | 1.689 | 2.344 |
| NuevaZaldivar220 | 943 | 0 | 877 | 1.820 |
| Kimal500 | 105 | 0 | 1.103 | 1.208 |
| NuevaCardones500 | 662 | 0 | 530 | 1.192 |
| NuevaMaitencillo500 | 163 | 0 | 945 | 1.108 |
| Lagunas220 | 196 | 0 | 893 | 1.089 |
| NuevaPozoAlmonte220 | 203 | 0 | 685 | 888 |
| Cumbre500 | 6 | 0 | 697 | 703 |
| Rapel500 | 244 | 105 | 288 | 637 |
| Parinas500 | 0 | 0 | 617 | 617 |
| NuevaCharrua500 | 236 | 77 | 294 | 607 |
| Polpaico500 | 364 | 0 | 199 | 563 |
| Candelaria500 | 318 | 0 | 200 | 518 |
| Parinacota220 | 127 | 0 | 322 | 449 |
| AltoJahuel500 | 276 | 0 | 126 | 402 |
| NuevaPandeAzucar500 | 166 | 0 | 201 | 367 |
| LosChangos220 | 13 | 0 | 348 | 361 |
| Ancoa500 | 239 | 0 | 116 | 356 |
| Quillota500 | 150 | 0 | 122 | 272 |
| Mulchen500 | 12 | 110 | 0 | 122 |
| Pichirropulli500 | 12 | 0 | 38 | 50 |
| LosChangos500 | 0 | 18 | 0 | 18 |
| **Total** | **5.090** | **310** | **10.290** | **15.690** |

**Lista pública:** `presentacion/fuente/datos/flota_real_2024_2026.csv`, con los 409 proyectos: nombre, titular, tecnología, estado, fecha, MW, MWh, región, comuna, punto de conexión, barra del modelo, acción (`agregar`, `reemplaza_candidato` o `ya_en_ameba`), regla de conciliación y fuente (reporte y página).

**Observaciones que quedan:**

- 14 BESS en construcción (843 MW) traen la nota de la CNE de incumplimiento de hitos. Entran igual, como lo declarado en construcción.
- Cuando las fuentes difieren en MWh se usa el Ministerio: Luz del Norte, 423 MWh (677 en la CNE); Copihue Nuevo, 80 (100 en la CNE).

---

## 5. Hidro y almacenamiento

### 5.1 Hidro existente: energía de AMEBA por día típico

- **Proyectos.** 21, uno por zona y tipo (5 de embalse y 16 de pasada), con 7.935 MW, igual que AMEBA.
- **Energía.** La potencia media de cada día típico es la generación que AMEBA despachó ese mes, neta de servicios auxiliares: 21.619 GWh en 2025, 19.031 en 2027, 13.914 en 2030 y 14.377 en 2033, iguales a AMEBA al 0,0 %. Es la misma en todos los escenarios: la hidro puede mover su energía dentro del día, pero no entre meses. Es una salida de AMEBA (sección 10).
- **«Embalse» quiere decir regulada.** Incluye las 10 centrales de embalse y 17 centrales aguas abajo de un embalse (1.559 MW), que en AMEBA siguen hora a hora el despacho del embalse. Su mínimo horario es el mínimo que AMEBA despachó.
- **Pasada.** Mínimo de 0,9 × la media del día: casi plana. Con el mínimo observado, Switch podría usarla como almacenamiento.
- **Candidatas.** 8 proyectos de pasada (6.313 MW, desde 2033), como generación variable con el caudal de la hidrología MIROC. AMEBA no construyó ninguna.

### 5.2 Almacenamiento con duración fija

- **Existente de AMEBA.** 20 proyectos en servicio el 1-ene-2025: 951,8 MW y 3.315 MWh entregables. Las 8 unidades de AMEBA que entran entre febrero de 2025 y el 1-ene-2026 (1.019,4 MW) se quitan: son proyectos reales que ya están en la flota real.
- **Con la flota real** (sección 4.4), el almacenamiento existente es 1.689 MW en 2025, 10.968 MW en 2027 y 11.242 MW desde 2030.
- **BESS «ley».** `ESS_Kimal_4h_ley` (1.000 MW), `ESS_NuevaCardones_4h_ley` (500 MW) y `ESS_Cumbres_4H_ley` (500 MW): 2.000 MW que en los datos de entrada de AMEBA son candidatos con inversión 0, O&M fijo 0 e inicio en 2026. Se quitan: en sus barras, las BESS reales suman más.
- **Candidatos.** BESS de 1, 2, 4, 6 y 8 h, CAES de 4 h y baterías Carnot de 4 y 12 h en carboneras reconvertidas, desde 2027; bombeo hidráulico desde 2030.
- **Duración fija.** Cada candidato tiene su razón energía/potencia y todo su costo va por MW.
- **Energía entregable.** En AMEBA el estado de carga baja en descarga/eficiencia de descarga, así que la energía entregable con el estanque lleno es la energía nominal × eficiencia de descarga. Por eso una batería «de 4 h» queda con 3,84 h.
- **Eficiencia de ida y vuelta.** Es el producto de las de carga y descarga: BESS 0,92; bombeo 0,81; CAES 0,59; Carnot 0,36.
- **Bombeo.** Su energía se topa en 12 h, lo que no restringe con un ciclo diario. AMEBA también opera el almacenamiento con ciclo diario.
- **Costo de referencia.** BESS de 4 h: 965 USD/kW en 2030, unos 241 USD/kWh.

---

## 6. Transmisión

- **Red de transporte sin pérdidas.** Las 161 líneas de AMEBA quedan en 34 corredores: 29 de red y 5 de enlace a los polos PDGE. Las líneas paralelas se suman en un solo corredor, porque Switch ignora la capacidad de un segundo tramo entre las mismas zonas. Se excluyen 6 enlaces a barras de H₂/NH₃ y 2 líneas desconectadas. La eficiencia es 1 (sección 3).
- **Existente.** 38.519 MW: las líneas de los datos de entrada en servicio el 1-ene-2025. Los 2.672 MW que AMEBA construyó hasta 2025 en 7 corredores no se suman y quedan como candidatos desde 2027; caben en el tope de cada corredor.
- **Obras comprometidas** (`trans_build_limits.csv`):
  - **HVDC Kimal–Alto Jahuel, 2.000 MW, en 2030.** Es el HVDC Kimal–Lo Aguirre, con fecha enero de 2029 en los datos de entrada. No está en servicio el 1-ene-2027, así que entra en el período 2030. La red de AMEBA lleva su terminal a la barra AltoJahuel500.
  - Río Malleco–Pichirropulli, 660 MW, en 2030.
- **Topes acumulados.** Cada corredor puede ampliarse hasta la suma de sus candidatos disponibles hasta ese período. Dentro del horizonte solo están los candidatos de AMEBA de 2025 (los demás entran en 2035, 2040 y 2050): 500 MW por corredor, 300 en dos, desde 2027. En 2025 el tope es 0. Kimal220–LosChangos220 no tiene candidatos y no se amplía.
- **Costos.** Costo overnight por corredor = `branch_inv_cost` × 1.000 USD/MW (entre 17.950 y 625.600 USD/MW), anualizado con vida de 40 años al 6 %, sin O&M, como en AMEBA. La evidencia de la unidad está en `Transmision_anual.csv` (sección 1). Los enlaces PDGE cuestan 1 USD/MW, como en AMEBA.
- **Red existente.** Switch cobra la anualidad de toda la capacidad, también la existente y la comprometida: 175,6 MUSD/año en 2025–2029 y 265,9 MUSD/año desde 2030. Es un costo constante que no cambia ninguna decisión y se cancela en las diferencias entre casos.
- **Fuera del modelo.** Los enlaces que AMEBA construye hacia las barras de H₂/NH₃ (19.892 MW, unos 995 MUSD) no existen en Switch, porque esa demanda se carga en la barra eléctrica.

---

## 7. Reserva, CO₂, ENS y finanzas

- **Reserva sistémica.** AMEBA usa un área única (SEN): primaria 331/85 MW y secundaria 220/322 MW (subir/bajar), constantes. Se suman en 551 MW de subida y 407 MW de bajada. Dan reserva los 104 proyectos que contienen al menos una unidad con reserva en AMEBA: 60 térmicos (existentes y geotermia candidata), 6 hidro que agrupan las 15 centrales con reserva, 34 CSP y 4 baterías Carnot. Cada uno aporta toda su holgura (sin el tope por unidad de AMEBA). Ni FV, ni eólica, ni BESS aportan reserva en AMEBA.
- **Impuesto al CO₂: promedio del período.** AMEBA lo cobra año a año: 0 hasta 2027, 5 USD/t en 2028–2029 y de 8 a 15,8 USD/t entre 2030 y 2035. Con el valor del año de inicio, el período 2027 tendría 0 y el 2033 tendría 11 USD/t, aunque dentro de ese período llega a 15,8. Como el impuesto cambia los precios relativos entre zonas, que es lo que decide la ubicación, se usa el promedio de cada período: 0; 3,33; 9 y 12,93 USD/t.
- **ENS.** 650 USD/MWh, el VOLL de AMEBA (igual para las 153 cargas).
- **Finanzas.** Tasa de descuento e interés de 6 %, la de AMEBA; valor presente a 2025.

---

## 8. Data centers

### 8.1 Lo que ya está en la demanda

Los data centers que operan hoy suman unos **99 MW medios**: los 198 MW instalados en 2024 que la PELP 2028–2032 toma como punto de partida, al 50 % de utilización. El CEN estima 0,9 TWh en 2025, unos 103 MW medios. La demanda de la PELP 2023–2027 se proyecta desde consumos históricos por barra, así que se supone que ya los incluye. Para no contarlos dos veces, **en todos los escenarios** se agrega solo lo que supera ese nivel: 84,15 MW medios en Polpaico500 y 14,85 en Quillota500, el reparto de la PELP 2028–2032. Con los archivos publicados no se puede confirmar que la demanda los incluya.

### 8.2 Escenarios

Carga media agregada al modelo por encima de lo existente, en MW medios. Cada período usa el **promedio** de la trayectoria anual en sus años, y no el valor del año de inicio: 2025–2029 es el tramo de crecimiento más rápido, y el año de inicio subestimaría la carga de los períodos 2025 y 2027.

| Período | `PELP_E2` | `PELP_N1` | `CEN` | `PROPIO`, ubicable | `PROPIO`, fija | `PROPIO`, total |
|---|---:|---:|---:|---:|---:|---:|
| 2025 | 0,0 | 37,5 | 138,3 | 8,0 | 11,5 | 19,5 |
| 2027 | 99,0 | 324,0 | 381,7 | 391,3 | 69,1 | 460,5 |
| 2030 | 211,4 | 661,4 | 611,9 | 1.703,0 | 115,2 | 1.818,2 |
| 2033 | 251,6 | 926,6 | 677,8 | 2.035,2 | 115,2 | 2.150,4 |

- La carga total de data centers del sistema es la de la tabla más los 99 MW existentes.
- En `PELP_E2`, `PELP_N1` y `CEN`, toda la carga agregada es ubicable.
- En `PROPIO`, la parte fija es el llenado de campus ya conectados (sección 8.5) y no se mueve en ningún caso.
- **Reubicable.** En el modo libre, la carga ubicable de los períodos 2025 y 2027 queda en la ubicación base: son proyectos comprometidos (`--dc-libre-desde 2030`). Desde 2030 el modelo elige la zona de lo que se agrega por sobre el nivel de 2027, y un data center ya ubicado no se traslada. En la sensibilidad con `--dc-libre-desde 2027`, solo queda fijo el período 2025.
- El caso `SIN_DC` no agrega nada (sección 8.6).

**Ubicación base** (dónde la ponen las proyecciones), en el período 2033, en % del total ubicable agregado o en MW medios:

| Escenario | Polpaico500 | Quillota500 | AltoJahuel500 | Kimal220 |
|---|---|---|---|---|
| `PELP_E2` | 85 % | 15 % | — | — |
| `PELP_N1` | como E2 | como E2 | — | 75 MW medios por año desde 2026 hasta 750 en 2035 (promedio por período: 37,5; 225; 450 y 675) |
| `CEN` | 89 % | 11 % | — | — |
| `PROPIO` | 43 % + 93,7 fija | 21 % | 36 % + 21,5 fija | — |

Las zonas candidatas del caso libre son las 26 barras eléctricas; los polos PDGE no lo son, porque son polos de generación sin ubicación propia. No hay tope por zona ni costo de conexión o de terreno.

### 8.3 `PELP_E2` y `PELP_N1`: PELP 2028–2032

La PELP 2028–2032 trae los data centers como tres cargas planas (el mismo valor todas las horas del año), cada una en un nodo de su red de 234 nodos:

| Carga | Nodo PELP 2028–2032 | Zona del modelo |
|---|---|---|
| Región Metropolitana | S/E El Salto 220 kV (Huechuraba) | Polpaico500 |
| Valparaíso | S/E Torquemada 110 kV (Concón) | Quillota500 |
| Antofagasta (solo N1) | S/E Kimal 220 kV (María Elena) | Kimal220 |

- **Trayectoria.** RM + Valparaíso: 99 MW medios en 2026, 297 en 2030, 364 en 2035 y 450 en 2057, siempre 85 % / 15 %. Es idéntica en los escenarios E1, E2, E3 y N2. N1 agrega Antofagasta: 75 MW más por año desde 2026 hasta 750 MW en 2035.
- **2025.** Las trayectorias de la PELP 2028–2032 parten en 2026. Para 2025 se usa el nivel de 2026 en RM + Valparaíso, que es el existente (sección 8.1), y 0 en Antofagasta: no se agrega nada sobre lo existente en ese año.
- **E2 y N1.** E2 es el escenario de demanda media. En N1, el informe agrega la carga de Antofagasta como medida para aprovechar el vertimiento del norte; coincide en nodo y tamaño con el campus de IA anunciado en Kimal.
- **Asignación a zonas.** La hicieron dos agentes por separado, con métodos distintos, y llegaron a la misma zona en los tres nodos:
  - uno con distancia geográfica, camino de menor reactancia, reactancia efectiva y reparto de Kron en la red de 234 nodos;
  - otro con el camino eléctrico de cada nodo, factores de distribución de un flujo DC y la zona en que AMEBA dejó las centrales de esos nodos.
- **El Salto** es el único caso dudoso: está en la malla 220/110 kV de Santiago, casi en empate entre Polpaico500 y AltoJahuel500. Se asigna a Polpaico500 porque su única línea de 220 kV llega a Polpaico, que es también el camino de menor reactancia y la barra más cercana (28 km). De los data centers de la RM que operan o tienen aprobación ambiental con capacidad conocida, ~88 % está en esa zona (Quilicura, Lampa, Colina, Huechuraba).

### 8.4 `CEN`: Coordinador Eléctrico Nacional

- **Capacidad hasta 2030.** La identificada por el CEN en su Proyección de Demanda 2026–2046 (figura 5-13): 398 MW en 2025, 552 en 2026, 642 en 2027, 963 en 2028, 1.281 en 2029 y **1.381 MW en 2030**. El CEN la deja plana después, porque se agota la cartera de proyectos informados por las empresas.
- **Crecimiento desde 2031: 3 % anual.** Una cartera agotada no implica que la industria deje de crecer. Se supone que la capacidad crece 3 % anual desde 2031, la misma tasa del escenario propio: 1.381 MW en 2030 y unos 1.600 MW en 2035.
- **Utilización: 50 %**, la misma con que la PELP pasa de capacidad a demanda. Da 690 MW medios en 2030.
- **Reparto.** El del CEN al 2030, en todos los años: RM 1.225 MW (a Polpaico500) y Valparaíso 155 MW (a Quillota500), 89 % y 11 %.

### 8.5 `PROPIO`: catastro de solicitudes de conexión

Proyección construida desde proyectos con solicitud de conexión, no desde anuncios. La base es el catastro de **Raúl Ugarte (CENTRA UAI)**: las solicitudes de conexión de data centers al CEN (plataforma de Acceso Abierto) vigentes en su cronograma, que suman 4.233,4 MW, y los proyectos del SEIA. Se complementa con un catálogo propio de 35 proyectos.

**Reglas de conciliación:**

1. **Existentes.** Toda solicitud vigente con conexión hasta 2025 se supone dentro de la demanda (sección 8.1) y no se agrega: 12 solicitudes, 428,4 MW. Las ampliaciones con solicitud propia desde 2026 sí entran.
2. **Un campus, una vez.** Se descartan las alternativas y duplicados: el segundo alimentador de 14 MW del mismo data center (misma subestación y fecha) y una solicitud detenida que repite otra. Aparte, quedan fuera dos solicitudes vigentes que no informan MW.
3. **Catálogo.** Un proyecto del catálogo se suma solo si no corresponde a un grupo del catastro (mismo titular, sitio o subestación; la comuna sola no basta). El único adicional es Cirion SAN2 (Quilicura, 20 MW en 2026), que se conecta en distribución y no aparece en el CEN. Los anuncios sin año de conexión (Atacama Data, campus de Grenergy, Solutions 2) quedan fuera.
4. **Utilización: 50 %** de los MW solicitados, en el año estimado de conexión, como carga plana.

**Resultado:** 19 solicitudes nuevas (3.791 MW) más Cirion = 3.811 MW solicitados, 1.905,5 MW medios en 2032.

| Año | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2031 | 2032 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| MW medios acumulados | 0 | 16 | 22 | 454 | 698 | 1.448 | 1.755,5 | 1.905,5 |

**Crecimiento desde 2033: 3 % anual.** Las solicitudes llegan hasta 2032. Desde 2033, la demanda total de data centers crece 3 % anual, la misma tasa de CEN: lo que ya está en la demanda (99 MW medios), el llenado de los campus conectados (115,2) y lo solicitado (1.905,5), 2.119,7 MW medios en 2032. El aumento es carga nueva y ubicable; su ubicación base reparte el aumento en proporción a lo solicitado en cada zona.

**Ubicación por subestación de conexión** (criterio: la barra de 500/220 kV que la abastece, verificada con la red de 234 nodos):

| Zona | MW solicitados | Subestaciones (comuna) |
|---|---:|---|
| Polpaico500 | 1.648 | Chacabuco, Quilicura y Punta Verde (Quilicura); Chicureo (Colina); Nueva Lampa y Santa Teresa (Lampa); Manuel Rodríguez y Polpaico 500 kV (Tiltil); Cirion (Quilicura) |
| AltoJahuel500 | 1.363 | Seccionadora Lo Aguirre 500 kV y Lo Prado (Pudahuel); Bajos de Mena (Puente Alto); Odata San Bernardo; Alto Jahuel 110 kV (Buin) |
| Quillota500 | 800 | La Pólvora 220 kV (Valparaíso) |

**Casos dudosos, decididos por el equipo del proyecto:**

- **Lo Aguirre → AltoJahuel500** (1.025 MW solicitados). Eléctricamente es un empate: Lo Aguirre secciona la línea Polpaico–Alto Jahuel, y el reparto de Kron da 51 % y 47 %. Decide la red de AMEBA, que lleva el terminal del HVDC Kimal–Lo Aguirre a AltoJahuel500. Ponerlos en Polpaico500 los separaría del HVDC con que comparten barra en la realidad.
- **Ignis = 2 proyectos.** Noviciado I (Lo Aguirre) y Pacífico 33-S (La Pólvora), de 500 MW cada uno, tienen otro nombre, otra comuna y otra región.
- **SC1 y SC2 = 2 proyectos.** SC1 (Manuel Rodríguez, 300 MW, detenida) y SC2 (Polpaico, 500 MW) tienen distinto titular, subestación y potencia.

Dos agentes hicieron la conciliación por separado, con las mismas reglas, y llegaron a la misma trayectoria por zona y año, sin ninguna diferencia.

**Llenado de los campus ya conectados: 115,2 MW medios fijos.** Las conexiones existentes (regla 1) suman 428,4 MW. Con la misma utilización de 50 %, a plena ocupación consumirían 214,2 MW medios. Hoy consumen unos 99–103 MW medios, según dos fuentes: la PELP (198 MW instalados × 50 %) y el CEN (0,9 TWh en 2025). La diferencia, 214,2 − 99 = 115,2 MW medios, es crecimiento dentro de conexiones que ya existen y que no aparece en ninguna solicitud nueva.

- **Fija.** Entra como carga fija, porque esos campus ya están construidos: 93,7 MW medios en Polpaico500 (Lampa, Colina, Quilicura) y 21,5 en AltoJahuel500 (San Bernardo, Padre Hurtado), en proporción a sus MW conectados.
- **Rampa.** Sube linealmente hasta 2030, un 20 % por año desde 2026, así que el período 2025 promedia 11,5 MW medios y el 2027, 69,1.

**Es una cota superior.** Toma toda la cartera vigente sin probabilidad de realización: en 2030 son 2.896 MW solicitados, frente a los 1.381 MW que identifica el CEN. Según el historial del propio catastro, en las cohortes de 2018–2023 solo el 25 % de los MW solicitados llegó a declararse en construcción. El catastro trae además un escenario con probabilidades que da 695 MW al 2030.

### 8.6 `SIN_DC`

Carbono Neutralidad con la demanda de AMEBA tal cual (que incluye los ~99 MW existentes) y sin carga adicional de data centers. Solo se corre en modo base. Es la referencia para medir el costo extra de los data centers de cada escenario.

---

## 9. Limitaciones

- **Previsión perfecta hasta 2035.** El modelo conoce todo el horizonte y no ve lo que pasa después. En el caso libre, cada data center va a la zona más barata desde que entra hasta 2035, con los precios futuros que el propio modelo produce.
- **Sin compromiso de unidades ni inercia.** No hay mínimos técnicos, rampas, costos de partida ni tiempos mínimos; el problema es lineal. Algunas centrales que AMEBA opera en su mínimo técnico quedan libres en Switch.
- **Transporte en vez de flujo DC.** No hay leyes de Kirchhoff. En la PELP 2028–2032, un modelo de transporte deja pasar 20–40 % más de flujo norte → centro que el flujo DC, lo que abarata abastecer la RM: el caso base sale más barato de lo que es y el ahorro de ubicar bien queda subestimado por este lado.
- **Sin costos de conexión ni de terreno de los data centers**, y sin tope por zona. El ahorro es solo del sistema eléctrico y, por este lado, una cota superior: el caso libre puede concentrar toda la carga en una o dos zonas sin pagar subestaciones, líneas de conexión ni terreno.
- **Red de 26 barras.** Es la red de AMEBA: agrega subestaciones que en la realidad están separadas (toda la demanda de Santiago está en dos barras, AltoJahuel500 y Polpaico500) y no tiene criterio N−1.
- **Hidro sin embalse entre meses.** La energía mensual es la que despachó AMEBA, la misma en todos los casos.
- **Períodos 2025 y 2027 con datos de su año de inicio.** El norte queda sin HVDC en 2025–2029. La ubicación de los data centers es fija en esos dos períodos (`--dc-libre-desde 2030`).
- **Regla del 1 de enero con períodos de dos y tres años.** Las 9 unidades a carbón que cierran el 1-ene-2026 (2.117 MW) operan todo el período 2025, también en 2026, cuando AMEBA ya no las tiene. Al revés, las reconversiones de 2026 (500 MW) no están en el período 2025.
- **Flota real con la regla del punto medio.** Lo que entró en 2026 está desde 2027: el período 2025 tiene 1.689 MW de BESS, frente a 3.880 MW operativos a oct-2026.
- **BESS en construcción como costo hundido.** 14 (843 MW) traen incumplimiento de hitos según la CNE y entran igual (sección 4.4).
- **Vida útil por períodos completos** (`--retire late`). Santa María (379 MW de carbón) opera en 2032, y Cochrane y Petropower (492 MW) en 2035, un año más que en AMEBA. Afecta igual al caso base y al libre.
- **Carga de data centers plana**, con 50 % de utilización, sin sensibilidad a ese supuesto y sin flexibilidad horaria.
- **Reserva simplificada.** Sin tope de reserva por unidad (sección 4.6 de la formulación).

---

## 10. Pendientes: salidas de AMEBA usadas como dato

Tres entradas de Switch salen todavía de la solución de AMEBA y no de sus datos de entrada. Son las mismas en todos los casos, así que no favorecen al caso base ni al libre, pero fijan decisiones de operación que Switch debería tomar por sí mismo:

1. **Energía hidro por día típico** (sección 5.1): la generación que AMEBA despachó cada mes, neta de servicios auxiliares.
2. **Perfil del consumo de H₂ y NH₃** (sección 3): el flujo horario que AMEBA mandó a las barras auxiliares.
3. **Factor 1,031 de la demanda** (sección 3): se obtuvo del balance de la solución de AMEBA y no figura en ningún archivo de entrada.
