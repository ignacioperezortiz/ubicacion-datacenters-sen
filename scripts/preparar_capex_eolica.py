"""Entradas de la sensibilidad de CAPEX eólico: casos_sensibilidad/<destino>/<CASO>/inputs desde casos/<CASO>/inputs.

Multiplica por FACTOR el costo de inversión (gen_overnight_cost de gen_build_costs.csv) de los candidatos eólicos:
proyectos con gen_tech = Eolica en los años que no son obras predeterminadas. La flota existente y la real
(gen_build_predetermined.csv) no cambian: su costo es hundido. Todo lo demás queda igual.

Por qué +10 % (30-nov-2026): frente a la PELP 2023-2027, los candidatos eólicos («onshore wind», trayectoria Media)
de la PELP 2028-2032 tienen un costo mínimo 9-13 % mayor en 2030-2035 y 25 % mayor en 2027; la mediana es parecida
(-5 a +8 %). Sin ajuste por inflación: ningún informe dice el año de los dólares. Ver docs/DATOS_Y_SUPUESTOS.md.

Es la misma operación que hizo el script original del estudio (modelo_switch/scripts/33_sensibilidad_capex_eolica.py)
sobre las mismas entradas, así que reproduce casos_sensibilidad/capex_eolica_10/<CASO>/inputs.

Uso: python -I scripts/preparar_capex_eolica.py [--factor 1.10] [--destino capex_eolica_10]
Después: python scripts/correr_casos.py --casos casos_sensibilidad/capex_eolica_10
"""
import argparse
import shutil
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--factor', type=float, default=1.10)
parser.add_argument('--destino', default='capex_eolica_10', help='carpeta dentro de casos_sensibilidad/')
args = parser.parse_args()

for caso in ['SIN_DC', 'PELP_E2', 'CEN', 'PELP_N1', 'PROPIO']:
    origen = RAIZ / 'casos' / caso / 'inputs'
    destino = RAIZ / 'casos_sensibilidad' / args.destino / caso / 'inputs'
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(origen, destino)

    # Candidatos eólicos: filas (proyecto, año) de gen_build_costs.csv que no están en gen_build_predetermined.csv
    info = pd.read_csv(destino / 'gen_info.csv', dtype=str)
    costos = pd.read_csv(destino / 'gen_build_costs.csv', dtype=str)
    predeterminadas = pd.read_csv(destino / 'gen_build_predetermined.csv', dtype=str)
    eolicos = set(info.loc[info['gen_tech'] == 'Eolica', 'GENERATION_PROJECT'])
    fijas = set(zip(predeterminadas['GENERATION_PROJECT'], predeterminadas['build_year']))
    es_candidato = pd.Series([g in eolicos and (g, a) not in fijas
                              for g, a in zip(costos['GENERATION_PROJECT'], costos['build_year'])], index=costos.index)

    antes = pd.to_numeric(costos.loc[es_candidato, 'gen_overnight_cost'])
    costos.loc[es_candidato, 'gen_overnight_cost'] = (antes * args.factor).map(lambda v: f'{v:.4f}')
    costos.to_csv(destino / 'gen_build_costs.csv', index=False)
    print(f'{caso}: {int(es_candidato.sum())} filas de candidatos eólicos x {args.factor} '
          f'(promedio {antes.mean() / 1000:.0f} -> {antes.mean() * args.factor / 1000:.0f} USD/kW)')
