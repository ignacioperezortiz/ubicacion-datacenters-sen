"""Extrae de las tablas de resultados del estudio todas las cifras que usa la presentación y las escribe
en cifras.json, que lee build.js. Así las láminas de casos y resultados no tienen números escritos a mano.

Uso: python -I extraer_cifras.py [<carpeta del repositorio> [cifras.json]]
Por omisión usa el repositorio que contiene este archivo (<repo>/presentacion/fuente/).
"""
import json
import sys
from pathlib import Path

import pandas as pd

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
SALIDA = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).with_name('cifras.json')
T = REPO / 'resultados' / 'tablas'
ESC = ['PELP_E2', 'CEN', 'PELP_N1', 'PROPIO']
ETIQ = {'PELP_E2': 'PELP E2', 'CEN': 'CEN', 'PELP_N1': 'PELP N1', 'PROPIO': 'Propio'}
DC_LIBRE_DESDE = 2030

leer = lambda nombre: pd.read_csv(T / nombre)
cif = {'escenarios': [ETIQ[e] for e in ESC]}

# ---- Tiempo: períodos y año base ----
entradas = REPO / 'casos' / 'SIN_DC' / 'inputs'
periodos = pd.read_csv(entradas / 'periods.csv')
cif['periodos'] = [int(p) for p in periodos['INVESTMENT_PERIOD']]
cif['periodos_rango'] = [f"{int(a)}–{int(b)}" for a, b in zip(periodos['period_start'], periodos['period_end'])]
cif['anio_base'] = int(pd.read_csv(entradas / 'financials.csv')['base_financial_year'].iloc[0])

# ---- Días típicos y demanda anual media por período (TWh/año), de las entradas del caso sin data centers ----
series = pd.read_csv(entradas / 'timeseries.csv')
cif['dias_tipicos'] = int(series.groupby('ts_period').size().iloc[0])
horas = pd.read_csv(entradas / 'timepoints.csv').merge(series, left_on='timeseries', right_on='TIMESERIES')
horas['peso_anual'] = horas['ts_duration_of_tp'] * horas['ts_scale_to_period'] / horas['ts_period'].map(
    dict(zip(periodos['INVESTMENT_PERIOD'], periodos['period_end'] - periodos['period_start'] + 1)))
cargas = pd.read_csv(entradas / 'loads.csv').merge(horas[['timepoint_id', 'ts_period', 'peso_anual']],
                                                   left_on='TIMEPOINT', right_on='timepoint_id')
demanda = (cargas['zone_demand_mw'] * cargas['peso_anual']).groupby(cargas['ts_period']).sum() / 1e6
cif['demanda_twh'] = [round(float(demanda[p]), 0) for p in cif['periodos']]

# ---- Flota real desde 2024 como costo hundido (proyectos *_REAL_* y *_real de las entradas) ----
predet = pd.read_csv(entradas / 'gen_build_predetermined.csv')
reales = predet[predet['GENERATION_PROJECT'].str.contains('_REAL_|_real$')]
tecnologia = reales['GENERATION_PROJECT'].map(lambda g: 'BESS' if g.startswith('ESS_') else g.split('_')[0])
cif['flota_real'] = {t: round(float(v), 0) for t, v in reales.groupby(tecnologia)['build_gen_predetermined'].sum().items()}
energia = pd.to_numeric(reales['build_gen_energy_predetermined'], errors='coerce')   # "." en los que no almacenan
cif['flota_real_bess_mwh'] = round(float(energia[tecnologia == 'BESS'].sum()), 0)

# ---- Costos: costo extra y ahorro ----
costos = leer('costos.csv').set_index('escenario').loc[ESC]
cif['costo_sin_dc'] = float(costos['costo_sin_dc_MMUSD'].iloc[0])
cif['extra_base'] = costos['extra_base_MMUSD'].round(0).tolist()
cif['extra_libre'] = costos['extra_libre_MMUSD'].round(0).tolist()
cif['ahorro'] = costos['ahorro_MMUSD'].round(0).tolist()
cif['ahorro_pct_extra'] = costos['ahorro_pct_del_extra'].round(0).tolist()
cif['extra_usd_mwh_base'] = costos['extra_base_usd_mwh'].round(0).tolist()
cif['extra_usd_mwh_libre'] = costos['extra_libre_usd_mwh'].round(0).tolist()
res_dc = leer('escenarios_dc_resumen.csv').set_index('escenario').loc[ESC]
cif['ahorro_usd_mwh_reubicable'] = res_dc['ahorro_usd_por_mwh_reubicable'].round(1).tolist()
cif['reubicable_ultimo_pct'] = res_dc['reubicable_ultimo_pct'].round(0).tolist()

# ---- Escenarios de data centers: MW medios por período y ubicación proyectada al último período ----
esc_dc = leer('escenarios_dc.csv')
cif['dc_total_por_periodo'] = {ETIQ[e]: esc_dc[esc_dc['escenario'] == e].sort_values('periodo')['dc_total_MW'].round(0).tolist()
                               for e in ESC}
ubic = leer('ubicacion_dc.csv')
zonas = leer('zonas.csv')
ultimo = cif['periodos'][-1]
u = ubic[ubic['PERIOD'] == ultimo].merge(zonas[['zona', 'nombre', 'region', 'orden']], left_on='LOAD_ZONE', right_on='zona')
reg = u[u['modo'] == 'base'].groupby(['escenario', 'region'])['dc_total_mw'].sum().unstack(fill_value=0).reindex(ESC, fill_value=0)
cif['ubicacion_proyectada_region'] = {r: reg[r].round(0).tolist() for r in reg.columns}

# ---- Ubicación por zona en el último período: proyectada -> óptima ----
tabla = u.pivot_table(index=['orden', 'nombre', 'region'], columns=['escenario', 'modo'], values='dc_total_mw', aggfunc='sum')
filas = []
for (orden, nombre, region), fila in tabla.sort_index().iterrows():
    celdas = []
    for e in ESC:
        b = fila.get((e, 'base'), float('nan'))
        l = fila.get((e, 'libre'), float('nan'))
        b, l = (0 if pd.isna(b) else b), (0 if pd.isna(l) else l)
        celdas.append('–' if b < 0.5 and l < 0.5 else f'{b:,.0f} → {l:,.0f}'.replace(',', '.'))
    filas.append({'zona': f'{nombre.rsplit(" ", 1)[0]} ({region})', 'celdas': celdas})
cif['ubicacion_por_zona'] = filas

# ---- Capacidad construida al último período, libre - base ----
inv = leer('inversiones_libre_menos_base.csv')
cap = {}
for grupo, nombre in [('Eólica', 'Eólica'), ('Solar FV', 'Solar FV'), ('Baterías', 'Baterías'), ('Bombeo', 'Bombeo')]:
    sub = inv[inv['grupo'] == grupo].set_index('escenario').reindex(ESC)['dif_MW'].fillna(0)
    cap[nombre] = sub.round(0).tolist()
tx = leer('transmision_libre_menos_base.csv').groupby('escenario')['dif_MW'].sum().reindex(ESC)
cap['Transmisión'] = tx.round(0).tolist()
cif['cambio_capacidad'] = cap

# ---- Ahorro por tipo de costo (base - libre) ----
comp = pd.read_csv(T / 'costos_por_componente.csv', header=[0, 1, 2], index_col=0)
comp.columns = pd.MultiIndex.from_tuples([(a, b) for a, b, _ in comp.columns])
def comp_ahorro(filas_tipo):
    return [round(sum(float(comp.loc[f, (e, 'base - libre')]) for f in filas_tipo), 0) for e in ESC]
cif['ahorro_componentes'] = {
    'Inversión en generación y almacenamiento': comp_ahorro(['Generación y almacenamiento: inversión + O&M fijo',
                                                             'Almacenamiento: inversión + O&M fijo en energía (MWh)']),
    'Combustible': comp_ahorro(['Combustible']),
    'Transmisión': comp_ahorro(['Transmisión: inversión + O&M fijo (incluye la existente)']),
    'Impuesto al CO₂ y O&M variable': comp_ahorro(['Impuesto al CO2', 'O&M variable']),
    'Energía no suministrada': comp_ahorro(['Energía no suministrada (VOLL)']),
}

# ---- Capacidad nueva por MW de data center y emisiones ----
rc = leer('resumen_casos.csv').set_index(['escenario', 'modo'])
nueva = lambda e, m: rc.loc[(e, m), 'generacion_nueva_MW'] + rc.loc[(e, m), 'almacenamiento_nuevo_MW']
dc_ult = {e: rc.loc[(e, 'base'), f'dc_{ultimo}_MW'] for e in ESC}   # resumen_casos.csv nombra la columna con el año
cif['mw_nuevos_por_mw_dc_base'] = [round((nueva(e, 'base') - nueva('SIN_DC', 'base')) / dc_ult[e], 1) for e in ESC]
cif['mw_nuevos_por_mw_dc_libre'] = [round((nueva(e, 'libre') - nueva('SIN_DC', 'base')) / dc_ult[e], 1) for e in ESC]
cif['emisiones_menos_libre_Mt'] = [round(rc.loc[(e, 'base'), 'emisiones_acumuladas_MtCO2'] - rc.loc[(e, 'libre'), 'emisiones_acumuladas_MtCO2'], 1) for e in ESC]
cif['dc_ultimo_periodo'] = [round(dc_ult[e], 0) for e in ESC]

# ---- Precio de una carga plana en el último período sin data centers: zonas elegidas frente a proyectadas ----
# (con horizonte 2050 se usaba 2040; desde el 30-nov-2026 el horizonte llega a 2035)
cif['anio_precio'] = int(ultimo)
pz = leer('precios_zonales.csv')
p40 = pz[(pz['escenario'] == 'SIN_DC') & (pz['modo'] == 'base') & (pz['periodo'] == ultimo)].set_index('zona')['precio_carga_plana_usd_mwh']
fijo_hasta = max(p for p in cif['periodos'] if p < DC_LIBRE_DESDE)
elegidas, proyectadas = set(), set()
for e in ESC:
    sub = ubic[ubic['escenario'] == e]
    piv = sub.pivot_table(index='LOAD_ZONE', columns=['modo', 'PERIOD'], values='dc_ubicado_mw', aggfunc='sum').fillna(0)
    libre_ult = piv.get(('libre', ultimo), pd.Series(dtype=float))
    libre_fijo = piv.get(('libre', fijo_hasta), pd.Series(0, index=piv.index))
    nuevo = libre_ult - libre_fijo.reindex(libre_ult.index, fill_value=0)
    elegidas |= set(nuevo[nuevo > max(1.0, 0.01 * nuevo[nuevo > 0].sum())].index)   # zonas con al menos el 1 % de lo reubicado
    base_ult = piv.get(('base', ultimo), pd.Series(dtype=float))
    proyectadas |= set(base_ult[base_ult > 1].index)
cif['zonas_elegidas'] = sorted(elegidas)
cif['zonas_proyectadas'] = sorted(proyectadas)
cif['precio_ref_elegidas'] = [round(p40.reindex(sorted(elegidas)).min(), 1), round(p40.reindex(sorted(elegidas)).max(), 1)]
cif['precio_ref_proyectadas'] = [round(p40.reindex(sorted(proyectadas)).min(), 1), round(p40.reindex(sorted(proyectadas)).max(), 1)]

# ---- Tamaño del problema y tiempos de cómputo ----
tc = leer('tiempos_computo.csv')
cif['filas'] = int(tc['filas'].max())
cif['columnas'] = int(tc['columnas'].max())
cif['minutos_corrida'] = [round(float(tc['reloj_total_min'].min())), round(float(tc['reloj_total_min'].max()))]
cif['n_corridas'] = int(len(tc))

# ---- Corredores en su tope de ampliación en todos los casos, y macrozona de las zonas elegidas ----
trl = leer('transmision_libre_menos_base.csv')
en_tope = trl.groupby('nombre')[['sin_dc_en_tope', 'base_en_tope', 'libre_en_tope']].all().all(axis=1)
cif['corredores_en_tope_todos'] = sorted(en_tope[en_tope].index)
macro = zonas.set_index('zona')['macrozona']
cif['macrozonas_elegidas'] = sorted(set(macro.reindex(sorted(elegidas)).dropna()))
# De esos, los que traen energía del sur hacia el centro: algún extremo en el Centro-Sur o el Sur y ninguno en el norte.
# Son los que explican por qué conviene ubicar en el sur (un corredor en Antofagasta no lo explica).
extremos = trl.drop_duplicates('nombre').set_index('nombre')['corredor'].str.split('_')
cif['corredores_sur_en_tope_todos'] = [
    n for n in cif['corredores_en_tope_todos']
    if any(macro.get(z) in ('Centro-Sur', 'Sur') for z in extremos[n])
    and not any(macro.get(z) in ('Norte Grande', 'Norte Chico') for z in extremos[n])]
# Zonas elegidas por escenario y su macrozona, y precio del último período por macrozona elegida
por_esc = {}
for e in ESC:
    sub = ubic[ubic['escenario'] == e]
    piv = sub.pivot_table(index='LOAD_ZONE', columns=['modo', 'PERIOD'], values='dc_ubicado_mw', aggfunc='sum').fillna(0)
    libre_ult = piv.get(('libre', ultimo), pd.Series(dtype=float))
    libre_fijo = piv.get(('libre', fijo_hasta), pd.Series(0, index=piv.index)).reindex(libre_ult.index, fill_value=0)
    nuevo = libre_ult - libre_fijo
    zs = sorted(nuevo[nuevo > max(1.0, 0.01 * nuevo[nuevo > 0].sum())].index)   # mismo umbral del 1 % que la figura g
    por_esc[ETIQ[e]] = sorted(set(macro.reindex(zs).dropna()))
cif['macrozonas_por_escenario'] = por_esc
cif['precio_ref_por_macrozona'] = {m: [round(p40.reindex([z for z in sorted(elegidas) if macro.get(z) == m]).min(), 1),
                                        round(p40.reindex([z for z in sorted(elegidas) if macro.get(z) == m]).max(), 1)]
                                    for m in cif['macrozonas_elegidas']}
# Otros cambios de capacidad grandes (|libre - base| >= 500 MW) fuera de las 5 tecnologías del gráfico
otros = inv[~inv['grupo'].isin(['Eólica', 'Solar FV', 'Baterías', 'Bombeo'])]
otros = otros[otros['dif_MW'].abs() >= 500]
cif['otros_cambios_capacidad'] = [{'escenario': ETIQ[r.escenario], 'grupo': r.grupo, 'dif_MW': round(float(r.dif_MW), 0)}
                                  for r in otros.itertuples() if r.escenario in ETIQ]

# ---- De dónde sale el ahorro: base - libre por foco (MMUSD, VP), positivo = ahorro ----
# Totales por componente de costos_por_componente.csv; la inversión en generación y almacenamiento y el combustible
# se abren por tecnología con costos_por_tecnologia.csv (lo que no cae en un grupo queda en «otras», para que sume).
comp = pd.read_csv(T / 'costos_por_componente.csv', header=[0, 1], index_col=0)
comp_ahorro = comp.xs('base - libre', axis=1, level=1).apply(pd.to_numeric)[ESC]
tec = leer('costos_por_tecnologia.csv')
tec['inv_om'] = tec['inversion'] + tec['om_fijo']
GRUPO_INV = {'FV': 'Solar FV', 'Eolica': 'Eólica', 'Bombeo': 'Bombeo'}
GRUPO_COMB = {'GNL_CC': 'gas natural', 'GNL_CA': 'gas natural', 'GNLCCS': 'gas natural', 'Motor_GNL': 'gas natural',
              'Carbon': 'carbón', 'Cofiring_NH3': 'carbón', 'Diesel_CA': 'diésel', 'Motor_Diesel': 'diésel'}


def ahorro_tec(columna, grupos):
    piv = tec.pivot_table(index=['escenario', 'gen_tech'], columns='modo', values=columna, aggfunc='sum').fillna(0)
    dif = (piv['base'] - piv['libre']).rename('ahorro').reset_index()
    dif['grupo'] = dif['gen_tech'].map(grupos)
    return dif.dropna(subset=['grupo']).pivot_table(index='grupo', columns='escenario', values='ahorro', aggfunc='sum').reindex(columns=ESC).fillna(0)


inv = ahorro_tec('inv_om', GRUPO_INV)
comb = ahorro_tec('combustible', GRUPO_COMB)
fila = lambda nombre: comp_ahorro.loc[nombre]
focos = {}
for g in ['Solar FV', 'Eólica', 'Bombeo']:
    if g in inv.index:
        focos[f'Inversión en {g.lower() if g != "Solar FV" else "solar FV"}'] = inv.loc[g]
focos['Inversión en otras tecnologías'] = fila('Generación y almacenamiento: inversión + O&M fijo') - inv.sum()
focos['Transmisión'] = fila('Transmisión: inversión + O&M fijo (incluye la existente)')
for g in ['gas natural', 'carbón', 'diésel']:
    if g in comb.index:
        focos[f'Combustible: {g}'] = comb.loc[g]
focos['Combustible: otros'] = fila('Combustible') - comb.sum()
focos['Impuesto al CO₂'] = fila('Impuesto al CO2')
focos['O&M variable'] = fila('O&M variable')
focos['Energía no suministrada'] = fila('Energía no suministrada (VOLL)')
total = fila('TOTAL')
assert (sum(focos.values()) - total).abs().max() < 0.01, 'los focos no suman el ahorro total'
cif['ahorro_focos'] = {k: [round(float(v[e]), 1) for e in ESC] for k, v in focos.items() if (v.abs() >= 0.5).any()}
cif['ahorro_focos_total'] = [round(float(total[e]), 1) for e in ESC]
cif['ahorro_combustible_pct'] = [round(100 * float(fila('Combustible')[e] / total[e]), 0) for e in ESC]
cif['ahorro_inversion_gen_pct'] = [round(100 * float(fila('Generación y almacenamiento: inversión + O&M fijo')[e] / total[e]), 0) for e in ESC]

# ---- Sensibilidad: ubicación libre desde otro año (scripts/sensibilidad.py) ----
if (T / 'sensibilidad_libre_desde.csv').exists():
    sens = leer('sensibilidad_libre_desde.csv')
    # Referencia y juegos de casos con otro supuesto (casos_sensibilidad/<nombre>): ahorro y destino en el último período,
    # con el mismo método (sens_referencia sirve para comparar el destino)
    for nombre in sorted(set(sens['sensibilidad']) - {s for s in sens['sensibilidad'] if s.startswith('libre_desde')}):
        sub = sens[sens['sensibilidad'] == nombre].set_index('escenario').loc[ESC]
        zonas_destino = {z.split()[0] for d in sub['destino_ultimo_periodo'].fillna('') for z in d.split('; ') if z}
        # % de lo reubicado en el último período que va al sur (macrozonas Sur y Centro-Sur), por escenario
        def pct_sur(destino):
            mw = {z.split()[0]: float(z.split()[1]) for z in str(destino).split('; ') if z.strip()}
            total = sum(mw.values())
            return round(100 * sum(v for z, v in mw.items() if macro.get(z) in ('Sur', 'Centro-Sur')) / total, 0) if total else 0.0
        cif[f'sens_{nombre}'] = {'ahorro': [round(float(v), 0) for v in sub['ahorro_MMUSD']],
                                 'pct_sur': [pct_sur(d) for d in sub['destino_ultimo_periodo'].fillna('')],
                                 'ahorro_pct_extra': [round(float(v), 0) for v in sub['ahorro_pct_del_extra']],
                                 'extra_base': [round(float(v), 0) for v in sub['extra_base_MMUSD']],
                                 'macrozonas': sorted(set(macro.reindex(sorted(zonas_destino)).dropna()))}
    sens = sens[sens['sensibilidad'].isin(['referencia']) | sens['sensibilidad'].str.startswith('libre_desde')]
    cif['sensibilidad'] = [{'escenario': ETIQ[r.escenario], 'libre_desde': int(r.libre_desde),
                            'ahorro': round(float(r.ahorro_MMUSD), 0), 'ahorro_pct_extra': round(float(r.ahorro_pct_del_extra), 0)}
                           for r in sens.itertuples() if r.escenario in ETIQ]
    # Dónde va lo que se ubica en el primer tramo libre de la sensibilidad (antes de DC_LIBRE_DESDE), frente al caso
    # base: zonas que ganan al menos el 1 % de lo reubicado de ese período, en los 4 escenarios
    anios = sorted({int(r.libre_desde) for r in sens.itertuples() if r.libre_desde < DC_LIBRE_DESDE})
    if anios:
        anio = anios[0]
        primer = min(p for p in cif['periodos'] if p >= anio)
        ganan = set()
        for e in ESC:
            leer_ubic = lambda carpeta: pd.read_csv(REPO / 'casos' / e / carpeta / 'dc_ubicacion.csv').query('PERIOD == @primer') \
                .groupby('LOAD_ZONE')['dc_total_mw'].sum()
            dif = leer_ubic(f'outputs_libre_desde{anio}').sub(leer_ubic('outputs_base'), fill_value=0)
            ganan |= set(dif[dif > max(1.0, 0.01 * dif[dif > 0].sum())].index)
        fin = periodos.set_index('INVESTMENT_PERIOD').loc[primer, 'period_end']
        cif['sensibilidad_destino'] = {'tramo': f'{primer}–{int(fin)}', 'zonas': [n for z, n in zip(zonas['zona'], zonas['nombre']) if z in ganan],
                                       'macrozonas': sorted(set(macro.reindex(sorted(ganan)).dropna()))}

# ---- Matriz de costos del sistema por tipo (componentes del objetivo de Switch), MMUSD en VP ----
# Filas: sin data centers y cada escenario en base y libre. Switch junta la inversión y el O&M fijo de generación y
# almacenamiento en un componente (TotalGenFixedCosts); aquí se separan con costos_por_tecnologia.csv
# (GenCapitalRecovery y GenFixedOMCosts de gen_cap.csv), que suma lo mismo (se comprueba abajo).
comp_todo = pd.read_csv(T / 'costos_por_componente.csv', header=[0, 1], index_col=0).apply(pd.to_numeric)
por_tec = leer('costos_por_tecnologia.csv').groupby(['escenario', 'modo'])[['inversion', 'om_fijo']].sum()
casos_tabla = [('SIN_DC', 'base')] + [(e, m) for e in ESC for m in ('base', 'libre')]
fila_comp = lambda nombre: (lambda e, m: comp_todo.loc[nombre, (e, m)])
COLUMNAS_COSTO = {'Inversión: generación y almacenamiento': lambda e, m: por_tec.loc[(e, m), 'inversion'],
                  'O&M fijo: generación y almacenamiento': lambda e, m: por_tec.loc[(e, m), 'om_fijo'],
                  'Transmisión: inversión y O&M fijo': fila_comp('Transmisión: inversión + O&M fijo (incluye la existente)'),
                  'Combustible': fila_comp('Combustible'), 'O&M variable': fila_comp('O&M variable'),
                  'Impuesto al CO₂': fila_comp('Impuesto al CO2'), 'Energía no suministrada': fila_comp('Energía no suministrada (VOLL)'),
                  'Total': fila_comp('TOTAL')}
for e, m in casos_tabla:
    gen = comp_todo.loc['Generación y almacenamiento: inversión + O&M fijo', (e, m)] + \
        comp_todo.loc['Almacenamiento: inversión + O&M fijo en energía (MWh)', (e, m)]
    assert abs(por_tec.loc[(e, m)].sum() - gen) < 1.0, (e, m, por_tec.loc[(e, m)].sum(), gen)
    partes = sum(f(e, m) for n, f in COLUMNAS_COSTO.items() if n != 'Total')
    assert abs(partes - COLUMNAS_COSTO['Total'](e, m)) < 1.0, (e, m, partes)   # falla si aparece otro componente
usadas = [n for n, f in COLUMNAS_COSTO.items() if n == 'Total' or any(abs(f(e, m)) >= 0.5 for e, m in casos_tabla)]
cif['costos_tipo'] = {'columnas': usadas,
                      'filas': [{'escenario': 'Sin data centers' if e == 'SIN_DC' else ETIQ[e], 'modo': '' if e == 'SIN_DC' else m,
                                 'valores': [round(float(COLUMNAS_COSTO[n](e, m)), 1) for n in usadas]} for e, m in casos_tabla]}

# ---- Sensibilidad de CAPEX eólico en el escenario propio: referencia frente a +10 % ----
# Las tablas de la sensibilidad salen de analisis.py y resultados.py corridos con
# --casos casos_sensibilidad/capex_eolica_10 --salida resultados/sensibilidad/capex_eolica_10/tablas,
# así que las definiciones (grupos, horizonte, componentes) son las mismas de la referencia.
T_CAPEX = REPO / 'resultados' / 'sensibilidad' / 'capex_eolica_10' / 'tablas'
GRUPOS_COSTO = {'Inversión en generación y almacenamiento': ['Generación y almacenamiento: inversión + O&M fijo',
                                                             'Almacenamiento: inversión + O&M fijo en energía (MWh)'],
                'Transmisión': ['Transmisión: inversión + O&M fijo (incluye la existente)'],
                'Combustible': ['Combustible'], 'Impuesto al CO₂': ['Impuesto al CO2'], 'O&M variable': ['O&M variable'],
                'Energía no suministrada': ['Energía no suministrada (VOLL)']}


def detalle_propio(tablas):
    """Cambio de capacidad libre - base por grupo (MW del horizonte), ubicación libre en el último período (MW por zona)
    y ahorro base - libre por tipo de costo (MMUSD en VP), del escenario propio."""
    inv = pd.read_csv(tablas / 'inversiones_libre_menos_base.csv').query("escenario == 'PROPIO'").set_index('grupo')['dif_MW']
    inv['Transmisión'] = pd.read_csv(tablas / 'transmision_libre_menos_base.csv').query("escenario == 'PROPIO'")['dif_MW'].sum()
    ub = pd.read_csv(tablas / 'ubicacion_dc.csv').query("escenario == 'PROPIO' and modo == 'libre' and PERIOD == @ultimo")
    ub = ub.groupby('LOAD_ZONE')['dc_total_mw'].sum()
    cp = pd.read_csv(tablas / 'costos_por_componente.csv', header=[0, 1, 2], index_col=0)
    cp.columns = pd.MultiIndex.from_tuples([(a, b) for a, b, _ in cp.columns])
    ah = pd.Series({g: sum(float(cp.loc[f, ('PROPIO', 'base - libre')]) for f in filas) for g, filas in GRUPOS_COSTO.items()})
    total = float(cp.loc['TOTAL', ('PROPIO', 'base - libre')])
    return inv, ub, ah, total


if T_CAPEX.exists():
    c_ref, u_ref, a_ref, t_ref = detalle_propio(T)
    c_k, u_k, a_k, t_k = detalle_propio(T_CAPEX)
    assert abs(t_ref - cif['ahorro'][ESC.index('PROPIO')]) < 1.0 and abs(a_ref.sum() - t_ref) < 1.0, (t_ref, a_ref.sum())
    assert abs(a_k.sum() - t_k) < 1.0, (t_k, a_k.sum())
    grupos = [g for g in ['Eólica', 'Solar FV', 'Solar CSP', 'Baterías', 'Bombeo', 'Aire comprimido y Carnot', 'Transmisión']
              if max(abs(c_ref.get(g, 0)), abs(c_k.get(g, 0))) >= 1]
    resto = (c_ref.drop(grupos, errors='ignore').abs().max() if len(c_ref.drop(grupos, errors='ignore')) else 0,
             c_k.drop(grupos, errors='ignore').abs().max() if len(c_k.drop(grupos, errors='ignore')) else 0)
    assert max(resto) < 1, f'hay grupos con cambio de capacidad fuera de la lista: {resto}'
    # Ubicación por región (como el mapa), de norte a sur
    region_de = zonas.set_index('zona')['region']
    orden_region = zonas.groupby('region')['orden'].min().sort_values()
    u_ref, u_k = u_ref.groupby(u_ref.index.map(region_de)).sum(), u_k.groupby(u_k.index.map(region_de)).sum()
    regiones = [r for r in orden_region.index if max(u_ref.get(r, 0), u_k.get(r, 0)) >= 0.5]
    regiones_mz = lambda m: set(zonas.loc[zonas['macrozona'] == m, 'region'])
    comps = [g for g in GRUPOS_COSTO if max(abs(a_ref[g]), abs(a_k[g])) >= 0.5]
    cif['sens_capex_propio'] = {
        'grupos': grupos, 'cambio_ref': [round(float(c_ref.get(g, 0)), 0) for g in grupos],
        'cambio_capex': [round(float(c_k.get(g, 0)), 0) for g in grupos],
        'regiones': regiones,
        'ubic_ref': [round(float(u_ref.get(r, 0)), 0) for r in regiones], 'ubic_capex': [round(float(u_k.get(r, 0)), 0) for r in regiones],
        'componentes': comps, 'ahorro_ref': [round(float(a_ref[g]), 0) for g in comps], 'ahorro_capex': [round(float(a_k[g]), 0) for g in comps],
        'ahorro_total': [round(t_ref, 0), round(t_k, 0)],
        # MW medios del caso libre en el último período en el norte grande y en el sur (Sur y Centro-Sur)
        'norte_grande': [round(float(sum(v for r, v in u.items() if r in regiones_mz('Norte Grande'))), 0) for u in (u_ref, u_k)],
        'sur': [round(float(sum(v for r, v in u.items() if r in regiones_mz('Sur') | regiones_mz('Centro-Sur'))), 0) for u in (u_ref, u_k)]}

SALIDA.write_text(json.dumps(cif, ensure_ascii=False, indent=1), encoding='utf-8')
print('cifras escritas en', SALIDA)
