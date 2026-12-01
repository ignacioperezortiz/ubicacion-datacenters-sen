# Ubicación de data centers en el Sistema Eléctrico Nacional

¿Cuánto se ahorra en la planificación del sistema eléctrico chileno si los data centers se ubican donde le conviene al sistema, en vez de donde dicen las proyecciones?

Proyecto del curso **Economía, Resiliencia y Mercados Energéticos** (Universidad Adolfo Ibáñez, 2026-S2).

El estudio usa el modelo de planificación de generación y transmisión [Switch 2.0.9](https://github.com/switch-model/switch) sobre la red de la **PELP 2023–2027** (Ministerio de Energía, escenario Carbono Neutralidad), en el mediano plazo: de 2025 a 2035. Le agrega cuatro proyecciones de demanda de data centers y compara tres situaciones:

| Caso | Qué representa |
|---|---|
| Sin data centers | Carbono Neutralidad sin data centers proyectados. Los que ya operan, ~99 MW medios, están dentro de la demanda de la PELP. |
| **Base** | Los data centers proyectados, en las zonas que indican las proyecciones. |
| **Libre** | Los mismos MW y en los mismos años, pero el modelo elige la zona desde 2030. Lo que se conecta en los períodos 2025 y 2027 son proyectos ya comprometidos y queda en su zona. Una sensibilidad deja elegir desde 2027. |

**Horizonte.** Cuatro períodos: 2025 (2025–2026), 2027 (2027–2029), 2030 (2030–2032) y 2033 (2033–2035), con 12 días típicos cada uno. El período 2025 queda fijo con la realidad: la flota de AMEBA, el modelo de la PELP 2023–2027, en servicio el 1-ene-2025, más las centrales solares fotovoltaicas, eólicas y de baterías reales que entraron desde 2024 o están en pruebas o en construcción (15,7 GW, cada proyecto desde el período que le corresponde por su fecha), como costo hundido. El modelo decide generación, almacenamiento y transmisión desde 2027. Ninguna inversión que decidió AMEBA entra como dato.

## Resultados principales

Valor presente a 2025, en millones de USD, con tasa de 6 %. El sistema sin data centers proyectados cuesta **14.515,7 MMUSD**.

| Escenario de data centers | Costo extra, ubicación proyectada | Costo extra, ubicación óptima | Ahorro | Ahorro / costo extra | Costo extra por MWh de data centers |
|---|---:|---:|---:|---:|---:|
| PELP 2028–2032, E2 | 332,2 | 301,4 | 30,9 | 9,3 % | 35,1 → 31,9 USD/MWh |
| Coordinador (CEN 2026) | 1.276,9 | 1.211,3 | 65,6 | 5,1 % | 41,4 → 39,3 USD/MWh |
| PELP 2028–2032, N1 | 1.101,4 | 982,8 | 118,6 | 10,8 % | 33,8 → 30,2 USD/MWh |
| Proyección propia (solicitudes CEN) | 2.616,9 | 2.222,0 | 394,9 | 15,1 % | 35,7 → 30,3 USD/MWh |

Ubicar bien los data centers evita entre el 5 % y el 15 % del costo que le agregan al sistema, de 7,3 a 8,4 USD por MWh reubicado. Zonas que elige el modelo: el sur, sobre todo Nueva Ancud; en la proyección propia, el 90 % va a cuatro zonas del sur y el 9 % a Parinas, en el norte grande. Las proyecciones los ponen sobre todo en Santiago y Valparaíso. Si el modelo elige desde 2027, el ahorro sube a 89,4–632,0 MMUSD, entre el 17 % y el 27 % del costo extra: lo que se agrega en 2027 va a Parinas, la zona más barata de ese período, y lo de 2030 en adelante, sobre todo al sur. Con la eólica candidata 10 % más cara, el ahorro baja a 29,6–371,8 MMUSD (4,8–13,8 % del costo extra) y lo reubicable sigue yendo al sur. El análisis completo, con la matriz eficiente, la transmisión, las inversiones, los precios y las emisiones, está en **[docs/ANALISIS.md](docs/ANALISIS.md)**.

## Contenido

```
casos/<CASO>/inputs/                    entradas de Switch (una carpeta por caso)
casos/<CASO>/outputs_base/              salidas del caso base
casos/<CASO>/outputs_libre/             salidas del caso libre
casos/<CASO>/outputs_libre_desde2027/   sensibilidad: ubicación libre desde 2027
casos/<CASO>/log_*.txt                  registro de cada corrida (tiempos, tamaño del problema)
casos_sensibilidad/capex_eolica_10/<CASO>/   sensibilidad: CAPEX eólico +10 % (entradas, salidas y logs)
modulos/                                módulos propios de Switch
scripts/                                corrida, resultados, análisis, sensibilidad y gráficos
resultados/tablas/                      tablas de resultados (CSV)
resultados/sensibilidad/<nombre>/tablas/   tablas de resultados.py y analisis.py para cada juego de sensibilidad
resultados/figuras/                     gráficos (PNG y SVG)
docs/                                   formulación, datos y supuestos, análisis, validación, cambios
presentacion/                           presentación del curso y su código
```

Los casos son `SIN_DC`, `PELP_E2`, `CEN`, `PELP_N1` y `PROPIO`. La demanda de data centers de cada escenario está en `casos/<CASO>/inputs/dc_*.csv`. La flota real desde 2024 está en `casos/<CASO>/inputs/gen_build_predetermined.csv` (proyectos `*_real` y `*_REAL_*`), y la lista de los 409 proyectos con su fuente, en `presentacion/fuente/datos/flota_real_2024_2026.csv`.

**Módulos propios** (`modulos/`):
- `data_centers.py`: demanda de data centers con ubicación fija o elegida por el modelo. El total por período es un dato y un data center no se traslada.
- `reserva_simple.py`: reserva sistémica de subida y bajada, sin compromiso de unidades.
- `limites_transmision.py`: obras de transmisión comprometidas y topes de ampliación de los candidatos de la PELP.
- `topes_tecnologia.py`: tope a los MW nuevos de una tecnología en un período, sumando todas las zonas. No se carga en estos casos: los topes anuales de AMEBA, sumados en los años de cada período, no restringen.
- `precios.py`: exporta los precios marginales por zona y hora a partir de los duales del balance.

**Documentación** (`docs/`):
- [FORMULACION.md](docs/FORMULACION.md): el modelo matemático en la notación del curso.
- [DATOS_Y_SUPUESTOS.md](docs/DATOS_Y_SUPUESTOS.md): de dónde sale cada entrada y por qué.
- [ANALISIS.md](docs/ANALISIS.md): resultados con tablas y gráficos.
- [VALIDACION.md](docs/VALIDACION.md): cómo se validó cada fase.
- [CAMBIOS_2035.md](docs/CAMBIOS_2035.md): qué cambió en la versión final, con horizonte 2035, y por qué.
- [CAMBIOS_2025.md](docs/CAMBIOS_2025.md): el cambio anterior, de la primera versión, que partía en 2026, a la que partía en 2025 y llegaba a 2054.

El repositorio no incluye los datos originales de la PELP, los reportes con que se armó la flota real ni los scripts que los tradujeron a Switch. Las entradas ya traducidas están en `casos/`, y `docs/DATOS_Y_SUPUESTOS.md` explica cómo se construyeron.

## Cómo replicar el estudio

### 1. Requisitos

- **Python 3.11.**
- **Un solver lineal:**
  - **Gurobi 13** (recomendado). La licencia académica es gratuita en [gurobi.com](https://www.gurobi.com/academia/academic-program-and-licenses/). El estudio se resolvió con él.
  - **HiGHS** (libre, se instala con `highspy`). Es una alternativa, pero bastante más lenta en estos casos; no se midió su tiempo con los casos finales.
- **Memoria:** con Gurobi, el ordenamiento de la barrera tiene un pico de unos 45 GB durante el primer minuto de cada corrida; después la factorización ocupa ~1,2 GB. Con 64 GB, conviene no iniciar dos corridas a la vez.

```bash
python -m venv .venv
```

En Windows:

```bash
.venv\Scripts\activate
```

En Linux o macOS:

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

Con Gurobi, la licencia (`gurobi.lic`) debe estar en la carpeta de usuario, o su ruta en la variable `GRB_LICENSE_FILE`.

### 2. Resolver los casos

Desde la raíz del repositorio. Todos los casos, uno a la vez con 14 hilos (por omisión, el script inicia 3 a la vez con 6 hilos, y los picos de memoria simultáneos pueden agotar 64 GB):

```bash
python scripts/correr_casos.py --paralelo 1 --hilos 14
```

Un solo caso:

```bash
python scripts/correr_casos.py PELP_E2 --modos base libre --paralelo 1 --hilos 14
```

Con HiGHS en vez de Gurobi:

```bash
python scripts/correr_casos.py SIN_DC --modos base --solver appsi_highs
```

El caso `SIN_DC` se resuelve solo en modo base, así que «todos los casos» son 9 corridas. Cada corrida reescribe `casos/<CASO>/outputs_<modo>/` y su log.

Sensibilidad con la ubicación libre desde 2027, una corrida por escenario (`PELP_E2`, `CEN`, `PELP_N1` y `PROPIO`), desde la carpeta del caso y con la raíz del repositorio en `PYTHONPATH` (en PowerShell, `$env:PYTHONPATH = "..\.."` antes de `switch solve`):

```bash
cd casos/PELP_E2
PYTHONPATH=../.. switch solve --inputs-dir inputs --outputs-dir outputs_libre_desde2027 --solver gurobi_direct --dc-modo libre --dc-libre-desde 2027 --suffixes dual --solver-options-string "Method=2 Threads=14"
```

Sensibilidad de CAPEX eólico +10 %: un juego de casos completo (sin data centers, 4 escenarios × base y libre, 9 corridas) con el costo de inversión de los candidatos eólicos multiplicado por 1,10. `preparar_capex_eolica.py` arma sus entradas desde `casos/` (ya están en el repositorio) y `correr_casos.py --casos` las resuelve:

```bash
python scripts/preparar_capex_eolica.py
```

```bash
python scripts/correr_casos.py --casos casos_sensibilidad/capex_eolica_10 --paralelo 1 --hilos 14
```

**Reproducibilidad exacta.** Con Gurobi y el mismo número de hilos que la corrida original (`hilos` en `resultados/tablas/tiempos_computo.csv`), la solución se reproduce bit a bit. Con otro número de hilos, el costo total es el mismo (diferencia relativa ~1e-16) y la ubicación de los data centers también. Pueden cambiar soluciones alternativas de igual costo: unos MW de almacenamiento entre zonas vecinas con parámetros idénticos, o el reparto del vertimiento. Los archivos horarios pesados (`dispatch.csv` y otros) no están en el repositorio y se regeneran al correr. La opción `--dc-libre-desde 2030` (por omisión) fija en el modo libre la ubicación de los data centers de los períodos anteriores a 2030 (2025 y 2027).

### 3. Regenerar tablas y gráficos

```bash
python scripts/resultados.py
```

```bash
python scripts/tiempos_computo.py
```

```bash
python scripts/analisis.py
```

```bash
python scripts/resultados.py --casos casos_sensibilidad/capex_eolica_10 --salida resultados/sensibilidad/capex_eolica_10/tablas
```

```bash
python scripts/analisis.py --casos casos_sensibilidad/capex_eolica_10 --salida resultados/sensibilidad/capex_eolica_10/tablas
```

```bash
python scripts/sensibilidad.py
```

```bash
python scripts/graficos.py
```

`resultados.py` calcula costos, el costo extra respecto del caso sin data centers, el ahorro, la ubicación, la capacidad, la transmisión y los precios. `analisis.py` agrega la matriz eficiente, las inversiones y la expansión por zona. `sensibilidad.py` compara el ahorro de la referencia (libre desde 2030) con el de la ubicación libre desde 2027 y el de cada juego de casos de `casos_sensibilidad/` (`resultados/tablas/sensibilidad_libre_desde.csv`). Con `--casos` y `--salida`, `resultados.py` y `analisis.py` arman las mismas tablas para un juego de sensibilidad. Los resultados de este repositorio se regeneran sin volver a resolver, porque las salidas ya están incluidas.

## Tiempos de cómputo

Cada caso es un programa lineal de **1,70 millones de restricciones, 1,49 millones de variables y 6,96 millones de coeficientes**. Tras el presolve de Gurobi quedan 0,80 × 1,08 millones. Se resolvió con Gurobi 13.0.3 por barrera, con 5 hilos y hasta 3 corridas a la vez, lanzadas cada unos 3 minutos, en un computador de 16 núcleos físicos (22 lógicos) y 63 GB de RAM. **Una corrida tarda entre 5 y 8 minutos.**

- **Estudio completo:** 13 corridas: sin data centers, 4 escenarios × base y libre, y 4 de sensibilidad con la ubicación libre desde 2027. Se resolvieron en 49 minutos de reloj. La sensibilidad de CAPEX eólico +10 % son 9 corridas más (5,3–6,4 minutos cada una, 31 minutos de reloj).
- **Tiempos por etapa y por corrida:** lectura y construcción del modelo, 22–28 s; paso del modelo a Gurobi y lectura de la solución, 83–98 s; Gurobi (presolve, barrera y crossover), 150–177 s; escritura de resultados, 45–48 s. En total, 5,3–6,0 minutos en las 9 corridas principales (`resultados/tablas/tiempos_computo.csv`) y 7,0–7,7 en las 4 de sensibilidad (`casos/corrida_2035.txt`).
- **Memoria:** el ordenamiento de la barrera tiene un pico de unos 45 GB durante el primer minuto; después la factorización ocupa ~1,2 GB. Por eso las corridas simultáneas se inician desfasadas.
- **12 días típicos**, uno por mes, como AMEBA. La versión hasta 2054 usaba 6, porque con 12 días y siete períodos la barrera se quedaba sin memoria.

## Supuestos y limitaciones principales

- **Planificación** con previsión perfecta, sin compromiso de unidades ni inercia, con reserva sistémica, de 2025 a 2035 y con valor presente a 2025.
- **Punto de partida:** las unidades de los datos de entrada de AMEBA en servicio el 1 de enero de 2025 y la flota real desde 2024: 5.090 MW solares fotovoltaicos, 310 MW eólicos y 10.290 MW de baterías, de los reportes del Ministerio de Energía y de la Comisión Nacional de Energía. Lo que AMEBA decidió construir vuelve a ser candidato desde 2027. Las obras de transmisión comprometidas (enlace de corriente continua Kimal–Lo Aguirre, 2.000 MW, y Río Malleco–Pichirropulli, 660 MW) entran en 2030.
- **Red:** modelo de transporte sin pérdidas. La red de 31 zonas tiene solo 3–4 lazos.
- **Demanda de data centers:** plana, igual al 50 % de la capacidad instalada o solicitada, el mismo factor de la PELP. Las proyecciones del CEN y la propia, que terminan en 2030 y 2032, crecen después 3 % anual.
- **Salidas de AMEBA que se usan como dato:** la energía hidro por día típico, el perfil de consumo de hidrógeno y amoníaco y el factor 1,031 de la demanda. Son pendientes documentados.
- **Fuera de esta versión:** flujo de potencia linealizado (flujo DC), fibra óptica, otros escenarios de la PELP, la red de 234 nodos, tarifas y sensibilidad a la utilización ([docs/CAMBIOS_2035.md](docs/CAMBIOS_2035.md)).
- **Sin costos de conexión ni de terreno** de los data centers: el ahorro es solo del sistema eléctrico.
- **Escenario propio:** viene de un catastro de solicitudes de conexión al Coordinador Eléctrico Nacional (Acceso Abierto) cruzado con el SEIA, elaborado por Raúl Ugarte (CENTRA UAI), conciliado sin duplicados con la demanda de la PELP y con un catálogo propio de proyectos.

El detalle está en [docs/DATOS_Y_SUPUESTOS.md](docs/DATOS_Y_SUPUESTOS.md).

## Fuentes

- **Ministerio de Energía:** Planificación Energética de Largo Plazo 2023–2027 (Informe Definitivo) y 2028–2032 (Informe Preliminar); *Reporte de proyectos en construcción e inversión en el sector energía* (ene-2024 a oct-2026).
- **Comisión Nacional de Energía:** Resolución Exenta N° 603/2026, declaración en construcción (oct-2026).
- **Coordinador Eléctrico Nacional:** Proyección de Demanda de Largo Plazo 2026–2046 y Plataforma de Acceso Abierto.
- **Servicio de Evaluación Ambiental:** SEIA.
- **Modelo:** Switch, de Fripp, Johnston, Mileva, Maluenda y otros (licencia Apache 2.0).

## Presentación

La presentación del curso (PPTX y PDF) y el código que la genera desde `resultados/` y `casos/` están en [presentacion/](presentacion/). Cómo regenerarla y editarla: [presentacion/README.md](presentacion/README.md).
