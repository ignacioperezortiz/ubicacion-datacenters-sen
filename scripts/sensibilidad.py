"""Sensibilidades del ahorro de ubicar bien los data centers.

1. Fecha desde la que el modelo elige la ubicación. El caso libre de referencia elige desde 2030
   (--dc-libre-desde 2030): lo que entra antes queda en la zona proyectada. Las corridas
   casos/<escenario>/outputs_libre_desde<año>/ lo dejan elegir desde otro año.
2. Juegos de casos completos con otro supuesto (casos_sensibilidad/<nombre>/<CASO>/, con su propio caso
   sin data centers, base y libre): por ahora capex_eolica_10, con el costo de inversión de la eólica
   candidata 10 % mayor (entradas de scripts/preparar_capex_eolica.py).

Para cada variante y escenario compara el costo libre con el base y con el caso sin data centers de la misma
variante, y resume dónde va lo reubicable en el último período (zonas que reciben al menos el 1 %).

Salida: resultados/tablas/sensibilidad_libre_desde.csv
  sensibilidad, escenario, libre_desde, costo_libre_MMUSD, costo_base_MMUSD, costo_sin_dc_MMUSD, ahorro_MMUSD,
  extra_base_MMUSD, ahorro_pct_del_extra, destino_ultimo_periodo
Incluye la referencia (libre desde 2030, outputs_libre) para comparar.
Uso: python -I scripts/sensibilidad.py
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ESCENARIOS = ['PELP_E2', 'CEN', 'PELP_N1', 'PROPIO']
LIBRE_DESDE_REFERENCIA = 2030
ultimo = int(pd.read_csv(RAIZ / 'casos' / 'SIN_DC' / 'inputs' / 'periods.csv')['INVESTMENT_PERIOD'].max())


def costo(carpeta_caso, salida):
    """Costo total en valor presente (MMUSD), de total_cost.txt."""
    return float((carpeta_caso / salida / 'total_cost.txt').read_text().strip()) / 1e6


def destino(carpeta_caso, salida):
    """Zonas que reciben al menos el 1 % de lo que el caso libre ubica distinto del base en el último período."""
    leer = lambda s: pd.read_csv(carpeta_caso / s / 'dc_ubicacion.csv').query('PERIOD == @ultimo') \
        .groupby('LOAD_ZONE')['dc_total_mw'].sum()
    dif = leer(salida).sub(leer('outputs_base'), fill_value=0)
    nuevo = dif[dif > 0]
    return '; '.join(f'{z} {v:.0f}' for z, v in nuevo[nuevo >= 0.01 * nuevo.sum()].sort_values(ascending=False).items())


filas = []
# Solo juegos ya resueltos: los que tienen el caso sin data centers con su costo total
variantes = [('referencia', RAIZ / 'casos')] + [(c.name, c) for c in sorted((RAIZ / 'casos_sensibilidad').glob('*'))
                                                if (c / 'SIN_DC' / 'outputs_base' / 'total_cost.txt').exists()]
for nombre, carpeta in variantes:
    sin_dc = costo(carpeta / 'SIN_DC', 'outputs_base')
    for e in ESCENARIOS:
        base = costo(carpeta / e, 'outputs_base')
        corridas = [(LIBRE_DESDE_REFERENCIA, 'outputs_libre')]
        if nombre == 'referencia':
            corridas += [(int(c.name.replace('outputs_libre_desde', '')), c.name)
                         for c in sorted((carpeta / e).glob('outputs_libre_desde*')) if (c / 'total_cost.txt').exists()]
        for anio, salida in corridas:
            libre = costo(carpeta / e, salida)
            etiqueta = nombre if anio == LIBRE_DESDE_REFERENCIA else f'libre_desde_{anio}'
            filas.append({'sensibilidad': etiqueta, 'escenario': e, 'libre_desde': anio, 'costo_libre_MMUSD': libre,
                          'costo_base_MMUSD': base, 'costo_sin_dc_MMUSD': sin_dc, 'ahorro_MMUSD': base - libre,
                          'extra_base_MMUSD': base - sin_dc, 'ahorro_pct_del_extra': 100 * (base - libre) / (base - sin_dc),
                          'destino_ultimo_periodo': destino(carpeta / e, salida)})

tabla = pd.DataFrame(filas)
salida = RAIZ / 'resultados' / 'tablas' / 'sensibilidad_libre_desde.csv'
tabla.to_csv(salida, index=False)
print(tabla.drop(columns='destino_ultimo_periodo').round(1).to_string(index=False))
print('escrito', salida)
