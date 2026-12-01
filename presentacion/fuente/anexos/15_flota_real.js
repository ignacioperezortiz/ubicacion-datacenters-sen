// Anexo de la flota real desde 2024. Generado por anexo_flota_real.py, que comprueba cada cifra contra las
// entradas del caso; no editar a mano. Formato: FORMATO.md.
module.exports = [
  {
    "titulo": "Anexo: flota real desde 2024",
    "subtitulo": "Proyectos en operación, en pruebas o en construcción que entran al modelo como costo hundido",
    "columnas": [
      {
        "ancho": 7.0,
        "bloques": [
          {
            "tipo": "tabla",
            "header": [
              "Tecnología",
              "Estado",
              "Proyectos",
              "MW",
              "MWh nominales"
            ],
            "filas": [
              [
                "Solar FV",
                "En operación",
                "245",
                "4.155",
                "—"
              ],
              [
                "Solar FV",
                "En pruebas",
                "19",
                "935",
                "—"
              ],
              [
                "Eólica",
                "En operación",
                "8",
                "310",
                "—"
              ],
              [
                "Baterías",
                "En operación",
                "21",
                "2.924",
                "14.448"
              ],
              [
                "Baterías",
                "En pruebas",
                "25",
                "2.917",
                "11.589"
              ],
              [
                "Baterías",
                "En construcción",
                "74",
                "4.448",
                "19.127"
              ],
              [
                "Total",
                "",
                "392",
                "15.690",
                "45.164"
              ]
            ],
            "anchos": [
              1.6,
              1.75,
              1.1,
              1.1,
              1.45
            ],
            "letra": 11,
            "derecha": [
              2,
              3,
              4
            ],
            "total": true
          },
          {
            "tipo": "texto",
            "texto": "Período de entrada (regla del punto medio)",
            "letra": 12
          },
          {
            "tipo": "tabla",
            "header": [
              "Entra en",
              "2025–2026",
              "2027–2029",
              "2030–2032",
              "2033–2035"
            ],
            "filas": [
              [
                "Solar FV (MW)",
                "2.870",
                "2.220",
                "—",
                "—"
              ],
              [
                "Eólica (MW)",
                "310",
                "—",
                "—",
                "—"
              ],
              [
                "Baterías (MW)",
                "737",
                "9.278",
                "274",
                "—"
              ],
              [
                "Baterías (MWh entregables)",
                "2.895",
                "39.246",
                "1.180",
                "—"
              ]
            ],
            "anchos": [
              2.0,
              1.25,
              1.25,
              1.25,
              1.25
            ],
            "letra": 11,
            "derecha": [
              1,
              2,
              3,
              4
            ]
          }
        ]
      },
      {
        "ancho": 4.68,
        "bloques": [
          {
            "tipo": "bullets",
            "letra": 12,
            "items": [
              "Entra en el primer período cuyo punto medio es posterior a su fecha de operación, de pruebas o estimada de construcción",
              "Costo hundido: sin inversión y con el O&M fijo de la flota existente; cada proyecto en su barra",
              "Se quitan de AMEBA sus baterías desde 2025 (1.019 MW) y las 3 baterías «ley» (2.000 MW candidatas a costo 0)",
              "No se suman 17 proyectos que ya están en AMEBA (949 MW)",
              "MWh nominales de la lista; el modelo usa la energía entregable, nominal × 0,9592 (43.322 MWh)"
            ]
          }
        ]
      }
    ],
    "fuente": "Fuente: Ministerio de Energía (2026c), CNE (2026b) y Ministerio de Energía (2025); elaboración propia.",
    "notas": "Siglas: FV, fotovoltaica; O&M, operación y mantenimiento; AMEBA, modelo de optimización con que el Ministerio de Energía hizo la PELP 2023–2027 (PELP, Planificación Energética de Largo Plazo); CNE, Comisión Nacional de Energía; CEN, Coordinador Eléctrico Nacional.\nAlcance: solar FV que entró en operación entre ene-2024 y oct-2026 o que está en pruebas; eólica que entró en 2024; baterías que entraron en operación desde enero de 2024, en pruebas o declaradas en construcción. Se parte en 2024 porque la flota existente de AMEBA llega a diciembre de 2023 en FV y eólica. Fuentes: los 34 reportes mensuales de proyectos del Ministerio de Energía (enero de 2024 a octubre de 2026) y la declaración en construcción de la CNE (Resolución Exenta N° 603/2026, octubre de 2026), que da el punto de conexión de cada batería.\nPeríodo de entrada: el primero cuyo punto medio es posterior a la fecha de entrada en operación, de inicio de pruebas o estimada de construcción (ene-2026 en 2025–2026, jul-2028 en 2027–2029, jul-2031 en 2030–2032). Costo hundido: inversión 0 y el O&M fijo de la flota existente de AMEBA (8.424 USD/MW-año en baterías, 0 en FV y eólica).\nAMEBA: se quitan sus baterías con entrada en 2026 (1.019,4 MW en 4 barras, que la PELP daba por comprometidas) y las 3 baterías «ley» (2.000 MW de 4 h, candidatas a costo 0); la lista real las reemplaza. Se mantienen sus baterías hasta 2024 (951,8 MW). No se suman 17 proyectos de la lista que ya son unidades de AMEBA: 12 baterías (562,5 MW) y 5 FV (386,5 MW). Parques FV que eran candidatos de AMEBA y se descuentan de su potencial: Willka (98,0 MW, Parinacota 220), Taira (200,2 MW, Kimal 220), Quillagua II (105,0 MW, Kimal 500) y Buenaventura (9,0 MW, Lagunas 220).\nMWh: la lista trae la energía nominal informada en las fuentes (45.164 MWh). El modelo usa la energía entregable, nominal × 0,9592 (eficiencia de descarga, raíz de la eficiencia de ida y vuelta de 92,0 %), como en las baterías de AMEBA: 43.322 MWh."
  },
  {
    "titulo": "Anexo: flota real por barra",
    "subtitulo": "MW de la flota real desde 2024 por barra del modelo y tecnología, de norte a sur",
    "columnas": [
      {
        "ancho": 5.84,
        "bloques": [
          {
            "tipo": "tabla",
            "header": [
              "Barra",
              "FV",
              "Eólica",
              "Baterías",
              "MWh"
            ],
            "filas": [
              [
                "Parinacota 220",
                "127",
                "—",
                "322",
                "1.315"
              ],
              [
                "Nueva Pozo Almonte 220",
                "203",
                "—",
                "685",
                "2.959"
              ],
              [
                "Lagunas 220",
                "196",
                "—",
                "893",
                "3.611"
              ],
              [
                "Kimal 220",
                "656",
                "—",
                "1.689",
                "7.019"
              ],
              [
                "Kimal 500",
                "105",
                "—",
                "1.103",
                "6.013"
              ],
              [
                "Los Changos 500",
                "—",
                "18",
                "—",
                "—"
              ],
              [
                "Los Changos 220",
                "13",
                "—",
                "348",
                "1.117"
              ],
              [
                "Nueva Zaldívar 220",
                "943",
                "—",
                "877",
                "3.273"
              ],
              [
                "Parinas 500",
                "—",
                "—",
                "617",
                "2.633"
              ],
              [
                "Cumbre 500",
                "6",
                "—",
                "697",
                "3.123"
              ],
              [
                "Nueva Cardones 500",
                "662",
                "—",
                "530",
                "1.731"
              ],
              [
                "Nueva Maitencillo 500",
                "163",
                "—",
                "945",
                "4.095"
              ]
            ],
            "anchos": [
              2.0,
              0.8,
              0.9,
              1.07,
              1.07
            ],
            "letra": 11,
            "derecha": [
              1,
              2,
              3,
              4
            ]
          }
        ]
      },
      {
        "ancho": 5.84,
        "bloques": [
          {
            "tipo": "tabla",
            "header": [
              "Barra",
              "FV",
              "Eólica",
              "Baterías",
              "MWh"
            ],
            "filas": [
              [
                "Nueva Pan de Azúcar 500",
                "166",
                "—",
                "201",
                "833"
              ],
              [
                "Quillota 500",
                "150",
                "—",
                "122",
                "324"
              ],
              [
                "Polpaico 500",
                "364",
                "—",
                "199",
                "921"
              ],
              [
                "Alto Jahuel 500",
                "276",
                "—",
                "126",
                "535"
              ],
              [
                "Candelaria 500",
                "318",
                "—",
                "200",
                "767"
              ],
              [
                "Rapel 500",
                "244",
                "105",
                "288",
                "1.258"
              ],
              [
                "Ancoa 500",
                "239",
                "—",
                "116",
                "476"
              ],
              [
                "Nueva Charrúa 500",
                "236",
                "77",
                "294",
                "1.150"
              ],
              [
                "Mulchén 500",
                "12",
                "110",
                "—",
                "—"
              ],
              [
                "Pichirropulli 500",
                "12",
                "—",
                "38",
                "168"
              ],
              [
                "Total",
                "5.090",
                "310",
                "10.290",
                "43.322"
              ]
            ],
            "anchos": [
              2.0,
              0.8,
              0.9,
              1.07,
              1.07
            ],
            "letra": 11,
            "derecha": [
              1,
              2,
              3,
              4
            ],
            "total": true
          },
          {
            "tipo": "texto",
            "gris": true,
            "letra": 12,
            "texto": "FV, eólica y baterías en MW; MWh: energía entregable de las baterías (nominal × 0,9592)."
          }
        ]
      }
    ],
    "fuente": "Fuente: Ministerio de Energía (2026c), CNE (2026b) y Ministerio de Energía (2025); elaboración propia.",
    "notas": "Siglas: FV, fotovoltaica; O&M, operación y mantenimiento; AMEBA, modelo de optimización con que el Ministerio de Energía hizo la PELP 2023–2027 (PELP, Planificación Energética de Largo Plazo); CNE, Comisión Nacional de Energía; CEN, Coordinador Eléctrico Nacional.\nBarra: la de la unidad o planta de AMEBA cuando el proyecto ya está en sus datos; si no, la que abastece la subestación de conexión según la red del CEN (Infotécnica) y la red de 234 nodos de la PELP 2028–2032. Dos analistas armaron la lista en forma independiente: coincidieron en los proyectos, su estado y sus MW, y se concilió la barra de los que diferían. En los híbridos, la FV va con su batería.\nEn el modelo hay un proyecto por barra y tecnología, con el perfil de la flota FV o eólica existente de la barra (o de una barra vecina, si no tiene); las baterías se agrupan además por duración (MWh/MW redondeado a horas; hasta 5 duraciones en una barra).\nSin flota real nueva: Concepción 500, Río Malleco 500, Nueva Puerto Montt 500 y Nueva Ancud 500."
  }
];
