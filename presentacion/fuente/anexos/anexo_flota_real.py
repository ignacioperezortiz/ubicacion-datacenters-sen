"""Anexo de la flota real desde 2024: calcula todas las cifras y escribe 15_flota_real.js.

Lee
  - fuente/datos/flota_real_2024_2026.csv: lista conciliada de proyectos reales (columna `accion`: agregar,
    ya_en_ameba o reemplaza_candidato), armada desde Ministerio de Energía (2026c) y CNE (2026b);
  - <inputs SIN_DC>/periods.csv, gen_build_predetermined.csv, gen_info.csv y gen_build_costs.csv: los proyectos
    *_REAL_* y ESS_*_real con que el modelo carga esa lista (bloque 7 del ensamblado de los casos);
  - fuente/datos/bess_ameba_quitadas.csv: las baterías de AMEBA que la flota real reemplaza (con entrada desde
    2025 y las «ley»). Si la variable de entorno INPUTS_SIN_FLOTA apunta a la carpeta SIN_DC/inputs de la
    versión anterior del modelo (sin flota real), el CSV se reescribe desde ahí y se comprueba lo que cambió.

Reconstruye desde la lista, con la regla del punto medio, cada fila de proyectos reales de las entradas del caso
y se detiene con «FALLA: ...» si algo no cuadra. La lista trae los MWh nominales; el caso, la energía entregable de
las baterías (nominal × eficiencia de descarga, la raíz de la eficiencia de ida y vuelta).

Uso: python -B anexo_flota_real.py [<salida 15_flota_real.js> [<carpeta inputs SIN_DC>]]
Por omisión escribe 15_flota_real.js junto a este script y lee <repo>/casos/SIN_DC/inputs.
"""
import json
import os
import sys
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[2]  # <repo>/presentacion/fuente/anexos -> <repo>
DATOS = AQUI.parent / "datos"
sys.stdout.reconfigure(encoding="utf-8")
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "15_flota_real.js"
INP = Path(sys.argv[2]) if len(sys.argv) > 2 else REPO / "casos" / "SIN_DC" / "inputs"
ANTES = os.environ.get("INPUTS_SIN_FLOTA")
FLOTA = DATOS / "flota_real_2024_2026.csv"
QUITADAS = DATOS / "bess_ameba_quitadas.csv"
print("Inputs:", INP)

CHECKS = []


def check(cond, msg):
    if not cond:
        raise SystemExit("FALLA: " + msg)
    CHECKS.append(msg)
    print("ok  ", msg)


def miles(x, dec=0):
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def celda(x, dec=0):
    return "—" if abs(x) < 0.05 else miles(x, dec)


def y_lista(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " y " + xs[-1]


ES_REAL = "_REAL_|_real$"
MES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

# ---------------------------------------------------------------- datos
fl = pd.read_csv(FLOTA)
per = pd.read_csv(INP / "periods.csv")
gi = pd.read_csv(INP / "gen_info.csv", na_values=".")
bp = pd.read_csv(INP / "gen_build_predetermined.csv", na_values=".")
bc = pd.read_csv(INP / "gen_build_costs.csv", na_values=".")
zonas = pd.read_csv(REPO / "resultados" / "tablas" / "zonas.csv").sort_values("orden")
NOMBRE = dict(zip(zonas.zona, zonas.nombre))
PERIODOS = per.INVESTMENT_PERIOD.tolist()
RANGO = {r.INVESTMENT_PERIOD: f"{r.period_start}–{r.period_end}" for r in per.itertuples()}

check(set(fl.tecnologia) == {"FV", "EOL", "BESS"} and set(fl.estado) == {"operacion", "pruebas", "construccion"}
      and set(fl.accion) == {"agregar", "ya_en_ameba", "reemplaza_candidato"},
      f"lista de {len(fl)} proyectos: FV, eólica y baterías; en operación, en pruebas o en construcción")
check(set(fl[fl.estado == "construccion"].tecnologia) == {"BESS"} and set(fl[fl.tecnologia == "EOL"].estado) == {"operacion"},
      "en construcción solo hay baterías; la eólica es solo la que entró en operación")
check(fl.mwh.notna().eq(fl.tecnologia == "BESS").all() and (fl.mw > 0).all(), "MWh solo en baterías; MW > 0 en todas las filas")
check(fl.zona_modelo.isin(NOMBRE).all() and not fl.zona_modelo.str.startswith("PDGE").any(), "cada proyecto está en una barra del modelo")
eol = fl[fl.tecnologia == "EOL"]
check(eol.fecha.str[:4].eq("2024").all(), "eólica: solo la que entró en 2024")
check(fl.fecha.min() >= "2024-01", f"fechas desde {fl.fecha.min()} (ene-2024)")

# ---------------------------------------------------------------- regla del punto medio
medio = {r.INVESTMENT_PERIOD: r.period_start + (r.period_end - r.period_start + 1) / 2 for r in per.itertuples()}


def periodo_de(fecha):
    anio, mes = int(fecha[:4]), int(fecha[5:7])
    t = anio + (mes - 1) / 12
    return next((p for p, m in sorted(medio.items()) if t < m), None)


def fecha_medio(m):
    anio = int(m)
    return f"{MES[round((m - anio) * 12)]}-{anio}"


ag = fl[fl.accion.isin(["agregar", "reemplaza_candidato"])].copy()
ag["periodo"] = ag.fecha.map(periodo_de)
fuera = ag[ag.periodo.isna()]
check(fuera.empty, f"todos los proyectos entran en el horizonte (la última fecha, {ag.fecha.max()}, es anterior al punto medio "
      f"del último período, {fecha_medio(medio[PERIODOS[-1]])})")
ag["periodo"] = ag.periodo.astype(int)
ya = fl[fl.accion == "ya_en_ameba"]

# ---------------------------------------------------------------- reconstrucción de las entradas del caso
bess = ag[ag.tecnologia == "BESS"].copy()
bess["horas"] = (bess.mwh / bess.mw).round().clip(lower=1).astype(int)
bess["proyecto"] = "ESS_" + bess.zona_modelo + "_" + bess.horas.astype(str) + "h_real"
vre = ag[ag.tecnologia != "BESS"].copy()
vre["proyecto"] = vre.tecnologia + "_REAL_" + vre.zona_modelo
esperado = pd.concat([bess, vre]).groupby(["proyecto", "periodo"]).agg(mw=("mw", "sum"), mwh=("mwh", "sum"))

real = bp[bp.GENERATION_PROJECT.str.contains(ES_REAL)].merge(
    gi[["GENERATION_PROJECT", "gen_tech", "gen_load_zone", "gen_capacity_limit_mw"]], how="left")
check(real.gen_load_zone.notna().all(), f"los {real.GENERATION_PROJECT.nunique()} proyectos reales del caso están en gen_info")
caso = real.set_index(["GENERATION_PROJECT", "build_year"])[["build_gen_predetermined", "build_gen_energy_predetermined"]]
caso.index.names = ["proyecto", "periodo"]
check(set(caso.index) == set(esperado.index),
      f"las {len(caso)} filas (proyecto, período) de proyectos reales del caso = las que da la lista con la regla del punto medio")
dif_mw = (caso.build_gen_predetermined - esperado.mw.reindex(caso.index)).abs().max()
check(dif_mw < 1e-3, f"MW de cada fila = suma de la lista (dif. máx. {dif_mw:.1e} MW)")
# energía entregable: MWh nominal × eficiencia de descarga (raíz de la eficiencia de ida y vuelta de gen_info)
eta = gi[gi.GENERATION_PROJECT.str.match(r"^ESS_.*_real$")].gen_storage_efficiency.unique()
check(len(eta) == 1, f"una sola eficiencia de ida y vuelta en las baterías reales ({eta[0]:.6f})")
EF = eta[0] ** 0.5
e_bess = caso.build_gen_energy_predetermined.notna()
dif_mwh = (caso.build_gen_energy_predetermined[e_bess] - EF * esperado.mwh.reindex(caso.index)[e_bess]).abs().max()
check(dif_mwh < 1e-2 and caso[~e_bess].index.get_level_values(0).str.contains("_REAL_").all(),
      f"MWh de cada fila de baterías = MWh nominales de la lista × {EF:.4f} (dif. máx. {dif_mwh:.1e} MWh)")
ag["mwh_ent"] = ag.mwh * EF
tec_caso = real.GENERATION_PROJECT.str.split("_").str[0].map({"ESS": "BESS", "FV": "FV", "EOL": "EOL"})
check((real.gen_load_zone == real.GENERATION_PROJECT.str.extract(r"^(?:ESS|FV_REAL|EOL_REAL)_([A-Za-z]+\d+)")[0]).all(),
      "cada proyecto real está en la barra que dice su nombre")
check((real[tec_caso == "BESS"].gen_tech == "BESS_" + real[tec_caso == "BESS"].GENERATION_PROJECT.str.extract(r"_(\d+h)_real$")[0] + "_real").all()
      and set(real[tec_caso == "FV"].gen_tech) == {"FV"} and set(real[tec_caso == "EOL"].gen_tech) == {"Eolica"}
      and real[tec_caso != "BESS"].gen_capacity_limit_mw.isna().all(),
      "tecnología de cada proyecto real (baterías por duración) y sin tope de capacidad")

# costo hundido: sin inversión; O&M fijo de la flota existente
cr = bc[bc.GENERATION_PROJECT.str.contains(ES_REAL)]
check(set(zip(cr.GENERATION_PROJECT, cr.build_year)) == set(caso.index) and (cr.gen_overnight_cost == 0).all()
      and (cr[cr.GENERATION_PROJECT.str.startswith("ESS_")].gen_storage_energy_overnight_cost == 0).all(),
      "costo hundido: inversión 0 (por MW y por MWh) en todas las filas de proyectos reales")
om_ess = bc[bc.GENERATION_PROJECT.str.startswith("ESS_") & bc.GENERATION_PROJECT.str.endswith("_exist")].gen_fixed_om.unique()
om_vre = bc[bc.GENERATION_PROJECT.str.match(r"^(FV|EOL)_EX_")].gen_fixed_om.unique()
check(len(om_ess) == 1 and (cr[cr.GENERATION_PROJECT.str.startswith("ESS_")].gen_fixed_om == om_ess[0]).all()
      and cr[~cr.GENERATION_PROJECT.str.startswith("ESS_")].gen_fixed_om.isin(om_vre).all(),
      f"O&M fijo = el de la flota existente de AMEBA ({miles(om_ess[0])} USD/MW-año en baterías; "
      f"{y_lista(miles(x) for x in sorted(om_vre))} en FV y eólica)")

# ---------------------------------------------------------------- lo que se quitó de AMEBA
ess_ameba = bp[bp.GENERATION_PROJECT.str.startswith("ESS_") & ~bp.GENERATION_PROJECT.str.contains(ES_REAL)]
P0 = PERIODOS[0]
check((ess_ameba.build_year < P0).all(), f"no quedan baterías de AMEBA con entrada desde {P0}")
check(not gi.gen_tech.str.contains("ley", case=False).any(), "no quedan baterías «ley» en gen_info")
mw_ameba_hasta = ess_ameba.build_gen_predetermined.sum()
if ANTES:
    a_gi = pd.read_csv(Path(ANTES) / "gen_info.csv", na_values=".")
    a_bp = pd.read_csv(Path(ANTES) / "gen_build_predetermined.csv", na_values=".")
    a_ess = a_bp[a_bp.GENERATION_PROJECT.str.startswith("ESS_")].merge(a_gi[["GENERATION_PROJECT", "gen_load_zone"]])
    q = a_ess[a_ess.build_year >= P0]
    ley = a_gi[a_gi.gen_tech.str.contains("ley", case=False)]
    tabla = pd.concat([
        pd.DataFrame({"tipo": "comprometida", "proyecto": q.GENERATION_PROJECT, "zona": q.gen_load_zone,
                      "anio": q.build_year, "mw": q.build_gen_predetermined, "mwh": q.build_gen_energy_predetermined}),
        pd.DataFrame({"tipo": "ley", "proyecto": ley.GENERATION_PROJECT, "zona": ley.gen_load_zone,
                      "anio": pd.NA, "mw": ley.gen_capacity_limit_mw, "mwh": pd.NA})])
    tabla.to_csv(QUITADAS, index=False)
    print("escrito", QUITADAS)
    hasta = a_ess[a_ess.build_year < P0].build_gen_predetermined.sum()
    check(abs(hasta - mw_ameba_hasta) < 1e-6, f"las baterías de AMEBA con entrada hasta {P0 - 1} siguen iguales ({miles(hasta, 1)} MW)")
    # el candidato descontado puede estar en otra barra y su tope no baja de 0: se comprueba el total
    cand = lambda g: g[g.gen_tech.eq("FV") & g.gen_capacity_limit_mw.notna()
                       & ~g.GENERATION_PROJECT.str.contains(ES_REAL)].gen_capacity_limit_mw.sum()
    baja, mw_r = cand(a_gi) - cand(gi), ag[ag.accion == "reemplaza_candidato"].mw.sum()
    check(0 < baja <= mw_r + 1e-6,
          f"el potencial FV candidato baja {miles(baja, 1)} MW, hasta los {miles(mw_r, 1)} MW de los proyectos que reemplazan candidatos")
quit = pd.read_csv(QUITADAS)
comp, ley = quit[quit.tipo == "comprometida"], quit[quit.tipo == "ley"]
check(not set(zip(comp.proyecto, comp.anio.astype(int))) & set(zip(bp.GENERATION_PROJECT, bp.build_year))
      and not set(ley.proyecto) & set(gi.GENERATION_PROJECT),
      f"ninguna de las baterías quitadas está en el caso: {len(comp)} de AMEBA con entrada desde {P0} "
      f"({miles(comp.mw.sum(), 1)} MW) y {len(ley)} «ley» ({miles(ley.mw.sum())} MW)")
anio_comp = sorted(comp.anio.astype(int).unique())

# ---------------------------------------------------------------- cifras de las láminas
ESTADO = {"operacion": "En operación", "pruebas": "En pruebas", "construccion": "En construcción"}
TEC = {"FV": "Solar FV", "EOL": "Eólica", "BESS": "Baterías"}
ORDEN = [("FV", "operacion"), ("FV", "pruebas"), ("EOL", "operacion"),
         ("BESS", "operacion"), ("BESS", "pruebas"), ("BESS", "construccion")]
te = ag.groupby(["tecnologia", "estado"]).agg(n=("mw", "size"), mw=("mw", "sum"), mwh=("mwh", "sum"))
check(set(te.index) == set(ORDEN), "combinaciones de tecnología y estado: " + ", ".join(f"{t} {e}" for t, e in ORDEN))
filas_te = [[TEC[t], ESTADO[e], miles(te.loc[(t, e), "n"]), miles(te.loc[(t, e), "mw"]),
             celda(te.loc[(t, e), "mwh"]) if t == "BESS" else "—"] for t, e in ORDEN]
filas_te.append(["Total", "", miles(len(ag)), miles(ag.mw.sum()), miles(ag.mwh.sum())])

# por período: lista (regla del punto medio) = entradas del caso por build_year
tp = ag.groupby(["tecnologia", "periodo"]).agg(mw=("mw", "sum"), mwh=("mwh_ent", "sum"))
cp = real.assign(tec=tec_caso).groupby(["tec", "build_year"]).agg(
    mw=("build_gen_predetermined", "sum"), mwh=("build_gen_energy_predetermined", "sum"))
cp.index.names = tp.index.names
check(((tp - cp.reindex(tp.index)).abs().max() < 1e-2).all() and set(tp.index) == set(cp.index),
      "MW y MWh entregables por tecnología y período de la lámina = suma de las entradas del caso por año de construcción")


def por_periodo(t, col):
    return [celda(tp[col].get((t, p), 0.0)) for p in PERIODOS]


filas_per = [["Solar FV (MW)"] + por_periodo("FV", "mw"), ["Eólica (MW)"] + por_periodo("EOL", "mw"),
             ["Baterías (MW)"] + por_periodo("BESS", "mw"), ["Baterías (MWh entregables)"] + por_periodo("BESS", "mwh")]

# por barra: lista = entradas del caso por zona
bz = ag.pivot_table(index="zona_modelo", columns="tecnologia", values="mw", aggfunc="sum", fill_value=0.0)
bz["MWh"] = ag.groupby("zona_modelo").mwh_ent.sum()
cz = real.assign(tec=tec_caso).pivot_table(index="gen_load_zone", columns="tec", values="build_gen_predetermined",
                                           aggfunc="sum", fill_value=0.0)
cz["MWh"] = real.groupby("gen_load_zone").build_gen_energy_predetermined.sum()
check(set(bz.index) == set(cz.index) and ((bz - cz.reindex(bz.index)[bz.columns]).abs().max() < 1e-2).all(),
      f"MW por barra y tecnología y MWh entregables de baterías por barra = entradas del caso ({len(bz)} barras)")
orden_z = [z for z in zonas.zona if z in bz.index]
sin_flota = [NOMBRE[z] for z in zonas.zona if z not in bz.index and not z.startswith("PDGE")]
filas_bz = [[NOMBRE[z], celda(bz.loc[z, "FV"]), celda(bz.loc[z, "EOL"]), celda(bz.loc[z, "BESS"]), celda(bz.loc[z, "MWh"])]
            for z in orden_z]
total_bz = ["Total", miles(bz.FV.sum()), miles(bz.EOL.sum()), miles(bz.BESS.sum()), miles(bz.MWh.sum())]
mitad = (len(filas_bz) + 2) // 2
col1, col2 = filas_bz[:mitad], filas_bz[mitad:] + [total_bz]

# ya en AMEBA y Willka
ya_t = ya.groupby("tecnologia").agg(n=("mw", "size"), mw=("mw", "sum"))
check(set(ya_t.index) == {"BESS", "FV"}, "los proyectos que ya están en AMEBA son baterías y FV")
reemp = ag[ag.accion == "reemplaza_candidato"]
check(len(reemp) >= 1 and set(reemp.tecnologia) == {"FV"},
      f"{len(reemp)} proyectos FV reemplazan a candidatos de AMEBA ({miles(reemp.mw.sum(), 1)} MW)")
corto = (reemp.nombre.str.replace(r"\s*\(.*\)", "", regex=True)
         .str.replace(r"^(Proyecto |PFV |Planta Fotovoltaica |Parque Fotovoltaico )+", "", regex=True)
         .str.replace(r"^(Parque Fotovoltaico |Planta Fotovoltaica )", "", regex=True))
reemp_txt = y_lista(f"{n} ({miles(m, 1)} MW, {NOMBRE[z]})" for n, m, z in zip(corto, reemp.mw, reemp.zona_modelo))
n_dur = bess.groupby("zona_modelo").horas.nunique()

# ---------------------------------------------------------------- láminas
FUENTE = "Fuente: Ministerio de Energía (2026c), CNE (2026b) y Ministerio de Energía (2025); elaboración propia."
PER_TXT = ", ".join(f"{fecha_medio(medio[p])} en {RANGO[p]}" for p in PERIODOS[:-1])
fv_op = fl[(fl.tecnologia == "FV") & (fl.estado == "operacion")].fecha
f_ini, f_fin = fv_op.min(), fv_op.max()
fmt_ef = miles(EF, 4)
fmt_mes = lambda f: f"{MES[int(f[5:7]) - 1]}-{f[:4]}"
# reportes mensuales del Ministerio de Energía citados en la columna «fuente» de la lista
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
rep = fl.fuente.str.extract(r"reporte_de_proyectos_-_([a-z]+)_(\d{4})").dropna().drop_duplicates()
rep = sorted((int(a), MESES.index(m)) for m, a in rep.itertuples(index=False))
check(len(rep) == (rep[-1][0] - rep[0][0]) * 12 + rep[-1][1] - rep[0][1] + 1,
      f"la lista cita {len(rep)} reportes mensuales del Ministerio de Energía, sin meses faltantes")
REP_TXT = f"{len(rep)} reportes mensuales de proyectos del Ministerio de Energía ({MESES[rep[0][1]]} de {rep[0][0]} a " \
          f"{MESES[rep[-1][1]]} de {rep[-1][0]})"
SIGLAS = ("Siglas: FV, fotovoltaica; O&M, operación y mantenimiento; AMEBA, modelo de optimización con que el Ministerio "
          "de Energía hizo la PELP 2023–2027 (PELP, Planificación Energética de Largo Plazo); CNE, Comisión Nacional de "
          "Energía; CEN, Coordinador Eléctrico Nacional.\n")
notas1 = (
    SIGLAS +
    f"Alcance: solar FV que entró en operación entre {fmt_mes(f_ini)} y {fmt_mes(f_fin)} o que está en pruebas; eólica que "
    "entró en 2024; baterías que entraron en operación desde enero de 2024, en pruebas o declaradas en construcción. "
    "Se parte en 2024 porque la flota existente de AMEBA llega a diciembre de 2023 en FV y eólica. "
    f"Fuentes: los {REP_TXT} y la "
    "declaración en construcción de la CNE (Resolución Exenta N° 603/2026, octubre de 2026), que da el punto de conexión "
    "de cada batería.\n"
    "Período de entrada: el primero cuyo punto medio es posterior a la fecha de entrada en operación, de inicio de pruebas "
    f"o estimada de construcción ({PER_TXT}). Costo hundido: inversión 0 y el O&M fijo de la flota existente de AMEBA "
    f"({miles(om_ess[0])} USD/MW-año en baterías, {y_lista(miles(x) for x in sorted(om_vre))} en FV y eólica).\n"
    f"AMEBA: se quitan sus baterías con entrada en {y_lista(anio_comp)} ({miles(comp.mw.sum(), 1)} MW en "
    f"{comp.zona.nunique()} barras, que la PELP daba por comprometidas) y las {len(ley)} baterías «ley» ({miles(ley.mw.sum())} MW de 4 h, candidatas a "
    f"costo 0); la lista real las reemplaza. Se mantienen sus baterías hasta {P0 - 1} ({miles(mw_ameba_hasta, 1)} MW). "
    f"No se suman {len(ya)} proyectos de la lista que ya son unidades de AMEBA: {ya_t.loc['BESS', 'n']} baterías "
    f"({miles(ya_t.loc['BESS', 'mw'], 1)} MW) y {ya_t.loc['FV', 'n']} FV ({miles(ya_t.loc['FV', 'mw'], 1)} MW). "
    f"Parques FV que eran candidatos de AMEBA y se descuentan de su potencial: {reemp_txt}.\n"
    f"MWh: la lista trae la energía nominal informada en las fuentes ({miles(ag.mwh.sum())} MWh). El modelo usa la energía "
    f"entregable, nominal × {fmt_ef} (eficiencia de descarga, raíz de la eficiencia de ida y vuelta de {miles(eta[0] * 100, 1)} %), "
    f"como en las baterías de AMEBA: {miles(ag.mwh_ent.sum())} MWh."
)
notas2 = (
    SIGLAS +
    "Barra: la de la unidad o planta de AMEBA cuando el proyecto ya está en sus datos; si no, la que abastece la "
    "subestación de conexión según la red del CEN (Infotécnica) y la red de 234 nodos de la PELP 2028–2032. "
    "Dos analistas armaron la lista en forma independiente: coincidieron en los proyectos, su estado y sus MW, y se "
    "concilió la barra de los que diferían. En los híbridos, la FV va con su batería.\n"
    "En el modelo hay un proyecto por barra y tecnología, con el perfil de la flota FV o eólica existente de la barra "
    "(o de una barra vecina, si no tiene); "
    f"las baterías se agrupan además por duración (MWh/MW redondeado a horas; hasta {n_dur.max()} duraciones en una barra).\n"
    f"Sin flota real nueva: {y_lista(sin_flota)}."
)

ANCHO_I, ANCHO_D = 7.0, 4.68
HDR_TE = ["Tecnología", "Estado", "Proyectos", "MW", "MWh nominales"]
ANCH_TE = [1.6, 1.75, 1.1, 1.1, 1.45]
HDR_PER = ["Entra en"] + [RANGO[p] for p in PERIODOS]
ANCH_PER = [2.0] + [round((ANCHO_I - 2.0) / len(PERIODOS), 4)] * len(PERIODOS)
lam1 = dict(
    titulo="Anexo: flota real desde 2024",
    subtitulo="Proyectos en operación, en pruebas o en construcción que entran al modelo como costo hundido",
    columnas=[
        dict(ancho=ANCHO_I, bloques=[
            dict(tipo="tabla", header=HDR_TE, filas=filas_te, anchos=ANCH_TE, letra=11, derecha=[2, 3, 4], total=True),
            dict(tipo="texto", texto="Período de entrada (regla del punto medio)", letra=12),
            dict(tipo="tabla", header=HDR_PER, filas=filas_per, anchos=ANCH_PER, letra=11,
                 derecha=list(range(1, len(PERIODOS) + 1))),
        ]),
        dict(ancho=ANCHO_D, bloques=[dict(tipo="bullets", letra=12, items=[
            "Entra en el primer período cuyo punto medio es posterior a su fecha de operación, de pruebas o estimada de construcción",
            "Costo hundido: sin inversión y con el O&M fijo de la flota existente; cada proyecto en su barra",
            f"Se quitan de AMEBA sus baterías desde {P0} ({miles(comp.mw.sum())} MW) y las {len(ley)} baterías «ley» "
            f"({miles(ley.mw.sum())} MW candidatas a costo 0)",
            f"No se suman {len(ya)} proyectos que ya están en AMEBA ({miles(ya.mw.sum())} MW)",
            f"MWh nominales de la lista; el modelo usa la energía entregable, nominal × {fmt_ef} "
            f"({miles(ag.mwh_ent.sum())} MWh)",
        ])]),
    ],
    fuente=FUENTE, notas=notas1)
HDR_BZ = ["Barra", "FV", "Eólica", "Baterías", "MWh"]
ANCH_BZ = [2.0, 0.8, 0.9, 1.07, 1.07]
nota_bz = dict(tipo="texto", gris=True, letra=12,
               texto=f"FV, eólica y baterías en MW; MWh: energía entregable de las baterías (nominal × {fmt_ef}).")
lam2 = dict(
    titulo="Anexo: flota real por barra",
    subtitulo="MW de la flota real desde 2024 por barra del modelo y tecnología, de norte a sur",
    columnas=[
        dict(ancho=5.84, bloques=[dict(tipo="tabla", header=HDR_BZ, filas=col1, anchos=ANCH_BZ, letra=11,
                                       derecha=[1, 2, 3, 4])]),
        dict(ancho=5.84, bloques=[dict(tipo="tabla", header=HDR_BZ, filas=col2, anchos=ANCH_BZ, letra=11,
                                       derecha=[1, 2, 3, 4], total=True), nota_bz]),
    ],
    fuente=FUENTE, notas=notas2)
laminas = [lam1, lam2]

# ---------------------------------------------------------------- formato (FORMATO.md)
ROW_H = {11: 0.29, 12: 0.31, 14: 0.34}
CPI = {11: 16, 12: 14, 14: 12}


def alto_texto(txt, fs, w):
    por_linea = max(10, int(w * 168 // fs))
    return -(-len(str(txt)) // por_linea) * fs * 1.25 / 72


def alto(b, w):
    if b["tipo"] == "tabla":
        return ROW_H[b["letra"]] * (len(b["filas"]) + 1)
    if b["tipo"] == "bullets":
        return sum(alto_texto(it, b["letra"], w - 0.3) + 0.08 for it in b["items"])
    return alto_texto(b["texto"], b["letra"], w) + 0.05


for lam in laminas:
    assert len(lam["titulo"]) <= 45 and len(lam["subtitulo"]) <= 110 and len(lam["fuente"]) <= 120, lam["titulo"]
    assert abs(sum(c["ancho"] for c in lam["columnas"]) - 11.68) < 1e-9
    altos = []
    for c in lam["columnas"]:
        h = sum(alto(b, c["ancho"]) for b in c["bloques"]) + 0.15 * (len(c["bloques"]) - 1)
        altos.append(round(h, 2))
        assert h <= 4.8 + 1e-9, (lam["titulo"], h)
        for b in c["bloques"]:
            if b["tipo"] != "tabla":
                continue
            assert abs(sum(b["anchos"]) - c["ancho"]) < 1e-6, (lam["titulo"], sum(b["anchos"]))
            for fila in [b["header"]] + b["filas"]:
                assert len(fila) == len(b["anchos"])
                for txt, w in zip(fila, b["anchos"]):
                    assert len(txt) <= (w - 0.17) * CPI[b["letra"]], f"celda larga: {txt!r} en {w} in"
    check(True, f"lámina «{lam['titulo']}»: alto por columna {altos} in (máx. 4,8), celdas en una línea")

js = ("// Anexo de la flota real desde 2024. Generado por anexo_flota_real.py, que comprueba cada cifra contra las\n"
      "// entradas del caso; no editar a mano. Formato: FORMATO.md.\n"
      "module.exports = " + json.dumps(laminas, ensure_ascii=False, indent=2) + ";\n")
OUT.write_text(js, encoding="utf-8")
print("escrito", OUT, f"({len(CHECKS)} comprobaciones)")
for f in filas_te + [[]] + [HDR_PER] + filas_per + [[]] + filas_bz + [total_bz]:
    print(" | ".join(f))
