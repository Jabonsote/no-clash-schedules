window.HORARIOS_DATA = {
  "summary": {
    "instance_id": "prepa-sintetica-42",
    "instance_name": "Preparatoria Sintética de Dos Shifts · No-Clash Schedules",
    "seed": 42,
    "counts": {
      "groups": 26,
      "sessions": 61,
      "professors": 14,
      "rooms": 11,
      "students": 220,
      "courses": 15,
      "events": 5,
      "hard_rules": 30,
      "historical_records": 140
    },
    "ml": {
      "mae_model": 0.8043,
      "mae_baseline": 1.0,
      "uses_model": true,
      "note": "El modelo supera a la baseline en el último periodo con temporal holdout (MAE 0.80 frente a 1.00, besta superior al 2 %); se pronostica con el modelo y se acota a feasible integer enrollment.",
      "split_info": "Corte temporal: entrena con 2025-1, 2025-2, 2026-1 (105 filas) y evalúa en 2026-2 (35 filas); 16 features; modelo LightGBM.",
      "feature_importance": [
        [
          "prior_enrolled",
          0.439189
        ],
        [
          "enrolled_lag",
          0.152027
        ],
        [
          "period_index",
          0.148649
        ],
        [
          "prior_ratio",
          0.067568
        ],
        [
          "capacity",
          0.057432
        ],
        [
          "semester",
          0.027027
        ],
        [
          "area_Física y Química",
          0.023649
        ],
        [
          "area_Matemáticas",
          0.02027
        ],
        [
          "area_Tecnología e Informática",
          0.016892
        ],
        [
          "prior_to_lag",
          0.016892
        ],
        [
          "area_Biología",
          0.010135
        ],
        [
          "is_elective",
          0.010135
        ],
        [
          "lag_ratio",
          0.010135
        ],
        [
          "area_Humanidades",
          0.0
        ],
        [
          "shift_M",
          0.0
        ],
        [
          "shift_V",
          0.0
        ]
      ]
    },
    "dl": {
      "backend": "numpy-mlp (Adam, retropropagación)",
      "n_samples": 320,
      "n_features": 62,
      "valid_rate": 0.0344,
      "split_info": "256 entrenamiento / 64 validación (semilla 42)",
      "mae_baseline": 0.00547,
      "mae_lgbm": 0.0046,
      "mae_dl": 0.00493,
      "r2_dl": 0.18018,
      "uses_dl": false,
      "epochs": 120,
      "train_loss_curve": [
        2.011979,
        0.951963,
        0.833612,
        0.748246,
        0.673979,
        0.618323,
        0.566793,
        0.52202,
        0.483223,
        0.448337,
        0.41857,
        0.393643,
        0.371752,
        0.352492,
        0.335732,
        0.319321,
        0.303755,
        0.289914,
        0.277164,
        0.26496,
        0.253971,
        0.243527,
        0.234207,
        0.225403,
        0.217114
      ],
      "val_loss_curve": [
        8.2e-05,
        6.8e-05,
        6.5e-05,
        6.2e-05,
        5.9e-05,
        5.9e-05,
        6.1e-05,
        6.2e-05,
        6.3e-05,
        6.4e-05,
        6.4e-05,
        6.5e-05,
        6.8e-05,
        7e-05,
        7.1e-05,
        7.3e-05,
        7.3e-05,
        7.5e-05,
        7.6e-05,
        7.8e-05,
        8.1e-05,
        8.4e-05,
        8.8e-05,
        9.1e-05,
        9.4e-05
      ],
      "per_objective_mae": {
        "huecos_alumno": 0.00542,
        "preferencias_docente": 0.00347,
        "traslados": 0.01271,
        "equidad_carga": 0.00186,
        "eficiencia_salas": 0.00265,
        "fragilidad": 0.00348
      },
      "note": "Con este conjunto de schedules el MLP no supera a LightGBM (MAE 0.0049 vs 0.0046); se descarta para evaluación y se usa LightGBM/el cómputo exacto. DL sí conviene con muchas escuelas, grafos grandes y etiquetas reales de calidad, no con una sola instancia sintética."
    },
    "optimization": {
      "evaluations": 152,
      "front_size": 42,
      "hv_2d": 0.5369490991793306,
      "hv_objectives": [
        "eficiencia_salas",
        "fragilidad"
      ],
      "spacing": 0.004534307949935997,
      "feasible_rate": 0.7302631578947368,
      "cpsat_status": "FEASIBLE",
      "lns_improvements": 109,
      "moea_improvements": 3,
      "runtime_s": 25.034,
      "violations_best": 0,
      "hard_rules_checked": 30,
      "validated": true,
      "baseline_strategies": {
        "greedy": 3,
        "aleatorio_reparado": 0
      }
    },
    "comparison": {
      "time_limit_s": 25.0,
      "optimization_runtime_s": 25.034,
      "baseline": {
        "valid": false,
        "total_violations": 485,
        "counts": {
          "H01": "Each catalog session is assigned exactly once with valid day, block, duration, and references.",
          "H02": "No room has two simultaneous sessions on the same day (including 2-block sessions).",
          "H03": "No teacher teaches two simultaneous sessions on the same day (including 2-block sessions).",
          "H04": "No group has two simultaneous sessions on the same day (including 2-block sessions).",
          "H05": "Room capacity is >= expected group enrollment (forecast or group.enrollment).",
          "H06": "Required course equipment is present in the assigned room.",
          "H07": "A needs_lab session uses a lab room with required lab equipment and 2 contiguous blocks; non-lab courses do not use lab rooms.",
          "H08": "No teacher session falls in unavailable blocks.",
          "H09": "Teacher load does not exceed max_blocks_day or max_blocks_week.",
          "H10": "No session is scheduled during an applicable SchoolEvent (all, group shift, or group_ids).",
          "H11": "Each session uses only blocks in TURNS[group.shift] and never block 4.",
          "H12": "Shift buffer: a room cannot chain an M session ending at block 3 with a V session starting at block 5.",
          "H13": "A teacher does not change buildings between consecutive blocks on the same day.",
          "H14": "No student appears in two simultaneous sessions derived from group.student_ids.",
          "H15": "No student exceeds 6 class blocks in the same day.",
          "H16": "If a student needs_accessible, all their sessions are in accessible rooms.",
          "H17": "At least 1 free room cushion per building and compatible teaching block.",
          "H18": "A 2-block session does not cross block 4 and does not change shift.",
          "H19": "Every group in semester > 1 has its track courses (Course.prerequisites) in the catalog.",
          "H20": "No group is taught in a shift different from its students' shift.",
          "H21": "Expected enrollment meets min_enrollment to keep the group open.",
          "H22": "Teacher exists in catalog and does not make 2+ building changes in a day.",
          "H23": "Room shift is compatible with the group shift.",
          "H24": "No group has more than 3 sessions on the same day.",
          "H25": "3rd-semester groups have at least one day with no class.",
          "H26": "Block 4 (meal/cleaning break) remains free of classes.",
          "H27": "No room exceeds 6 occupied teaching blocks in the same day.",
          "H28": "Every teacher has at least one day with no class in the week.",
          "H29": "1st-semester students do not change buildings in consecutive blocks on the same day.",
          "H30": "No lab room delivers more than 2 lab sessions on the same day."
        },
        "hard_checked": 30,
        "raw_objectives": {
          "huecos_alumno": 0.04945054945054945,
          "preferencias_docente": 33.5,
          "traslados": 462.0,
          "equidad_carga": 4.6779112760727894,
          "eficiencia_salas": 2.0015455909139614,
          "fragilidad": 0.4627933177933178
        },
        "objective_vector": [
          0.008241758241758242,
          0.33011272141706927,
          0.33189655172413796,
          0.10310533176469323,
          0.5003863977284904,
          0.4627933177933178
        ],
        "weighted_score": 0.2894226797782445
      },
      "best": {
        "valid": true,
        "total_violations": 0,
        "counts": {
          "H01": "Each catalog session is assigned exactly once with valid day, block, duration, and references.",
          "H02": "No room has two simultaneous sessions on the same day (including 2-block sessions).",
          "H03": "No teacher teaches two simultaneous sessions on the same day (including 2-block sessions).",
          "H04": "No group has two simultaneous sessions on the same day (including 2-block sessions).",
          "H05": "Room capacity is >= expected group enrollment (forecast or group.enrollment).",
          "H06": "Required course equipment is present in the assigned room.",
          "H07": "A needs_lab session uses a lab room with required lab equipment and 2 contiguous blocks; non-lab courses do not use lab rooms.",
          "H08": "No teacher session falls in unavailable blocks.",
          "H09": "Teacher load does not exceed max_blocks_day or max_blocks_week.",
          "H10": "No session is scheduled during an applicable SchoolEvent (all, group shift, or group_ids).",
          "H11": "Each session uses only blocks in TURNS[group.shift] and never block 4.",
          "H12": "Shift buffer: a room cannot chain an M session ending at block 3 with a V session starting at block 5.",
          "H13": "A teacher does not change buildings between consecutive blocks on the same day.",
          "H14": "No student appears in two simultaneous sessions derived from group.student_ids.",
          "H15": "No student exceeds 6 class blocks in the same day.",
          "H16": "If a student needs_accessible, all their sessions are in accessible rooms.",
          "H17": "At least 1 free room cushion per building and compatible teaching block.",
          "H18": "A 2-block session does not cross block 4 and does not change shift.",
          "H19": "Every group in semester > 1 has its track courses (Course.prerequisites) in the catalog.",
          "H20": "No group is taught in a shift different from its students' shift.",
          "H21": "Expected enrollment meets min_enrollment to keep the group open.",
          "H22": "Teacher exists in catalog and does not make 2+ building changes in a day.",
          "H23": "Room shift is compatible with the group shift.",
          "H24": "No group has more than 3 sessions on the same day.",
          "H25": "3rd-semester groups have at least one day with no class.",
          "H26": "Block 4 (meal/cleaning break) remains free of classes.",
          "H27": "No room exceeds 6 occupied teaching blocks in the same day.",
          "H28": "Every teacher has at least one day with no class in the week.",
          "H29": "1st-semester students do not change buildings in consecutive blocks on the same day.",
          "H30": "No lab room delivers more than 2 lab sessions on the same day."
        },
        "hard_checked": 30,
        "raw_objectives": {
          "huecos_alumno": 0.3989547038327526,
          "preferencias_docente": 2.5,
          "traslados": 142.0,
          "equidad_carga": 2.674969714117188,
          "eficiencia_salas": 1.9161282545805207,
          "fragilidad": 0.2665873015873016
        },
        "objective_vector": [
          0.0664924506387921,
          0.23027375201288244,
          0.10201149425287356,
          0.05895871545176089,
          0.4790320636451302,
          0.2665873015873016
        ],
        "weighted_score": 0.20055929626479013
      },
      "violations_before": 485,
      "violations_after": 0,
      "violations_reduced": 485,
      "reduction_pct": 100.0
    },
    "technique_map": [
      {
        "stage": "Demand forecast",
        "technique": "Tabular ML (LightGBM, time split)",
        "why_use": "Learns demand patterns by semester/area/shift/prior enrollment; compared against a last-period baseline.",
        "when_not_to_use": "Do not use as the final decision when data is scarce/noisy, no time validation, or it cannot beat the baseline."
      },
      {
        "stage": "Construcción de un schedule factible",
        "technique": "CP-SAT (programación por restricciones con OR-Tools)",
        "why_use": "Resuelve de una vez las decenas de rules duras (rooms, teachers, laboratorios, shifts y eventos) y garantiza una semilla válida.",
        "when_not_to_use": "Si la instancia crece tanto que el solver agota el tiempo sin solution o las rules cambian en cada corrida; ahí conviene descomponer o relajar restricciones."
      },
      {
        "stage": "Reparación y besta local",
        "technique": "LNS (búsqueda de vecindarios grandes)",
        "why_use": "Desarma y reasigna groups de sessions manteniendo la factibilidad para bestar objetivos sin romper ninguna rule dura.",
        "when_not_to_use": "Si no hay todavía un schedule factible que reparar o revalidar cada movimiento cuesta más que la besta obtenida."
      },
      {
        "stage": "Exploración de compromisos",
        "technique": "MOEA (NSGA-III/SMS-EMOA)",
        "why_use": "Busca un frente de soluciones no dominadas para que el decisor elija entre menos huecos, menos traslados y más preferencias teachers.",
        "when_not_to_use": "Si solo importa un único objetivo o se necesita una respuesta inmediata; un método voraz o un solo CP-SAT resuelve más barato."
      },
      {
        "stage": "Surrogate de evaluación multiobjetivo (DL medido)",
        "technique": "DL: MLP 2 capas con retropropagación y Adam (NumPy)",
        "why_use": "Entrena sobre schedules candidatos reales del optimizador para estimar los 6 objetivos y se compite contra LightGBM y la media en un corte de validación; si gana con margen, acelera el filtrado del MOEA.",
        "when_not_to_use": "Cuando no supera a LightGBM en el corte de validación (medición real en data/results.json) o no hay suficientes instancias etiquetadas; entonces se usa cómputo exacto y se documenta el resultado negativo."
      },
      {
        "stage": "Política secuencial de asignación",
        "technique": "RL (aprendizaje por refuerzo)",
        "why_use": "Aprendería a decidir asignación tras asignación con retroalimentación de restricciones y objetivos en entornos dinámicos.",
        "when_not_to_use": "Cuando las rules son conocidas y estáticas y el espacio es discreto: requiere miles de episodios y no da garantías de factibilidad, a diferencia de CP-SAT."
      },
      {
        "stage": "Explicación y apoyo al decisor",
        "technique": "LLM (lenguaje natural, solo narración)",
        "why_use": "Traduce el frente de Pareto, las violaciones y los compromisos a español llano para que el usuario entienda los resultados.",
        "when_not_to_use": "Nunca para calcular schedules ni certificar factibilidad: puede inventar rules o números. El código calcula, el LLM solo narra."
      }
    ]
  },
  "metadata": {
    "instance_id": "prepa-sintetica-42",
    "instance_name": "Preparatoria Sintética de Dos Shifts · No-Clash Schedules",
    "seed": 42
  },
  "data_summary": {
    "groups": 26,
    "sessions": 61,
    "professors": 14,
    "rooms": 11,
    "students": 220,
    "courses": 15,
    "events": 5,
    "hard_rules": 30,
    "historical_records": 140
  },
  "demand": {
    "mae_model": 0.8043,
    "mae_baseline": 1.0,
    "uses_model": true,
    "forecast": {
      "G01": 25,
      "G02": 23,
      "G03": 26,
      "G04": 23,
      "G05": 25,
      "G06": 27,
      "G07": 22,
      "G08": 25,
      "G09": 25,
      "G10": 27,
      "G11": 27,
      "G12": 25,
      "G13": 23,
      "G14": 26,
      "G15": 22,
      "G16": 25,
      "G17": 26,
      "G18": 22,
      "G19": 27,
      "G20": 25,
      "G21": 26,
      "G22": 26,
      "G23": 23,
      "G24": 23,
      "G25": 25,
      "G26": 23
    },
    "feature_importance": [
      [
        "prior_enrolled",
        0.439189
      ],
      [
        "enrolled_lag",
        0.152027
      ],
      [
        "period_index",
        0.148649
      ],
      [
        "prior_ratio",
        0.067568
      ],
      [
        "capacity",
        0.057432
      ],
      [
        "semester",
        0.027027
      ],
      [
        "area_Física y Química",
        0.023649
      ],
      [
        "area_Matemáticas",
        0.02027
      ],
      [
        "area_Tecnología e Informática",
        0.016892
      ],
      [
        "prior_to_lag",
        0.016892
      ],
      [
        "area_Biología",
        0.010135
      ],
      [
        "is_elective",
        0.010135
      ],
      [
        "lag_ratio",
        0.010135
      ],
      [
        "area_Humanidades",
        0.0
      ],
      [
        "shift_M",
        0.0
      ],
      [
        "shift_V",
        0.0
      ]
    ],
    "note": "El modelo supera a la baseline en el último periodo con temporal holdout (MAE 0.80 frente a 1.00, besta superior al 2 %); se pronostica con el modelo y se acota a feasible integer enrollment.",
    "split_info": "Corte temporal: entrena con 2025-1, 2025-2, 2026-1 (105 filas) y evalúa en 2026-2 (35 filas); 16 features; modelo LightGBM."
  },
  "ml": {
    "mae_model": 0.8043,
    "mae_baseline": 1.0,
    "uses_model": true,
    "forecast": {
      "G01": 25,
      "G02": 23,
      "G03": 26,
      "G04": 23,
      "G05": 25,
      "G06": 27,
      "G07": 22,
      "G08": 25,
      "G09": 25,
      "G10": 27,
      "G11": 27,
      "G12": 25,
      "G13": 23,
      "G14": 26,
      "G15": 22,
      "G16": 25,
      "G17": 26,
      "G18": 22,
      "G19": 27,
      "G20": 25,
      "G21": 26,
      "G22": 26,
      "G23": 23,
      "G24": 23,
      "G25": 25,
      "G26": 23
    },
    "feature_importance": [
      [
        "prior_enrolled",
        0.439189
      ],
      [
        "enrolled_lag",
        0.152027
      ],
      [
        "period_index",
        0.148649
      ],
      [
        "prior_ratio",
        0.067568
      ],
      [
        "capacity",
        0.057432
      ],
      [
        "semester",
        0.027027
      ],
      [
        "area_Física y Química",
        0.023649
      ],
      [
        "area_Matemáticas",
        0.02027
      ],
      [
        "area_Tecnología e Informática",
        0.016892
      ],
      [
        "prior_to_lag",
        0.016892
      ],
      [
        "area_Biología",
        0.010135
      ],
      [
        "is_elective",
        0.010135
      ],
      [
        "lag_ratio",
        0.010135
      ],
      [
        "area_Humanidades",
        0.0
      ],
      [
        "shift_M",
        0.0
      ],
      [
        "shift_V",
        0.0
      ]
    ],
    "note": "El modelo supera a la baseline en el último periodo con temporal holdout (MAE 0.80 frente a 1.00, besta superior al 2 %); se pronostica con el modelo y se acota a feasible integer enrollment.",
    "split_info": "Corte temporal: entrena con 2025-1, 2025-2, 2026-1 (105 filas) y evalúa en 2026-2 (35 filas); 16 features; modelo LightGBM."
  },
  "dl": {
    "backend": "numpy-mlp (Adam, retropropagación)",
    "n_samples": 320,
    "n_features": 62,
    "valid_rate": 0.0344,
    "split_info": "256 entrenamiento / 64 validación (semilla 42)",
    "mae_baseline": 0.00547,
    "mae_lgbm": 0.0046,
    "mae_dl": 0.00493,
    "r2_dl": 0.18018,
    "uses_dl": false,
    "epochs": 120,
    "train_loss_curve": [
      2.011979,
      0.951963,
      0.833612,
      0.748246,
      0.673979,
      0.618323,
      0.566793,
      0.52202,
      0.483223,
      0.448337,
      0.41857,
      0.393643,
      0.371752,
      0.352492,
      0.335732,
      0.319321,
      0.303755,
      0.289914,
      0.277164,
      0.26496,
      0.253971,
      0.243527,
      0.234207,
      0.225403,
      0.217114
    ],
    "val_loss_curve": [
      8.2e-05,
      6.8e-05,
      6.5e-05,
      6.2e-05,
      5.9e-05,
      5.9e-05,
      6.1e-05,
      6.2e-05,
      6.3e-05,
      6.4e-05,
      6.4e-05,
      6.5e-05,
      6.8e-05,
      7e-05,
      7.1e-05,
      7.3e-05,
      7.3e-05,
      7.5e-05,
      7.6e-05,
      7.8e-05,
      8.1e-05,
      8.4e-05,
      8.8e-05,
      9.1e-05,
      9.4e-05
    ],
    "per_objective_mae": {
      "huecos_alumno": 0.00542,
      "preferencias_docente": 0.00347,
      "traslados": 0.01271,
      "equidad_carga": 0.00186,
      "eficiencia_salas": 0.00265,
      "fragilidad": 0.00348
    },
    "note": "Con este conjunto de schedules el MLP no supera a LightGBM (MAE 0.0049 vs 0.0046); se descarta para evaluación y se usa LightGBM/el cómputo exacto. DL sí conviene con muchas escuelas, grafos grandes y etiquetas reales de calidad, no con una sola instancia sintética."
  },
  "optimization": {
    "evaluations": 152,
    "front_size": 42,
    "hv_2d": 0.5369490991793306,
    "hv_objectives": [
      "eficiencia_salas",
      "fragilidad"
    ],
    "spacing": 0.004534307949935997,
    "feasible_rate": 0.7302631578947368,
    "cpsat_status": "FEASIBLE",
    "lns_improvements": 109,
    "moea_improvements": 3,
    "runtime_s": 24.918,
    "violations_best": 0,
    "hard_rules_checked": 30
  },
  "metrics": {
    "evaluations": 152,
    "front_size": 42,
    "hv_2d": 0.5369490991793306,
    "hv_objectives": [
      "eficiencia_salas",
      "fragilidad"
    ],
    "spacing": 0.004534307949935997,
    "feasible_rate": 0.7302631578947368,
    "cpsat_status": "FEASIBLE",
    "lns_improvements": 109,
    "moea_improvements": 3,
    "runtime_s": 24.918,
    "violations_best": 0,
    "hard_rules_checked": 30
  },
  "technique_map": [
    {
      "stage": "Demand forecast",
      "technique": "Tabular ML (LightGBM, time split)",
      "why_use": "Learns demand patterns by semester/area/shift/prior enrollment; compared against a last-period baseline.",
      "when_not_to_use": "Do not use as the final decision when data is scarce/noisy, no time validation, or it cannot beat the baseline."
    },
    {
      "stage": "Construcción de un schedule factible",
      "technique": "CP-SAT (programación por restricciones con OR-Tools)",
      "why_use": "Resuelve de una vez las decenas de rules duras (rooms, teachers, laboratorios, shifts y eventos) y garantiza una semilla válida.",
      "when_not_to_use": "Si la instancia crece tanto que el solver agota el tiempo sin solution o las rules cambian en cada corrida; ahí conviene descomponer o relajar restricciones."
    },
    {
      "stage": "Reparación y besta local",
      "technique": "LNS (búsqueda de vecindarios grandes)",
      "why_use": "Desarma y reasigna groups de sessions manteniendo la factibilidad para bestar objetivos sin romper ninguna rule dura.",
      "when_not_to_use": "Si no hay todavía un schedule factible que reparar o revalidar cada movimiento cuesta más que la besta obtenida."
    },
    {
      "stage": "Exploración de compromisos",
      "technique": "MOEA (NSGA-III/SMS-EMOA)",
      "why_use": "Busca un frente de soluciones no dominadas para que el decisor elija entre menos huecos, menos traslados y más preferencias teachers.",
      "when_not_to_use": "Si solo importa un único objetivo o se necesita una respuesta inmediata; un método voraz o un solo CP-SAT resuelve más barato."
    },
    {
      "stage": "Surrogate de evaluación multiobjetivo (DL medido)",
      "technique": "DL: MLP 2 capas con retropropagación y Adam (NumPy)",
      "why_use": "Entrena sobre schedules candidatos reales del optimizador para estimar los 6 objetivos y se compite contra LightGBM y la media en un corte de validación; si gana con margen, acelera el filtrado del MOEA.",
      "when_not_to_use": "Cuando no supera a LightGBM en el corte de validación (medición real en data/results.json) o no hay suficientes instancias etiquetadas; entonces se usa cómputo exacto y se documenta el resultado negativo."
    },
    {
      "stage": "Política secuencial de asignación",
      "technique": "RL (aprendizaje por refuerzo)",
      "why_use": "Aprendería a decidir asignación tras asignación con retroalimentación de restricciones y objetivos en entornos dinámicos.",
      "when_not_to_use": "Cuando las rules son conocidas y estáticas y el espacio es discreto: requiere miles de episodios y no da garantías de factibilidad, a diferencia de CP-SAT."
    },
    {
      "stage": "Explicación y apoyo al decisor",
      "technique": "LLM (lenguaje natural, solo narración)",
      "why_use": "Traduce el frente de Pareto, las violaciones y los compromisos a español llano para que el usuario entienda los resultados.",
      "when_not_to_use": "Nunca para calcular schedules ni certificar factibilidad: puede inventar rules o números. El código calcula, el LLM solo narra."
    }
  ],
  "hard_rules": {
    "H01": "Each catalog session is assigned exactly once with valid day, block, duration, and references.",
    "H02": "No room has two simultaneous sessions on the same day (including 2-block sessions).",
    "H03": "No teacher teaches two simultaneous sessions on the same day (including 2-block sessions).",
    "H04": "No group has two simultaneous sessions on the same day (including 2-block sessions).",
    "H05": "Room capacity is >= expected group enrollment (forecast or group.enrollment).",
    "H06": "Required course equipment is present in the assigned room.",
    "H07": "A needs_lab session uses a lab room with required lab equipment and 2 contiguous blocks; non-lab courses do not use lab rooms.",
    "H08": "No teacher session falls in unavailable blocks.",
    "H09": "Teacher load does not exceed max_blocks_day or max_blocks_week.",
    "H10": "No session is scheduled during an applicable SchoolEvent (all, group shift, or group_ids).",
    "H11": "Each session uses only blocks in TURNS[group.shift] and never block 4.",
    "H12": "Shift buffer: a room cannot chain an M session ending at block 3 with a V session starting at block 5.",
    "H13": "A teacher does not change buildings between consecutive blocks on the same day.",
    "H14": "No student appears in two simultaneous sessions derived from group.student_ids.",
    "H15": "No student exceeds 6 class blocks in the same day.",
    "H16": "If a student needs_accessible, all their sessions are in accessible rooms.",
    "H17": "At least 1 free room cushion per building and compatible teaching block.",
    "H18": "A 2-block session does not cross block 4 and does not change shift.",
    "H19": "Every group in semester > 1 has its track courses (Course.prerequisites) in the catalog.",
    "H20": "No group is taught in a shift different from its students' shift.",
    "H21": "Expected enrollment meets min_enrollment to keep the group open.",
    "H22": "Teacher exists in catalog and does not make 2+ building changes in a day.",
    "H23": "Room shift is compatible with the group shift.",
    "H24": "No group has more than 3 sessions on the same day.",
    "H25": "3rd-semester groups have at least one day with no class.",
    "H26": "Block 4 (meal/cleaning break) remains free of classes.",
    "H27": "No room exceeds 6 occupied teaching blocks in the same day.",
    "H28": "Every teacher has at least one day with no class in the week.",
    "H29": "1st-semester students do not change buildings in consecutive blocks on the same day.",
    "H30": "No lab room delivers more than 2 lab sessions on the same day."
  },
  "objective_names": [
    "huecos_alumno",
    "preferencias_teacher",
    "traslados",
    "equidad_carga",
    "eficiencia_salas",
    "fragilidad"
  ],
  "front": [
    {
      "index": 0,
      "strategy": "lns_day",
      "objective_vector": [
        0.0664924506387921,
        0.23027375201288244,
        0.10201149425287356,
        0.05895871545176089,
        0.4790320636451302,
        0.2665873015873016
      ],
      "raw_objectives": {
        "huecos_alumno": 0.3989547038327526,
        "preferencias_docente": 2.5,
        "traslados": 142.0,
        "equidad_carga": 2.674969714117188,
        "eficiencia_salas": 1.9161282545805207,
        "fragilidad": 0.2665873015873016
      },
      "weighted_score": 1.2033557775887407,
      "evaluations": 54
    },
    {
      "index": 1,
      "strategy": "lns_professor",
      "objective_vector": [
        0.06503327283726558,
        0.23027375201288244,
        0.10488505747126436,
        0.05895871545176089,
        0.4790320636451302,
        0.2665873015873016
      ],
      "raw_objectives": {
        "huecos_alumno": 0.39019963702359345,
        "preferencias_docente": 2.5,
        "traslados": 146.0,
        "equidad_carga": 2.674969714117188,
        "eficiencia_salas": 1.9161282545805207,
        "fragilidad": 0.2665873015873016
      },
      "weighted_score": 1.2047701630056051,
      "evaluations": 53
    },
    {
      "index": 2,
      "strategy": "lns_professor",
      "objective_vector": [
        0.08529741863075196,
        0.2463768115942029,
        0.08620689655172414,
        0.051308021657377884,
        0.4724974552662595,
        0.26575396825396824
      ],
      "raw_objectives": {
        "huecos_alumno": 0.5117845117845118,
        "preferencias_docente": 7.5,
        "traslados": 120.0,
        "equidad_carga": 2.327856076461644,
        "eficiencia_salas": 1.889989821065038,
        "fragilidad": 0.26575396825396824
      },
      "weighted_score": 1.2074405719542847,
      "evaluations": 58
    },
    {
      "index": 3,
      "strategy": "lns_random",
      "objective_vector": [
        0.06330275229357799,
        0.23027375201288244,
        0.11135057471264367,
        0.05895871545176089,
        0.4790320636451302,
        0.2665873015873016
      ],
      "raw_objectives": {
        "huecos_alumno": 0.3798165137614679,
        "preferencias_docente": 2.5,
        "traslados": 155.0,
        "equidad_carga": 2.674969714117188,
        "eficiencia_salas": 1.9161282545805207,
        "fragilidad": 0.2665873015873016
      },
      "weighted_score": 1.2095051597032969,
      "evaluations": 50
    },
    {
      "index": 4,
      "strategy": "lns_building",
      "objective_vector": [
        0.0733220530174845,
        0.2463768115942029,
        0.09985632183908046,
        0.051308021657377884,
        0.4727820636451302,
        0.26609126984126985
      ],
      "raw_objectives": {
        "huecos_alumno": 0.43993231810490696,
        "preferencias_docente": 7.5,
        "traslados": 139.0,
        "equidad_carga": 2.327856076461644,
        "eficiencia_salas": 1.8911282545805208,
        "fragilidad": 0.26609126984126985
      },
      "weighted_score": 1.2097365415945458,
      "evaluations": 57
    },
    {
      "index": 5,
      "strategy": "lns_day",
      "objective_vector": [
        0.06330275229357799,
        0.22544283413848631,
        0.11135057471264367,
        0.06720749086880246,
        0.4790320636451302,
        0.2649206349206349
      ],
      "raw_objectives": {
        "huecos_alumno": 0.3798165137614679,
        "preferencias_docente": 1.0,
        "traslados": 155.0,
        "equidad_carga": 3.0492184447767627,
        "eficiencia_salas": 1.9161282545805207,
        "fragilidad": 0.2649206349206349
      },
      "weighted_score": 1.2112563505792755,
      "evaluations": 49
    },
    {
      "index": 6,
      "strategy": "lns_professor",
      "objective_vector": [
        0.07744107744107744,
        0.2463768115942029,
        0.10272988505747127,
        0.052446841924528934,
        0.4724974552662595,
        0.2666468253968254
      ],
      "raw_objectives": {
        "huecos_alumno": 0.46464646464646464,
        "preferencias_docente": 7.5,
        "traslados": 143.0,
        "equidad_carga": 2.3795245991068557,
        "eficiencia_salas": 1.889989821065038,
        "fragilidad": 0.2666468253968254
      },
      "weighted_score": 1.2181388966803655,
      "evaluations": 59
    },
    {
      "index": 7,
      "strategy": "lns_building",
      "objective_vector": [
        0.06975414522584335,
        0.24154589371980675,
        0.11637931034482758,
        0.05895871545176089,
        0.4727820636451302,
        0.2653968253968254
      ],
      "raw_objectives": {
        "huecos_alumno": 0.41852487135506006,
        "preferencias_docente": 6.0,
        "traslados": 162.0,
        "equidad_carga": 2.674969714117188,
        "eficiencia_salas": 1.8911282545805208,
        "fragilidad": 0.2653968253968254
      },
      "weighted_score": 1.2248169537841942,
      "evaluations": 56
    },
    {
      "index": 8,
      "strategy": "lns_professor",
      "objective_vector": [
        0.06494252873563218,
        0.23993558776167473,
        0.13290229885057472,
        0.051308021657377884,
        0.47221284688738885,
        0.2661706349206349
      ],
      "raw_objectives": {
        "huecos_alumno": 0.3896551724137931,
        "preferencias_docente": 5.5,
        "traslados": 185.0,
        "equidad_carga": 2.327856076461644,
        "eficiencia_salas": 1.8888513875495554,
        "fragilidad": 0.2661706349206349
      },
      "weighted_score": 1.2274719188132832,
      "evaluations": 71
    },
    {
      "index": 9,
      "strategy": "lns_professor",
      "objective_vector": [
        0.06626506024096386,
        0.24476650563607086,
        0.1336206896551724,
        0.051308021657377884,
        0.47221284688738885,
        0.26436507936507936
      ],
      "raw_objectives": {
        "huecos_alumno": 0.39759036144578314,
        "preferencias_docente": 7.0,
        "traslados": 186.0,
        "equidad_carga": 2.327856076461644,
        "eficiencia_salas": 1.8888513875495554,
        "fragilidad": 0.26436507936507936
      },
      "weighted_score": 1.2325382034420531,
      "evaluations": 70
    },
    {
      "index": 10,
      "strategy": "lns_professor",
      "objective_vector": [
        0.08001107419712071,
        0.2463768115942029,
        0.11206896551724138,
        0.06051800409166196,
        0.4724974552662595,
        0.26575396825396824
      ],
      "raw_objectives": {
        "huecos_alumno": 0.48006644518272423,
        "preferencias_docente": 7.5,
        "traslados": 156.0,
        "equidad_carga": 2.745714978075916,
        "eficiencia_salas": 1.889989821065038,
        "fragilidad": 0.26575396825396824
      },
      "weighted_score": 1.2372262789204547,
      "evaluations": 60
    },
    {
      "index": 11,
      "strategy": "lns_day",
      "objective_vector": [
        0.06197352587244284,
        0.23027375201288244,
        0.14152298850574713,
        0.06720749086880246,
        0.4790320636451302,
        0.2607539682539682
      ],
      "raw_objectives": {
        "huecos_alumno": 0.37184115523465705,
        "preferencias_docente": 2.5,
        "traslados": 197.0,
        "equidad_carga": 3.0492184447767627,
        "eficiencia_salas": 1.9161282545805207,
        "fragilidad": 0.2607539682539682
      },
      "weighted_score": 1.2407637891589731,
      "evaluations": 48
    },
    {
      "index": 12,
      "strategy": "lns_building",
      "objective_vector": [
        0.06949569495694957,
        0.23671497584541062,
        0.13218390804597702,
        0.06720749086880246,
        0.4727820636451302,
        0.26283730158730156
      ],
      "raw_objectives": {
        "huecos_alumno": 0.41697416974169743,
        "preferencias_docente": 4.5,
        "traslados": 184.0,
        "equidad_carga": 3.0492184447767627,
        "eficiencia_salas": 1.8911282545805208,
        "fragilidad": 0.26283730158730156
      },
      "weighted_score": 1.2412214349495714,
      "evaluations": 47
    },
    {
      "index": 13,
      "strategy": "lns_professor",
      "objective_vector": [
        0.08142701525054466,
        0.24476650563607086,
        0.12140804597701149,
        0.06051800409166196,
        0.47221284688738885,
        0.26478174603174603
      ],
      "raw_objectives": {
        "huecos_alumno": 0.48856209150326796,
        "preferencias_docente": 7.0,
        "traslados": 169.0,
        "equidad_carga": 2.745714978075916,
        "eficiencia_salas": 1.8888513875495554,
        "fragilidad": 0.26478174603174603
      },
      "weighted_score": 1.2451141638744239,
      "evaluations": 61
    },
    {
      "index": 14,
      "strategy": "lns_day",
      "objective_vector": [
        0.06330532212885154,
        0.24476650563607086,
        0.14942528735632185,
        0.051308021657377884,
        0.4724974552662595,
        0.26561507936507933
      ],
      "raw_objectives": {
        "huecos_alumno": 0.3798319327731092,
        "preferencias_docente": 7.0,
        "traslados": 208.0,
        "equidad_carga": 2.327856076461644,
        "eficiencia_salas": 1.889989821065038,
        "fragilidad": 0.26561507936507933
      },
      "weighted_score": 1.246917671409961,
      "evaluations": 72
    },
    {
      "index": 15,
      "strategy": "lns_random",
      "objective_vector": [
        0.0819304152637486,
        0.2431561996779388,
        0.13793103448275862,
        0.052446841924528934,
        0.47192823850851817,
        0.26150793650793647
      ],
      "raw_objectives": {
        "huecos_alumno": 0.49158249158249157,
        "preferencias_docente": 6.5,
        "traslados": 192.0,
        "equidad_carga": 2.3795245991068557,
        "eficiencia_salas": 1.8877129540340727,
        "fragilidad": 0.26150793650793647
      },
      "weighted_score": 1.2489006663654296,
      "evaluations": 62
    },
    {
      "index": 16,
      "strategy": "lns_random",
      "objective_vector": [
        0.0692262943571844,
        0.21739130434782608,
        0.1752873563218391,
        0.051308021657377884,
        0.47916331833279757,
        0.26045634920634925
      ],
      "raw_objectives": {
        "huecos_alumno": 0.41535776614310643,
        "preferencias_docente": -1.5,
        "traslados": 244.0,
        "equidad_carga": 2.327856076461644,
        "eficiencia_salas": 1.9166532733311903,
        "fragilidad": 0.26045634920634925
      },
      "weighted_score": 1.2528326442233744,
      "evaluations": 21
    },
    {
      "index": 17,
      "strategy": "lns_day",
      "objective_vector": [
        0.05383211678832117,
        0.2318840579710145,
        0.17600574712643677,
        0.05895871545176089,
        0.4727820636451302,
        0.2637301587301587
      ],
      "raw_objectives": {
        "huecos_alumno": 0.32299270072992703,
        "preferencias_docente": 3.0,
        "traslados": 245.0,
        "equidad_carga": 2.674969714117188,
        "eficiencia_salas": 1.8911282545805208,
        "fragilidad": 0.2637301587301587
      },
      "weighted_score": 1.2571928597128221,
      "evaluations": 39
    },
    {
      "index": 18,
      "strategy": "lns_building",
      "objective_vector": [
        0.06684815486993345,
        0.2318840579710145,
        0.16451149425287356,
        0.06051800409166196,
        0.4727820636451302,
        0.2633928571428571
      ],
      "raw_objectives": {
        "huecos_alumno": 0.4010889292196007,
        "preferencias_docente": 3.0,
        "traslados": 229.0,
        "equidad_carga": 2.745714978075916,
        "eficiencia_salas": 1.8911282545805208,
        "fragilidad": 0.2633928571428571
      },
      "weighted_score": 1.2599366319734708,
      "evaluations": 41
    },
    {
      "index": 19,
      "strategy": "lns_random",
      "objective_vector": [
        0.07875457875457875,
        0.23671497584541062,
        0.15229885057471265,
        0.05895871545176089,
        0.4724974552662595,
        0.26283730158730156
      ],
      "raw_objectives": {
        "huecos_alumno": 0.4725274725274725,
        "preferencias_docente": 4.5,
        "traslados": 212.0,
        "equidad_carga": 2.674969714117188,
        "eficiencia_salas": 1.889989821065038,
        "fragilidad": 0.26283730158730156
      },
      "weighted_score": 1.262061877480024,
      "evaluations": 46
    },
    {
      "index": 20,
      "strategy": "lns_random",
      "objective_vector": [
        0.08319327731092437,
        0.24798711755233493,
        0.13793103448275862,
        0.06051800409166196,
        0.47192823850851817,
        0.2606150793650793
      ],
      "raw_objectives": {
        "huecos_alumno": 0.4991596638655462,
        "preferencias_docente": 8.0,
        "traslados": 192.0,
        "equidad_carga": 2.745714978075916,
        "eficiencia_salas": 1.8877129540340727,
        "fragilidad": 0.2606150793650793
      },
      "weighted_score": 1.2621727513112775,
      "evaluations": 64
    },
    {
      "index": 21,
      "strategy": "lns_building",
      "objective_vector": [
        0.07762155828939661,
        0.24476650563607086,
        0.15301724137931033,
        0.051308021657377884,
        0.47221284688738885,
        0.2638690476190476
      ],
      "raw_objectives": {
        "huecos_alumno": 0.46572934973637964,
        "preferencias_docente": 7.0,
        "traslados": 213.0,
        "equidad_carga": 2.327856076461644,
        "eficiencia_salas": 1.8888513875495554,
        "fragilidad": 0.2638690476190476
      },
      "weighted_score": 1.2627952214685922,
      "evaluations": 68
    },
    {
      "index": 22,
      "strategy": "lns_building",
      "objective_vector": [
        0.0823008849557522,
        0.24476650563607086,
        0.15014367816091953,
        0.051308021657377884,
        0.47221284688738885,
        0.2638690476190476
      ],
      "raw_objectives": {
        "huecos_alumno": 0.49380530973451325,
        "preferencias_docente": 7.0,
        "traslados": 209.0,
        "equidad_carga": 2.327856076461644,
        "eficiencia_salas": 1.8888513875495554,
        "fragilidad": 0.2638690476190476
      },
      "weighted_score": 1.264600984916557,
      "evaluations": 67
    },
    {
      "index": 23,
      "strategy": "lns_professor",
      "objective_vector": [
        0.09168184578020644,
        0.23671497584541062,
        0.14727011494252873,
        0.06051800409166196,
        0.4727820636451302,
        0.2645833333333333
      ],
      "raw_objectives": {
        "huecos_alumno": 0.5500910746812386,
        "preferencias_docente": 4.5,
        "traslados": 205.0,
        "equidad_carga": 2.745714978075916,
        "eficiencia_salas": 1.8911282545805208,
        "fragilidad": 0.2645833333333333
      },
      "weighted_score": 1.2735503376382713,
      "evaluations": 43
    },
    {
      "index": 24,
      "strategy": "lns_building",
      "objective_vector": [
        0.07138694638694638,
        0.2222222222222222,
        0.1903735632183908,
        0.051308021657377884,
        0.4788787099539269,
        0.2617857142857143
      ],
      "raw_objectives": {
        "huecos_alumno": 0.42832167832167833,
        "preferencias_docente": 0.0,
        "traslados": 265.0,
        "equidad_carga": 2.327856076461644,
        "eficiencia_salas": 1.9155148398157076,
        "fragilidad": 0.2617857142857143
      },
      "weighted_score": 1.2759551777245786,
      "evaluations": 22
    },
    {
      "index": 25,
      "strategy": "lns_professor",
      "objective_vector": [
        0.09168184578020644,
        0.23671497584541062,
        0.16020114942528735,
        0.06051800409166196,
        0.4724974552662595,
        0.2625
      ],
      "raw_objectives": {
        "huecos_alumno": 0.5500910746812386,
        "preferencias_docente": 4.5,
        "traslados": 223.0,
        "equidad_carga": 2.745714978075916,
        "eficiencia_salas": 1.889989821065038,
        "fragilidad": 0.2625
      },
      "weighted_score": 1.284113430408826,
      "evaluations": 45
    },
    {
      "index": 26,
      "strategy": "lns_professor",
      "objective_vector": [
        0.07413793103448275,
        0.2222222222222222,
        0.1997126436781609,
        0.051308021657377884,
        0.4788787099539269,
        0.2605952380952381
      ],
      "raw_objectives": {
        "huecos_alumno": 0.44482758620689655,
        "preferencias_docente": 0.0,
        "traslados": 278.0,
        "equidad_carga": 2.327856076461644,
        "eficiencia_salas": 1.9155148398157076,
        "fragilidad": 0.2605952380952381
      },
      "weighted_score": 1.2868547666414087,
      "evaluations": 24
    },
    {
      "index": 27,
      "strategy": "lns_professor",
      "objective_vector": [
        0.07413793103448275,
        0.2222222222222222,
        0.20833333333333334,
        0.051308021657377884,
        0.4785941015750562,
        0.2564285714285714
      ],
      "raw_objectives": {
        "huecos_alumno": 0.44482758620689655,
        "preferencias_docente": 0.0,
        "traslados": 290.0,
        "equidad_carga": 2.327856076461644,
        "eficiencia_salas": 1.9143764063002249,
        "fragilidad": 0.2564285714285714
      },
      "weighted_score": 1.291024181251044,
      "evaluations": 26
    },
    {
      "index": 28,
      "strategy": "greedy",
      "objective_vector": [
        0.05913043478260869,
        0.22383252818035426,
        0.19468390804597702,
        0.04875401259632728,
        0.5166860870031073,
        0.24845598845598846
      ],
      "raw_objectives": {
        "huecos_alumno": 0.35478260869565215,
        "preferencias_docente": 0.5,
        "traslados": 271.0,
        "equidad_carga": 2.211980131140532,
        "eficiencia_salas": 2.066744348012429,
        "fragilidad": 0.24845598845598846
      },
      "weighted_score": 1.291542959064363,
      "evaluations": 139
    },
    {
      "index": 29,
      "strategy": "greedy",
      "objective_vector": [
        0.0627177700348432,
        0.21900161030595813,
        0.20114942528735633,
        0.051308021657377884,
        0.5166860870031073,
        0.24724386724386724
      ],
      "raw_objectives": {
        "huecos_alumno": 0.37630662020905925,
        "preferencias_docente": -1.0,
        "traslados": 280.0,
        "equidad_carga": 2.327856076461644,
        "eficiencia_salas": 2.066744348012429,
        "fragilidad": 0.24724386724386724
      },
      "weighted_score": 1.29810678153251,
      "evaluations": 141
    },
    {
      "index": 30,
      "strategy": "greedy",
      "objective_vector": [
        0.05752961082910321,
        0.2318840579710145,
        0.19468390804597702,
        0.04875401259632728,
        0.5162702239365692,
        0.24909090909090909
      ],
      "raw_objectives": {
        "huecos_alumno": 0.34517766497461927,
        "preferencias_docente": 3.0,
        "traslados": 271.0,
        "equidad_carga": 2.211980131140532,
        "eficiencia_salas": 2.0650808957462767,
        "fragilidad": 0.24909090909090909
      },
      "weighted_score": 1.2982127224699003,
      "evaluations": 145
    },
    {
      "index": 31,
      "strategy": "greedy",
      "objective_vector": [
        0.06187974314068884,
        0.21900161030595813,
        0.20330459770114942,
        0.051308021657377884,
        0.5166860870031073,
        0.24724386724386724
      ],
      "raw_objectives": {
        "huecos_alumno": 0.3712784588441331,
        "preferencias_docente": -1.0,
        "traslados": 283.0,
        "equidad_carga": 2.327856076461644,
        "eficiencia_salas": 2.066744348012429,
        "fragilidad": 0.24724386724386724
      },
      "weighted_score": 1.2994239270521488,
      "evaluations": 140
    },
    {
      "index": 32,
      "strategy": "greedy",
      "objective_vector": [
        0.07130434782608695,
        0.22383252818035426,
        0.19468390804597702,
        0.04875401259632728,
        0.516378709953927,
        0.2463726551226551
      ],
      "raw_objectives": {
        "huecos_alumno": 0.42782608695652175,
        "preferencias_docente": 0.5,
        "traslados": 271.0,
        "equidad_carga": 2.211980131140532,
        "eficiencia_salas": 2.065514839815708,
        "fragilidad": 0.2463726551226551
      },
      "weighted_score": 1.3013261617253276,
      "evaluations": 125
    },
    {
      "index": 33,
      "strategy": "lns_random",
      "objective_vector": [
        0.076592082616179,
        0.22705314009661837,
        0.20474137931034483,
        0.05895871545176089,
        0.4785941015750562,
        0.25783730158730156
      ],
      "raw_objectives": {
        "huecos_alumno": 0.459552495697074,
        "preferencias_docente": 1.5,
        "traslados": 285.0,
        "equidad_carga": 2.674969714117188,
        "eficiencia_salas": 1.9143764063002249,
        "fragilidad": 0.25783730158730156
      },
      "weighted_score": 1.3037767206372608,
      "evaluations": 28
    },
    {
      "index": 34,
      "strategy": "lns_professor",
      "objective_vector": [
        0.076592082616179,
        0.22705314009661837,
        0.20474137931034483,
        0.05895871545176089,
        0.4785941015750562,
        0.25783730158730156
      ],
      "raw_objectives": {
        "huecos_alumno": 0.459552495697074,
        "preferencias_docente": 1.5,
        "traslados": 285.0,
        "equidad_carga": 2.674969714117188,
        "eficiencia_salas": 1.9143764063002249,
        "fragilidad": 0.25783730158730156
      },
      "weighted_score": 1.3037767206372608,
      "evaluations": 30
    },
    {
      "index": 35,
      "strategy": "greedy",
      "objective_vector": [
        0.05913043478260869,
        0.22383252818035426,
        0.21048850574712644,
        0.04875401259632728,
        0.516378709953927,
        0.2463726551226551
      ],
      "raw_objectives": {
        "huecos_alumno": 0.35478260869565215,
        "preferencias_docente": 0.5,
        "traslados": 293.0,
        "equidad_carga": 2.211980131140532,
        "eficiencia_salas": 2.065514839815708,
        "fragilidad": 0.2463726551226551
      },
      "weighted_score": 1.3049568463829988,
      "evaluations": 137
    },
    {
      "index": 36,
      "strategy": "greedy",
      "objective_vector": [
        0.06571936056838366,
        0.22383252818035426,
        0.20617816091954022,
        0.04875401259632728,
        0.516378709953927,
        0.2463726551226551
      ],
      "raw_objectives": {
        "huecos_alumno": 0.39431616341030196,
        "preferencias_docente": 0.5,
        "traslados": 287.0,
        "equidad_carga": 2.211980131140532,
        "eficiencia_salas": 2.065514839815708,
        "fragilidad": 0.2463726551226551
      },
      "weighted_score": 1.3072354273411875,
      "evaluations": 136
    },
    {
      "index": 37,
      "strategy": "greedy",
      "objective_vector": [
        0.07130434782608695,
        0.22383252818035426,
        0.20977011494252873,
        0.04875401259632728,
        0.5160941015750563,
        0.24428932178932178
      ],
      "raw_objectives": {
        "huecos_alumno": 0.42782608695652175,
        "preferencias_docente": 0.5,
        "traslados": 292.0,
        "equidad_carga": 2.211980131140532,
        "eficiencia_salas": 2.0643764063002252,
        "fragilidad": 0.24428932178932178
      },
      "weighted_score": 1.3140444269096754,
      "evaluations": 114
    },
    {
      "index": 38,
      "strategy": "greedy",
      "objective_vector": [
        0.0803004043905257,
        0.22383252818035426,
        0.20617816091954022,
        0.04875401259632728,
        0.516378709953927,
        0.24518217893217892
      ],
      "raw_objectives": {
        "huecos_alumno": 0.48180242634315423,
        "preferencias_docente": 0.5,
        "traslados": 287.0,
        "equidad_carga": 2.211980131140532,
        "eficiencia_salas": 2.065514839815708,
        "fragilidad": 0.24518217893217892
      },
      "weighted_score": 1.3206259949728534,
      "evaluations": 129
    },
    {
      "index": 39,
      "strategy": "greedy",
      "objective_vector": [
        0.07768115942028986,
        0.2286634460547504,
        0.20977011494252873,
        0.04875401259632728,
        0.5098441015750562,
        0.2489520202020202
      ],
      "raw_objectives": {
        "huecos_alumno": 0.46608695652173915,
        "preferencias_docente": 2.0,
        "traslados": 292.0,
        "equidad_carga": 2.211980131140532,
        "eficiencia_salas": 2.039376406300225,
        "fragilidad": 0.2489520202020202
      },
      "weighted_score": 1.3236648547909726,
      "evaluations": 120
    },
    {
      "index": 40,
      "strategy": "lns_day",
      "objective_vector": [
        0.08393285371702637,
        0.23027375201288244,
        0.21839080459770116,
        0.05895871545176089,
        0.47817823850851815,
        0.2558928571428571
      ],
      "raw_objectives": {
        "huecos_alumno": 0.5035971223021583,
        "preferencias_docente": 2.5,
        "traslados": 304.0,
        "equidad_carga": 2.674969714117188,
        "eficiencia_salas": 1.9127129540340726,
        "fragilidad": 0.2558928571428571
      },
      "weighted_score": 1.325627221430746,
      "evaluations": 10
    },
    {
      "index": 41,
      "strategy": "lns_professor",
      "objective_vector": [
        0.08290304073436604,
        0.2318840579710145,
        0.22054597701149425,
        0.05895871545176089,
        0.47192823850851817,
        0.2608928571428571
      ],
      "raw_objectives": {
        "huecos_alumno": 0.4974182444061962,
        "preferencias_docente": 3.0,
        "traslados": 307.0,
        "equidad_carga": 2.674969714117188,
        "eficiencia_salas": 1.8877129540340727,
        "fragilidad": 0.2608928571428571
      },
      "weighted_score": 1.3271128868200108,
      "evaluations": 31
    }
  ],
  "best_meetings": [
    {
      "session_id": "G03-S2",
      "group_id": "G03",
      "course_id": "C03",
      "course_name": "Taller de Lectura y Redacción",
      "subject": "Taller de Lectura y Redacción",
      "group_label": "G03",
      "group_name": "G03",
      "turno": "M",
      "professor_id": "P09",
      "professor_name": "Teacher 09",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 0,
      "day_name": "Lun",
      "block": 0,
      "block_label": "B0",
      "time": "07:00-07:50",
      "start": "07:00",
      "end": "07:50",
      "duration": 1,
      "enrollment": 26,
      "strategy": "lns_day"
    },
    {
      "session_id": "G10-S3",
      "group_id": "G10",
      "course_id": "C10",
      "course_name": "Física II",
      "subject": "Física II",
      "group_label": "G10",
      "group_name": "G10",
      "turno": "M",
      "professor_id": "P06",
      "professor_name": "Teacher 06",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 0,
      "day_name": "Lun",
      "block": 0,
      "block_label": "B0",
      "time": "07:00-07:50",
      "start": "07:00",
      "end": "07:50",
      "duration": 1,
      "enrollment": 27,
      "strategy": "lns_day"
    },
    {
      "session_id": "G08-S2",
      "group_id": "G08",
      "course_id": "C08",
      "course_name": "Historia de México",
      "subject": "Historia de México",
      "group_label": "G08",
      "group_name": "G08",
      "turno": "M",
      "professor_id": "P10",
      "professor_name": "Teacher 10",
      "room_id": "L-103",
      "room_name": "Room L-103",
      "building": "L",
      "day": 0,
      "day_name": "Lun",
      "block": 0,
      "block_label": "B0",
      "time": "07:00-07:50",
      "start": "07:00",
      "end": "07:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G03-S3",
      "group_id": "G03",
      "course_id": "C03",
      "course_name": "Taller de Lectura y Redacción",
      "subject": "Taller de Lectura y Redacción",
      "group_label": "G03",
      "group_name": "G03",
      "turno": "M",
      "professor_id": "P09",
      "professor_name": "Teacher 09",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 0,
      "day_name": "Lun",
      "block": 1,
      "block_label": "B1",
      "time": "08:00-08:50",
      "start": "08:00",
      "end": "08:50",
      "duration": 1,
      "enrollment": 26,
      "strategy": "lns_day"
    },
    {
      "session_id": "G25-S1",
      "group_id": "G25",
      "course_id": "C13",
      "course_name": "Estadística Aplicada",
      "subject": "Estadística Aplicada",
      "group_label": "G25",
      "group_name": "G25",
      "turno": "M",
      "professor_id": "P01",
      "professor_name": "Teacher 01",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 0,
      "day_name": "Lun",
      "block": 1,
      "block_label": "B1",
      "time": "08:00-08:50",
      "start": "08:00",
      "end": "08:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G10-S2",
      "group_id": "G10",
      "course_id": "C10",
      "course_name": "Física II",
      "subject": "Física II",
      "group_label": "G10",
      "group_name": "G10",
      "turno": "M",
      "professor_id": "P06",
      "professor_name": "Teacher 06",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 0,
      "day_name": "Lun",
      "block": 2,
      "block_label": "B2",
      "time": "09:00-09:50",
      "start": "09:00",
      "end": "09:50",
      "duration": 1,
      "enrollment": 27,
      "strategy": "lns_day"
    },
    {
      "session_id": "G07-S1",
      "group_id": "G07",
      "course_id": "C07",
      "course_name": "Biología General",
      "subject": "Biología General",
      "group_label": "G07",
      "group_name": "G07",
      "turno": "M",
      "professor_id": "P07",
      "professor_name": "Teacher 07",
      "room_id": "L-101",
      "room_name": "Laboratorio de Química",
      "building": "L",
      "day": 0,
      "day_name": "Lun",
      "block": 2,
      "block_label": "B2",
      "time": "09:00-10:50",
      "start": "09:00",
      "end": "10:50",
      "duration": 2,
      "enrollment": 22,
      "strategy": "lns_day"
    },
    {
      "session_id": "G04-S2",
      "group_id": "G04",
      "course_id": "C04",
      "course_name": "Introducción a la Computación",
      "subject": "Introducción a la Computación",
      "group_label": "G04",
      "group_name": "G04",
      "turno": "M",
      "professor_id": "P12",
      "professor_name": "Teacher 12",
      "room_id": "A-104",
      "room_name": "Room A-104",
      "building": "A",
      "day": 0,
      "day_name": "Lun",
      "block": 3,
      "block_label": "B3",
      "time": "10:00-10:50",
      "start": "10:00",
      "end": "10:50",
      "duration": 1,
      "enrollment": 23,
      "strategy": "lns_day"
    },
    {
      "session_id": "G09-S3",
      "group_id": "G09",
      "course_id": "C09",
      "course_name": "Cálculo Diferencial",
      "subject": "Cálculo Diferencial",
      "group_label": "G09",
      "group_name": "G09",
      "turno": "M",
      "professor_id": "P03",
      "professor_name": "Teacher 03",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 0,
      "day_name": "Lun",
      "block": 3,
      "block_label": "B3",
      "time": "10:00-10:50",
      "start": "10:00",
      "end": "10:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G24-S2",
      "group_id": "G24",
      "course_id": "C12",
      "course_name": "Programación en Python",
      "subject": "Programación en Python",
      "group_label": "G24",
      "group_name": "G24",
      "turno": "V",
      "professor_id": "P12",
      "professor_name": "Teacher 12",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 0,
      "day_name": "Lun",
      "block": 5,
      "block_label": "B5",
      "time": "13:00-13:50",
      "start": "13:00",
      "end": "13:50",
      "duration": 1,
      "enrollment": 23,
      "strategy": "lns_day"
    },
    {
      "session_id": "G12-S2",
      "group_id": "G12",
      "course_id": "C01",
      "course_name": "Álgebra y Trigonometría",
      "subject": "Álgebra y Trigonometría",
      "group_label": "G12",
      "group_name": "G12",
      "turno": "V",
      "professor_id": "P01",
      "professor_name": "Teacher 01",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 0,
      "day_name": "Lun",
      "block": 6,
      "block_label": "B6",
      "time": "14:00-14:50",
      "start": "14:00",
      "end": "14:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G16-S2",
      "group_id": "G16",
      "course_id": "C05",
      "course_name": "Geometría Analítica",
      "subject": "Geometría Analítica",
      "group_label": "G16",
      "group_name": "G16",
      "turno": "V",
      "professor_id": "P02",
      "professor_name": "Teacher 02",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 0,
      "day_name": "Lun",
      "block": 6,
      "block_label": "B6",
      "time": "14:00-14:50",
      "start": "14:00",
      "end": "14:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G21-S2",
      "group_id": "G21",
      "course_id": "C10",
      "course_name": "Física II",
      "subject": "Física II",
      "group_label": "G21",
      "group_name": "G21",
      "turno": "V",
      "professor_id": "P06",
      "professor_name": "Teacher 06",
      "room_id": "B-204",
      "room_name": "Room B-204",
      "building": "B",
      "day": 0,
      "day_name": "Lun",
      "block": 6,
      "block_label": "B6",
      "time": "14:00-14:50",
      "start": "14:00",
      "end": "14:50",
      "duration": 1,
      "enrollment": 26,
      "strategy": "lns_day"
    },
    {
      "session_id": "G12-S3",
      "group_id": "G12",
      "course_id": "C01",
      "course_name": "Álgebra y Trigonometría",
      "subject": "Álgebra y Trigonometría",
      "group_label": "G12",
      "group_name": "G12",
      "turno": "V",
      "professor_id": "P01",
      "professor_name": "Teacher 01",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 0,
      "day_name": "Lun",
      "block": 7,
      "block_label": "B7",
      "time": "15:00-15:50",
      "start": "15:00",
      "end": "15:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G17-S1",
      "group_id": "G17",
      "course_id": "C06",
      "course_name": "Física I",
      "subject": "Física I",
      "group_label": "G17",
      "group_name": "G17",
      "turno": "V",
      "professor_id": "P05",
      "professor_name": "Teacher 05",
      "room_id": "B-204",
      "room_name": "Room B-204",
      "building": "B",
      "day": 0,
      "day_name": "Lun",
      "block": 7,
      "block_label": "B7",
      "time": "15:00-15:50",
      "start": "15:00",
      "end": "15:50",
      "duration": 1,
      "enrollment": 26,
      "strategy": "lns_day"
    },
    {
      "session_id": "G19-S3",
      "group_id": "G19",
      "course_id": "C08",
      "course_name": "Historia de México",
      "subject": "Historia de México",
      "group_label": "G19",
      "group_name": "G19",
      "turno": "V",
      "professor_id": "P10",
      "professor_name": "Teacher 10",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 0,
      "day_name": "Lun",
      "block": 8,
      "block_label": "B8",
      "time": "16:00-16:50",
      "start": "16:00",
      "end": "16:50",
      "duration": 1,
      "enrollment": 27,
      "strategy": "lns_day"
    },
    {
      "session_id": "G21-S3",
      "group_id": "G21",
      "course_id": "C10",
      "course_name": "Física II",
      "subject": "Física II",
      "group_label": "G21",
      "group_name": "G21",
      "turno": "V",
      "professor_id": "P06",
      "professor_name": "Teacher 06",
      "room_id": "B-204",
      "room_name": "Room B-204",
      "building": "B",
      "day": 0,
      "day_name": "Lun",
      "block": 8,
      "block_label": "B8",
      "time": "16:00-16:50",
      "start": "16:00",
      "end": "16:50",
      "duration": 1,
      "enrollment": 26,
      "strategy": "lns_day"
    },
    {
      "session_id": "G11-S2",
      "group_id": "G11",
      "course_id": "C11",
      "course_name": "Ética y Ciudadanía",
      "subject": "Ética y Ciudadanía",
      "group_label": "G11",
      "group_name": "G11",
      "turno": "M",
      "professor_id": "P11",
      "professor_name": "Teacher 11",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 1,
      "day_name": "Mar",
      "block": 0,
      "block_label": "B0",
      "time": "07:00-07:50",
      "start": "07:00",
      "end": "07:50",
      "duration": 1,
      "enrollment": 27,
      "strategy": "lns_day"
    },
    {
      "session_id": "G02-S1",
      "group_id": "G02",
      "course_id": "C02",
      "course_name": "Química I",
      "subject": "Química I",
      "group_label": "G02",
      "group_name": "G02",
      "turno": "M",
      "professor_id": "P04",
      "professor_name": "Teacher 04",
      "room_id": "L-101",
      "room_name": "Laboratorio de Química",
      "building": "L",
      "day": 1,
      "day_name": "Mar",
      "block": 0,
      "block_label": "B0",
      "time": "07:00-08:50",
      "start": "07:00",
      "end": "08:50",
      "duration": 2,
      "enrollment": 23,
      "strategy": "lns_day"
    },
    {
      "session_id": "G23-S1",
      "group_id": "G23",
      "course_id": "C12",
      "course_name": "Programación en Python",
      "subject": "Programación en Python",
      "group_label": "G23",
      "group_name": "G23",
      "turno": "M",
      "professor_id": "P14",
      "professor_name": "Teacher 14",
      "room_id": "L-102",
      "room_name": "Laboratorio de Cómputo",
      "building": "L",
      "day": 1,
      "day_name": "Mar",
      "block": 1,
      "block_label": "B1",
      "time": "08:00-09:50",
      "start": "08:00",
      "end": "09:50",
      "duration": 2,
      "enrollment": 23,
      "strategy": "lns_day"
    },
    {
      "session_id": "G01-S2",
      "group_id": "G01",
      "course_id": "C01",
      "course_name": "Álgebra y Trigonometría",
      "subject": "Álgebra y Trigonometría",
      "group_label": "G01",
      "group_name": "G01",
      "turno": "M",
      "professor_id": "P01",
      "professor_name": "Teacher 01",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 1,
      "day_name": "Mar",
      "block": 3,
      "block_label": "B3",
      "time": "10:00-10:50",
      "start": "10:00",
      "end": "10:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G26-S2",
      "group_id": "G26",
      "course_id": "C15",
      "course_name": "Inglés para Ciencias",
      "subject": "Inglés para Ciencias",
      "group_label": "G26",
      "group_name": "G26",
      "turno": "V",
      "professor_id": "P09",
      "professor_name": "Teacher 09",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 1,
      "day_name": "Mar",
      "block": 5,
      "block_label": "B5",
      "time": "13:00-13:50",
      "start": "13:00",
      "end": "13:50",
      "duration": 1,
      "enrollment": 23,
      "strategy": "lns_day"
    },
    {
      "session_id": "G15-S1",
      "group_id": "G15",
      "course_id": "C04",
      "course_name": "Introducción a la Computación",
      "subject": "Introducción a la Computación",
      "group_label": "G15",
      "group_name": "G15",
      "turno": "V",
      "professor_id": "P13",
      "professor_name": "Teacher 13",
      "room_id": "L-102",
      "room_name": "Laboratorio de Cómputo",
      "building": "L",
      "day": 1,
      "day_name": "Mar",
      "block": 5,
      "block_label": "B5",
      "time": "13:00-14:50",
      "start": "13:00",
      "end": "14:50",
      "duration": 2,
      "enrollment": 22,
      "strategy": "lns_day"
    },
    {
      "session_id": "G20-S2",
      "group_id": "G20",
      "course_id": "C09",
      "course_name": "Cálculo Diferencial",
      "subject": "Cálculo Diferencial",
      "group_label": "G20",
      "group_name": "G20",
      "turno": "V",
      "professor_id": "P03",
      "professor_name": "Teacher 03",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 1,
      "day_name": "Mar",
      "block": 6,
      "block_label": "B6",
      "time": "14:00-14:50",
      "start": "14:00",
      "end": "14:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G19-S2",
      "group_id": "G19",
      "course_id": "C08",
      "course_name": "Historia de México",
      "subject": "Historia de México",
      "group_label": "G19",
      "group_name": "G19",
      "turno": "V",
      "professor_id": "P10",
      "professor_name": "Teacher 10",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 1,
      "day_name": "Mar",
      "block": 6,
      "block_label": "B6",
      "time": "14:00-14:50",
      "start": "14:00",
      "end": "14:50",
      "duration": 1,
      "enrollment": 27,
      "strategy": "lns_day"
    },
    {
      "session_id": "G20-S3",
      "group_id": "G20",
      "course_id": "C09",
      "course_name": "Cálculo Diferencial",
      "subject": "Cálculo Diferencial",
      "group_label": "G20",
      "group_name": "G20",
      "turno": "V",
      "professor_id": "P03",
      "professor_name": "Teacher 03",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 1,
      "day_name": "Mar",
      "block": 7,
      "block_label": "B7",
      "time": "15:00-15:50",
      "start": "15:00",
      "end": "15:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G16-S1",
      "group_id": "G16",
      "course_id": "C05",
      "course_name": "Geometría Analítica",
      "subject": "Geometría Analítica",
      "group_label": "G16",
      "group_name": "G16",
      "turno": "V",
      "professor_id": "P02",
      "professor_name": "Teacher 02",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 1,
      "day_name": "Mar",
      "block": 7,
      "block_label": "B7",
      "time": "15:00-15:50",
      "start": "15:00",
      "end": "15:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G14-S1",
      "group_id": "G14",
      "course_id": "C03",
      "course_name": "Taller de Lectura y Redacción",
      "subject": "Taller de Lectura y Redacción",
      "group_label": "G14",
      "group_name": "G14",
      "turno": "V",
      "professor_id": "P09",
      "professor_name": "Teacher 09",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 1,
      "day_name": "Mar",
      "block": 8,
      "block_label": "B8",
      "time": "16:00-16:50",
      "start": "16:00",
      "end": "16:50",
      "duration": 1,
      "enrollment": 26,
      "strategy": "lns_day"
    },
    {
      "session_id": "G17-S2",
      "group_id": "G17",
      "course_id": "C06",
      "course_name": "Física I",
      "subject": "Física I",
      "group_label": "G17",
      "group_name": "G17",
      "turno": "V",
      "professor_id": "P05",
      "professor_name": "Teacher 05",
      "room_id": "B-203",
      "room_name": "Room B-203",
      "building": "B",
      "day": 1,
      "day_name": "Mar",
      "block": 8,
      "block_label": "B8",
      "time": "16:00-16:50",
      "start": "16:00",
      "end": "16:50",
      "duration": 1,
      "enrollment": 26,
      "strategy": "lns_day"
    },
    {
      "session_id": "G21-S1",
      "group_id": "G21",
      "course_id": "C10",
      "course_name": "Física II",
      "subject": "Física II",
      "group_label": "G21",
      "group_name": "G21",
      "turno": "V",
      "professor_id": "P06",
      "professor_name": "Teacher 06",
      "room_id": "B-204",
      "room_name": "Room B-204",
      "building": "B",
      "day": 1,
      "day_name": "Mar",
      "block": 8,
      "block_label": "B8",
      "time": "16:00-16:50",
      "start": "16:00",
      "end": "16:50",
      "duration": 1,
      "enrollment": 26,
      "strategy": "lns_day"
    },
    {
      "session_id": "G07-S2",
      "group_id": "G07",
      "course_id": "C07",
      "course_name": "Biología General",
      "subject": "Biología General",
      "group_label": "G07",
      "group_name": "G07",
      "turno": "M",
      "professor_id": "P07",
      "professor_name": "Teacher 07",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 2,
      "day_name": "Mié",
      "block": 0,
      "block_label": "B0",
      "time": "07:00-07:50",
      "start": "07:00",
      "end": "07:50",
      "duration": 1,
      "enrollment": 22,
      "strategy": "lns_day"
    },
    {
      "session_id": "G09-S1",
      "group_id": "G09",
      "course_id": "C09",
      "course_name": "Cálculo Diferencial",
      "subject": "Cálculo Diferencial",
      "group_label": "G09",
      "group_name": "G09",
      "turno": "M",
      "professor_id": "P03",
      "professor_name": "Teacher 03",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 2,
      "day_name": "Mié",
      "block": 0,
      "block_label": "B0",
      "time": "07:00-07:50",
      "start": "07:00",
      "end": "07:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G08-S1",
      "group_id": "G08",
      "course_id": "C08",
      "course_name": "Historia de México",
      "subject": "Historia de México",
      "group_label": "G08",
      "group_name": "G08",
      "turno": "M",
      "professor_id": "P10",
      "professor_name": "Teacher 10",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 2,
      "day_name": "Mié",
      "block": 1,
      "block_label": "B1",
      "time": "08:00-08:50",
      "start": "08:00",
      "end": "08:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G10-S1",
      "group_id": "G10",
      "course_id": "C10",
      "course_name": "Física II",
      "subject": "Física II",
      "group_label": "G10",
      "group_name": "G10",
      "turno": "M",
      "professor_id": "P06",
      "professor_name": "Teacher 06",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 2,
      "day_name": "Mié",
      "block": 1,
      "block_label": "B1",
      "time": "08:00-08:50",
      "start": "08:00",
      "end": "08:50",
      "duration": 1,
      "enrollment": 27,
      "strategy": "lns_day"
    },
    {
      "session_id": "G03-S1",
      "group_id": "G03",
      "course_id": "C03",
      "course_name": "Taller de Lectura y Redacción",
      "subject": "Taller de Lectura y Redacción",
      "group_label": "G03",
      "group_name": "G03",
      "turno": "M",
      "professor_id": "P09",
      "professor_name": "Teacher 09",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 2,
      "day_name": "Mié",
      "block": 2,
      "block_label": "B2",
      "time": "09:00-09:50",
      "start": "09:00",
      "end": "09:50",
      "duration": 1,
      "enrollment": 26,
      "strategy": "lns_day"
    },
    {
      "session_id": "G25-S2",
      "group_id": "G25",
      "course_id": "C13",
      "course_name": "Estadística Aplicada",
      "subject": "Estadística Aplicada",
      "group_label": "G25",
      "group_name": "G25",
      "turno": "M",
      "professor_id": "P01",
      "professor_name": "Teacher 01",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 2,
      "day_name": "Mié",
      "block": 2,
      "block_label": "B2",
      "time": "09:00-09:50",
      "start": "09:00",
      "end": "09:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G22-S1",
      "group_id": "G22",
      "course_id": "C11",
      "course_name": "Ética y Ciudadanía",
      "subject": "Ética y Ciudadanía",
      "group_label": "G22",
      "group_name": "G22",
      "turno": "V",
      "professor_id": "P11",
      "professor_name": "Teacher 11",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 2,
      "day_name": "Mié",
      "block": 5,
      "block_label": "B5",
      "time": "13:00-13:50",
      "start": "13:00",
      "end": "13:50",
      "duration": 1,
      "enrollment": 26,
      "strategy": "lns_day"
    },
    {
      "session_id": "G18-S1",
      "group_id": "G18",
      "course_id": "C07",
      "course_name": "Biología General",
      "subject": "Biología General",
      "group_label": "G18",
      "group_name": "G18",
      "turno": "V",
      "professor_id": "P08",
      "professor_name": "Teacher 08",
      "room_id": "L-101",
      "room_name": "Laboratorio de Química",
      "building": "L",
      "day": 2,
      "day_name": "Mié",
      "block": 5,
      "block_label": "B5",
      "time": "13:00-14:50",
      "start": "13:00",
      "end": "14:50",
      "duration": 2,
      "enrollment": 22,
      "strategy": "lns_day"
    },
    {
      "session_id": "G13-S1",
      "group_id": "G13",
      "course_id": "C02",
      "course_name": "Química I",
      "subject": "Química I",
      "group_label": "G13",
      "group_name": "G13",
      "turno": "V",
      "professor_id": "P04",
      "professor_name": "Teacher 04",
      "room_id": "L-101",
      "room_name": "Laboratorio de Química",
      "building": "L",
      "day": 2,
      "day_name": "Mié",
      "block": 7,
      "block_label": "B7",
      "time": "15:00-16:50",
      "start": "15:00",
      "end": "16:50",
      "duration": 2,
      "enrollment": 23,
      "strategy": "lns_day"
    },
    {
      "session_id": "G24-S1",
      "group_id": "G24",
      "course_id": "C12",
      "course_name": "Programación en Python",
      "subject": "Programación en Python",
      "group_label": "G24",
      "group_name": "G24",
      "turno": "V",
      "professor_id": "P12",
      "professor_name": "Teacher 12",
      "room_id": "L-102",
      "room_name": "Laboratorio de Cómputo",
      "building": "L",
      "day": 2,
      "day_name": "Mié",
      "block": 7,
      "block_label": "B7",
      "time": "15:00-16:50",
      "start": "15:00",
      "end": "16:50",
      "duration": 2,
      "enrollment": 23,
      "strategy": "lns_day"
    },
    {
      "session_id": "G09-S2",
      "group_id": "G09",
      "course_id": "C09",
      "course_name": "Cálculo Diferencial",
      "subject": "Cálculo Diferencial",
      "group_label": "G09",
      "group_name": "G09",
      "turno": "M",
      "professor_id": "P03",
      "professor_name": "Teacher 03",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 3,
      "day_name": "Jue",
      "block": 0,
      "block_label": "B0",
      "time": "07:00-07:50",
      "start": "07:00",
      "end": "07:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G05-S1",
      "group_id": "G05",
      "course_id": "C05",
      "course_name": "Geometría Analítica",
      "subject": "Geometría Analítica",
      "group_label": "G05",
      "group_name": "G05",
      "turno": "M",
      "professor_id": "P02",
      "professor_name": "Teacher 02",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 3,
      "day_name": "Jue",
      "block": 0,
      "block_label": "B0",
      "time": "07:00-07:50",
      "start": "07:00",
      "end": "07:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G01-S3",
      "group_id": "G01",
      "course_id": "C01",
      "course_name": "Álgebra y Trigonometría",
      "subject": "Álgebra y Trigonometría",
      "group_label": "G01",
      "group_name": "G01",
      "turno": "M",
      "professor_id": "P01",
      "professor_name": "Teacher 01",
      "room_id": "L-103",
      "room_name": "Room L-103",
      "building": "L",
      "day": 3,
      "day_name": "Jue",
      "block": 0,
      "block_label": "B0",
      "time": "07:00-07:50",
      "start": "07:00",
      "end": "07:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G11-S1",
      "group_id": "G11",
      "course_id": "C11",
      "course_name": "Ética y Ciudadanía",
      "subject": "Ética y Ciudadanía",
      "group_label": "G11",
      "group_name": "G11",
      "turno": "M",
      "professor_id": "P11",
      "professor_name": "Teacher 11",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 3,
      "day_name": "Jue",
      "block": 1,
      "block_label": "B1",
      "time": "08:00-08:50",
      "start": "08:00",
      "end": "08:50",
      "duration": 1,
      "enrollment": 27,
      "strategy": "lns_day"
    },
    {
      "session_id": "G04-S1",
      "group_id": "G04",
      "course_id": "C04",
      "course_name": "Introducción a la Computación",
      "subject": "Introducción a la Computación",
      "group_label": "G04",
      "group_name": "G04",
      "turno": "M",
      "professor_id": "P12",
      "professor_name": "Teacher 12",
      "room_id": "L-102",
      "room_name": "Laboratorio de Cómputo",
      "building": "L",
      "day": 3,
      "day_name": "Jue",
      "block": 1,
      "block_label": "B1",
      "time": "08:00-09:50",
      "start": "08:00",
      "end": "09:50",
      "duration": 2,
      "enrollment": 23,
      "strategy": "lns_day"
    },
    {
      "session_id": "G05-S2",
      "group_id": "G05",
      "course_id": "C05",
      "course_name": "Geometría Analítica",
      "subject": "Geometría Analítica",
      "group_label": "G05",
      "group_name": "G05",
      "turno": "M",
      "professor_id": "P02",
      "professor_name": "Teacher 02",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 3,
      "day_name": "Jue",
      "block": 2,
      "block_label": "B2",
      "time": "09:00-09:50",
      "start": "09:00",
      "end": "09:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G23-S2",
      "group_id": "G23",
      "course_id": "C12",
      "course_name": "Programación en Python",
      "subject": "Programación en Python",
      "group_label": "G23",
      "group_name": "G23",
      "turno": "M",
      "professor_id": "P14",
      "professor_name": "Teacher 14",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 3,
      "day_name": "Jue",
      "block": 3,
      "block_label": "B3",
      "time": "10:00-10:50",
      "start": "10:00",
      "end": "10:50",
      "duration": 1,
      "enrollment": 23,
      "strategy": "lns_day"
    },
    {
      "session_id": "G01-S1",
      "group_id": "G01",
      "course_id": "C01",
      "course_name": "Álgebra y Trigonometría",
      "subject": "Álgebra y Trigonometría",
      "group_label": "G01",
      "group_name": "G01",
      "turno": "M",
      "professor_id": "P01",
      "professor_name": "Teacher 01",
      "room_id": "L-103",
      "room_name": "Room L-103",
      "building": "L",
      "day": 3,
      "day_name": "Jue",
      "block": 3,
      "block_label": "B3",
      "time": "10:00-10:50",
      "start": "10:00",
      "end": "10:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G20-S1",
      "group_id": "G20",
      "course_id": "C09",
      "course_name": "Cálculo Diferencial",
      "subject": "Cálculo Diferencial",
      "group_label": "G20",
      "group_name": "G20",
      "turno": "V",
      "professor_id": "P03",
      "professor_name": "Teacher 03",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 3,
      "day_name": "Jue",
      "block": 6,
      "block_label": "B6",
      "time": "14:00-14:50",
      "start": "14:00",
      "end": "14:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G15-S2",
      "group_id": "G15",
      "course_id": "C04",
      "course_name": "Introducción a la Computación",
      "subject": "Introducción a la Computación",
      "group_label": "G15",
      "group_name": "G15",
      "turno": "V",
      "professor_id": "P13",
      "professor_name": "Teacher 13",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 3,
      "day_name": "Jue",
      "block": 6,
      "block_label": "B6",
      "time": "14:00-14:50",
      "start": "14:00",
      "end": "14:50",
      "duration": 1,
      "enrollment": 22,
      "strategy": "lns_day"
    },
    {
      "session_id": "G22-S2",
      "group_id": "G22",
      "course_id": "C11",
      "course_name": "Ética y Ciudadanía",
      "subject": "Ética y Ciudadanía",
      "group_label": "G22",
      "group_name": "G22",
      "turno": "V",
      "professor_id": "P11",
      "professor_name": "Teacher 11",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 3,
      "day_name": "Jue",
      "block": 7,
      "block_label": "B7",
      "time": "15:00-15:50",
      "start": "15:00",
      "end": "15:50",
      "duration": 1,
      "enrollment": 26,
      "strategy": "lns_day"
    },
    {
      "session_id": "G12-S1",
      "group_id": "G12",
      "course_id": "C01",
      "course_name": "Álgebra y Trigonometría",
      "subject": "Álgebra y Trigonometría",
      "group_label": "G12",
      "group_name": "G12",
      "turno": "V",
      "professor_id": "P01",
      "professor_name": "Teacher 01",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 3,
      "day_name": "Jue",
      "block": 7,
      "block_label": "B7",
      "time": "15:00-15:50",
      "start": "15:00",
      "end": "15:50",
      "duration": 1,
      "enrollment": 25,
      "strategy": "lns_day"
    },
    {
      "session_id": "G18-S2",
      "group_id": "G18",
      "course_id": "C07",
      "course_name": "Biología General",
      "subject": "Biología General",
      "group_label": "G18",
      "group_name": "G18",
      "turno": "V",
      "professor_id": "P08",
      "professor_name": "Teacher 08",
      "room_id": "B-204",
      "room_name": "Room B-204",
      "building": "B",
      "day": 3,
      "day_name": "Jue",
      "block": 7,
      "block_label": "B7",
      "time": "15:00-15:50",
      "start": "15:00",
      "end": "15:50",
      "duration": 1,
      "enrollment": 22,
      "strategy": "lns_day"
    },
    {
      "session_id": "G19-S1",
      "group_id": "G19",
      "course_id": "C08",
      "course_name": "Historia de México",
      "subject": "Historia de México",
      "group_label": "G19",
      "group_name": "G19",
      "turno": "V",
      "professor_id": "P10",
      "professor_name": "Teacher 10",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 3,
      "day_name": "Jue",
      "block": 8,
      "block_label": "B8",
      "time": "16:00-16:50",
      "start": "16:00",
      "end": "16:50",
      "duration": 1,
      "enrollment": 27,
      "strategy": "lns_day"
    },
    {
      "session_id": "G06-S1",
      "group_id": "G06",
      "course_id": "C06",
      "course_name": "Física I",
      "subject": "Física I",
      "group_label": "G06",
      "group_name": "G06",
      "turno": "M",
      "professor_id": "P05",
      "professor_name": "Teacher 05",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 4,
      "day_name": "Vie",
      "block": 0,
      "block_label": "B0",
      "time": "07:00-07:50",
      "start": "07:00",
      "end": "07:50",
      "duration": 1,
      "enrollment": 27,
      "strategy": "lns_day"
    },
    {
      "session_id": "G11-S3",
      "group_id": "G11",
      "course_id": "C11",
      "course_name": "Ética y Ciudadanía",
      "subject": "Ética y Ciudadanía",
      "group_label": "G11",
      "group_name": "G11",
      "turno": "M",
      "professor_id": "P11",
      "professor_name": "Teacher 11",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 4,
      "day_name": "Vie",
      "block": 1,
      "block_label": "B1",
      "time": "08:00-08:50",
      "start": "08:00",
      "end": "08:50",
      "duration": 1,
      "enrollment": 27,
      "strategy": "lns_day"
    },
    {
      "session_id": "G06-S2",
      "group_id": "G06",
      "course_id": "C06",
      "course_name": "Física I",
      "subject": "Física I",
      "group_label": "G06",
      "group_name": "G06",
      "turno": "M",
      "professor_id": "P05",
      "professor_name": "Teacher 05",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 4,
      "day_name": "Vie",
      "block": 1,
      "block_label": "B1",
      "time": "08:00-08:50",
      "start": "08:00",
      "end": "08:50",
      "duration": 1,
      "enrollment": 27,
      "strategy": "lns_day"
    },
    {
      "session_id": "G02-S2",
      "group_id": "G02",
      "course_id": "C02",
      "course_name": "Química I",
      "subject": "Química I",
      "group_label": "G02",
      "group_name": "G02",
      "turno": "M",
      "professor_id": "P04",
      "professor_name": "Teacher 04",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 4,
      "day_name": "Vie",
      "block": 3,
      "block_label": "B3",
      "time": "10:00-10:50",
      "start": "10:00",
      "end": "10:50",
      "duration": 1,
      "enrollment": 23,
      "strategy": "lns_day"
    },
    {
      "session_id": "G14-S2",
      "group_id": "G14",
      "course_id": "C03",
      "course_name": "Taller de Lectura y Redacción",
      "subject": "Taller de Lectura y Redacción",
      "group_label": "G14",
      "group_name": "G14",
      "turno": "V",
      "professor_id": "P09",
      "professor_name": "Teacher 09",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 4,
      "day_name": "Vie",
      "block": 5,
      "block_label": "B5",
      "time": "13:00-13:50",
      "start": "13:00",
      "end": "13:50",
      "duration": 1,
      "enrollment": 26,
      "strategy": "lns_day"
    },
    {
      "session_id": "G26-S1",
      "group_id": "G26",
      "course_id": "C15",
      "course_name": "Inglés para Ciencias",
      "subject": "Inglés para Ciencias",
      "group_label": "G26",
      "group_name": "G26",
      "turno": "V",
      "professor_id": "P09",
      "professor_name": "Teacher 09",
      "room_id": "A-103",
      "room_name": "Room A-103",
      "building": "A",
      "day": 4,
      "day_name": "Vie",
      "block": 8,
      "block_label": "B8",
      "time": "16:00-16:50",
      "start": "16:00",
      "end": "16:50",
      "duration": 1,
      "enrollment": 23,
      "strategy": "lns_day"
    },
    {
      "session_id": "G13-S2",
      "group_id": "G13",
      "course_id": "C02",
      "course_name": "Química I",
      "subject": "Química I",
      "group_label": "G13",
      "group_name": "G13",
      "turno": "V",
      "professor_id": "P04",
      "professor_name": "Teacher 04",
      "room_id": "B-202",
      "room_name": "Room B-202",
      "building": "B",
      "day": 4,
      "day_name": "Vie",
      "block": 8,
      "block_label": "B8",
      "time": "16:00-16:50",
      "start": "16:00",
      "end": "16:50",
      "duration": 1,
      "enrollment": 23,
      "strategy": "lns_day"
    }
  ],
  "baseline": {
    "valid": false,
    "total_violations": 485,
    "counts": {
      "H01": "Each catalog session is assigned exactly once with valid day, block, duration, and references.",
      "H02": "No room has two simultaneous sessions on the same day (including 2-block sessions).",
      "H03": "No teacher teaches two simultaneous sessions on the same day (including 2-block sessions).",
      "H04": "No group has two simultaneous sessions on the same day (including 2-block sessions).",
      "H05": "Room capacity is >= expected group enrollment (forecast or group.enrollment).",
      "H06": "Required course equipment is present in the assigned room.",
      "H07": "A needs_lab session uses a lab room with required lab equipment and 2 contiguous blocks; non-lab courses do not use lab rooms.",
      "H08": "No teacher session falls in unavailable blocks.",
      "H09": "Teacher load does not exceed max_blocks_day or max_blocks_week.",
      "H10": "No session is scheduled during an applicable SchoolEvent (all, group shift, or group_ids).",
      "H11": "Each session uses only blocks in TURNS[group.shift] and never block 4.",
      "H12": "Shift buffer: a room cannot chain an M session ending at block 3 with a V session starting at block 5.",
      "H13": "A teacher does not change buildings between consecutive blocks on the same day.",
      "H14": "No student appears in two simultaneous sessions derived from group.student_ids.",
      "H15": "No student exceeds 6 class blocks in the same day.",
      "H16": "If a student needs_accessible, all their sessions are in accessible rooms.",
      "H17": "At least 1 free room cushion per building and compatible teaching block.",
      "H18": "A 2-block session does not cross block 4 and does not change shift.",
      "H19": "Every group in semester > 1 has its track courses (Course.prerequisites) in the catalog.",
      "H20": "No group is taught in a shift different from its students' shift.",
      "H21": "Expected enrollment meets min_enrollment to keep the group open.",
      "H22": "Teacher exists in catalog and does not make 2+ building changes in a day.",
      "H23": "Room shift is compatible with the group shift.",
      "H24": "No group has more than 3 sessions on the same day.",
      "H25": "3rd-semester groups have at least one day with no class.",
      "H26": "Block 4 (meal/cleaning break) remains free of classes.",
      "H27": "No room exceeds 6 occupied teaching blocks in the same day.",
      "H28": "Every teacher has at least one day with no class in the week.",
      "H29": "1st-semester students do not change buildings in consecutive blocks on the same day.",
      "H30": "No lab room delivers more than 2 lab sessions on the same day."
    },
    "hard_checked": 30,
    "raw_objectives": {
      "huecos_alumno": 0.04945054945054945,
      "preferencias_docente": 33.5,
      "traslados": 462.0,
      "equidad_carga": 4.6779112760727894,
      "eficiencia_salas": 2.0015455909139614,
      "fragilidad": 0.4627933177933178
    },
    "objective_vector": [
      0.008241758241758242,
      0.33011272141706927,
      0.33189655172413796,
      0.10310533176469323,
      0.5003863977284904,
      0.4627933177933178
    ],
    "weighted_score": 0.2894226797782445
  },
  "best": {
    "valid": true,
    "total_violations": 0,
    "counts": {
      "H01": "Each catalog session is assigned exactly once with valid day, block, duration, and references.",
      "H02": "No room has two simultaneous sessions on the same day (including 2-block sessions).",
      "H03": "No teacher teaches two simultaneous sessions on the same day (including 2-block sessions).",
      "H04": "No group has two simultaneous sessions on the same day (including 2-block sessions).",
      "H05": "Room capacity is >= expected group enrollment (forecast or group.enrollment).",
      "H06": "Required course equipment is present in the assigned room.",
      "H07": "A needs_lab session uses a lab room with required lab equipment and 2 contiguous blocks; non-lab courses do not use lab rooms.",
      "H08": "No teacher session falls in unavailable blocks.",
      "H09": "Teacher load does not exceed max_blocks_day or max_blocks_week.",
      "H10": "No session is scheduled during an applicable SchoolEvent (all, group shift, or group_ids).",
      "H11": "Each session uses only blocks in TURNS[group.shift] and never block 4.",
      "H12": "Shift buffer: a room cannot chain an M session ending at block 3 with a V session starting at block 5.",
      "H13": "A teacher does not change buildings between consecutive blocks on the same day.",
      "H14": "No student appears in two simultaneous sessions derived from group.student_ids.",
      "H15": "No student exceeds 6 class blocks in the same day.",
      "H16": "If a student needs_accessible, all their sessions are in accessible rooms.",
      "H17": "At least 1 free room cushion per building and compatible teaching block.",
      "H18": "A 2-block session does not cross block 4 and does not change shift.",
      "H19": "Every group in semester > 1 has its track courses (Course.prerequisites) in the catalog.",
      "H20": "No group is taught in a shift different from its students' shift.",
      "H21": "Expected enrollment meets min_enrollment to keep the group open.",
      "H22": "Teacher exists in catalog and does not make 2+ building changes in a day.",
      "H23": "Room shift is compatible with the group shift.",
      "H24": "No group has more than 3 sessions on the same day.",
      "H25": "3rd-semester groups have at least one day with no class.",
      "H26": "Block 4 (meal/cleaning break) remains free of classes.",
      "H27": "No room exceeds 6 occupied teaching blocks in the same day.",
      "H28": "Every teacher has at least one day with no class in the week.",
      "H29": "1st-semester students do not change buildings in consecutive blocks on the same day.",
      "H30": "No lab room delivers more than 2 lab sessions on the same day."
    },
    "hard_checked": 30,
    "raw_objectives": {
      "huecos_alumno": 0.3989547038327526,
      "preferencias_docente": 2.5,
      "traslados": 142.0,
      "equidad_carga": 2.674969714117188,
      "eficiencia_salas": 1.9161282545805207,
      "fragilidad": 0.2665873015873016
    },
    "objective_vector": [
      0.0664924506387921,
      0.23027375201288244,
      0.10201149425287356,
      0.05895871545176089,
      0.4790320636451302,
      0.2665873015873016
    ],
    "weighted_score": 0.20055929626479013
  },
  "baseline_report": {
    "valid": false,
    "total_violations": 485,
    "counts": {
      "H01": "Each catalog session is assigned exactly once with valid day, block, duration, and references.",
      "H02": "No room has two simultaneous sessions on the same day (including 2-block sessions).",
      "H03": "No teacher teaches two simultaneous sessions on the same day (including 2-block sessions).",
      "H04": "No group has two simultaneous sessions on the same day (including 2-block sessions).",
      "H05": "Room capacity is >= expected group enrollment (forecast or group.enrollment).",
      "H06": "Required course equipment is present in the assigned room.",
      "H07": "A needs_lab session uses a lab room with required lab equipment and 2 contiguous blocks; non-lab courses do not use lab rooms.",
      "H08": "No teacher session falls in unavailable blocks.",
      "H09": "Teacher load does not exceed max_blocks_day or max_blocks_week.",
      "H10": "No session is scheduled during an applicable SchoolEvent (all, group shift, or group_ids).",
      "H11": "Each session uses only blocks in TURNS[group.shift] and never block 4.",
      "H12": "Shift buffer: a room cannot chain an M session ending at block 3 with a V session starting at block 5.",
      "H13": "A teacher does not change buildings between consecutive blocks on the same day.",
      "H14": "No student appears in two simultaneous sessions derived from group.student_ids.",
      "H15": "No student exceeds 6 class blocks in the same day.",
      "H16": "If a student needs_accessible, all their sessions are in accessible rooms.",
      "H17": "At least 1 free room cushion per building and compatible teaching block.",
      "H18": "A 2-block session does not cross block 4 and does not change shift.",
      "H19": "Every group in semester > 1 has its track courses (Course.prerequisites) in the catalog.",
      "H20": "No group is taught in a shift different from its students' shift.",
      "H21": "Expected enrollment meets min_enrollment to keep the group open.",
      "H22": "Teacher exists in catalog and does not make 2+ building changes in a day.",
      "H23": "Room shift is compatible with the group shift.",
      "H24": "No group has more than 3 sessions on the same day.",
      "H25": "3rd-semester groups have at least one day with no class.",
      "H26": "Block 4 (meal/cleaning break) remains free of classes.",
      "H27": "No room exceeds 6 occupied teaching blocks in the same day.",
      "H28": "Every teacher has at least one day with no class in the week.",
      "H29": "1st-semester students do not change buildings in consecutive blocks on the same day.",
      "H30": "No lab room delivers more than 2 lab sessions on the same day."
    },
    "hard_checked": 30,
    "raw_objectives": {
      "huecos_alumno": 0.04945054945054945,
      "preferencias_docente": 33.5,
      "traslados": 462.0,
      "equidad_carga": 4.6779112760727894,
      "eficiencia_salas": 2.0015455909139614,
      "fragilidad": 0.4627933177933178
    },
    "objective_vector": [
      0.008241758241758242,
      0.33011272141706927,
      0.33189655172413796,
      0.10310533176469323,
      0.5003863977284904,
      0.4627933177933178
    ],
    "weighted_score": 0.2894226797782445,
    "violations": [
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P01' day 0 blocks [0].",
        "session_ids": [
          "G01-S1",
          "G01-S2"
        ],
        "evidence": {
          "professor_id": "P01",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P01' day 0 blocks [0].",
        "session_ids": [
          "G01-S1",
          "G01-S3"
        ],
        "evidence": {
          "professor_id": "P01",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P01' day 0 blocks [0].",
        "session_ids": [
          "G01-S2",
          "G01-S3"
        ],
        "evidence": {
          "professor_id": "P01",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P01' day 0 blocks [5].",
        "session_ids": [
          "G12-S1",
          "G12-S2"
        ],
        "evidence": {
          "professor_id": "P01",
          "day": 0,
          "overlap": [
            5
          ],
          "blocks": [
            [
              5
            ],
            [
              5
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P01' day 0 blocks [5].",
        "session_ids": [
          "G12-S1",
          "G12-S3"
        ],
        "evidence": {
          "professor_id": "P01",
          "day": 0,
          "overlap": [
            5
          ],
          "blocks": [
            [
              5
            ],
            [
              5
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P01' day 0 blocks [5].",
        "session_ids": [
          "G12-S2",
          "G12-S3"
        ],
        "evidence": {
          "professor_id": "P01",
          "day": 0,
          "overlap": [
            5
          ],
          "blocks": [
            [
              5
            ],
            [
              5
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P01' day 0 blocks [3].",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "professor_id": "P01",
          "day": 0,
          "overlap": [
            3
          ],
          "blocks": [
            [
              3
            ],
            [
              3
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P04' day 0 blocks [0].",
        "session_ids": [
          "G02-S1",
          "G02-S2"
        ],
        "evidence": {
          "professor_id": "P04",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0,
              1
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P04' day 0 blocks [5].",
        "session_ids": [
          "G13-S1",
          "G13-S2"
        ],
        "evidence": {
          "professor_id": "P04",
          "day": 0,
          "overlap": [
            5
          ],
          "blocks": [
            [
              5,
              6
            ],
            [
              5
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P09' day 0 blocks [0].",
        "session_ids": [
          "G03-S1",
          "G03-S2"
        ],
        "evidence": {
          "professor_id": "P09",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P09' day 0 blocks [0].",
        "session_ids": [
          "G03-S1",
          "G03-S3"
        ],
        "evidence": {
          "professor_id": "P09",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P09' day 0 blocks [0].",
        "session_ids": [
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "professor_id": "P09",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P09' day 0 blocks [5].",
        "session_ids": [
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "professor_id": "P09",
          "day": 0,
          "overlap": [
            5
          ],
          "blocks": [
            [
              5
            ],
            [
              5
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P09' day 0 blocks [8].",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "professor_id": "P09",
          "day": 0,
          "overlap": [
            8
          ],
          "blocks": [
            [
              8
            ],
            [
              8
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P12' day 0 blocks [0].",
        "session_ids": [
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "professor_id": "P12",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0,
              1
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P12' day 0 blocks [8].",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "professor_id": "P12",
          "day": 0,
          "overlap": [
            8
          ],
          "blocks": [
            [
              7,
              8
            ],
            [
              8
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P02' day 0 blocks [1].",
        "session_ids": [
          "G05-S1",
          "G05-S2"
        ],
        "evidence": {
          "professor_id": "P02",
          "day": 0,
          "overlap": [
            1
          ],
          "blocks": [
            [
              1
            ],
            [
              1
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P05' day 0 blocks [1].",
        "session_ids": [
          "G06-S1",
          "G06-S2"
        ],
        "evidence": {
          "professor_id": "P05",
          "day": 0,
          "overlap": [
            1
          ],
          "blocks": [
            [
              1
            ],
            [
              1
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P05' day 0 blocks [6].",
        "session_ids": [
          "G17-S1",
          "G17-S2"
        ],
        "evidence": {
          "professor_id": "P05",
          "day": 0,
          "overlap": [
            6
          ],
          "blocks": [
            [
              6
            ],
            [
              6
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P07' day 0 blocks [1].",
        "session_ids": [
          "G07-S1",
          "G07-S2"
        ],
        "evidence": {
          "professor_id": "P07",
          "day": 0,
          "overlap": [
            1
          ],
          "blocks": [
            [
              1,
              2
            ],
            [
              1
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P10' day 0 blocks [1].",
        "session_ids": [
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "professor_id": "P10",
          "day": 0,
          "overlap": [
            1
          ],
          "blocks": [
            [
              1
            ],
            [
              1
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P10' day 0 blocks [6].",
        "session_ids": [
          "G19-S1",
          "G19-S2"
        ],
        "evidence": {
          "professor_id": "P10",
          "day": 0,
          "overlap": [
            6
          ],
          "blocks": [
            [
              6
            ],
            [
              6
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P10' day 0 blocks [6].",
        "session_ids": [
          "G19-S1",
          "G19-S3"
        ],
        "evidence": {
          "professor_id": "P10",
          "day": 0,
          "overlap": [
            6
          ],
          "blocks": [
            [
              6
            ],
            [
              6
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P10' day 0 blocks [6].",
        "session_ids": [
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "professor_id": "P10",
          "day": 0,
          "overlap": [
            6
          ],
          "blocks": [
            [
              6
            ],
            [
              6
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P03' day 0 blocks [2].",
        "session_ids": [
          "G09-S1",
          "G09-S2"
        ],
        "evidence": {
          "professor_id": "P03",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P03' day 0 blocks [2].",
        "session_ids": [
          "G09-S1",
          "G09-S3"
        ],
        "evidence": {
          "professor_id": "P03",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P03' day 0 blocks [2].",
        "session_ids": [
          "G09-S2",
          "G09-S3"
        ],
        "evidence": {
          "professor_id": "P03",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P03' day 0 blocks [7].",
        "session_ids": [
          "G20-S1",
          "G20-S2"
        ],
        "evidence": {
          "professor_id": "P03",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P03' day 0 blocks [7].",
        "session_ids": [
          "G20-S1",
          "G20-S3"
        ],
        "evidence": {
          "professor_id": "P03",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P03' day 0 blocks [7].",
        "session_ids": [
          "G20-S2",
          "G20-S3"
        ],
        "evidence": {
          "professor_id": "P03",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P06' day 0 blocks [2].",
        "session_ids": [
          "G10-S1",
          "G10-S2"
        ],
        "evidence": {
          "professor_id": "P06",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P06' day 0 blocks [2].",
        "session_ids": [
          "G10-S1",
          "G10-S3"
        ],
        "evidence": {
          "professor_id": "P06",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P06' day 0 blocks [2].",
        "session_ids": [
          "G10-S2",
          "G10-S3"
        ],
        "evidence": {
          "professor_id": "P06",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P06' day 0 blocks [7].",
        "session_ids": [
          "G21-S1",
          "G21-S2"
        ],
        "evidence": {
          "professor_id": "P06",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P06' day 0 blocks [7].",
        "session_ids": [
          "G21-S1",
          "G21-S3"
        ],
        "evidence": {
          "professor_id": "P06",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P06' day 0 blocks [7].",
        "session_ids": [
          "G21-S2",
          "G21-S3"
        ],
        "evidence": {
          "professor_id": "P06",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P11' day 0 blocks [2].",
        "session_ids": [
          "G11-S1",
          "G11-S2"
        ],
        "evidence": {
          "professor_id": "P11",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P11' day 0 blocks [2].",
        "session_ids": [
          "G11-S1",
          "G11-S3"
        ],
        "evidence": {
          "professor_id": "P11",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P11' day 0 blocks [2].",
        "session_ids": [
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "professor_id": "P11",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P11' day 0 blocks [7].",
        "session_ids": [
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "professor_id": "P11",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P13' day 0 blocks [5].",
        "session_ids": [
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "professor_id": "P13",
          "day": 0,
          "overlap": [
            5
          ],
          "blocks": [
            [
              5,
              6
            ],
            [
              5
            ]
          ]
        }
      },
      {
        "rule": "H03",
        "message": "Teacher overlap: 'P08' day 0 blocks [6].",
        "session_ids": [
          "G18-S1",
          "G18-S2"
        ],
        "evidence": {
          "professor_id": "P08",
          "day": 0,
          "overlap": [
            6
          ],
          "blocks": [
            [
              6,
              7
            ],
            [
              6
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G01' day 0 blocks [0].",
        "session_ids": [
          "G01-S1",
          "G01-S2"
        ],
        "evidence": {
          "group_id": "G01",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G01' day 0 blocks [0].",
        "session_ids": [
          "G01-S1",
          "G01-S3"
        ],
        "evidence": {
          "group_id": "G01",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G01' day 0 blocks [0].",
        "session_ids": [
          "G01-S2",
          "G01-S3"
        ],
        "evidence": {
          "group_id": "G01",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G02' day 0 blocks [0].",
        "session_ids": [
          "G02-S1",
          "G02-S2"
        ],
        "evidence": {
          "group_id": "G02",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0,
              1
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G03' day 0 blocks [0].",
        "session_ids": [
          "G03-S1",
          "G03-S2"
        ],
        "evidence": {
          "group_id": "G03",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G03' day 0 blocks [0].",
        "session_ids": [
          "G03-S1",
          "G03-S3"
        ],
        "evidence": {
          "group_id": "G03",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G03' day 0 blocks [0].",
        "session_ids": [
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "group_id": "G03",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G04' day 0 blocks [0].",
        "session_ids": [
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "group_id": "G04",
          "day": 0,
          "overlap": [
            0
          ],
          "blocks": [
            [
              0,
              1
            ],
            [
              0
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G05' day 0 blocks [1].",
        "session_ids": [
          "G05-S1",
          "G05-S2"
        ],
        "evidence": {
          "group_id": "G05",
          "day": 0,
          "overlap": [
            1
          ],
          "blocks": [
            [
              1
            ],
            [
              1
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G06' day 0 blocks [1].",
        "session_ids": [
          "G06-S1",
          "G06-S2"
        ],
        "evidence": {
          "group_id": "G06",
          "day": 0,
          "overlap": [
            1
          ],
          "blocks": [
            [
              1
            ],
            [
              1
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G07' day 0 blocks [1].",
        "session_ids": [
          "G07-S1",
          "G07-S2"
        ],
        "evidence": {
          "group_id": "G07",
          "day": 0,
          "overlap": [
            1
          ],
          "blocks": [
            [
              1,
              2
            ],
            [
              1
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G08' day 0 blocks [1].",
        "session_ids": [
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "group_id": "G08",
          "day": 0,
          "overlap": [
            1
          ],
          "blocks": [
            [
              1
            ],
            [
              1
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G09' day 0 blocks [2].",
        "session_ids": [
          "G09-S1",
          "G09-S2"
        ],
        "evidence": {
          "group_id": "G09",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G09' day 0 blocks [2].",
        "session_ids": [
          "G09-S1",
          "G09-S3"
        ],
        "evidence": {
          "group_id": "G09",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G09' day 0 blocks [2].",
        "session_ids": [
          "G09-S2",
          "G09-S3"
        ],
        "evidence": {
          "group_id": "G09",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G10' day 0 blocks [2].",
        "session_ids": [
          "G10-S1",
          "G10-S2"
        ],
        "evidence": {
          "group_id": "G10",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G10' day 0 blocks [2].",
        "session_ids": [
          "G10-S1",
          "G10-S3"
        ],
        "evidence": {
          "group_id": "G10",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G10' day 0 blocks [2].",
        "session_ids": [
          "G10-S2",
          "G10-S3"
        ],
        "evidence": {
          "group_id": "G10",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G11' day 0 blocks [2].",
        "session_ids": [
          "G11-S1",
          "G11-S2"
        ],
        "evidence": {
          "group_id": "G11",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G11' day 0 blocks [2].",
        "session_ids": [
          "G11-S1",
          "G11-S3"
        ],
        "evidence": {
          "group_id": "G11",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G11' day 0 blocks [2].",
        "session_ids": [
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "group_id": "G11",
          "day": 0,
          "overlap": [
            2
          ],
          "blocks": [
            [
              2
            ],
            [
              2
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G12' day 0 blocks [5].",
        "session_ids": [
          "G12-S1",
          "G12-S2"
        ],
        "evidence": {
          "group_id": "G12",
          "day": 0,
          "overlap": [
            5
          ],
          "blocks": [
            [
              5
            ],
            [
              5
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G12' day 0 blocks [5].",
        "session_ids": [
          "G12-S1",
          "G12-S3"
        ],
        "evidence": {
          "group_id": "G12",
          "day": 0,
          "overlap": [
            5
          ],
          "blocks": [
            [
              5
            ],
            [
              5
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G12' day 0 blocks [5].",
        "session_ids": [
          "G12-S2",
          "G12-S3"
        ],
        "evidence": {
          "group_id": "G12",
          "day": 0,
          "overlap": [
            5
          ],
          "blocks": [
            [
              5
            ],
            [
              5
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G13' day 0 blocks [5].",
        "session_ids": [
          "G13-S1",
          "G13-S2"
        ],
        "evidence": {
          "group_id": "G13",
          "day": 0,
          "overlap": [
            5
          ],
          "blocks": [
            [
              5,
              6
            ],
            [
              5
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G14' day 0 blocks [5].",
        "session_ids": [
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "group_id": "G14",
          "day": 0,
          "overlap": [
            5
          ],
          "blocks": [
            [
              5
            ],
            [
              5
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G15' day 0 blocks [5].",
        "session_ids": [
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "group_id": "G15",
          "day": 0,
          "overlap": [
            5
          ],
          "blocks": [
            [
              5,
              6
            ],
            [
              5
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G17' day 0 blocks [6].",
        "session_ids": [
          "G17-S1",
          "G17-S2"
        ],
        "evidence": {
          "group_id": "G17",
          "day": 0,
          "overlap": [
            6
          ],
          "blocks": [
            [
              6
            ],
            [
              6
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G18' day 0 blocks [6].",
        "session_ids": [
          "G18-S1",
          "G18-S2"
        ],
        "evidence": {
          "group_id": "G18",
          "day": 0,
          "overlap": [
            6
          ],
          "blocks": [
            [
              6,
              7
            ],
            [
              6
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G19' day 0 blocks [6].",
        "session_ids": [
          "G19-S1",
          "G19-S2"
        ],
        "evidence": {
          "group_id": "G19",
          "day": 0,
          "overlap": [
            6
          ],
          "blocks": [
            [
              6
            ],
            [
              6
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G19' day 0 blocks [6].",
        "session_ids": [
          "G19-S1",
          "G19-S3"
        ],
        "evidence": {
          "group_id": "G19",
          "day": 0,
          "overlap": [
            6
          ],
          "blocks": [
            [
              6
            ],
            [
              6
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G19' day 0 blocks [6].",
        "session_ids": [
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "group_id": "G19",
          "day": 0,
          "overlap": [
            6
          ],
          "blocks": [
            [
              6
            ],
            [
              6
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G20' day 0 blocks [7].",
        "session_ids": [
          "G20-S1",
          "G20-S2"
        ],
        "evidence": {
          "group_id": "G20",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G20' day 0 blocks [7].",
        "session_ids": [
          "G20-S1",
          "G20-S3"
        ],
        "evidence": {
          "group_id": "G20",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G20' day 0 blocks [7].",
        "session_ids": [
          "G20-S2",
          "G20-S3"
        ],
        "evidence": {
          "group_id": "G20",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G21' day 0 blocks [7].",
        "session_ids": [
          "G21-S1",
          "G21-S2"
        ],
        "evidence": {
          "group_id": "G21",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G21' day 0 blocks [7].",
        "session_ids": [
          "G21-S1",
          "G21-S3"
        ],
        "evidence": {
          "group_id": "G21",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G21' day 0 blocks [7].",
        "session_ids": [
          "G21-S2",
          "G21-S3"
        ],
        "evidence": {
          "group_id": "G21",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G22' day 0 blocks [7].",
        "session_ids": [
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "group_id": "G22",
          "day": 0,
          "overlap": [
            7
          ],
          "blocks": [
            [
              7
            ],
            [
              7
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G24' day 0 blocks [8].",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "group_id": "G24",
          "day": 0,
          "overlap": [
            8
          ],
          "blocks": [
            [
              7,
              8
            ],
            [
              8
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G25' day 0 blocks [3].",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "group_id": "G25",
          "day": 0,
          "overlap": [
            3
          ],
          "blocks": [
            [
              3
            ],
            [
              3
            ]
          ]
        }
      },
      {
        "rule": "H04",
        "message": "Group session overlap: 'G26' day 0 blocks [8].",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "group_id": "G26",
          "day": 0,
          "overlap": [
            8
          ],
          "blocks": [
            [
              8
            ],
            [
              8
            ]
          ]
        }
      },
      {
        "rule": "H05",
        "message": "Insufficient capacity in 'L-101' (24) for expected enrollment 26 group 'G03'.",
        "session_ids": [
          "G03-S3"
        ],
        "evidence": {
          "group_id": "G03",
          "room_id": "L-101",
          "capacity": 24,
          "expected_enrollment": 26.0,
          "source": "forecast"
        }
      },
      {
        "rule": "H05",
        "message": "Insufficient capacity in 'L-101' (24) for expected enrollment 27 group 'G06'.",
        "session_ids": [
          "G06-S2"
        ],
        "evidence": {
          "group_id": "G06",
          "room_id": "L-101",
          "capacity": 24,
          "expected_enrollment": 27.0,
          "source": "forecast"
        }
      },
      {
        "rule": "H05",
        "message": "Insufficient capacity in 'L-101' (24) for expected enrollment 25 group 'G09'.",
        "session_ids": [
          "G09-S1"
        ],
        "evidence": {
          "group_id": "G09",
          "room_id": "L-101",
          "capacity": 24,
          "expected_enrollment": 25.0,
          "source": "forecast"
        }
      },
      {
        "rule": "H05",
        "message": "Insufficient capacity in 'L-102' (24) for expected enrollment 25 group 'G09'.",
        "session_ids": [
          "G09-S2"
        ],
        "evidence": {
          "group_id": "G09",
          "room_id": "L-102",
          "capacity": 24,
          "expected_enrollment": 25.0,
          "source": "forecast"
        }
      },
      {
        "rule": "H05",
        "message": "Insufficient capacity in 'L-101' (24) for expected enrollment 25 group 'G20'.",
        "session_ids": [
          "G20-S1"
        ],
        "evidence": {
          "group_id": "G20",
          "room_id": "L-101",
          "capacity": 24,
          "expected_enrollment": 25.0,
          "source": "forecast"
        }
      },
      {
        "rule": "H06",
        "message": "Missing equipment ['proyector'] in 'B-203' for course 'C03'.",
        "session_ids": [
          "G03-S2"
        ],
        "evidence": {
          "group_id": "G03",
          "course_id": "C03",
          "room_id": "B-203",
          "missing_equipment": [
            "proyector"
          ],
          "room_equipment": []
        }
      },
      {
        "rule": "H06",
        "message": "Missing equipment ['proyector'] in 'B-203' for course 'C11'.",
        "session_ids": [
          "G11-S3"
        ],
        "evidence": {
          "group_id": "G11",
          "course_id": "C11",
          "room_id": "B-203",
          "missing_equipment": [
            "proyector"
          ],
          "room_equipment": []
        }
      },
      {
        "rule": "H06",
        "message": "Missing equipment ['proyector'] in 'B-203' for course 'C03'.",
        "session_ids": [
          "G14-S1"
        ],
        "evidence": {
          "group_id": "G14",
          "course_id": "C03",
          "room_id": "B-203",
          "missing_equipment": [
            "proyector"
          ],
          "room_equipment": []
        }
      },
      {
        "rule": "H06",
        "message": "Missing equipment ['proyector'] in 'B-204' for course 'C03'.",
        "session_ids": [
          "G14-S2"
        ],
        "evidence": {
          "group_id": "G14",
          "course_id": "C03",
          "room_id": "B-204",
          "missing_equipment": [
            "proyector"
          ],
          "room_equipment": []
        }
      },
      {
        "rule": "H06",
        "message": "Missing equipment ['proyector'] in 'B-203' for course 'C11'.",
        "session_ids": [
          "G22-S2"
        ],
        "evidence": {
          "group_id": "G22",
          "course_id": "C11",
          "room_id": "B-203",
          "missing_equipment": [
            "proyector"
          ],
          "room_equipment": []
        }
      },
      {
        "rule": "H06",
        "message": "Missing equipment ['proyector'] in 'A-104' for course 'C13'.",
        "session_ids": [
          "G25-S2"
        ],
        "evidence": {
          "group_id": "G25",
          "course_id": "C13",
          "room_id": "A-104",
          "missing_equipment": [
            "proyector"
          ],
          "room_equipment": []
        }
      },
      {
        "rule": "H07",
        "message": "Lab session 'G02-S1' violates rule: room is not a lab / missing lab equipment ['lab_quimica'].",
        "session_ids": [
          "G02-S1"
        ],
        "evidence": {
          "group_id": "G02",
          "room_id": "A-104",
          "blocks": [
            0,
            1
          ],
          "duration": 2,
          "missing_lab_equipment": [
            "lab_quimica"
          ],
          "problems": [
            "sala sin equipo de laboratorio",
            "falta equipo de laboratorio ['lab_quimica']"
          ]
        }
      },
      {
        "rule": "H07",
        "message": "La sesión sin laboratorio 'G03-S3' uses el room de laboratorio 'L-101'.",
        "session_ids": [
          "G03-S3"
        ],
        "evidence": {
          "group_id": "G03",
          "room_id": "L-101",
          "blocks": [
            0
          ]
        }
      },
      {
        "rule": "H07",
        "message": "La sesión sin laboratorio 'G06-S2' uses el room de laboratorio 'L-101'.",
        "session_ids": [
          "G06-S2"
        ],
        "evidence": {
          "group_id": "G06",
          "room_id": "L-101",
          "blocks": [
            1
          ]
        }
      },
      {
        "rule": "H07",
        "message": "Lab session 'G07-S1' violates rule: room is not a lab / missing lab equipment ['lab_quimica'].",
        "session_ids": [
          "G07-S1"
        ],
        "evidence": {
          "group_id": "G07",
          "room_id": "L-103",
          "blocks": [
            1,
            2
          ],
          "duration": 2,
          "missing_lab_equipment": [
            "lab_quimica"
          ],
          "problems": [
            "sala sin equipo de laboratorio",
            "falta equipo de laboratorio ['lab_quimica']"
          ]
        }
      },
      {
        "rule": "H07",
        "message": "La sesión sin laboratorio 'G09-S1' uses el room de laboratorio 'L-101'.",
        "session_ids": [
          "G09-S1"
        ],
        "evidence": {
          "group_id": "G09",
          "room_id": "L-101",
          "blocks": [
            2
          ]
        }
      },
      {
        "rule": "H07",
        "message": "La sesión sin laboratorio 'G09-S2' uses el room de laboratorio 'L-102'.",
        "session_ids": [
          "G09-S2"
        ],
        "evidence": {
          "group_id": "G09",
          "room_id": "L-102",
          "blocks": [
            2
          ]
        }
      },
      {
        "rule": "H07",
        "message": "Lab session 'G13-S1' violates rule: room is not a lab / missing lab equipment ['lab_quimica'].",
        "session_ids": [
          "G13-S1"
        ],
        "evidence": {
          "group_id": "G13",
          "room_id": "B-201",
          "blocks": [
            5,
            6
          ],
          "duration": 2,
          "missing_lab_equipment": [
            "lab_quimica"
          ],
          "problems": [
            "sala sin equipo de laboratorio",
            "falta equipo de laboratorio ['lab_quimica']"
          ]
        }
      },
      {
        "rule": "H07",
        "message": "Lab session 'G15-S1' incumple: falta equipo de laboratorio ['lab_computo'].",
        "session_ids": [
          "G15-S1"
        ],
        "evidence": {
          "group_id": "G15",
          "room_id": "L-101",
          "blocks": [
            5,
            6
          ],
          "duration": 2,
          "missing_lab_equipment": [
            "lab_computo"
          ],
          "problems": [
            "falta equipo de laboratorio ['lab_computo']"
          ]
        }
      },
      {
        "rule": "H07",
        "message": "Lab session 'G18-S1' incumple: falta equipo de laboratorio ['lab_quimica'].",
        "session_ids": [
          "G18-S1"
        ],
        "evidence": {
          "group_id": "G18",
          "room_id": "L-102",
          "blocks": [
            6,
            7
          ],
          "duration": 2,
          "missing_lab_equipment": [
            "lab_quimica"
          ],
          "problems": [
            "falta equipo de laboratorio ['lab_quimica']"
          ]
        }
      },
      {
        "rule": "H07",
        "message": "La sesión sin laboratorio 'G20-S1' uses el room de laboratorio 'L-101'.",
        "session_ids": [
          "G20-S1"
        ],
        "evidence": {
          "group_id": "G20",
          "room_id": "L-101",
          "blocks": [
            7
          ]
        }
      },
      {
        "rule": "H07",
        "message": "Lab session 'G23-S1' violates rule: room is not a lab / missing lab equipment ['lab_computo'].",
        "session_ids": [
          "G23-S1"
        ],
        "evidence": {
          "group_id": "G23",
          "room_id": "A-101",
          "blocks": [
            0,
            1
          ],
          "duration": 2,
          "missing_lab_equipment": [
            "lab_computo"
          ],
          "problems": [
            "sala sin equipo de laboratorio",
            "falta equipo de laboratorio ['lab_computo']"
          ]
        }
      },
      {
        "rule": "H07",
        "message": "Lab session 'G24-S1' violates rule: room is not a lab / missing lab equipment ['lab_computo'].",
        "session_ids": [
          "G24-S1"
        ],
        "evidence": {
          "group_id": "G24",
          "room_id": "B-204",
          "blocks": [
            7,
            8
          ],
          "duration": 2,
          "missing_lab_equipment": [
            "lab_computo"
          ],
          "problems": [
            "sala sin equipo de laboratorio",
            "falta equipo de laboratorio ['lab_computo']"
          ]
        }
      },
      {
        "rule": "H08",
        "message": "Teacher 'P05' is unavailable at [(0, 6)] during 'G17-S1'.",
        "session_ids": [
          "G17-S1"
        ],
        "evidence": {
          "professor_id": "P05",
          "day": 0,
          "blocks": [
            6
          ],
          "unavailable": [
            [
              0,
              6
            ]
          ]
        }
      },
      {
        "rule": "H08",
        "message": "Teacher 'P05' is unavailable at [(0, 6)] during 'G17-S2'.",
        "session_ids": [
          "G17-S2"
        ],
        "evidence": {
          "professor_id": "P05",
          "day": 0,
          "blocks": [
            6
          ],
          "unavailable": [
            [
              0,
              6
            ]
          ]
        }
      },
      {
        "rule": "H08",
        "message": "Teacher 'P14' is unavailable at [(0, 3)] during 'G23-S2'.",
        "session_ids": [
          "G23-S2"
        ],
        "evidence": {
          "professor_id": "P14",
          "day": 0,
          "blocks": [
            3
          ],
          "unavailable": [
            [
              0,
              3
            ]
          ]
        }
      },
      {
        "rule": "H08",
        "message": "Teacher 'P12' is unavailable at [(0, 8)] during 'G24-S1'.",
        "session_ids": [
          "G24-S1"
        ],
        "evidence": {
          "professor_id": "P12",
          "day": 0,
          "blocks": [
            7,
            8
          ],
          "unavailable": [
            [
              0,
              8
            ]
          ]
        }
      },
      {
        "rule": "H08",
        "message": "Teacher 'P12' is unavailable at [(0, 8)] during 'G24-S2'.",
        "session_ids": [
          "G24-S2"
        ],
        "evidence": {
          "professor_id": "P12",
          "day": 0,
          "blocks": [
            8
          ],
          "unavailable": [
            [
              0,
              8
            ]
          ]
        }
      },
      {
        "rule": "H08",
        "message": "Teacher 'P01' is unavailable at [(0, 3)] during 'G25-S1'.",
        "session_ids": [
          "G25-S1"
        ],
        "evidence": {
          "professor_id": "P01",
          "day": 0,
          "blocks": [
            3
          ],
          "unavailable": [
            [
              0,
              3
            ]
          ]
        }
      },
      {
        "rule": "H08",
        "message": "Teacher 'P01' is unavailable at [(0, 3)] during 'G25-S2'.",
        "session_ids": [
          "G25-S2"
        ],
        "evidence": {
          "professor_id": "P01",
          "day": 0,
          "blocks": [
            3
          ],
          "unavailable": [
            [
              0,
              3
            ]
          ]
        }
      },
      {
        "rule": "H08",
        "message": "Teacher 'P09' is unavailable at [(0, 8)] during 'G26-S1'.",
        "session_ids": [
          "G26-S1"
        ],
        "evidence": {
          "professor_id": "P09",
          "day": 0,
          "blocks": [
            8
          ],
          "unavailable": [
            [
              0,
              8
            ]
          ]
        }
      },
      {
        "rule": "H08",
        "message": "Teacher 'P09' is unavailable at [(0, 8)] during 'G26-S2'.",
        "session_ids": [
          "G26-S2"
        ],
        "evidence": {
          "professor_id": "P09",
          "day": 0,
          "blocks": [
            8
          ],
          "unavailable": [
            [
              0,
              8
            ]
          ]
        }
      },
      {
        "rule": "H09",
        "message": "Teacher 'P04' teaches 4 blocks day 0 (limit 3).",
        "session_ids": [
          "G02-S1",
          "G02-S2",
          "G13-S1",
          "G13-S2"
        ],
        "evidence": {
          "professor_id": "P04",
          "day": 0,
          "load": 4,
          "max_blocks_day": 3
        }
      },
      {
        "rule": "H10",
        "message": "Session 'G01-S1' falls during event 'Academia de matemáticas' (EV-05).",
        "session_ids": [
          "G01-S1"
        ],
        "evidence": {
          "event_id": "EV-05",
          "event_name": "Academia de matemáticas",
          "scope": "group",
          "day": 0,
          "block": 0,
          "group_id": "G01"
        }
      },
      {
        "rule": "H10",
        "message": "Session 'G01-S2' falls during event 'Academia de matemáticas' (EV-05).",
        "session_ids": [
          "G01-S2"
        ],
        "evidence": {
          "event_id": "EV-05",
          "event_name": "Academia de matemáticas",
          "scope": "group",
          "day": 0,
          "block": 0,
          "group_id": "G01"
        }
      },
      {
        "rule": "H10",
        "message": "Session 'G01-S3' falls during event 'Academia de matemáticas' (EV-05).",
        "session_ids": [
          "G01-S3"
        ],
        "evidence": {
          "event_id": "EV-05",
          "event_name": "Academia de matemáticas",
          "scope": "group",
          "day": 0,
          "block": 0,
          "group_id": "G01"
        }
      },
      {
        "rule": "H12",
        "message": "Sin buffer entre shifts in 'A-101' day 0: M ends at 3 and V starts at 5.",
        "session_ids": [
          "G12-S1",
          "G23-S2"
        ],
        "evidence": {
          "room_id": "A-101",
          "day": 0,
          "morning_sessions": [
            "G23-S2"
          ],
          "afternoon_sessions": [
            "G12-S1"
          ],
          "lunch_block": 4
        }
      },
      {
        "rule": "H12",
        "message": "Sin buffer entre shifts in 'A-103' day 0: M ends at 3 and V starts at 5.",
        "session_ids": [
          "G12-S3",
          "G25-S1"
        ],
        "evidence": {
          "room_id": "A-103",
          "day": 0,
          "morning_sessions": [
            "G25-S1"
          ],
          "afternoon_sessions": [
            "G12-S3"
          ],
          "lunch_block": 4
        }
      },
      {
        "rule": "H13",
        "message": "Teacher 'P02' changes building (L -> B) day 0.",
        "session_ids": [
          "G16-S1",
          "G16-S2"
        ],
        "evidence": {
          "professor_id": "P02",
          "day": 0,
          "room_a": "L-103",
          "room_b": "B-202",
          "building_a": "L",
          "building_b": "B",
          "blocks": [
            [
              5
            ],
            [
              6
            ]
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S001' has 8 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S001",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S002' has 10 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S002",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S002' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S002",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S005' has 7 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S005",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S005' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S005",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S006' has 6 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G03-S1",
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "student_id": "S006",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S007' has 8 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S007",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S009' has 10 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S009",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S009' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S009",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S010' has 7 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S010",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S010' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S010",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S011' has 3 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3"
        ],
        "evidence": {
          "student_id": "S011",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S014' has 6 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G03-S1",
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "student_id": "S014",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S015' has 5 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S015",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S018' has 6 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G03-S1",
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "student_id": "S018",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S019' has 7 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S019",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S019' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S019",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S020' has 7 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S020",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S020' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S020",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S021' has 10 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S021",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S021' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S021",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S023' has 3 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3"
        ],
        "evidence": {
          "student_id": "S023",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S024' has 10 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S024",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S024' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S024",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S025' has 10 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S025",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S025' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S025",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S026' has 10 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S026",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S026' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S026",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S028' has 8 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "student_id": "S028",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S032' has 8 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "student_id": "S032",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S033' has 8 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "student_id": "S033",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S034' has 6 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G03-S1",
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "student_id": "S034",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S035' has 8 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "student_id": "S035",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S036' has 8 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S036",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S037' has 8 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S037",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S038' has 10 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G01-S1",
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S038",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S038' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S038",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S004' has 2 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G02-S1",
          "G02-S2"
        ],
        "evidence": {
          "student_id": "S004",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-104",
            "B-201"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S008' has 4 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G02-S1",
          "G02-S2",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S008",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-104",
            "B-201",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S008' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S008",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S012' has 5 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "student_id": "S012",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S013' has 7 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S013",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S013' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S013",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S022' has 5 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "student_id": "S022",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S027' has 7 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S027",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S027' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G02-S1",
          "G04-S1"
        ],
        "evidence": {
          "student_id": "S027",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-104",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S029' has 2 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G02-S1",
          "G02-S2"
        ],
        "evidence": {
          "student_id": "S029",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-104",
            "B-201"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S030' has 5 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G02-S1",
          "G02-S2",
          "G03-S1",
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "student_id": "S030",
          "day": 0,
          "block": 0,
          "room_ids": [
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S003' has 5 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S003",
          "day": 0,
          "block": 0,
          "room_ids": [
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S016' has 5 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S016",
          "day": 0,
          "block": 0,
          "room_ids": [
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S017' has 5 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "student_id": "S017",
          "day": 0,
          "block": 0,
          "room_ids": [
            "B-202",
            "B-203",
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S031' has 3 sessions simultáneas day 0 at block 0.",
        "session_ids": [
          "G03-S1",
          "G03-S2",
          "G03-S3"
        ],
        "evidence": {
          "student_id": "S031",
          "day": 0,
          "block": 0,
          "room_ids": [
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S039' has 8 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S039",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S040' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S040",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S041' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2"
        ],
        "evidence": {
          "student_id": "S041",
          "day": 0,
          "block": 1,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S043' has 4 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2"
        ],
        "evidence": {
          "student_id": "S043",
          "day": 0,
          "block": 1,
          "room_ids": [
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S043' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S043",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S044' has 8 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S044",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S045' has 8 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S045",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S046' has 8 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S046",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S046' has 3 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G23-S2",
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S046",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-101",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S048' has 4 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S048",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S049' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S049",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S050' has 8 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S050",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S050' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S050",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S051' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S051",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S051' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S051",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S055' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S055",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S055' has 3 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G23-S2",
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S055",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-101",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S058' has 8 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S058",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S059' has 4 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2"
        ],
        "evidence": {
          "student_id": "S059",
          "day": 0,
          "block": 1,
          "room_ids": [
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S060' has 8 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S060",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S062' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2"
        ],
        "evidence": {
          "student_id": "S062",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S063' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2"
        ],
        "evidence": {
          "student_id": "S063",
          "day": 0,
          "block": 1,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S064' has 8 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S064",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S065' has 8 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S065",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S066' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S066",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S068' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S068",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S068' has 3 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G23-S2",
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S068",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-101",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S069' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S069",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S070' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S070",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S070' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S070",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S071' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S071",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S072' has 4 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S072",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S073' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2"
        ],
        "evidence": {
          "student_id": "S073",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S042' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G06-S1",
          "G06-S2"
        ],
        "evidence": {
          "student_id": "S042",
          "day": 0,
          "block": 1,
          "room_ids": [
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S052' has 4 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2"
        ],
        "evidence": {
          "student_id": "S052",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S053' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G06-S1",
          "G06-S2"
        ],
        "evidence": {
          "student_id": "S053",
          "day": 0,
          "block": 1,
          "room_ids": [
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S056' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S056",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S056' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S056",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S057' has 2 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G06-S1",
          "G06-S2"
        ],
        "evidence": {
          "student_id": "S057",
          "day": 0,
          "block": 1,
          "room_ids": [
            "B-203",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S061' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S061",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S067' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S067",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S074' has 4 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2"
        ],
        "evidence": {
          "student_id": "S074",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S075' has 6 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G06-S1",
          "G06-S2",
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S075",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S047' has 4 sessions simultáneas day 0 at block 1.",
        "session_ids": [
          "G07-S1",
          "G07-S2",
          "G08-S1",
          "G08-S2"
        ],
        "evidence": {
          "student_id": "S047",
          "day": 0,
          "block": 1,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S077' has 6 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S077",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S077' has 3 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G23-S2",
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S077",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-101",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S078' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S078",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S079' has 6 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S079",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S079' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S079",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S080' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S080",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S080' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S080",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S081' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S081",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S082' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S082",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S082' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S082",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S083' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S083",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S083' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S083",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S086' has 6 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3"
        ],
        "evidence": {
          "student_id": "S086",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S087' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S087",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S088' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S088",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S088' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S088",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S089' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S089",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S089' has 3 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G23-S2",
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S089",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-101",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S091' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S091",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S093' has 3 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3"
        ],
        "evidence": {
          "student_id": "S093",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S094' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S094",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S095' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S095",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S096' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S096",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S098' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S098",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S098' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S098",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S099' has 6 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3"
        ],
        "evidence": {
          "student_id": "S099",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S100' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S100",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S102' has 3 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3"
        ],
        "evidence": {
          "student_id": "S102",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S103' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S103",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S103' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S103",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S104' has 6 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S104",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S106' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S106",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S108' has 6 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3"
        ],
        "evidence": {
          "student_id": "S108",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S108' has 3 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G23-S2",
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S108",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-101",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S111' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S111",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S112' has 9 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S112",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S084' has 3 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G10-S1",
          "G10-S2",
          "G10-S3"
        ],
        "evidence": {
          "student_id": "S084",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-102",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S084' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S084",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S090' has 6 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S090",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S090' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S090",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S092' has 6 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S092",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S097' has 6 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G10-S1",
          "G10-S2",
          "G10-S3",
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S097",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-102",
            "A-103",
            "A-104",
            "B-201",
            "B-202",
            "B-203"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S097' has 3 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G23-S2",
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S097",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-101",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S109' has 3 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G10-S1",
          "G10-S2",
          "G10-S3"
        ],
        "evidence": {
          "student_id": "S109",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-102",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S110' has 3 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G10-S1",
          "G10-S2",
          "G10-S3"
        ],
        "evidence": {
          "student_id": "S110",
          "day": 0,
          "block": 2,
          "room_ids": [
            "A-102",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S110' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S110",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S076' has 3 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S076",
          "day": 0,
          "block": 2,
          "room_ids": [
            "B-201",
            "B-202",
            "B-203"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S076' has 3 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G23-S2",
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S076",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-101",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S085' has 3 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S085",
          "day": 0,
          "block": 2,
          "room_ids": [
            "B-201",
            "B-202",
            "B-203"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S085' has 2 sessions simultáneas day 0 at block 3.",
        "session_ids": [
          "G25-S1",
          "G25-S2"
        ],
        "evidence": {
          "student_id": "S085",
          "day": 0,
          "block": 3,
          "room_ids": [
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S101' has 3 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S101",
          "day": 0,
          "block": 2,
          "room_ids": [
            "B-201",
            "B-202",
            "B-203"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S107' has 3 sessions simultáneas day 0 at block 2.",
        "session_ids": [
          "G11-S1",
          "G11-S2",
          "G11-S3"
        ],
        "evidence": {
          "student_id": "S107",
          "day": 0,
          "block": 2,
          "room_ids": [
            "B-201",
            "B-202",
            "B-203"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S113' has 9 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S113",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S113' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S113",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S116' has 7 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S116",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S117' has 7 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S117",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S117' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S117",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S118' has 9 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S118",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S118' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S118",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S121' has 9 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S121",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S121' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S121",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S122' has 7 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S122",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S123' has 9 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S123",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S123' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S123",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S124' has 7 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S124",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S125' has 9 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S125",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S125' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S125",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S126' has 7 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S126",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S126' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S126",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S128' has 9 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S128",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S128' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S128",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S129' has 7 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S129",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S130' has 7 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S130",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S131' has 9 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S131",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S131' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S131",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S134' has 5 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2"
        ],
        "evidence": {
          "student_id": "S134",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S135' has 7 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S135",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S136' has 7 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S136",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S137' has 7 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S137",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S137' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S137",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S138' has 7 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S138",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S138' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S138",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S139' has 7 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S139",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S141' has 5 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S141",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S145' has 5 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S145",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S146' has 7 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S146",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S147' has 5 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S147",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S148' has 3 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G12-S1",
          "G12-S2",
          "G12-S3"
        ],
        "evidence": {
          "student_id": "S148",
          "day": 0,
          "block": 5,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S115' has 6 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S115",
          "day": 0,
          "block": 5,
          "room_ids": [
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S115' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S115",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S132' has 2 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G13-S1",
          "G13-S2"
        ],
        "evidence": {
          "student_id": "S132",
          "day": 0,
          "block": 5,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S133' has 6 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S133",
          "day": 0,
          "block": 5,
          "room_ids": [
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S133' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S133",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S140' has 6 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S140",
          "day": 0,
          "block": 5,
          "room_ids": [
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S140' has 2 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G13-S1",
          "G15-S1"
        ],
        "evidence": {
          "student_id": "S140",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-201",
            "L-101"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S142' has 4 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S142",
          "day": 0,
          "block": 5,
          "room_ids": [
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S143' has 4 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S143",
          "day": 0,
          "block": 5,
          "room_ids": [
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S114' has 2 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S114",
          "day": 0,
          "block": 5,
          "room_ids": [
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S119' has 2 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S119",
          "day": 0,
          "block": 5,
          "room_ids": [
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S120' has 2 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S120",
          "day": 0,
          "block": 5,
          "room_ids": [
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S144' has 4 sessions simultáneas day 0 at block 5.",
        "session_ids": [
          "G14-S1",
          "G14-S2",
          "G15-S1",
          "G15-S2"
        ],
        "evidence": {
          "student_id": "S144",
          "day": 0,
          "block": 5,
          "room_ids": [
            "B-203",
            "B-204",
            "L-101",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S149' has 6 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S149",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S149' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S149",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S150' has 4 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S150",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S150' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S150",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S151' has 8 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S151",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S153' has 6 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S153",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S154' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S154",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S155' has 6 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S155",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S156' has 8 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S156",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S156' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S156",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S157' has 4 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S157",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S158' has 6 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S158",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S158' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S158",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S159' has 3 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2"
        ],
        "evidence": {
          "student_id": "S159",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S160' has 6 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S160",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S161' has 8 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S161",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S161' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S161",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S162' has 5 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2"
        ],
        "evidence": {
          "student_id": "S162",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-202",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S162' has 2 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G18-S1",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S162",
          "day": 0,
          "block": 7,
          "room_ids": [
            "B-204",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S162' has 4 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2",
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S162",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-201",
            "B-202",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S163' has 8 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S163",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S164' has 5 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2"
        ],
        "evidence": {
          "student_id": "S164",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-202",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S165' has 8 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S165",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S165' has 2 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G18-S1",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S165",
          "day": 0,
          "block": 7,
          "room_ids": [
            "B-204",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S165' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S165",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S166' has 4 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2",
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S166",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-201",
            "B-202",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S168' has 8 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S168",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S168' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S168",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S170' has 5 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2"
        ],
        "evidence": {
          "student_id": "S170",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-202",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S172' has 6 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S172",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S177' has 5 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2"
        ],
        "evidence": {
          "student_id": "S177",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-202",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S177' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S177",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S180' has 6 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S180",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S180' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S180",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S181' has 8 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S181",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S183' has 4 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S183",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S184' has 8 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G16-S2",
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S184",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-202",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S184' has 2 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G18-S1",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S184",
          "day": 0,
          "block": 7,
          "room_ids": [
            "B-204",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S184' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S184",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S152' has 4 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2"
        ],
        "evidence": {
          "student_id": "S152",
          "day": 0,
          "block": 6,
          "room_ids": [
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S152' has 2 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G18-S1",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S152",
          "day": 0,
          "block": 7,
          "room_ids": [
            "B-204",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S152' has 4 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2",
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S152",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-201",
            "B-202",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S169' has 7 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S169",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S169' has 2 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G18-S1",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S169",
          "day": 0,
          "block": 7,
          "room_ids": [
            "B-204",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S169' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S169",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S171' has 5 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G17-S1",
          "G17-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S171",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S171' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S171",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S173' has 5 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G17-S1",
          "G17-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S173",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S174' has 7 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S174",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S175' has 7 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S175",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S175' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S175",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S178' has 7 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S178",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S178' has 2 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G18-S1",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S178",
          "day": 0,
          "block": 7,
          "room_ids": [
            "B-204",
            "L-102"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S178' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S178",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S182' has 7 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G17-S1",
          "G17-S2",
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S182",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-203",
            "B-204",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S179' has 5 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G18-S1",
          "G18-S2",
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S179",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S167' has 3 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S167",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S176' has 3 sessions simultáneas day 0 at block 6.",
        "session_ids": [
          "G19-S1",
          "G19-S2",
          "G19-S3"
        ],
        "evidence": {
          "student_id": "S176",
          "day": 0,
          "block": 6,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S176' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S176",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S186' has 9 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S186",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S186' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S186",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S187' has 5 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S187",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S188' has 8 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S188",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S188' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S188",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S189' has 6 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3"
        ],
        "evidence": {
          "student_id": "S189",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S190' has 5 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S190",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S191' has 5 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S191",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S194' has 9 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S194",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S194' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S194",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S195' has 8 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S195",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S195' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S195",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S198' has 5 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S198",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S199' has 8 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S199",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S200' has 5 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S200",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S203' has 3 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3"
        ],
        "evidence": {
          "student_id": "S203",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S204' has 9 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S204",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S204' has 4 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2",
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S204",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-201",
            "B-202",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S205' has 8 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S205",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S206' has 6 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3"
        ],
        "evidence": {
          "student_id": "S206",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S208' has 6 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G22-S1",
          "G22-S2",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S208",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S208' has 4 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2",
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S208",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-201",
            "B-202",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S209' has 8 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S209",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S210' has 8 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S210",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S211' has 9 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S211",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S211' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S211",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S213' has 7 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S213",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-204",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S213' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S213",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S215' has 8 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S215",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S217' has 6 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3"
        ],
        "evidence": {
          "student_id": "S217",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S217' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S217",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S218' has 6 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3"
        ],
        "evidence": {
          "student_id": "S218",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S219' has 8 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S219",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S220' has 9 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G20-S1",
          "G20-S2",
          "G20-S3",
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S220",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-101",
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204",
            "L-101",
            "L-103"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S220' has 4 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2",
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S220",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-201",
            "B-202",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S185' has 6 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S185",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S185' has 4 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2",
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S185",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-201",
            "B-202",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S192' has 5 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S192",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S193' has 6 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S193",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S193' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S193",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S196' has 3 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G21-S1",
          "G21-S2",
          "G21-S3"
        ],
        "evidence": {
          "student_id": "S196",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S196' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S196",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S202' has 6 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S202",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S202' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S202",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S207' has 5 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G21-S1",
          "G21-S2",
          "G21-S3",
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S207",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201",
            "B-202",
            "B-203"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S214' has 3 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G21-S1",
          "G21-S2",
          "G21-S3"
        ],
        "evidence": {
          "student_id": "S214",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S216' has 3 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G21-S1",
          "G21-S2",
          "G21-S3"
        ],
        "evidence": {
          "student_id": "S216",
          "day": 0,
          "block": 7,
          "room_ids": [
            "A-102",
            "A-103",
            "B-201"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S216' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S216",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S197' has 3 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G22-S1",
          "G22-S2",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S197",
          "day": 0,
          "block": 7,
          "room_ids": [
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S197' has 4 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2",
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S197",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-201",
            "B-202",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S201' has 3 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G22-S1",
          "G22-S2",
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S201",
          "day": 0,
          "block": 7,
          "room_ids": [
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S201' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S201",
          "day": 0,
          "block": 8,
          "room_ids": [
            "A-102",
            "B-204"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S212' has 2 sessions simultáneas day 0 at block 7.",
        "session_ids": [
          "G22-S1",
          "G22-S2"
        ],
        "evidence": {
          "student_id": "S212",
          "day": 0,
          "block": 7,
          "room_ids": [
            "B-202",
            "B-203"
          ]
        }
      },
      {
        "rule": "H14",
        "message": "Student 'S212' has 2 sessions simultáneas day 0 at block 8.",
        "session_ids": [
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "student_id": "S212",
          "day": 0,
          "block": 8,
          "room_ids": [
            "B-201",
            "B-202"
          ]
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S029' needs an accessible room but 'G02-S1' uses 'A-104'.",
        "session_ids": [
          "G02-S1"
        ],
        "evidence": {
          "student_id": "S029",
          "room_id": "A-104",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S029' needs an accessible room but 'G02-S2' uses 'B-201'.",
        "session_ids": [
          "G02-S2"
        ],
        "evidence": {
          "student_id": "S029",
          "room_id": "B-201",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S057' needs an accessible room but 'G06-S1' uses 'B-203'.",
        "session_ids": [
          "G06-S1"
        ],
        "evidence": {
          "student_id": "S057",
          "room_id": "B-203",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S074' needs an accessible room but 'G06-S1' uses 'B-203'.",
        "session_ids": [
          "G06-S1"
        ],
        "evidence": {
          "student_id": "S074",
          "room_id": "B-203",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S074' needs an accessible room but 'G07-S1' uses 'L-103'.",
        "session_ids": [
          "G07-S1"
        ],
        "evidence": {
          "student_id": "S074",
          "room_id": "L-103",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S074' needs an accessible room but 'G07-S2' uses 'A-101'.",
        "session_ids": [
          "G07-S2"
        ],
        "evidence": {
          "student_id": "S074",
          "room_id": "A-101",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S109' needs an accessible room but 'G10-S1' uses 'A-102'.",
        "session_ids": [
          "G10-S1"
        ],
        "evidence": {
          "student_id": "S109",
          "room_id": "A-102",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S109' needs an accessible room but 'G10-S3' uses 'A-104'.",
        "session_ids": [
          "G10-S3"
        ],
        "evidence": {
          "student_id": "S109",
          "room_id": "A-104",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S109' needs an accessible room but 'G23-S1' uses 'A-101'.",
        "session_ids": [
          "G23-S1"
        ],
        "evidence": {
          "student_id": "S109",
          "room_id": "A-101",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S109' needs an accessible room but 'G23-S2' uses 'A-101'.",
        "session_ids": [
          "G23-S2"
        ],
        "evidence": {
          "student_id": "S109",
          "room_id": "A-101",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S124' needs an accessible room but 'G12-S1' uses 'A-101'.",
        "session_ids": [
          "G12-S1"
        ],
        "evidence": {
          "student_id": "S124",
          "room_id": "A-101",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S124' needs an accessible room but 'G12-S2' uses 'A-102'.",
        "session_ids": [
          "G12-S2"
        ],
        "evidence": {
          "student_id": "S124",
          "room_id": "A-102",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S124' needs an accessible room but 'G14-S1' uses 'B-203'.",
        "session_ids": [
          "G14-S1"
        ],
        "evidence": {
          "student_id": "S124",
          "room_id": "B-203",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S124' needs an accessible room but 'G14-S2' uses 'B-204'.",
        "session_ids": [
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S124",
          "room_id": "B-204",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S125' needs an accessible room but 'G12-S1' uses 'A-101'.",
        "session_ids": [
          "G12-S1"
        ],
        "evidence": {
          "student_id": "S125",
          "room_id": "A-101",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S125' needs an accessible room but 'G12-S2' uses 'A-102'.",
        "session_ids": [
          "G12-S2"
        ],
        "evidence": {
          "student_id": "S125",
          "room_id": "A-102",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S125' needs an accessible room but 'G13-S1' uses 'B-201'.",
        "session_ids": [
          "G13-S1"
        ],
        "evidence": {
          "student_id": "S125",
          "room_id": "B-201",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S125' needs an accessible room but 'G14-S1' uses 'B-203'.",
        "session_ids": [
          "G14-S1"
        ],
        "evidence": {
          "student_id": "S125",
          "room_id": "B-203",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S125' needs an accessible room but 'G14-S2' uses 'B-204'.",
        "session_ids": [
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S125",
          "room_id": "B-204",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S134' needs an accessible room but 'G12-S1' uses 'A-101'.",
        "session_ids": [
          "G12-S1"
        ],
        "evidence": {
          "student_id": "S134",
          "room_id": "A-101",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S134' needs an accessible room but 'G12-S2' uses 'A-102'.",
        "session_ids": [
          "G12-S2"
        ],
        "evidence": {
          "student_id": "S134",
          "room_id": "A-102",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S134' needs an accessible room but 'G13-S1' uses 'B-201'.",
        "session_ids": [
          "G13-S1"
        ],
        "evidence": {
          "student_id": "S134",
          "room_id": "B-201",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S142' needs an accessible room but 'G13-S1' uses 'B-201'.",
        "session_ids": [
          "G13-S1"
        ],
        "evidence": {
          "student_id": "S142",
          "room_id": "B-201",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S142' needs an accessible room but 'G14-S1' uses 'B-203'.",
        "session_ids": [
          "G14-S1"
        ],
        "evidence": {
          "student_id": "S142",
          "room_id": "B-203",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S142' needs an accessible room but 'G14-S2' uses 'B-204'.",
        "session_ids": [
          "G14-S2"
        ],
        "evidence": {
          "student_id": "S142",
          "room_id": "B-204",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S150' needs an accessible room but 'G16-S1' uses 'L-103'.",
        "session_ids": [
          "G16-S1"
        ],
        "evidence": {
          "student_id": "S150",
          "room_id": "L-103",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S150' needs an accessible room but 'G19-S1' uses 'A-101'.",
        "session_ids": [
          "G19-S1"
        ],
        "evidence": {
          "student_id": "S150",
          "room_id": "A-101",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S150' needs an accessible room but 'G19-S2' uses 'A-102'.",
        "session_ids": [
          "G19-S2"
        ],
        "evidence": {
          "student_id": "S150",
          "room_id": "A-102",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S150' needs an accessible room but 'G24-S1' uses 'B-204'.",
        "session_ids": [
          "G24-S1"
        ],
        "evidence": {
          "student_id": "S150",
          "room_id": "B-204",
          "accessible": false
        }
      },
      {
        "rule": "H16",
        "message": "Student 'S150' needs an accessible room but 'G24-S2' uses 'A-102'.",
        "session_ids": [
          "G24-S2"
        ],
        "evidence": {
          "student_id": "S150",
          "room_id": "A-102",
          "accessible": false
        }
      },
      {
        "rule": "H17",
        "message": "No free-room cushion in building 'A' during el block 0 (shift M).",
        "session_ids": [
          "G01-S2",
          "G01-S3",
          "G02-S1",
          "G23-S1"
        ],
        "evidence": {
          "building": "A",
          "block": 0,
          "turno": "M",
          "free_rooms": [],
          "building_rooms": [
            "A-101",
            "A-102",
            "A-103",
            "A-104"
          ],
          "occupied_rooms": [
            "A-101",
            "A-102",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H17",
        "message": "No free-room cushion in building 'L' during el block 0 (shift M).",
        "session_ids": [
          "G03-S3",
          "G04-S1",
          "G04-S2"
        ],
        "evidence": {
          "building": "L",
          "block": 0,
          "turno": "M",
          "free_rooms": [],
          "building_rooms": [
            "L-101",
            "L-102",
            "L-103"
          ],
          "occupied_rooms": [
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H17",
        "message": "No free-room cushion in building 'A' during el block 1 (shift M).",
        "session_ids": [
          "G02-S1",
          "G08-S1",
          "G08-S2",
          "G23-S1"
        ],
        "evidence": {
          "building": "A",
          "block": 1,
          "turno": "M",
          "free_rooms": [],
          "building_rooms": [
            "A-101",
            "A-102",
            "A-103",
            "A-104"
          ],
          "occupied_rooms": [
            "A-101",
            "A-102",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H17",
        "message": "No free-room cushion in building 'L' during el block 1 (shift M).",
        "session_ids": [
          "G04-S1",
          "G06-S2",
          "G07-S1"
        ],
        "evidence": {
          "building": "L",
          "block": 1,
          "turno": "M",
          "free_rooms": [],
          "building_rooms": [
            "L-101",
            "L-102",
            "L-103"
          ],
          "occupied_rooms": [
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H17",
        "message": "No free-room cushion in building 'A' during el block 2 (shift M).",
        "session_ids": [
          "G09-S3",
          "G10-S1",
          "G10-S2",
          "G10-S3"
        ],
        "evidence": {
          "building": "A",
          "block": 2,
          "turno": "M",
          "free_rooms": [],
          "building_rooms": [
            "A-101",
            "A-102",
            "A-103",
            "A-104"
          ],
          "occupied_rooms": [
            "A-101",
            "A-102",
            "A-103",
            "A-104"
          ]
        }
      },
      {
        "rule": "H17",
        "message": "No free-room cushion in building 'L' during el block 2 (shift M).",
        "session_ids": [
          "G07-S1",
          "G09-S1",
          "G09-S2"
        ],
        "evidence": {
          "building": "L",
          "block": 2,
          "turno": "M",
          "free_rooms": [],
          "building_rooms": [
            "L-101",
            "L-102",
            "L-103"
          ],
          "occupied_rooms": [
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H17",
        "message": "No free-room cushion in building 'B' during el block 5 (shift V).",
        "session_ids": [
          "G13-S1",
          "G13-S2",
          "G14-S1",
          "G14-S2"
        ],
        "evidence": {
          "building": "B",
          "block": 5,
          "turno": "V",
          "free_rooms": [],
          "building_rooms": [
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ],
          "occupied_rooms": [
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H17",
        "message": "No free-room cushion in building 'L' during el block 5 (shift V).",
        "session_ids": [
          "G15-S1",
          "G15-S2",
          "G16-S1"
        ],
        "evidence": {
          "building": "L",
          "block": 5,
          "turno": "V",
          "free_rooms": [],
          "building_rooms": [
            "L-101",
            "L-102",
            "L-103"
          ],
          "occupied_rooms": [
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H17",
        "message": "No free-room cushion in building 'B' during el block 6 (shift V).",
        "session_ids": [
          "G13-S1",
          "G16-S2",
          "G17-S1",
          "G17-S2"
        ],
        "evidence": {
          "building": "B",
          "block": 6,
          "turno": "V",
          "free_rooms": [],
          "building_rooms": [
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ],
          "occupied_rooms": [
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H17",
        "message": "No free-room cushion in building 'L' during el block 6 (shift V).",
        "session_ids": [
          "G15-S1",
          "G18-S1",
          "G18-S2"
        ],
        "evidence": {
          "building": "L",
          "block": 6,
          "turno": "V",
          "free_rooms": [],
          "building_rooms": [
            "L-101",
            "L-102",
            "L-103"
          ],
          "occupied_rooms": [
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H17",
        "message": "No free-room cushion in building 'B' during el block 7 (shift V).",
        "session_ids": [
          "G21-S3",
          "G22-S1",
          "G22-S2",
          "G24-S1"
        ],
        "evidence": {
          "building": "B",
          "block": 7,
          "turno": "V",
          "free_rooms": [],
          "building_rooms": [
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ],
          "occupied_rooms": [
            "B-201",
            "B-202",
            "B-203",
            "B-204"
          ]
        }
      },
      {
        "rule": "H17",
        "message": "No free-room cushion in building 'L' during el block 7 (shift V).",
        "session_ids": [
          "G18-S1",
          "G20-S1",
          "G20-S2"
        ],
        "evidence": {
          "building": "L",
          "block": 7,
          "turno": "V",
          "free_rooms": [],
          "building_rooms": [
            "L-101",
            "L-102",
            "L-103"
          ],
          "occupied_rooms": [
            "L-101",
            "L-102",
            "L-103"
          ]
        }
      },
      {
        "rule": "H22",
        "message": "Teacher 'P09' has 2 cambios de edificio day 0 (limit 1).",
        "session_ids": [
          "G03-S1",
          "G03-S2",
          "G03-S3",
          "G14-S1",
          "G14-S2",
          "G26-S1",
          "G26-S2"
        ],
        "evidence": {
          "professor_id": "P09",
          "day": 0,
          "home_building": "A",
          "changes": 2,
          "building_sequence": [
            "B",
            "B",
            "L",
            "B",
            "B",
            "B",
            "B"
          ]
        }
      },
      {
        "rule": "H22",
        "message": "Teacher 'P12' has 2 cambios de edificio day 0 (limit 1).",
        "session_ids": [
          "G04-S1",
          "G04-S2",
          "G24-S1",
          "G24-S2"
        ],
        "evidence": {
          "professor_id": "P12",
          "day": 0,
          "home_building": "L",
          "changes": 2,
          "building_sequence": [
            "L",
            "L",
            "B",
            "A"
          ]
        }
      },
      {
        "rule": "H22",
        "message": "Teacher 'P02' has 2 cambios de edificio day 0 (limit 1).",
        "session_ids": [
          "G05-S1",
          "G05-S2",
          "G16-S1",
          "G16-S2"
        ],
        "evidence": {
          "professor_id": "P02",
          "day": 0,
          "home_building": "B",
          "changes": 2,
          "building_sequence": [
            "B",
            "B",
            "L",
            "B"
          ]
        }
      },
      {
        "rule": "H22",
        "message": "Teacher 'P05' has 2 cambios de edificio day 0 (limit 1).",
        "session_ids": [
          "G06-S1",
          "G06-S2",
          "G17-S1",
          "G17-S2"
        ],
        "evidence": {
          "professor_id": "P05",
          "day": 0,
          "home_building": "B",
          "changes": 2,
          "building_sequence": [
            "B",
            "L",
            "B",
            "B"
          ]
        }
      },
      {
        "rule": "H22",
        "message": "Teacher 'P03' has 3 cambios de edificio day 0 (limit 1).",
        "session_ids": [
          "G09-S1",
          "G09-S2",
          "G09-S3",
          "G20-S1",
          "G20-S2",
          "G20-S3"
        ],
        "evidence": {
          "professor_id": "P03",
          "day": 0,
          "home_building": "L",
          "changes": 3,
          "building_sequence": [
            "L",
            "L",
            "A",
            "L",
            "L",
            "A"
          ]
        }
      },
      {
        "rule": "H27",
        "message": "Room 'A-101' uses 7 blocks day 0 (limit 6).",
        "session_ids": [
          "G01-S1",
          "G07-S2",
          "G09-S3",
          "G12-S1",
          "G19-S1",
          "G20-S3",
          "G23-S2"
        ],
        "evidence": {
          "room_id": "A-101",
          "day": 0,
          "blocks": [
            0,
            1,
            2,
            3,
            5,
            6,
            7
          ],
          "limit": 6
        }
      },
      {
        "rule": "H27",
        "message": "Room 'A-102' uses 7 blocks day 0 (limit 6).",
        "session_ids": [
          "G01-S2",
          "G08-S1",
          "G10-S1",
          "G12-S2",
          "G19-S2",
          "G21-S1",
          "G24-S2"
        ],
        "evidence": {
          "room_id": "A-102",
          "day": 0,
          "blocks": [
            0,
            1,
            2,
            5,
            6,
            7,
            8
          ],
          "limit": 6
        }
      },
      {
        "rule": "H27",
        "message": "Room 'A-103' uses 7 blocks day 0 (limit 6).",
        "session_ids": [
          "G01-S3",
          "G08-S2",
          "G10-S2",
          "G12-S3",
          "G19-S3",
          "G21-S2",
          "G25-S1"
        ],
        "evidence": {
          "room_id": "A-103",
          "day": 0,
          "blocks": [
            0,
            1,
            2,
            3,
            5,
            6,
            7
          ],
          "limit": 6
        }
      },
      {
        "rule": "H27",
        "message": "Room 'B-201' uses 7 blocks day 0 (limit 6).",
        "session_ids": [
          "G02-S2",
          "G05-S1",
          "G11-S1",
          "G13-S1",
          "G21-S3",
          "G26-S1"
        ],
        "evidence": {
          "room_id": "B-201",
          "day": 0,
          "blocks": [
            0,
            1,
            2,
            5,
            6,
            7,
            8
          ],
          "limit": 6
        }
      },
      {
        "rule": "H27",
        "message": "Room 'B-202' uses 7 blocks day 0 (limit 6).",
        "session_ids": [
          "G03-S1",
          "G05-S2",
          "G11-S2",
          "G13-S2",
          "G16-S2",
          "G22-S1",
          "G26-S2"
        ],
        "evidence": {
          "room_id": "B-202",
          "day": 0,
          "blocks": [
            0,
            1,
            2,
            5,
            6,
            7,
            8
          ],
          "limit": 6
        }
      }
    ]
  },
  "best_report": {
    "valid": true,
    "total_violations": 0,
    "counts": {
      "H01": "Each catalog session is assigned exactly once with valid day, block, duration, and references.",
      "H02": "No room has two simultaneous sessions on the same day (including 2-block sessions).",
      "H03": "No teacher teaches two simultaneous sessions on the same day (including 2-block sessions).",
      "H04": "No group has two simultaneous sessions on the same day (including 2-block sessions).",
      "H05": "Room capacity is >= expected group enrollment (forecast or group.enrollment).",
      "H06": "Required course equipment is present in the assigned room.",
      "H07": "A needs_lab session uses a lab room with required lab equipment and 2 contiguous blocks; non-lab courses do not use lab rooms.",
      "H08": "No teacher session falls in unavailable blocks.",
      "H09": "Teacher load does not exceed max_blocks_day or max_blocks_week.",
      "H10": "No session is scheduled during an applicable SchoolEvent (all, group shift, or group_ids).",
      "H11": "Each session uses only blocks in TURNS[group.shift] and never block 4.",
      "H12": "Shift buffer: a room cannot chain an M session ending at block 3 with a V session starting at block 5.",
      "H13": "A teacher does not change buildings between consecutive blocks on the same day.",
      "H14": "No student appears in two simultaneous sessions derived from group.student_ids.",
      "H15": "No student exceeds 6 class blocks in the same day.",
      "H16": "If a student needs_accessible, all their sessions are in accessible rooms.",
      "H17": "At least 1 free room cushion per building and compatible teaching block.",
      "H18": "A 2-block session does not cross block 4 and does not change shift.",
      "H19": "Every group in semester > 1 has its track courses (Course.prerequisites) in the catalog.",
      "H20": "No group is taught in a shift different from its students' shift.",
      "H21": "Expected enrollment meets min_enrollment to keep the group open.",
      "H22": "Teacher exists in catalog and does not make 2+ building changes in a day.",
      "H23": "Room shift is compatible with the group shift.",
      "H24": "No group has more than 3 sessions on the same day.",
      "H25": "3rd-semester groups have at least one day with no class.",
      "H26": "Block 4 (meal/cleaning break) remains free of classes.",
      "H27": "No room exceeds 6 occupied teaching blocks in the same day.",
      "H28": "Every teacher has at least one day with no class in the week.",
      "H29": "1st-semester students do not change buildings in consecutive blocks on the same day.",
      "H30": "No lab room delivers more than 2 lab sessions on the same day."
    },
    "hard_checked": 30,
    "raw_objectives": {
      "huecos_alumno": 0.3989547038327526,
      "preferencias_docente": 2.5,
      "traslados": 142.0,
      "equidad_carga": 2.674969714117188,
      "eficiencia_salas": 1.9161282545805207,
      "fragilidad": 0.2665873015873016
    },
    "objective_vector": [
      0.0664924506387921,
      0.23027375201288244,
      0.10201149425287356,
      0.05895871545176089,
      0.4790320636451302,
      0.2665873015873016
    ],
    "weighted_score": 0.20055929626479013,
    "violations": []
  },
  "comparison": {
    "time_limit_s": 25.0,
    "optimization_runtime_s": 25.034,
    "baseline": {
      "valid": false,
      "total_violations": 485,
      "counts": {
        "H01": "Each catalog session is assigned exactly once with valid day, block, duration, and references.",
        "H02": "No room has two simultaneous sessions on the same day (including 2-block sessions).",
        "H03": "No teacher teaches two simultaneous sessions on the same day (including 2-block sessions).",
        "H04": "No group has two simultaneous sessions on the same day (including 2-block sessions).",
        "H05": "Room capacity is >= expected group enrollment (forecast or group.enrollment).",
        "H06": "Required course equipment is present in the assigned room.",
        "H07": "A needs_lab session uses a lab room with required lab equipment and 2 contiguous blocks; non-lab courses do not use lab rooms.",
        "H08": "No teacher session falls in unavailable blocks.",
        "H09": "Teacher load does not exceed max_blocks_day or max_blocks_week.",
        "H10": "No session is scheduled during an applicable SchoolEvent (all, group shift, or group_ids).",
        "H11": "Each session uses only blocks in TURNS[group.shift] and never block 4.",
        "H12": "Shift buffer: a room cannot chain an M session ending at block 3 with a V session starting at block 5.",
        "H13": "A teacher does not change buildings between consecutive blocks on the same day.",
        "H14": "No student appears in two simultaneous sessions derived from group.student_ids.",
        "H15": "No student exceeds 6 class blocks in the same day.",
        "H16": "If a student needs_accessible, all their sessions are in accessible rooms.",
        "H17": "At least 1 free room cushion per building and compatible teaching block.",
        "H18": "A 2-block session does not cross block 4 and does not change shift.",
        "H19": "Every group in semester > 1 has its track courses (Course.prerequisites) in the catalog.",
        "H20": "No group is taught in a shift different from its students' shift.",
        "H21": "Expected enrollment meets min_enrollment to keep the group open.",
        "H22": "Teacher exists in catalog and does not make 2+ building changes in a day.",
        "H23": "Room shift is compatible with the group shift.",
        "H24": "No group has more than 3 sessions on the same day.",
        "H25": "3rd-semester groups have at least one day with no class.",
        "H26": "Block 4 (meal/cleaning break) remains free of classes.",
        "H27": "No room exceeds 6 occupied teaching blocks in the same day.",
        "H28": "Every teacher has at least one day with no class in the week.",
        "H29": "1st-semester students do not change buildings in consecutive blocks on the same day.",
        "H30": "No lab room delivers more than 2 lab sessions on the same day."
      },
      "hard_checked": 30,
      "raw_objectives": {
        "huecos_alumno": 0.04945054945054945,
        "preferencias_docente": 33.5,
        "traslados": 462.0,
        "equidad_carga": 4.6779112760727894,
        "eficiencia_salas": 2.0015455909139614,
        "fragilidad": 0.4627933177933178
      },
      "objective_vector": [
        0.008241758241758242,
        0.33011272141706927,
        0.33189655172413796,
        0.10310533176469323,
        0.5003863977284904,
        0.4627933177933178
      ],
      "weighted_score": 0.2894226797782445
    },
    "best": {
      "valid": true,
      "total_violations": 0,
      "counts": {
        "H01": "Each catalog session is assigned exactly once with valid day, block, duration, and references.",
        "H02": "No room has two simultaneous sessions on the same day (including 2-block sessions).",
        "H03": "No teacher teaches two simultaneous sessions on the same day (including 2-block sessions).",
        "H04": "No group has two simultaneous sessions on the same day (including 2-block sessions).",
        "H05": "Room capacity is >= expected group enrollment (forecast or group.enrollment).",
        "H06": "Required course equipment is present in the assigned room.",
        "H07": "A needs_lab session uses a lab room with required lab equipment and 2 contiguous blocks; non-lab courses do not use lab rooms.",
        "H08": "No teacher session falls in unavailable blocks.",
        "H09": "Teacher load does not exceed max_blocks_day or max_blocks_week.",
        "H10": "No session is scheduled during an applicable SchoolEvent (all, group shift, or group_ids).",
        "H11": "Each session uses only blocks in TURNS[group.shift] and never block 4.",
        "H12": "Shift buffer: a room cannot chain an M session ending at block 3 with a V session starting at block 5.",
        "H13": "A teacher does not change buildings between consecutive blocks on the same day.",
        "H14": "No student appears in two simultaneous sessions derived from group.student_ids.",
        "H15": "No student exceeds 6 class blocks in the same day.",
        "H16": "If a student needs_accessible, all their sessions are in accessible rooms.",
        "H17": "At least 1 free room cushion per building and compatible teaching block.",
        "H18": "A 2-block session does not cross block 4 and does not change shift.",
        "H19": "Every group in semester > 1 has its track courses (Course.prerequisites) in the catalog.",
        "H20": "No group is taught in a shift different from its students' shift.",
        "H21": "Expected enrollment meets min_enrollment to keep the group open.",
        "H22": "Teacher exists in catalog and does not make 2+ building changes in a day.",
        "H23": "Room shift is compatible with the group shift.",
        "H24": "No group has more than 3 sessions on the same day.",
        "H25": "3rd-semester groups have at least one day with no class.",
        "H26": "Block 4 (meal/cleaning break) remains free of classes.",
        "H27": "No room exceeds 6 occupied teaching blocks in the same day.",
        "H28": "Every teacher has at least one day with no class in the week.",
        "H29": "1st-semester students do not change buildings in consecutive blocks on the same day.",
        "H30": "No lab room delivers more than 2 lab sessions on the same day."
      },
      "hard_checked": 30,
      "raw_objectives": {
        "huecos_alumno": 0.3989547038327526,
        "preferencias_docente": 2.5,
        "traslados": 142.0,
        "equidad_carga": 2.674969714117188,
        "eficiencia_salas": 1.9161282545805207,
        "fragilidad": 0.2665873015873016
      },
      "objective_vector": [
        0.0664924506387921,
        0.23027375201288244,
        0.10201149425287356,
        0.05895871545176089,
        0.4790320636451302,
        0.2665873015873016
      ],
      "weighted_score": 0.20055929626479013
    },
    "violations_before": 485,
    "violations_after": 0,
    "violations_reduced": 485,
    "reduction_pct": 100.0
  },
  "baseline_vs_best": {
    "time_limit_s": 25.0,
    "optimization_runtime_s": 25.034,
    "baseline": {
      "valid": false,
      "total_violations": 485,
      "counts": {
        "H01": "Each catalog session is assigned exactly once with valid day, block, duration, and references.",
        "H02": "No room has two simultaneous sessions on the same day (including 2-block sessions).",
        "H03": "No teacher teaches two simultaneous sessions on the same day (including 2-block sessions).",
        "H04": "No group has two simultaneous sessions on the same day (including 2-block sessions).",
        "H05": "Room capacity is >= expected group enrollment (forecast or group.enrollment).",
        "H06": "Required course equipment is present in the assigned room.",
        "H07": "A needs_lab session uses a lab room with required lab equipment and 2 contiguous blocks; non-lab courses do not use lab rooms.",
        "H08": "No teacher session falls in unavailable blocks.",
        "H09": "Teacher load does not exceed max_blocks_day or max_blocks_week.",
        "H10": "No session is scheduled during an applicable SchoolEvent (all, group shift, or group_ids).",
        "H11": "Each session uses only blocks in TURNS[group.shift] and never block 4.",
        "H12": "Shift buffer: a room cannot chain an M session ending at block 3 with a V session starting at block 5.",
        "H13": "A teacher does not change buildings between consecutive blocks on the same day.",
        "H14": "No student appears in two simultaneous sessions derived from group.student_ids.",
        "H15": "No student exceeds 6 class blocks in the same day.",
        "H16": "If a student needs_accessible, all their sessions are in accessible rooms.",
        "H17": "At least 1 free room cushion per building and compatible teaching block.",
        "H18": "A 2-block session does not cross block 4 and does not change shift.",
        "H19": "Every group in semester > 1 has its track courses (Course.prerequisites) in the catalog.",
        "H20": "No group is taught in a shift different from its students' shift.",
        "H21": "Expected enrollment meets min_enrollment to keep the group open.",
        "H22": "Teacher exists in catalog and does not make 2+ building changes in a day.",
        "H23": "Room shift is compatible with the group shift.",
        "H24": "No group has more than 3 sessions on the same day.",
        "H25": "3rd-semester groups have at least one day with no class.",
        "H26": "Block 4 (meal/cleaning break) remains free of classes.",
        "H27": "No room exceeds 6 occupied teaching blocks in the same day.",
        "H28": "Every teacher has at least one day with no class in the week.",
        "H29": "1st-semester students do not change buildings in consecutive blocks on the same day.",
        "H30": "No lab room delivers more than 2 lab sessions on the same day."
      },
      "hard_checked": 30,
      "raw_objectives": {
        "huecos_alumno": 0.04945054945054945,
        "preferencias_docente": 33.5,
        "traslados": 462.0,
        "equidad_carga": 4.6779112760727894,
        "eficiencia_salas": 2.0015455909139614,
        "fragilidad": 0.4627933177933178
      },
      "objective_vector": [
        0.008241758241758242,
        0.33011272141706927,
        0.33189655172413796,
        0.10310533176469323,
        0.5003863977284904,
        0.4627933177933178
      ],
      "weighted_score": 0.2894226797782445
    },
    "best": {
      "valid": true,
      "total_violations": 0,
      "counts": {
        "H01": "Each catalog session is assigned exactly once with valid day, block, duration, and references.",
        "H02": "No room has two simultaneous sessions on the same day (including 2-block sessions).",
        "H03": "No teacher teaches two simultaneous sessions on the same day (including 2-block sessions).",
        "H04": "No group has two simultaneous sessions on the same day (including 2-block sessions).",
        "H05": "Room capacity is >= expected group enrollment (forecast or group.enrollment).",
        "H06": "Required course equipment is present in the assigned room.",
        "H07": "A needs_lab session uses a lab room with required lab equipment and 2 contiguous blocks; non-lab courses do not use lab rooms.",
        "H08": "No teacher session falls in unavailable blocks.",
        "H09": "Teacher load does not exceed max_blocks_day or max_blocks_week.",
        "H10": "No session is scheduled during an applicable SchoolEvent (all, group shift, or group_ids).",
        "H11": "Each session uses only blocks in TURNS[group.shift] and never block 4.",
        "H12": "Shift buffer: a room cannot chain an M session ending at block 3 with a V session starting at block 5.",
        "H13": "A teacher does not change buildings between consecutive blocks on the same day.",
        "H14": "No student appears in two simultaneous sessions derived from group.student_ids.",
        "H15": "No student exceeds 6 class blocks in the same day.",
        "H16": "If a student needs_accessible, all their sessions are in accessible rooms.",
        "H17": "At least 1 free room cushion per building and compatible teaching block.",
        "H18": "A 2-block session does not cross block 4 and does not change shift.",
        "H19": "Every group in semester > 1 has its track courses (Course.prerequisites) in the catalog.",
        "H20": "No group is taught in a shift different from its students' shift.",
        "H21": "Expected enrollment meets min_enrollment to keep the group open.",
        "H22": "Teacher exists in catalog and does not make 2+ building changes in a day.",
        "H23": "Room shift is compatible with the group shift.",
        "H24": "No group has more than 3 sessions on the same day.",
        "H25": "3rd-semester groups have at least one day with no class.",
        "H26": "Block 4 (meal/cleaning break) remains free of classes.",
        "H27": "No room exceeds 6 occupied teaching blocks in the same day.",
        "H28": "Every teacher has at least one day with no class in the week.",
        "H29": "1st-semester students do not change buildings in consecutive blocks on the same day.",
        "H30": "No lab room delivers more than 2 lab sessions on the same day."
      },
      "hard_checked": 30,
      "raw_objectives": {
        "huecos_alumno": 0.3989547038327526,
        "preferencias_docente": 2.5,
        "traslados": 142.0,
        "equidad_carga": 2.674969714117188,
        "eficiencia_salas": 1.9161282545805207,
        "fragilidad": 0.2665873015873016
      },
      "objective_vector": [
        0.0664924506387921,
        0.23027375201288244,
        0.10201149425287356,
        0.05895871545176089,
        0.4790320636451302,
        0.2665873015873016
      ],
      "weighted_score": 0.20055929626479013
    },
    "violations_before": 485,
    "violations_after": 0,
    "violations_reduced": 485,
    "reduction_pct": 100.0
  },
  "baseline_violations": [
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P01' day 0 blocks [0].",
      "session_ids": [
        "G01-S1",
        "G01-S2"
      ],
      "evidence": {
        "professor_id": "P01",
        "day": 0,
        "overlap": [
          0
        ],
        "blocks": [
          [
            0
          ],
          [
            0
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P01' day 0 blocks [0].",
      "session_ids": [
        "G01-S1",
        "G01-S3"
      ],
      "evidence": {
        "professor_id": "P01",
        "day": 0,
        "overlap": [
          0
        ],
        "blocks": [
          [
            0
          ],
          [
            0
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P01' day 0 blocks [0].",
      "session_ids": [
        "G01-S2",
        "G01-S3"
      ],
      "evidence": {
        "professor_id": "P01",
        "day": 0,
        "overlap": [
          0
        ],
        "blocks": [
          [
            0
          ],
          [
            0
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P01' day 0 blocks [5].",
      "session_ids": [
        "G12-S1",
        "G12-S2"
      ],
      "evidence": {
        "professor_id": "P01",
        "day": 0,
        "overlap": [
          5
        ],
        "blocks": [
          [
            5
          ],
          [
            5
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P01' day 0 blocks [5].",
      "session_ids": [
        "G12-S1",
        "G12-S3"
      ],
      "evidence": {
        "professor_id": "P01",
        "day": 0,
        "overlap": [
          5
        ],
        "blocks": [
          [
            5
          ],
          [
            5
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P01' day 0 blocks [5].",
      "session_ids": [
        "G12-S2",
        "G12-S3"
      ],
      "evidence": {
        "professor_id": "P01",
        "day": 0,
        "overlap": [
          5
        ],
        "blocks": [
          [
            5
          ],
          [
            5
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P01' day 0 blocks [3].",
      "session_ids": [
        "G25-S1",
        "G25-S2"
      ],
      "evidence": {
        "professor_id": "P01",
        "day": 0,
        "overlap": [
          3
        ],
        "blocks": [
          [
            3
          ],
          [
            3
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P04' day 0 blocks [0].",
      "session_ids": [
        "G02-S1",
        "G02-S2"
      ],
      "evidence": {
        "professor_id": "P04",
        "day": 0,
        "overlap": [
          0
        ],
        "blocks": [
          [
            0,
            1
          ],
          [
            0
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P04' day 0 blocks [5].",
      "session_ids": [
        "G13-S1",
        "G13-S2"
      ],
      "evidence": {
        "professor_id": "P04",
        "day": 0,
        "overlap": [
          5
        ],
        "blocks": [
          [
            5,
            6
          ],
          [
            5
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P09' day 0 blocks [0].",
      "session_ids": [
        "G03-S1",
        "G03-S2"
      ],
      "evidence": {
        "professor_id": "P09",
        "day": 0,
        "overlap": [
          0
        ],
        "blocks": [
          [
            0
          ],
          [
            0
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P09' day 0 blocks [0].",
      "session_ids": [
        "G03-S1",
        "G03-S3"
      ],
      "evidence": {
        "professor_id": "P09",
        "day": 0,
        "overlap": [
          0
        ],
        "blocks": [
          [
            0
          ],
          [
            0
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P09' day 0 blocks [0].",
      "session_ids": [
        "G03-S2",
        "G03-S3"
      ],
      "evidence": {
        "professor_id": "P09",
        "day": 0,
        "overlap": [
          0
        ],
        "blocks": [
          [
            0
          ],
          [
            0
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P09' day 0 blocks [5].",
      "session_ids": [
        "G14-S1",
        "G14-S2"
      ],
      "evidence": {
        "professor_id": "P09",
        "day": 0,
        "overlap": [
          5
        ],
        "blocks": [
          [
            5
          ],
          [
            5
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P09' day 0 blocks [8].",
      "session_ids": [
        "G26-S1",
        "G26-S2"
      ],
      "evidence": {
        "professor_id": "P09",
        "day": 0,
        "overlap": [
          8
        ],
        "blocks": [
          [
            8
          ],
          [
            8
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P12' day 0 blocks [0].",
      "session_ids": [
        "G04-S1",
        "G04-S2"
      ],
      "evidence": {
        "professor_id": "P12",
        "day": 0,
        "overlap": [
          0
        ],
        "blocks": [
          [
            0,
            1
          ],
          [
            0
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P12' day 0 blocks [8].",
      "session_ids": [
        "G24-S1",
        "G24-S2"
      ],
      "evidence": {
        "professor_id": "P12",
        "day": 0,
        "overlap": [
          8
        ],
        "blocks": [
          [
            7,
            8
          ],
          [
            8
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P02' day 0 blocks [1].",
      "session_ids": [
        "G05-S1",
        "G05-S2"
      ],
      "evidence": {
        "professor_id": "P02",
        "day": 0,
        "overlap": [
          1
        ],
        "blocks": [
          [
            1
          ],
          [
            1
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P05' day 0 blocks [1].",
      "session_ids": [
        "G06-S1",
        "G06-S2"
      ],
      "evidence": {
        "professor_id": "P05",
        "day": 0,
        "overlap": [
          1
        ],
        "blocks": [
          [
            1
          ],
          [
            1
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P05' day 0 blocks [6].",
      "session_ids": [
        "G17-S1",
        "G17-S2"
      ],
      "evidence": {
        "professor_id": "P05",
        "day": 0,
        "overlap": [
          6
        ],
        "blocks": [
          [
            6
          ],
          [
            6
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P07' day 0 blocks [1].",
      "session_ids": [
        "G07-S1",
        "G07-S2"
      ],
      "evidence": {
        "professor_id": "P07",
        "day": 0,
        "overlap": [
          1
        ],
        "blocks": [
          [
            1,
            2
          ],
          [
            1
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P10' day 0 blocks [1].",
      "session_ids": [
        "G08-S1",
        "G08-S2"
      ],
      "evidence": {
        "professor_id": "P10",
        "day": 0,
        "overlap": [
          1
        ],
        "blocks": [
          [
            1
          ],
          [
            1
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P10' day 0 blocks [6].",
      "session_ids": [
        "G19-S1",
        "G19-S2"
      ],
      "evidence": {
        "professor_id": "P10",
        "day": 0,
        "overlap": [
          6
        ],
        "blocks": [
          [
            6
          ],
          [
            6
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P10' day 0 blocks [6].",
      "session_ids": [
        "G19-S1",
        "G19-S3"
      ],
      "evidence": {
        "professor_id": "P10",
        "day": 0,
        "overlap": [
          6
        ],
        "blocks": [
          [
            6
          ],
          [
            6
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P10' day 0 blocks [6].",
      "session_ids": [
        "G19-S2",
        "G19-S3"
      ],
      "evidence": {
        "professor_id": "P10",
        "day": 0,
        "overlap": [
          6
        ],
        "blocks": [
          [
            6
          ],
          [
            6
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P03' day 0 blocks [2].",
      "session_ids": [
        "G09-S1",
        "G09-S2"
      ],
      "evidence": {
        "professor_id": "P03",
        "day": 0,
        "overlap": [
          2
        ],
        "blocks": [
          [
            2
          ],
          [
            2
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P03' day 0 blocks [2].",
      "session_ids": [
        "G09-S1",
        "G09-S3"
      ],
      "evidence": {
        "professor_id": "P03",
        "day": 0,
        "overlap": [
          2
        ],
        "blocks": [
          [
            2
          ],
          [
            2
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P03' day 0 blocks [2].",
      "session_ids": [
        "G09-S2",
        "G09-S3"
      ],
      "evidence": {
        "professor_id": "P03",
        "day": 0,
        "overlap": [
          2
        ],
        "blocks": [
          [
            2
          ],
          [
            2
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P03' day 0 blocks [7].",
      "session_ids": [
        "G20-S1",
        "G20-S2"
      ],
      "evidence": {
        "professor_id": "P03",
        "day": 0,
        "overlap": [
          7
        ],
        "blocks": [
          [
            7
          ],
          [
            7
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P03' day 0 blocks [7].",
      "session_ids": [
        "G20-S1",
        "G20-S3"
      ],
      "evidence": {
        "professor_id": "P03",
        "day": 0,
        "overlap": [
          7
        ],
        "blocks": [
          [
            7
          ],
          [
            7
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P03' day 0 blocks [7].",
      "session_ids": [
        "G20-S2",
        "G20-S3"
      ],
      "evidence": {
        "professor_id": "P03",
        "day": 0,
        "overlap": [
          7
        ],
        "blocks": [
          [
            7
          ],
          [
            7
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P06' day 0 blocks [2].",
      "session_ids": [
        "G10-S1",
        "G10-S2"
      ],
      "evidence": {
        "professor_id": "P06",
        "day": 0,
        "overlap": [
          2
        ],
        "blocks": [
          [
            2
          ],
          [
            2
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P06' day 0 blocks [2].",
      "session_ids": [
        "G10-S1",
        "G10-S3"
      ],
      "evidence": {
        "professor_id": "P06",
        "day": 0,
        "overlap": [
          2
        ],
        "blocks": [
          [
            2
          ],
          [
            2
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P06' day 0 blocks [2].",
      "session_ids": [
        "G10-S2",
        "G10-S3"
      ],
      "evidence": {
        "professor_id": "P06",
        "day": 0,
        "overlap": [
          2
        ],
        "blocks": [
          [
            2
          ],
          [
            2
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P06' day 0 blocks [7].",
      "session_ids": [
        "G21-S1",
        "G21-S2"
      ],
      "evidence": {
        "professor_id": "P06",
        "day": 0,
        "overlap": [
          7
        ],
        "blocks": [
          [
            7
          ],
          [
            7
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P06' day 0 blocks [7].",
      "session_ids": [
        "G21-S1",
        "G21-S3"
      ],
      "evidence": {
        "professor_id": "P06",
        "day": 0,
        "overlap": [
          7
        ],
        "blocks": [
          [
            7
          ],
          [
            7
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P06' day 0 blocks [7].",
      "session_ids": [
        "G21-S2",
        "G21-S3"
      ],
      "evidence": {
        "professor_id": "P06",
        "day": 0,
        "overlap": [
          7
        ],
        "blocks": [
          [
            7
          ],
          [
            7
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P11' day 0 blocks [2].",
      "session_ids": [
        "G11-S1",
        "G11-S2"
      ],
      "evidence": {
        "professor_id": "P11",
        "day": 0,
        "overlap": [
          2
        ],
        "blocks": [
          [
            2
          ],
          [
            2
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P11' day 0 blocks [2].",
      "session_ids": [
        "G11-S1",
        "G11-S3"
      ],
      "evidence": {
        "professor_id": "P11",
        "day": 0,
        "overlap": [
          2
        ],
        "blocks": [
          [
            2
          ],
          [
            2
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P11' day 0 blocks [2].",
      "session_ids": [
        "G11-S2",
        "G11-S3"
      ],
      "evidence": {
        "professor_id": "P11",
        "day": 0,
        "overlap": [
          2
        ],
        "blocks": [
          [
            2
          ],
          [
            2
          ]
        ]
      }
    },
    {
      "rule": "H03",
      "message": "Teacher overlap: 'P11' day 0 blocks [7].",
      "session_ids": [
        "G22-S1",
        "G22-S2"
      ],
      "evidence": {
        "professor_id": "P11",
        "day": 0,
        "overlap": [
          7
        ],
        "blocks": [
          [
            7
          ],
          [
            7
          ]
        ]
      }
    }
  ],
  "best_violations": [],
  "contingency": {
    "incidente": {
      "tipo": "docente_ausente",
      "dia": 0,
      "bloque": 0,
      "objetivo_id": "P06",
      "duracion": 1,
      "descripcion": "Licencia médica de P06 el Lun (1 bloque desde B0)"
    },
    "resumen": {
      "movimientos": 1,
      "afectados": {
        "alumnos": [
          "S078",
          "S080",
          "S081",
          "S082",
          "S083",
          "S084",
          "S086",
          "S087",
          "S088",
          "S089",
          "S090",
          "S091",
          "S092",
          "S094",
          "S095",
          "S096",
          "S097",
          "S098",
          "S099",
          "S100",
          "S103",
          "S106",
          "S108",
          "S109",
          "S110",
          "S111",
          "S112"
        ],
        "docentes": [
          "P06"
        ],
        "aulas": [
          "A-103",
          "B-202"
        ],
        "sesiones": 1
      },
      "valida": true,
      "tiempo_s": 2.015,
      "tiempo": 2.015,
      "sesiones_cubiertas": 61,
      "estrategia": "reparacion_minima_perturbacion",
      "docente_incidente": "P06"
    },
    "cambios": [
      {
        "session_id": "G10-S3",
        "group_id": "G10",
        "antes": {
          "dia": "Lun",
          "dia_indice": 0,
          "bloque": 0,
          "aula": "B-202",
          "docente": "P06",
          "hora": "07:00-07:50"
        },
        "despues": {
          "dia": "Jue",
          "dia_indice": 3,
          "bloque": 2,
          "aula": "A-103",
          "docente": "P06",
          "hora": "09:00-09:50"
        }
      }
    ],
    "nota": "CP-SAT probó la mínima perturbación global con 1 movimientos."
  },
  "explicacion": {
    "titulo": "Explicación verificada · Preparatoria Sintética de Dos Turnos · No-Clash Schedules",
    "parrafos": [
      "Se resolvió la asignación de 61 sesiones de 26 grupos para 220 alumnos y 14 docentes en 11 aulas, cumpliendo 30 reglas duras de traslapes, aforos, laboratorios, turnos, disponibilidad y eventos, con un pronóstico de matrícula apoyado en 140 registros históricos. Todo proviene de la instancia sintética prepa-sintetica-42, reproducible con semilla 42: ninguna cifra pertenece a una escuela real.",
      "Antes, el horario artesanal simulado acumulaba 485 violaciones de esas reglas; después, la mejor solución (estrategia lns_day) quedó en 0 violaciones, es decir 485 menos, una reducción del 100 por ciento. No hay un óptimo único: el frente de Pareto conserva 42 horarios válidos para que la coordinadora elija según lo que más le convenga.",
      "Los seis objetivos se minimizan y compiten entre sí. Respecto al horario artesanal, las preferencias de los docentes pasan de 33.5 a 2.5, los traslados de 462 a 142 y la fragilidad de 0.4628 a 0.2666, mientras los huecos de los alumnos pasan de 0.0495 a 0.399 y el desperdicio de aforo de 2.0015 a 1.9161. La tabla de compromisos muestra el antes y el después de cada objetivo: mejorar unas medidas exige ceder en otras.",
      "Decisión de ML: para estimar la matrícula esperada se entrenó un modelo tabular con corte temporal y se comparó contra la baseline del último valor conocido. El error medio absoluto (MAE) fue 0.8043 para el modelo frente a 1 de la baseline. Por eso se adoptó el modelo para pronosticar la matrícula, informando su error sin disfrazarlo.",
      "Decisión de DL: también se probó una red neuronal (MLP) para estimar los objetivos a partir de 320 horarios candidatos, frente a LightGBM y a la media. Los MAE medidos fueron 0.00493 para el MLP, 0.0046 para LightGBM y 0.00547 para la media. Como el MLP no superó a LightGBM en esta medición, se descartó con clear y se conservó el cómputo exacto de los objetivos.",
      "Advertencias para la decisión: los datos son sintéticos y reproducibles; el frente de Pareto reúne compromisos entre objetivos en conflicto, no una respuesta única correcta; y estas cifras describen solo esta instancia y semilla, por lo que antes de aplicarlas en un plantel real se deben revalidar reglas, aulas y matrículas. El código calcula y verifica; el modelo solo pronostica matrículas; el LLM solo narra lo ya validado."
    ],
    "trade_offs": [
      {
        "objetivo": "huecos_alumno",
        "etiqueta": "huecos entre clases para los alumnos",
        "antes": "0.0495",
        "despues": "0.399",
        "delta": "0.3495"
      },
      {
        "objetivo": "preferencias_docente",
        "etiqueta": "preferencias de horario de los docentes",
        "antes": "33.5",
        "despues": "2.5",
        "delta": "-31"
      },
      {
        "objetivo": "traslados",
        "etiqueta": "traslados entre edificios",
        "antes": "462",
        "despues": "142",
        "delta": "-320"
      },
      {
        "objetivo": "equidad_carga",
        "etiqueta": "reparto equitativo de la carga docente",
        "antes": "4.6779",
        "despues": "2.675",
        "delta": "-2.0029"
      },
      {
        "objetivo": "eficiencia_salas",
        "etiqueta": "desperdicio de aforo",
        "antes": "2.0015",
        "despues": "1.9161",
        "delta": "-0.0854"
      },
      {
        "objetivo": "fragilidad",
        "etiqueta": "fragilidad del horario ante cambios",
        "antes": "0.4628",
        "despues": "0.2666",
        "delta": "-0.1962"
      }
    ],
    "advertencias": [
      "Los datos son sintéticos y reproducibles: no representan a ninguna institución ni a personas reales.",
      "El frente de Pareto es un conjunto de compromisos entre objetivos en conflicto; no existe un óptimo único.",
      "Estas cifras describen solo esta instancia y semilla: antes de usarlas en un plantel real hay que revalidar reglas, aulas y matrículas.",
      "El surrogate neuronal se descartó por no superar a LightGBM en la medición real; se conservó el cómputo exacto de los objetivos."
    ],
    "facts_used": [
      "prepa-sintetica-42",
      "42",
      "lns_day",
      "26",
      "61",
      "14",
      "11",
      "220",
      "30",
      "140",
      "485",
      "0",
      "100",
      "320",
      "0.8043",
      "1",
      "0.00493",
      "0.0046",
      "0.00547",
      "0.0495",
      "0.399",
      "0.3495",
      "33.5",
      "2.5",
      "-31",
      "462",
      "142",
      "-320",
      "4.6779",
      "2.675",
      "-2.0029",
      "2.0015",
      "1.9161",
      "-0.0854",
      "0.4628",
      "0.2666",
      "-0.1962"
    ],
    "provider": "plantilla"
  },
  "real_audit": {
    "procedencia": {
      "fuente_url": "https://www.ssa.ingenieria.unam.mx/horarios.html",
      "institucion": "Universidad Nacional Autónoma de México — Facultad de Ingeniería (SSA)",
      "documento": "Horarios de asignaturas, semestre 2027-1; tablas HTML públicas de https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/1433.html (ANÁLISIS NUMÉRICO), https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/1644.html (BASES DE DATOS y LAB. BASES DE DATOS 6644), https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/406.html (INTELIGENCIA ARTIFICIAL) e índice https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/listaAsignatura.js; sello en la fuente: 'Horario Actualizado: 20:00:02 11-12-2026'. Fragmento de 57 filas, días Lun-Vie, con 'Mie' normalizado a 'Mié' y rangos 'HH:MM a HH:MM' normalizados a 'HH:MM-HH:MM'.",
      "fecha_consulta": "2026-12-28",
      "licencia_o_nota": "Fuente institucional pública de consulta académica; la página no declara una licencia de reutilización, por lo que se usa un fragmento pequeño con fines de demostración académica y atribución explícita, sin fines comerciales. Sin datos personales de alumnos; docentes anonimizados de forma determinism a DOC-###. Consultar la fuente antes de cualquier uso posterior: las Divisiones Académicas pueden modificar los grupos en cualquier momento."
    },
    "filas": 57,
    "filas_validas": 57,
    "hallazgos": [],
    "cobertura": {
      "dia": "verificado",
      "bloque": "verificado",
      "aula": "verificado",
      "docente_anonimizado": "verificado",
      "asignatura": "verificado",
      "grupo": "verificado",
      "aforo": "no_disponible_en_fuente",
      "matricula": "no_disponible_en_fuente",
      "disponibilidad_docente": "no_disponible_en_fuente",
      "prerrequisitos": "no_disponible_en_fuente",
      "equipamiento": "no_disponible_en_fuente"
    },
    "resumen": {
      "sala_simultanea": 0,
      "docente_simultaneo": 0,
      "grupo_simultaneo": 0,
      "hora_fuera_de_rango": 0,
      "total": 0
    },
    "nota": "Estos son datos públicos reales de muestra (fragmento verificado de horarios de la UNAM Facultad de Ingeniería, semestre 2027-1), normalizados y sin datos personales: los docentes se anonimizan de forma determinism a DOC-### y no hay nombres, matrículas ni información de alumnos. Los hallazgos son informativos sobre la fuente pública: hallazgo sobre datos públicos, no validación institucional ni fallo del optimizador (la instancia optimizada es 100 % sintética). Solo se auditan los campos verificados (día, bloque, aula, docente anonimizado, asignatura y grupo); aforo, matrícula (matricula), disponibilidad docente (disponibilidad_docente), prerrequisitos y equipamiento no aparecen en la fuente y se marcan como no_disponible_en_fuente, por lo que no se emite ningún juicio sobre factibilidad académica, capacidad ni restricciones institucionales. Las Divisiones Académicas pueden modificar los grupos en cualquier momento: consulte la fuente antes de cualquier uso posterior."
  },
  "moea": {
    "meta": {
      "fecha_utc": "2026-12-29T06:45:37+00:00",
      "fecha": "2026-12-29T06:45:37+00:00",
      "python": "3.12.2",
      "pymoo": "0.6.1.6",
      "ortools": "9.15.6755",
      "numpy": "2.4.6",
      "plataforma": "Linux-6.14.0-33-generic-x86_64-with-glibc2.39",
      "seed": 42,
      "budget": 120,
      "time_limit_s": 30.0,
      "pop_size": 21,
      "ref_dirs": "das-dennis, 6 objetivos, n_partitions=2, 21 direcciones",
      "objetivos": [
        "huecos_alumno",
        "preferencias_docente",
        "traslados",
        "equidad_carga",
        "eficiencia_salas",
        "fragilidad"
      ],
      "hv_pares": [
        "eficiencia_salas",
        "fragilidad"
      ],
      "hv_ref": [
        1.1,
        1.1
      ],
      "algoritmos": [
        "NSGA-II",
        "NSGA-III",
        "RVEA",
        "MOEA/D"
      ],
      "metodo": "Misma instancia generate_instance(seed=42), misma semilla común de individuos factibles (CP-SAT + LNS breve) verificada con validate(), misma representación entera por sesión y mismo presupuesto de evaluaciones por algoritmo; clases reales de pymoo 0.6.1.",
      "limitacion": "Una sola instancia sintética (generate_instance, preparatoria de dos turnos, 61 sesiones, 11 aulas, 14 docentes), presupuesto corto de evaluaciones y un solo par de objetivos para HV (eficiencia_salas, fragilidad). El resultado no se generaliza a otras instancias ni a presupuestos largos. Para seed=42 se reutiliza un conjunto de 9 individuos factibles cacheado (producido por CP-SAT + LNS breve y revalidado con validate() en cada corrida), de modo que todas las métricas salvo runtime_s son reproducibles entre procesos; otras semillas calculan la semilla en vivo y pueden variar por el reloj de CP-SAT.",
      "runtime_total_s": 11.58
    },
    "corridas": [
      {
        "algoritmo": "NSGA-II",
        "seed": 42,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.530573,
        "hv_6d": null,
        "spacing": 0.004168,
        "改进_lns": 10,
        "runtime_s": 2.925,
        "todas_validas": true,
        "violaciones_max": 0,
        "nota": "NSGA-II sin referencias (pop=21, 6 objetivos normalizados, genes enteros de dominio (day, block, room), UniformCrossover(0.75), mutación elemento a elemento (prob=0.85, prob_var=0.10), RankAndCrowding 6D). Semilla común: 9 factibles verificados (semilla CP-SAT + LNS breve cacheada y validada, 10 mejoras LNS). Evaluaciones del MOEA: 111 (reparaciones por reversión a factible: 102, validaciones internas de reparación: 713); total 120/120 (cortado por presupuesto de evaluaciones). Frente sobre vectores factibles únicos no dominados; hv_6d=None (HV 6D no calculado: sin punto de referencia 6D acordado y coste exponencial, se reporta hv_2d sobre el par fijo ('eficiencia_salas', 'fragilidad') con ref (1.1, 1.1)). Penalizaciones de individuos inválidos solo guían la búsqueda y nunca entran al frente; todas las soluciones del frente pasan validate() con 0 violaciones."
      },
      {
        "algoritmo": "NSGA-III",
        "seed": 42,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.530573,
        "hv_6d": null,
        "spacing": 0.003352,
        "改进_lns": 10,
        "runtime_s": 2.912,
        "todas_validas": true,
        "violaciones_max": 0,
        "nota": "NSGA-III (pop=21, 6 objetivos normalizados, genes enteros de dominio (day, block, room), UniformCrossover(0.75), mutación elemento a elemento (prob=0.85, prob_var=0.10), ref_dirs=Das-Dennis 6D n_partitions=2 → 21 direcciones, ReferenceDirectionSurvival). Semilla común: 9 factibles verificados (semilla CP-SAT + LNS breve cacheada y validada, 10 mejoras LNS). Evaluaciones del MOEA: 111 (reparaciones por reversión a factible: 101, validaciones internas de reparación: 690); total 120/120 (cortado por presupuesto de evaluaciones). Frente sobre vectores factibles únicos no dominados; hv_6d=None (HV 6D no calculado: sin punto de referencia 6D acordado y coste exponencial, se reporta hv_2d sobre el par fijo ('eficiencia_salas', 'fragilidad') con ref (1.1, 1.1)). Penalizaciones de individuos inválidos solo guían la búsqueda y nunca entran al frente; todas las soluciones del frente pasan validate() con 0 violaciones."
      },
      {
        "algoritmo": "RVEA",
        "seed": 42,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.530572,
        "hv_6d": null,
        "spacing": 0.001031,
        "改进_lns": 10,
        "runtime_s": 2.854,
        "todas_validas": true,
        "violaciones_max": 0,
        "nota": "RVEA (pop=21, 6 objetivos normalizados, genes enteros de dominio (day, block, room), UniformCrossover(0.75), mutación elemento a elemento (prob=0.85, prob_var=0.10), mismas 21 ref_dirs Das-Dennis 6D, alpha=2.0, adapt_freq=0.1, APDSurvival). Semilla común: 9 factibles verificados (semilla CP-SAT + LNS breve cacheada y validada, 10 mejoras LNS). Evaluaciones del MOEA: 111 (reparaciones por reversión a factible: 102, validaciones internas de reparación: 685); total 120/120 (cortado por presupuesto de evaluaciones). Frente sobre vectores factibles únicos no dominados; hv_6d=None (HV 6D no calculado: sin punto de referencia 6D acordado y coste exponencial, se reporta hv_2d sobre el par fijo ('eficiencia_salas', 'fragilidad') con ref (1.1, 1.1)). Penalizaciones de individuos inválidos solo guían la búsqueda y nunca entran al frente; todas las soluciones del frente pasan validate() con 0 violaciones."
      },
      {
        "algoritmo": "MOEA/D",
        "seed": 42,
        "evaluaciones": 120,
        "front_size": 5,
        "hv_2d": 0.530573,
        "hv_6d": null,
        "spacing": 0.003582,
        "改进_lns": 10,
        "runtime_s": 2.674,
        "todas_validas": true,
        "violaciones_max": 0,
        "nota": "MOEA/D (pop=21, 6 objetivos normalizados, genes enteros de dominio (day, block, room), UniformCrossover(0.75), mutación elemento a elemento (prob=0.85, prob_var=0.10), mismas 21 ref_dirs Das-Dennis 6D, descomposición PBI(theta=5.0), n_neighbors=7, prob_neighbor_mating=0.9; pymoo 0.6.1 exige ref_dirs explícitas para >3 objetivos). Semilla común: 9 factibles verificados (semilla CP-SAT + LNS breve cacheada y validada, 10 mejoras LNS). Evaluaciones del MOEA: 111 (reparaciones por reversión a factible: 89, validaciones internas de reparación: 617); total 120/120 (cortado por presupuesto de evaluaciones). Frente sobre vectores factibles únicos no dominados; hv_6d=None (HV 6D no calculado: sin punto de referencia 6D acordado y coste exponencial, se reporta hv_2d sobre el par fijo ('eficiencia_salas', 'fragilidad') con ref (1.1, 1.1)). Penalizaciones de individuos inválidos solo guían la búsqueda y nunca entran al frente; todas las soluciones del frente pasan validate() con 0 violaciones."
      }
    ],
    "runs": [
      {
        "algoritmo": "NSGA-II",
        "seed": 42,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.530573,
        "hv_6d": null,
        "spacing": 0.004168,
        "改进_lns": 10,
        "runtime_s": 2.925,
        "todas_validas": true,
        "violaciones_max": 0,
        "nota": "NSGA-II sin referencias (pop=21, 6 objetivos normalizados, genes enteros de dominio (day, block, room), UniformCrossover(0.75), mutación elemento a elemento (prob=0.85, prob_var=0.10), RankAndCrowding 6D). Semilla común: 9 factibles verificados (semilla CP-SAT + LNS breve cacheada y validada, 10 mejoras LNS). Evaluaciones del MOEA: 111 (reparaciones por reversión a factible: 102, validaciones internas de reparación: 713); total 120/120 (cortado por presupuesto de evaluaciones). Frente sobre vectores factibles únicos no dominados; hv_6d=None (HV 6D no calculado: sin punto de referencia 6D acordado y coste exponencial, se reporta hv_2d sobre el par fijo ('eficiencia_salas', 'fragilidad') con ref (1.1, 1.1)). Penalizaciones de individuos inválidos solo guían la búsqueda y nunca entran al frente; todas las soluciones del frente pasan validate() con 0 violaciones."
      },
      {
        "algoritmo": "NSGA-III",
        "seed": 42,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.530573,
        "hv_6d": null,
        "spacing": 0.003352,
        "改进_lns": 10,
        "runtime_s": 2.912,
        "todas_validas": true,
        "violaciones_max": 0,
        "nota": "NSGA-III (pop=21, 6 objetivos normalizados, genes enteros de dominio (day, block, room), UniformCrossover(0.75), mutación elemento a elemento (prob=0.85, prob_var=0.10), ref_dirs=Das-Dennis 6D n_partitions=2 → 21 direcciones, ReferenceDirectionSurvival). Semilla común: 9 factibles verificados (semilla CP-SAT + LNS breve cacheada y validada, 10 mejoras LNS). Evaluaciones del MOEA: 111 (reparaciones por reversión a factible: 101, validaciones internas de reparación: 690); total 120/120 (cortado por presupuesto de evaluaciones). Frente sobre vectores factibles únicos no dominados; hv_6d=None (HV 6D no calculado: sin punto de referencia 6D acordado y coste exponencial, se reporta hv_2d sobre el par fijo ('eficiencia_salas', 'fragilidad') con ref (1.1, 1.1)). Penalizaciones de individuos inválidos solo guían la búsqueda y nunca entran al frente; todas las soluciones del frente pasan validate() con 0 violaciones."
      },
      {
        "algoritmo": "RVEA",
        "seed": 42,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.530572,
        "hv_6d": null,
        "spacing": 0.001031,
        "改进_lns": 10,
        "runtime_s": 2.854,
        "todas_validas": true,
        "violaciones_max": 0,
        "nota": "RVEA (pop=21, 6 objetivos normalizados, genes enteros de dominio (day, block, room), UniformCrossover(0.75), mutación elemento a elemento (prob=0.85, prob_var=0.10), mismas 21 ref_dirs Das-Dennis 6D, alpha=2.0, adapt_freq=0.1, APDSurvival). Semilla común: 9 factibles verificados (semilla CP-SAT + LNS breve cacheada y validada, 10 mejoras LNS). Evaluaciones del MOEA: 111 (reparaciones por reversión a factible: 102, validaciones internas de reparación: 685); total 120/120 (cortado por presupuesto de evaluaciones). Frente sobre vectores factibles únicos no dominados; hv_6d=None (HV 6D no calculado: sin punto de referencia 6D acordado y coste exponencial, se reporta hv_2d sobre el par fijo ('eficiencia_salas', 'fragilidad') con ref (1.1, 1.1)). Penalizaciones de individuos inválidos solo guían la búsqueda y nunca entran al frente; todas las soluciones del frente pasan validate() con 0 violaciones."
      },
      {
        "algoritmo": "MOEA/D",
        "seed": 42,
        "evaluaciones": 120,
        "front_size": 5,
        "hv_2d": 0.530573,
        "hv_6d": null,
        "spacing": 0.003582,
        "改进_lns": 10,
        "runtime_s": 2.674,
        "todas_validas": true,
        "violaciones_max": 0,
        "nota": "MOEA/D (pop=21, 6 objetivos normalizados, genes enteros de dominio (day, block, room), UniformCrossover(0.75), mutación elemento a elemento (prob=0.85, prob_var=0.10), mismas 21 ref_dirs Das-Dennis 6D, descomposición PBI(theta=5.0), n_neighbors=7, prob_neighbor_mating=0.9; pymoo 0.6.1 exige ref_dirs explícitas para >3 objetivos). Semilla común: 9 factibles verificados (semilla CP-SAT + LNS breve cacheada y validada, 10 mejoras LNS). Evaluaciones del MOEA: 111 (reparaciones por reversión a factible: 89, validaciones internas de reparación: 617); total 120/120 (cortado por presupuesto de evaluaciones). Frente sobre vectores factibles únicos no dominados; hv_6d=None (HV 6D no calculado: sin punto de referencia 6D acordado y coste exponencial, se reporta hv_2d sobre el par fijo ('eficiencia_salas', 'fragilidad') con ref (1.1, 1.1)). Penalizaciones de individuos inválidos solo guían la búsqueda y nunca entran al frente; todas las soluciones del frente pasan validate() con 0 violaciones."
      }
    ],
    "resumen": {
      "total": 4,
      "todas_validas": true,
      "mejor_hv_2d": 0.530573,
      "mejor_algoritmo_hv_2d": "NSGA-II",
      "presupuestos": [
        120,
        120,
        120,
        120
      ]
    }
  },
  "moea_estadistico": {
    "meta": {
      "fecha_utc": "2026-12-30T03:51:57+00:00",
      "python": "3.12.2",
      "pymoo": "0.6.1.6",
      "ortools": "9.15.6755",
      "numpy": "2.4.6",
      "plataforma": "Linux-6.14.0-33-generic-x86_64-with-glibc2.39",
      "base_seed_instancia": 42,
      "runs_por_algoritmo": 31,
      "total_corridas": 124,
      "budget_evaluaciones": 120,
      "time_limit_s": 30.0,
      "algoritmos": [
        "NSGA-III",
        "SMS-EMOA",
        "MOEA/D",
        "RVEA"
      ],
      "objetivos": [
        "eficiencia_salas",
        "fragilidad"
      ],
      "hv_ref": [
        1.1,
        1.1
      ],
      "metodo": "31 ejecuciones independientes por algoritmo (semilla MOEA = 1..31) sobre la misma instancia sintética y el mismo pool factible validado (CP-SAT+LNS, 0 violaciones). Mismo presupuesto de 120 evaluaciones. Se reporta mediana/IQR/min/max y se construye un frente consolidado no dominado uniendo frentes de todas las corridas.",
      "limitacion": "Una sola instancia sintética (generate_instance, preparatoria de dos turnos, 61 sesiones, 11 aulas, 14 docentes), presupuesto corto de evaluaciones y un solo par de objetivos para HV (eficiencia_salas, fragilidad). El resultado no se generaliza a otras instancias ni a presupuestos largos. Para seed=42 se reutiliza un conjunto de 9 individuos factibles cacheado (producido por CP-SAT + LNS breve y revalidado con validate() en cada corrida), de modo que todas las métricas salvo runtime_s son reproducibles entre procesos; otras semillas calculan la semilla en vivo y pueden variar por el reloj de CP-SAT. El consolidado une corridas de una sola instancia sintética; no sustituye un estudio multi-instancia.",
      "runtime_total_s": 358.174,
      "pool_info": {
        "semilla_pool": 9,
        "evaluaciones_semilla": 9,
        "mejoras_lns": 10,
        "cpsat_status": "cpsat_lns_cache_validada",
        "tiempo_semilla_s": 0.146
      }
    },
    "corridas": [
      {
        "run": 1,
        "algoritmo": "NSGA-III",
        "seed_moea": 1,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5306058574291133,
        "spacing": 0.007581262583227828,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0376
      },
      {
        "run": 1,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 1,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305974472515176,
        "spacing": 0.003982541010956155,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.1124
      },
      {
        "run": 1,
        "algoritmo": "MOEA/D",
        "seed_moea": 1,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305994605169786,
        "spacing": 0.0021998137411726737,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.4731
      },
      {
        "run": 1,
        "algoritmo": "RVEA",
        "seed_moea": 1,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5309617334999425,
        "spacing": 0.00356912394511627,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6644
      },
      {
        "run": 2,
        "algoritmo": "NSGA-III",
        "seed_moea": 2,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0021967542114554356,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9448
      },
      {
        "run": 2,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 2,
        "evaluaciones": 120,
        "front_size": 5,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003423341387243786,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.064
      },
      {
        "run": 2,
        "algoritmo": "MOEA/D",
        "seed_moea": 2,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.004268145543577503,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6667
      },
      {
        "run": 2,
        "algoritmo": "RVEA",
        "seed_moea": 2,
        "evaluaciones": 120,
        "front_size": 11,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0014848851302690616,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9787
      },
      {
        "run": 3,
        "algoritmo": "NSGA-III",
        "seed_moea": 3,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0015128777536617063,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.1102
      },
      {
        "run": 3,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 3,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.0034404217652233803,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.074
      },
      {
        "run": 3,
        "algoritmo": "MOEA/D",
        "seed_moea": 3,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0032960704235647864,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7882
      },
      {
        "run": 3,
        "algoritmo": "RVEA",
        "seed_moea": 3,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.530962520517846,
        "spacing": 0.003253891027057339,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6924
      },
      {
        "run": 4,
        "algoritmo": "NSGA-III",
        "seed_moea": 4,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.0032394660821608587,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.1633
      },
      {
        "run": 4,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 4,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5313046020909125,
        "spacing": 0.0008901839259593516,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0078
      },
      {
        "run": 4,
        "algoritmo": "MOEA/D",
        "seed_moea": 4,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.004392904855579869,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.4499
      },
      {
        "run": 4,
        "algoritmo": "RVEA",
        "seed_moea": 4,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5305783791677723,
        "spacing": 0.003136847365715761,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8822
      },
      {
        "run": 5,
        "algoritmo": "NSGA-III",
        "seed_moea": 5,
        "evaluaciones": 120,
        "front_size": 11,
        "hv_2d": 0.5327055162152902,
        "spacing": 0.002993467982621303,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8099
      },
      {
        "run": 5,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 5,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0032121012907876468,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9004
      },
      {
        "run": 5,
        "algoritmo": "MOEA/D",
        "seed_moea": 5,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305723360894905,
        "spacing": 0.009049110403491708,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.4651
      },
      {
        "run": 5,
        "algoritmo": "RVEA",
        "seed_moea": 5,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5306007005963437,
        "spacing": 0.002822003980881832,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7611
      },
      {
        "run": 6,
        "algoritmo": "NSGA-III",
        "seed_moea": 6,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5305724227209859,
        "spacing": 0.0037337211991636194,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9432
      },
      {
        "run": 6,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 6,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0025810868529638213,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0207
      },
      {
        "run": 6,
        "algoritmo": "MOEA/D",
        "seed_moea": 6,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305754865527725,
        "spacing": 0.0031925099882000596,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7292
      },
      {
        "run": 6,
        "algoritmo": "RVEA",
        "seed_moea": 6,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305791232153914,
        "spacing": 0.003732470998618453,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6026
      },
      {
        "run": 7,
        "algoritmo": "NSGA-III",
        "seed_moea": 7,
        "evaluaciones": 120,
        "front_size": 5,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.0035816583409818965,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8363
      },
      {
        "run": 7,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 7,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305788128567306,
        "spacing": 0.003133799317316365,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0035
      },
      {
        "run": 7,
        "algoritmo": "MOEA/D",
        "seed_moea": 7,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0032615737264063754,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.3874
      },
      {
        "run": 7,
        "algoritmo": "RVEA",
        "seed_moea": 7,
        "evaluaciones": 120,
        "front_size": 13,
        "hv_2d": 0.5313046020909125,
        "spacing": 0.002640644657102242,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9022
      },
      {
        "run": 8,
        "algoritmo": "NSGA-III",
        "seed_moea": 8,
        "evaluaciones": 120,
        "front_size": 13,
        "hv_2d": 0.5305903530488548,
        "spacing": 0.005126153163285674,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8657
      },
      {
        "run": 8,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 8,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003366190345918714,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0573
      },
      {
        "run": 8,
        "algoritmo": "MOEA/D",
        "seed_moea": 8,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.004296476777270502,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.4693
      },
      {
        "run": 8,
        "algoritmo": "RVEA",
        "seed_moea": 8,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5306222291872883,
        "spacing": 0.002385435837151307,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6219
      },
      {
        "run": 9,
        "algoritmo": "NSGA-III",
        "seed_moea": 9,
        "evaluaciones": 120,
        "front_size": 5,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.0035816583409818965,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9202
      },
      {
        "run": 9,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 9,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305955539281592,
        "spacing": 0.001953952709103455,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.1229
      },
      {
        "run": 9,
        "algoritmo": "MOEA/D",
        "seed_moea": 9,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305770970747894,
        "spacing": 0.002278599630285115,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7965
      },
      {
        "run": 9,
        "algoritmo": "RVEA",
        "seed_moea": 9,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003649902162003931,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7849
      },
      {
        "run": 10,
        "algoritmo": "NSGA-III",
        "seed_moea": 10,
        "evaluaciones": 120,
        "front_size": 5,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003423341387243786,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0346
      },
      {
        "run": 10,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 10,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305992823377834,
        "spacing": 0.004964007520051063,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9845
      },
      {
        "run": 10,
        "algoritmo": "MOEA/D",
        "seed_moea": 10,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.004166549368812936,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6623
      },
      {
        "run": 10,
        "algoritmo": "RVEA",
        "seed_moea": 10,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305990261503813,
        "spacing": 0.0016438248037738583,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9638
      },
      {
        "run": 11,
        "algoritmo": "NSGA-III",
        "seed_moea": 11,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.004169781117208931,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9505
      },
      {
        "run": 11,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 11,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.003957671674610065,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9108
      },
      {
        "run": 11,
        "algoritmo": "MOEA/D",
        "seed_moea": 11,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.003545241889600783,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6831
      },
      {
        "run": 11,
        "algoritmo": "RVEA",
        "seed_moea": 11,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.00749088368432981,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9229
      },
      {
        "run": 12,
        "algoritmo": "NSGA-III",
        "seed_moea": 12,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305745782507753,
        "spacing": 0.002067854428062531,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8979
      },
      {
        "run": 12,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 12,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003440305227145263,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7737
      },
      {
        "run": 12,
        "algoritmo": "MOEA/D",
        "seed_moea": 12,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0038650156957362436,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6991
      },
      {
        "run": 12,
        "algoritmo": "RVEA",
        "seed_moea": 12,
        "evaluaciones": 120,
        "front_size": 11,
        "hv_2d": 0.5306080497905752,
        "spacing": 0.0040929677700017155,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6181
      },
      {
        "run": 13,
        "algoritmo": "NSGA-III",
        "seed_moea": 13,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5309894453474318,
        "spacing": 0.0031172476329282355,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8735
      },
      {
        "run": 13,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 13,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003210474449899468,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.026
      },
      {
        "run": 13,
        "algoritmo": "MOEA/D",
        "seed_moea": 13,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.0027634971743644167,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8673
      },
      {
        "run": 13,
        "algoritmo": "RVEA",
        "seed_moea": 13,
        "evaluaciones": 120,
        "front_size": 12,
        "hv_2d": 0.530684638463385,
        "spacing": 0.002959178126535785,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.691
      },
      {
        "run": 14,
        "algoritmo": "NSGA-III",
        "seed_moea": 14,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.004054284928410189,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8876
      },
      {
        "run": 14,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 14,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305907176186354,
        "spacing": 0.005052668125140094,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9329
      },
      {
        "run": 14,
        "algoritmo": "MOEA/D",
        "seed_moea": 14,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5305783791677723,
        "spacing": 0.00141912431383399,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6277
      },
      {
        "run": 14,
        "algoritmo": "RVEA",
        "seed_moea": 14,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.0034669763974212054,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6304
      },
      {
        "run": 15,
        "algoritmo": "NSGA-III",
        "seed_moea": 15,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0006658782405337125,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9054
      },
      {
        "run": 15,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 15,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305737508934207,
        "spacing": 0.0021604570754996132,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0141
      },
      {
        "run": 15,
        "algoritmo": "MOEA/D",
        "seed_moea": 15,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0033666186612201993,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6132
      },
      {
        "run": 15,
        "algoritmo": "RVEA",
        "seed_moea": 15,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305725203010015,
        "spacing": 0.004070190617577842,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8418
      },
      {
        "run": 16,
        "algoritmo": "NSGA-III",
        "seed_moea": 16,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.0033140684805134215,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8966
      },
      {
        "run": 16,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 16,
        "evaluaciones": 120,
        "front_size": 11,
        "hv_2d": 0.5305831732377987,
        "spacing": 0.003978637723486264,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9944
      },
      {
        "run": 16,
        "algoritmo": "MOEA/D",
        "seed_moea": 16,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003443150742377302,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6839
      },
      {
        "run": 16,
        "algoritmo": "RVEA",
        "seed_moea": 16,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5342919647879645,
        "spacing": 0.003979004417350832,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.5115
      },
      {
        "run": 17,
        "algoritmo": "NSGA-III",
        "seed_moea": 17,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.000829827150489469,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0136
      },
      {
        "run": 17,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 17,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0033734427313891276,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9325
      },
      {
        "run": 17,
        "algoritmo": "MOEA/D",
        "seed_moea": 17,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003617167128637589,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6213
      },
      {
        "run": 17,
        "algoritmo": "RVEA",
        "seed_moea": 17,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305788991427629,
        "spacing": 0.003080676215546292,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7676
      },
      {
        "run": 18,
        "algoritmo": "NSGA-III",
        "seed_moea": 18,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0042392446358138144,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7562
      },
      {
        "run": 18,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 18,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305824725059273,
        "spacing": 0.004706132472335663,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0808
      },
      {
        "run": 18,
        "algoritmo": "MOEA/D",
        "seed_moea": 18,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5331324013458603,
        "spacing": 0.0013343969421790978,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6879
      },
      {
        "run": 18,
        "algoritmo": "RVEA",
        "seed_moea": 18,
        "evaluaciones": 120,
        "front_size": 11,
        "hv_2d": 0.5314088055626774,
        "spacing": 0.0028388189272545265,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7477
      },
      {
        "run": 19,
        "algoritmo": "NSGA-III",
        "seed_moea": 19,
        "evaluaciones": 120,
        "front_size": 5,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003423341387243786,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0694
      },
      {
        "run": 19,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 19,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.006154855141907904,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0595
      },
      {
        "run": 19,
        "algoritmo": "MOEA/D",
        "seed_moea": 19,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0016874338582628615,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7084
      },
      {
        "run": 19,
        "algoritmo": "RVEA",
        "seed_moea": 19,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.00484151084585681,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7332
      },
      {
        "run": 20,
        "algoritmo": "NSGA-III",
        "seed_moea": 20,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5306043826607755,
        "spacing": 0.0025860431477367388,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9395
      },
      {
        "run": 20,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 20,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.530583210335212,
        "spacing": 0.0036063451272458575,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9708
      },
      {
        "run": 20,
        "algoritmo": "MOEA/D",
        "seed_moea": 20,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305791232153914,
        "spacing": 0.002899459055076932,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6766
      },
      {
        "run": 20,
        "algoritmo": "RVEA",
        "seed_moea": 20,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003305501032245594,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0714
      },
      {
        "run": 21,
        "algoritmo": "NSGA-III",
        "seed_moea": 21,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.004150209779479868,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0126
      },
      {
        "run": 21,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 21,
        "evaluaciones": 120,
        "front_size": 11,
        "hv_2d": 0.5305775307637477,
        "spacing": 0.0019038242554370165,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.983
      },
      {
        "run": 21,
        "algoritmo": "MOEA/D",
        "seed_moea": 21,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0035246228369026893,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7375
      },
      {
        "run": 21,
        "algoritmo": "RVEA",
        "seed_moea": 21,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5309215530949024,
        "spacing": 0.002221658139247681,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7468
      },
      {
        "run": 22,
        "algoritmo": "NSGA-III",
        "seed_moea": 22,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5309104065180262,
        "spacing": 0.0033013207266840284,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9944
      },
      {
        "run": 22,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 22,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.0036934679669720647,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9935
      },
      {
        "run": 22,
        "algoritmo": "MOEA/D",
        "seed_moea": 22,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.006957932156453831,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8964
      },
      {
        "run": 22,
        "algoritmo": "RVEA",
        "seed_moea": 22,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5321632901232057,
        "spacing": 0.006177015941305358,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9353
      },
      {
        "run": 23,
        "algoritmo": "NSGA-III",
        "seed_moea": 23,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305848628176986,
        "spacing": 0.001430399626859246,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9728
      },
      {
        "run": 23,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 23,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.0035178059241900437,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0519
      },
      {
        "run": 23,
        "algoritmo": "MOEA/D",
        "seed_moea": 23,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003443150742377302,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.809
      },
      {
        "run": 23,
        "algoritmo": "RVEA",
        "seed_moea": 23,
        "evaluaciones": 120,
        "front_size": 5,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.0035816583409818965,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6162
      },
      {
        "run": 24,
        "algoritmo": "NSGA-III",
        "seed_moea": 24,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.00117791155053199,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9985
      },
      {
        "run": 24,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 24,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305857688210379,
        "spacing": 0.0016772476819286312,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.1485
      },
      {
        "run": 24,
        "algoritmo": "MOEA/D",
        "seed_moea": 24,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305951202392009,
        "spacing": 0.00122243267341604,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7135
      },
      {
        "run": 24,
        "algoritmo": "RVEA",
        "seed_moea": 24,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.0034118133122223774,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6543
      },
      {
        "run": 25,
        "algoritmo": "NSGA-III",
        "seed_moea": 25,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.530919974328909,
        "spacing": 0.004093382991499366,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0483
      },
      {
        "run": 25,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 25,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305912738406688,
        "spacing": 0.004811462763636848,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9558
      },
      {
        "run": 25,
        "algoritmo": "MOEA/D",
        "seed_moea": 25,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5309045319991236,
        "spacing": 0.0046062008327632095,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8156
      },
      {
        "run": 25,
        "algoritmo": "RVEA",
        "seed_moea": 25,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5306324276541978,
        "spacing": 0.005649099038002613,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9541
      },
      {
        "run": 26,
        "algoritmo": "NSGA-III",
        "seed_moea": 26,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.004062596192247623,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8162
      },
      {
        "run": 26,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 26,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5305825330948258,
        "spacing": 0.004051568676781059,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.1442
      },
      {
        "run": 26,
        "algoritmo": "MOEA/D",
        "seed_moea": 26,
        "evaluaciones": 120,
        "front_size": 5,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003423341387243786,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7805
      },
      {
        "run": 26,
        "algoritmo": "RVEA",
        "seed_moea": 26,
        "evaluaciones": 120,
        "front_size": 11,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.004579399191482178,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7388
      },
      {
        "run": 27,
        "algoritmo": "NSGA-III",
        "seed_moea": 27,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5306058727889306,
        "spacing": 0.003719044737941914,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9615
      },
      {
        "run": 27,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 27,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003441860703802194,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0825
      },
      {
        "run": 27,
        "algoritmo": "MOEA/D",
        "seed_moea": 27,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305784654538046,
        "spacing": 0.0016867048429320723,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8274
      },
      {
        "run": 27,
        "algoritmo": "RVEA",
        "seed_moea": 27,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5313205262884604,
        "spacing": 0.00426495919752566,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.8765
      },
      {
        "run": 28,
        "algoritmo": "NSGA-III",
        "seed_moea": 28,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5305901000636292,
        "spacing": 0.004686229888537189,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0129
      },
      {
        "run": 28,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 28,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0031440873120220053,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.2438
      },
      {
        "run": 28,
        "algoritmo": "MOEA/D",
        "seed_moea": 28,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0030972176420801735,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7279
      },
      {
        "run": 28,
        "algoritmo": "RVEA",
        "seed_moea": 28,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5321581563047959,
        "spacing": 0.004345328141255219,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.0563
      },
      {
        "run": 29,
        "algoritmo": "NSGA-III",
        "seed_moea": 29,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305723685098662,
        "spacing": 0.0037608802823675316,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9877
      },
      {
        "run": 29,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 29,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003548700189459721,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.2124
      },
      {
        "run": 29,
        "algoritmo": "MOEA/D",
        "seed_moea": 29,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.005067106200179773,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.6052
      },
      {
        "run": 29,
        "algoritmo": "RVEA",
        "seed_moea": 29,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305999732638199,
        "spacing": 0.003302114787232477,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.5323
      },
      {
        "run": 30,
        "algoritmo": "NSGA-III",
        "seed_moea": 30,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.0038713606055960624,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9748
      },
      {
        "run": 30,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 30,
        "evaluaciones": 120,
        "front_size": 7,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003598119830402075,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.053
      },
      {
        "run": 30,
        "algoritmo": "MOEA/D",
        "seed_moea": 30,
        "evaluaciones": 120,
        "front_size": 6,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003443150742377302,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.5827
      },
      {
        "run": 30,
        "algoritmo": "RVEA",
        "seed_moea": 30,
        "evaluaciones": 120,
        "front_size": 10,
        "hv_2d": 0.5327312232080144,
        "spacing": 0.002420799550892685,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7006
      },
      {
        "run": 31,
        "algoritmo": "NSGA-III",
        "seed_moea": 31,
        "evaluaciones": 120,
        "front_size": 5,
        "hv_2d": 0.5305721787709469,
        "spacing": 0.003423341387243786,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9142
      },
      {
        "run": 31,
        "algoritmo": "SMS-EMOA",
        "seed_moea": 31,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.531662660225748,
        "spacing": 0.0010609118480167448,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 3.1528
      },
      {
        "run": 31,
        "algoritmo": "MOEA/D",
        "seed_moea": 31,
        "evaluaciones": 120,
        "front_size": 8,
        "hv_2d": 0.5306765590932033,
        "spacing": 0.0030526268901637033,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.7473
      },
      {
        "run": 31,
        "algoritmo": "RVEA",
        "seed_moea": 31,
        "evaluaciones": 120,
        "front_size": 9,
        "hv_2d": 0.5305726124599052,
        "spacing": 0.0010640162123609425,
        "todas_validas": true,
        "violaciones_max": 0,
        "runtime_s": 2.9901
      }
    ],
    "resumen": {
      "NSGA-III": {
        "hv_2d": {
          "n": 31,
          "mean": 0.530682,
          "median": 0.530573,
          "std": 0.000385,
          "min": 0.530572,
          "max": 0.532706,
          "q1": 0.530572,
          "q3": 0.53059,
          "iqr": 1.8e-05
        },
        "spacing": {
          "n": 31,
          "mean": 0.003326,
          "median": 0.003423,
          "std": 0.001349,
          "min": 0.000666,
          "max": 0.007581,
          "q1": 0.00279,
          "q3": 0.004058,
          "iqr": 0.001269
        },
        "front_size": {
          "n": 31,
          "mean": 8.0,
          "median": 8.0,
          "std": 1.91766,
          "min": 5.0,
          "max": 13.0,
          "q1": 7.0,
          "q3": 9.0,
          "iqr": 2.0
        },
        "runtime_s": {
          "n": 31,
          "mean": 2.953223,
          "median": 2.9505,
          "std": 0.088591,
          "min": 2.7562,
          "max": 3.1633,
          "q1": 2.89725,
          "q3": 3.01275,
          "iqr": 0.1155
        },
        "todas_validas": true
      },
      "SMS-EMOA": {
        "hv_2d": {
          "n": 31,
          "mean": 0.530637,
          "median": 0.530573,
          "std": 0.000227,
          "min": 0.530572,
          "max": 0.531663,
          "q1": 0.530572,
          "q3": 0.530584,
          "iqr": 1.2e-05
        },
        "spacing": {
          "n": 31,
          "mean": 0.003388,
          "median": 0.00344,
          "std": 0.00113,
          "min": 0.00089,
          "max": 0.006155,
          "q1": 0.003139,
          "q3": 0.003968,
          "iqr": 0.000829
        },
        "front_size": {
          "n": 31,
          "mean": 8.193548,
          "median": 8.0,
          "std": 1.468362,
          "min": 5.0,
          "max": 11.0,
          "q1": 7.0,
          "q3": 9.0,
          "iqr": 2.0
        },
        "runtime_s": {
          "n": 31,
          "mean": 3.034335,
          "median": 3.026,
          "std": 0.095056,
          "min": 2.7737,
          "max": 3.2438,
          "q1": 2.98375,
          "q3": 3.08165,
          "iqr": 0.0979
        },
        "todas_validas": true
      },
      "MOEA/D": {
        "hv_2d": {
          "n": 31,
          "mean": 0.530671,
          "median": 0.530572,
          "std": 0.000453,
          "min": 0.530572,
          "max": 0.533132,
          "q1": 0.530572,
          "q3": 0.530578,
          "iqr": 6e-06
        },
        "spacing": {
          "n": 31,
          "mean": 0.00348,
          "median": 0.003423,
          "std": 0.00155,
          "min": 0.001222,
          "max": 0.009049,
          "q1": 0.002831,
          "q3": 0.004016,
          "iqr": 0.001184
        },
        "front_size": {
          "n": 31,
          "mean": 7.387097,
          "median": 7.0,
          "std": 1.287093,
          "min": 5.0,
          "max": 10.0,
          "q1": 6.0,
          "q3": 8.0,
          "iqr": 2.0
        },
        "runtime_s": {
          "n": 31,
          "mean": 2.677394,
          "median": 2.6879,
          "std": 0.125328,
          "min": 2.3874,
          "max": 2.8964,
          "q1": 2.61725,
          "q3": 2.7639,
          "iqr": 0.14665
        },
        "todas_validas": true
      },
      "RVEA": {
        "hv_2d": {
          "n": 31,
          "mean": 0.530987,
          "median": 0.5306,
          "std": 0.000812,
          "min": 0.530572,
          "max": 0.534292,
          "q1": 0.530573,
          "q3": 0.530962,
          "iqr": 0.00039
        },
        "spacing": {
          "n": 31,
          "mean": 0.003531,
          "median": 0.003412,
          "std": 0.001305,
          "min": 0.001064,
          "max": 0.007491,
          "q1": 0.00283,
          "q3": 0.004082,
          "iqr": 0.001251
        },
        "front_size": {
          "n": 31,
          "mean": 8.677419,
          "median": 9.0,
          "std": 1.890334,
          "min": 5.0,
          "max": 13.0,
          "q1": 7.0,
          "q3": 10.0,
          "iqr": 3.0
        },
        "runtime_s": {
          "n": 31,
          "mean": 2.780358,
          "median": 2.7477,
          "std": 0.151868,
          "min": 2.5115,
          "max": 3.0714,
          "q1": 2.65935,
          "q3": 2.91255,
          "iqr": 0.2532
        },
        "todas_validas": true
      }
    },
    "ranking": {
      "mejor_hv_mediana": [
        "RVEA",
        "NSGA-III",
        "SMS-EMOA",
        "MOEA/D"
      ],
      "mejor_spacing_mediana": [
        "RVEA",
        "NSGA-III",
        "MOEA/D",
        "SMS-EMOA"
      ]
    },
    "frente_consolidado": {
      "size": 103,
      "hv_2d": 0.534737,
      "hv_ref": [
        1.1,
        1.1
      ],
      "objetivos": [
        "eficiencia_salas",
        "fragilidad"
      ],
      "soluciones": [
        {
          "objective_vector": [
            0.05954415954415954,
            0.23027375201288244,
            0.20761494252873564,
            0.05895871545176089,
            0.47193761384335153,
            0.2571428571428571
          ],
          "algoritmo": "NSGA-III",
          "run": 13,
          "seed_moea": 13
        },
        {
          "objective_vector": [
            0.06953828828828829,
            0.24154589371980675,
            0.20833333333333334,
            0.051308021657377884,
            0.47195770384656593,
            0.2610119047619047
          ],
          "algoritmo": "RVEA",
          "run": 21,
          "seed_moea": 21
        },
        {
          "objective_vector": [
            0.0700280112044818,
            0.23510466988727857,
            0.21408045977011494,
            0.051308021657377884,
            0.47195770384656593,
            0.2642857142857143
          ],
          "algoritmo": "RVEA",
          "run": 1,
          "seed_moea": 1
        },
        {
          "objective_vector": [
            0.06210826210826211,
            0.22544283413848631,
            0.21695402298850575,
            0.051308021657377884,
            0.4722108378870674,
            0.25783730158730156
          ],
          "algoritmo": "RVEA",
          "run": 1,
          "seed_moea": 1
        },
        {
          "objective_vector": [
            0.06966033390903857,
            0.23027375201288244,
            0.20833333333333334,
            0.052446841924528934,
            0.4723554859102111,
            0.260813492063492
          ],
          "algoritmo": "NSGA-III",
          "run": 8,
          "seed_moea": 8
        },
        {
          "objective_vector": [
            0.06342434584755403,
            0.2318840579710145,
            0.2025862068965517,
            0.05895871545176089,
            0.4723554859102111,
            0.2622023809523809
          ],
          "algoritmo": "RVEA",
          "run": 1,
          "seed_moea": 1
        },
        {
          "objective_vector": [
            0.07196315486470926,
            0.22705314009661837,
            0.21336206896551724,
            0.051308021657377884,
            0.4723554859102111,
            0.2623412698412698
          ],
          "algoritmo": "NSGA-III",
          "run": 20,
          "seed_moea": 20
        },
        {
          "objective_vector": [
            0.06363105662580269,
            0.23027375201288244,
            0.19899425287356323,
            0.06051800409166196,
            0.4723554859102111,
            0.2624801587301587
          ],
          "algoritmo": "NSGA-III",
          "run": 8,
          "seed_moea": 8
        },
        {
          "objective_vector": [
            0.06963470319634703,
            0.23510466988727857,
            0.20402298850574713,
            0.051308021657377884,
            0.4723554859102111,
            0.2630952380952381
          ],
          "algoritmo": "NSGA-III",
          "run": 29,
          "seed_moea": 29
        },
        {
          "objective_vector": [
            0.0714699074074074,
            0.2318840579710145,
            0.1867816091954023,
            0.051308021657377884,
            0.4723554859102111,
            0.26378968253968255
          ],
          "algoritmo": "SMS-EMOA",
          "run": 17,
          "seed_moea": 17
        },
        {
          "objective_vector": [
            0.06770833333333333,
            0.2318840579710145,
            0.20545977011494254,
            0.051308021657377884,
            0.4723554859102111,
            0.26378968253968255
          ],
          "algoritmo": "NSGA-III",
          "run": 21,
          "seed_moea": 21
        },
        {
          "objective_vector": [
            0.06253585771658061,
            0.22705314009661837,
            0.19827586206896552,
            0.05895871545176089,
            0.4723554859102111,
            0.2638690476190476
          ],
          "algoritmo": "MOEA/D",
          "run": 1,
          "seed_moea": 1
        },
        {
          "objective_vector": [
            0.07260435038212816,
            0.23027375201288244,
            0.20833333333333334,
            0.051308021657377884,
            0.4723554859102111,
            0.2640873015873016
          ],
          "algoritmo": "NSGA-III",
          "run": 27,
          "seed_moea": 27
        },
        {
          "objective_vector": [
            0.06421232876712328,
            0.23027375201288244,
            0.20977011494252873,
            0.051308021657377884,
            0.4723554859102111,
            0.2642857142857143
          ],
          "algoritmo": "MOEA/D",
          "run": 2,
          "seed_moea": 2
        },
        {
          "objective_vector": [
            0.06036972848064703,
            0.23510466988727857,
            0.19181034482758622,
            0.051308021657377884,
            0.4723554859102111,
            0.2646825396825397
          ],
          "algoritmo": "SMS-EMOA",
          "run": 18,
          "seed_moea": 18
        },
        {
          "objective_vector": [
            0.06539351851851852,
            0.23027375201288244,
            0.20833333333333334,
            0.051308021657377884,
            0.4723554859102111,
            0.2646825396825397
          ],
          "algoritmo": "SMS-EMOA",
          "run": 27,
          "seed_moea": 27
        },
        {
          "objective_vector": [
            0.07687894434882386,
            0.22544283413848631,
            0.21192528735632185,
            0.052446841924528934,
            0.4723554859102111,
            0.26498015873015873
          ],
          "algoritmo": "SMS-EMOA",
          "run": 6,
          "seed_moea": 6
        },
        {
          "objective_vector": [
            0.07570523891767415,
            0.23027375201288244,
            0.21408045977011494,
            0.04875401259632728,
            0.4723554859102111,
            0.26498015873015873
          ],
          "algoritmo": "NSGA-III",
          "run": 18,
          "seed_moea": 18
        },
        {
          "objective_vector": [
            0.07196315486470926,
            0.2222222222222222,
            0.21408045977011494,
            0.051308021657377884,
            0.4723554859102111,
            0.2656746031746032
          ],
          "algoritmo": "SMS-EMOA",
          "run": 30,
          "seed_moea": 30
        },
        {
          "objective_vector": [
            0.0730593607305936,
            0.22705314009661837,
            0.20977011494252873,
            0.051308021657377884,
            0.4723554859102111,
            0.26587301587301587
          ],
          "algoritmo": "NSGA-III",
          "run": 6,
          "seed_moea": 6
        },
        {
          "objective_vector": [
            0.06091954022988506,
            0.23027375201288244,
            0.1968390804597701,
            0.051308021657377884,
            0.4723554859102111,
            0.26587301587301587
          ],
          "algoritmo": "RVEA",
          "run": 9,
          "seed_moea": 9
        },
        {
          "objective_vector": [
            0.07045840407470289,
            0.22705314009661837,
            0.24568965517241378,
            0.04875401259632728,
            0.4723554859102111,
            0.26587301587301587
          ],
          "algoritmo": "RVEA",
          "run": 11,
          "seed_moea": 11
        },
        {
          "objective_vector": [
            0.06845753899480068,
            0.23027375201288244,
            0.21192528735632185,
            0.051308021657377884,
            0.4726287099539269,
            0.26130952380952377
          ],
          "algoritmo": "SMS-EMOA",
          "run": 1,
          "seed_moea": 1
        },
        {
          "objective_vector": [
            0.06119571347997744,
            0.23510466988727857,
            0.20330459770114942,
            0.05895871545176089,
            0.4726287099539269,
            0.2616468253968254
          ],
          "algoritmo": "RVEA",
          "run": 6,
          "seed_moea": 6
        },
        {
          "objective_vector": [
            0.06335616438356165,
            0.2222222222222222,
            0.20689655172413793,
            0.051308021657377884,
            0.4726287099539269,
            0.2620039682539682
          ],
          "algoritmo": "RVEA",
          "run": 1,
          "seed_moea": 1
        },
        {
          "objective_vector": [
            0.06342434584755403,
            0.2318840579710145,
            0.20114942528735633,
            0.05895871545176089,
            0.4726287099539269,
            0.2622023809523809
          ],
          "algoritmo": "SMS-EMOA",
          "run": 8,
          "seed_moea": 8
        },
        {
          "objective_vector": [
            0.06031468531468531,
            0.23510466988727857,
            0.20043103448275862,
            0.05895871545176089,
            0.4726287099539269,
            0.2622023809523809
          ],
          "algoritmo": "RVEA",
          "run": 11,
          "seed_moea": 11
        },
        {
          "objective_vector": [
            0.06345177664974619,
            0.23027375201288244,
            0.20330459770114942,
            0.051308021657377884,
            0.4726287099539269,
            0.2622023809523809
          ],
          "algoritmo": "SMS-EMOA",
          "run": 16,
          "seed_moea": 16
        },
        {
          "objective_vector": [
            0.060814687320711415,
            0.2318840579710145,
            0.20689655172413793,
            0.04875401259632728,
            0.4726287099539269,
            0.2622023809523809
          ],
          "algoritmo": "SMS-EMOA",
          "run": 27,
          "seed_moea": 27
        },
        {
          "objective_vector": [
            0.06029579067121729,
            0.23027375201288244,
            0.21192528735632185,
            0.051308021657377884,
            0.4726287099539269,
            0.26289682539682535
          ],
          "algoritmo": "RVEA",
          "run": 31,
          "seed_moea": 31
        },
        {
          "objective_vector": [
            0.057451649601820254,
            0.23027375201288244,
            0.21192528735632185,
            0.05895871545176089,
            0.4726287099539269,
            0.26309523809523805
          ],
          "algoritmo": "RVEA",
          "run": 13,
          "seed_moea": 13
        },
        {
          "objective_vector": [
            0.06942102304665543,
            0.22544283413848631,
            0.1896551724137931,
            0.051308021657377884,
            0.4726287099539269,
            0.2636706349206349
          ],
          "algoritmo": "RVEA",
          "run": 27,
          "seed_moea": 27
        },
        {
          "objective_vector": [
            0.05748122472559214,
            0.22705314009661837,
            0.19468390804597702,
            0.051308021657377884,
            0.4726287099539269,
            0.2637896825396825
          ],
          "algoritmo": "RVEA",
          "run": 14,
          "seed_moea": 14
        },
        {
          "objective_vector": [
            0.05880665519219736,
            0.22705314009661837,
            0.20689655172413793,
            0.04875401259632728,
            0.4726287099539269,
            0.2638690476190476
          ],
          "algoritmo": "RVEA",
          "run": 5,
          "seed_moea": 5
        },
        {
          "objective_vector": [
            0.05923344947735192,
            0.2222222222222222,
            0.1925287356321839,
            0.051308021657377884,
            0.4726287099539269,
            0.26456349206349206
          ],
          "algoritmo": "NSGA-III",
          "run": 3,
          "seed_moea": 3
        },
        {
          "objective_vector": [
            0.0714699074074074,
            0.2318840579710145,
            0.1853448275862069,
            0.051308021657377884,
            0.47264009428908177,
            0.2658730158730158
          ],
          "algoritmo": "SMS-EMOA",
          "run": 26,
          "seed_moea": 26
        },
        {
          "objective_vector": [
            0.06684027777777778,
            0.23349436392914655,
            0.1867816091954023,
            0.051308021657377884,
            0.4726742472945462,
            0.2649801587301587
          ],
          "algoritmo": "NSGA-III",
          "run": 26,
          "seed_moea": 26
        },
        {
          "objective_vector": [
            0.06379310344827586,
            0.22544283413848631,
            0.20689655172413793,
            0.051308021657377884,
            0.4728028233151184,
            0.25950396825396826
          ],
          "algoritmo": "NSGA-III",
          "run": 27,
          "seed_moea": 27
        },
        {
          "objective_vector": [
            0.06060606060606061,
            0.22544283413848631,
            0.21910919540229884,
            0.051308021657377884,
            0.4729133183327976,
            0.2640873015873016
          ],
          "algoritmo": "SMS-EMOA",
          "run": 1,
          "seed_moea": 1
        },
        {
          "objective_vector": [
            0.05722713864306785,
            0.23027375201288244,
            0.17097701149425287,
            0.051308021657377884,
            0.4729133183327976,
            0.266984126984127
          ],
          "algoritmo": "SMS-EMOA",
          "run": 19,
          "seed_moea": 19
        },
        {
          "objective_vector": [
            0.05696559503666102,
            0.22544283413848631,
            0.21192528735632185,
            0.051308021657377884,
            0.47292470266795245,
            0.26587301587301587
          ],
          "algoritmo": "NSGA-III",
          "run": 11,
          "seed_moea": 11
        },
        {
          "objective_vector": [
            0.0567986230636833,
            0.23027375201288244,
            0.20617816091954022,
            0.05640970366511275,
            0.47292470266795245,
            0.26628968253968255
          ],
          "algoritmo": "RVEA",
          "run": 5,
          "seed_moea": 5
        },
        {
          "objective_vector": [
            0.06626157407407407,
            0.24154589371980675,
            0.1853448275862069,
            0.051308021657377884,
            0.47292470266795245,
            0.26650793650793647
          ],
          "algoritmo": "SMS-EMOA",
          "run": 16,
          "seed_moea": 16
        },
        {
          "objective_vector": [
            0.05583756345177665,
            0.23027375201288244,
            0.20402298850574713,
            0.051308021657377884,
            0.47293608700310724,
            0.2642857142857143
          ],
          "algoritmo": "SMS-EMOA",
          "run": 23,
          "seed_moea": 23
        },
        {
          "objective_vector": [
            0.055162241887905604,
            0.23510466988727857,
            0.17672413793103448,
            0.05895871545176089,
            0.4729474713382621,
            0.259563492063492
          ],
          "algoritmo": "RVEA",
          "run": 22,
          "seed_moea": 22
        },
        {
          "objective_vector": [
            0.06538237011091652,
            0.23510466988727857,
            0.20474137931034483,
            0.051308021657377884,
            0.4729474713382621,
            0.2599206349206349
          ],
          "algoritmo": "RVEA",
          "run": 29,
          "seed_moea": 29
        },
        {
          "objective_vector": [
            0.06304728546409807,
            0.2318840579710145,
            0.20474137931034483,
            0.05895871545176089,
            0.4729474713382621,
            0.2622023809523809
          ],
          "algoritmo": "RVEA",
          "run": 12,
          "seed_moea": 12
        },
        {
          "objective_vector": [
            0.05839002267573696,
            0.22383252818035426,
            0.23419540229885058,
            0.051308021657377884,
            0.4729474713382621,
            0.2686507936507936
          ],
          "algoritmo": "MOEA/D",
          "run": 19,
          "seed_moea": 19
        },
        {
          "objective_vector": [
            0.06678082191780822,
            0.2318840579710145,
            0.20114942528735633,
            0.051308021657377884,
            0.4730465820207864,
            0.2623412698412698
          ],
          "algoritmo": "RVEA",
          "run": 18,
          "seed_moea": 18
        },
        {
          "objective_vector": [
            0.06828703703703703,
            0.22705314009661837,
            0.20186781609195403,
            0.051308021657377884,
            0.4730465820207864,
            0.26323412698412696
          ],
          "algoritmo": "NSGA-III",
          "run": 24,
          "seed_moea": 24
        },
        {
          "objective_vector": [
            0.06876061120543293,
            0.23027375201288244,
            0.20617816091954022,
            0.04875401259632728,
            0.4730465820207864,
            0.26656746031746026
          ],
          "algoritmo": "RVEA",
          "run": 7,
          "seed_moea": 7
        },
        {
          "objective_vector": [
            0.06122448979591837,
            0.22544283413848631,
            0.22844827586206898,
            0.051308021657377884,
            0.4730988160291439,
            0.2606150793650793
          ],
          "algoritmo": "SMS-EMOA",
          "run": 25,
          "seed_moea": 25
        },
        {
          "objective_vector": [
            0.06060606060606061,
            0.22544283413848631,
            0.20402298850574713,
            0.051308021657377884,
            0.47319792671166827,
            0.2640873015873016
          ],
          "algoritmo": "MOEA/D",
          "run": 21,
          "seed_moea": 21
        },
        {
          "objective_vector": [
            0.06342434584755403,
            0.2318840579710145,
            0.18893678160919541,
            0.05895871545176089,
            0.47319792671166827,
            0.2642857142857143
          ],
          "algoritmo": "SMS-EMOA",
          "run": 1,
          "seed_moea": 1
        },
        {
          "objective_vector": [
            0.06504065040650407,
            0.23510466988727857,
            0.1882183908045977,
            0.051308021657377884,
            0.47319792671166827,
            0.26442460317460315
          ],
          "algoritmo": "NSGA-III",
          "run": 11,
          "seed_moea": 11
        },
        {
          "objective_vector": [
            0.06425702811244981,
            0.2222222222222222,
            0.19468390804597702,
            0.051308021657377884,
            0.4732206953819779,
            0.26192460317460314
          ],
          "algoritmo": "MOEA/D",
          "run": 6,
          "seed_moea": 6
        },
        {
          "objective_vector": [
            0.06425702811244981,
            0.22061191626409019,
            0.20761494252873564,
            0.051308021657377884,
            0.4732206953819779,
            0.2666468253968254
          ],
          "algoritmo": "NSGA-III",
          "run": 26,
          "seed_moea": 26
        },
        {
          "objective_vector": [
            0.05670103092783505,
            0.22544283413848631,
            0.1925287356321839,
            0.051308021657377884,
            0.4732206953819779,
            0.2668452380952381
          ],
          "algoritmo": "NSGA-III",
          "run": 3,
          "seed_moea": 3
        },
        {
          "objective_vector": [
            0.08043981481481481,
            0.23510466988727857,
            0.20330459770114942,
            0.04875401259632728,
            0.47324346405228757,
            0.2658730158730158
          ],
          "algoritmo": "RVEA",
          "run": 5,
          "seed_moea": 5
        },
        {
          "objective_vector": [
            0.05651176133103844,
            0.22705314009661837,
            0.22270114942528735,
            0.05895871545176089,
            0.47326623272259727,
            0.26595238095238094
          ],
          "algoritmo": "SMS-EMOA",
          "run": 22,
          "seed_moea": 22
        },
        {
          "objective_vector": [
            0.07707622298065984,
            0.2222222222222222,
            0.1903735632183908,
            0.051308021657377884,
            0.47326623272259727,
            0.2668452380952381
          ],
          "algoritmo": "NSGA-III",
          "run": 5,
          "seed_moea": 5
        },
        {
          "objective_vector": [
            0.07900614182021216,
            0.2222222222222222,
            0.1853448275862069,
            0.051308021657377884,
            0.47326623272259727,
            0.2675396825396825
          ],
          "algoritmo": "NSGA-III",
          "run": 8,
          "seed_moea": 8
        },
        {
          "objective_vector": [
            0.06467236467236467,
            0.23027375201288244,
            0.1896551724137931,
            0.051308021657377884,
            0.4734403460837887,
            0.2599206349206349
          ],
          "algoritmo": "SMS-EMOA",
          "run": 10,
          "seed_moea": 10
        },
        {
          "objective_vector": [
            0.0740418118466899,
            0.2431561996779388,
            0.18893678160919541,
            0.04875401259632728,
            0.4736157987785278,
            0.26323412698412696
          ],
          "algoritmo": "NSGA-III",
          "run": 28,
          "seed_moea": 28
        },
        {
          "objective_vector": [
            0.058434081750143925,
            0.2318840579710145,
            0.1961206896551724,
            0.05895871545176089,
            0.4738126808100289,
            0.2616468253968254
          ],
          "algoritmo": "RVEA",
          "run": 29,
          "seed_moea": 29
        },
        {
          "objective_vector": [
            0.059726962457337884,
            0.22705314009661837,
            0.1961206896551724,
            0.051308021657377884,
            0.4738126808100289,
            0.26289682539682535
          ],
          "algoritmo": "MOEA/D",
          "run": 31,
          "seed_moea": 31
        },
        {
          "objective_vector": [
            0.07224118316268487,
            0.23349436392914655,
            0.20186781609195403,
            0.04875401259632728,
            0.4744046662380799,
            0.2658730158730158
          ],
          "algoritmo": "SMS-EMOA",
          "run": 8,
          "seed_moea": 8
        },
        {
          "objective_vector": [
            0.06342434584755403,
            0.2318840579710145,
            0.2025862068965517,
            0.05895871545176089,
            0.47860548591021107,
            0.2591468253968254
          ],
          "algoritmo": "SMS-EMOA",
          "run": 1,
          "seed_moea": 1
        },
        {
          "objective_vector": [
            0.06342434584755403,
            0.22544283413848631,
            0.21192528735632185,
            0.051308021657377884,
            0.4788787099539269,
            0.258531746031746
          ],
          "algoritmo": "SMS-EMOA",
          "run": 9,
          "seed_moea": 9
        },
        {
          "objective_vector": [
            0.05850456621004566,
            0.22705314009661837,
            0.1875,
            0.04875401259632728,
            0.4788787099539269,
            0.25930555555555557
          ],
          "algoritmo": "SMS-EMOA",
          "run": 14,
          "seed_moea": 14
        },
        {
          "objective_vector": [
            0.06598407281001138,
            0.23671497584541062,
            0.20905172413793102,
            0.05895871545176089,
            0.4794706953819779,
            0.25658730158730153
          ],
          "algoritmo": "NSGA-III",
          "run": 20,
          "seed_moea": 20
        },
        {
          "objective_vector": [
            0.06934731934731934,
            0.23510466988727857,
            0.18606321839080459,
            0.051308021657377884,
            0.48038144219436407,
            0.2637301587301587
          ],
          "algoritmo": "NSGA-III",
          "run": 21,
          "seed_moea": 21
        },
        {
          "objective_vector": [
            0.06743421052631579,
            0.23349436392914655,
            0.22844827586206898,
            0.054528101333071614,
            0.4847309278902817,
            0.2570833333333333
          ],
          "algoritmo": "NSGA-III",
          "run": 12,
          "seed_moea": 12
        },
        {
          "objective_vector": [
            0.07196315486470926,
            0.22544283413848631,
            0.21408045977011494,
            0.051308021657377884,
            0.48485548591021105,
            0.2564484126984127
          ],
          "algoritmo": "NSGA-III",
          "run": 12,
          "seed_moea": 12
        },
        {
          "objective_vector": [
            0.06976065382370111,
            0.22544283413848631,
            0.21048850574712644,
            0.051308021657377884,
            0.48485548591021105,
            0.25803571428571426
          ],
          "algoritmo": "RVEA",
          "run": 13,
          "seed_moea": 13
        },
        {
          "objective_vector": [
            0.0714699074074074,
            0.23671497584541062,
            0.20833333333333334,
            0.051308021657377884,
            0.4848554859102111,
            0.2571428571428571
          ],
          "algoritmo": "NSGA-III",
          "run": 28,
          "seed_moea": 28
        },
        {
          "objective_vector": [
            0.06958473625140292,
            0.22383252818035426,
            0.21551724137931033,
            0.05640970366511275,
            0.4851287099539269,
            0.25192460317460313
          ],
          "algoritmo": "RVEA",
          "run": 28,
          "seed_moea": 28
        },
        {
          "objective_vector": [
            0.06342434584755403,
            0.23027375201288244,
            0.21192528735632185,
            0.05895871545176089,
            0.4851287099539269,
            0.25297619047619047
          ],
          "algoritmo": "RVEA",
          "run": 30,
          "seed_moea": 30
        },
        {
          "objective_vector": [
            0.06655092592592593,
            0.22383252818035426,
            0.22270114942528735,
            0.051308021657377884,
            0.4851287099539269,
            0.253313492063492
          ],
          "algoritmo": "SMS-EMOA",
          "run": 4,
          "seed_moea": 4
        },
        {
          "objective_vector": [
            0.06342434584755403,
            0.22544283413848631,
            0.21192528735632185,
            0.051308021657377884,
            0.4851287099539269,
            0.2536706349206349
          ],
          "algoritmo": "RVEA",
          "run": 27,
          "seed_moea": 27
        },
        {
          "objective_vector": [
            0.05890804597701149,
            0.22544283413848631,
            0.21695402298850575,
            0.04875401259632728,
            0.4851287099539269,
            0.2539484126984127
          ],
          "algoritmo": "NSGA-III",
          "run": 25,
          "seed_moea": 25
        },
        {
          "objective_vector": [
            0.062356321839080464,
            0.22544283413848631,
            0.19755747126436782,
            0.054528101333071614,
            0.4851287099539269,
            0.2545039682539682
          ],
          "algoritmo": "NSGA-III",
          "run": 14,
          "seed_moea": 14
        },
        {
          "objective_vector": [
            0.06742556917688267,
            0.21900161030595813,
            0.21767241379310345,
            0.054528101333071614,
            0.4851287099539269,
            0.2549801587301587
          ],
          "algoritmo": "RVEA",
          "run": 31,
          "seed_moea": 31
        },
        {
          "objective_vector": [
            0.061130334486735875,
            0.23027375201288244,
            0.20905172413793102,
            0.05895871545176089,
            0.4851287099539269,
            0.2552579365079365
          ],
          "algoritmo": "NSGA-III",
          "run": 2,
          "seed_moea": 2
        },
        {
          "objective_vector": [
            0.06412478336221837,
            0.21578099838969403,
            0.21264367816091953,
            0.051308021657377884,
            0.4851287099539269,
            0.25553571428571425
          ],
          "algoritmo": "MOEA/D",
          "run": 27,
          "seed_moea": 27
        },
        {
          "objective_vector": [
            0.061130334486735875,
            0.22544283413848631,
            0.20905172413793102,
            0.051308021657377884,
            0.4851287099539269,
            0.25595238095238093
          ],
          "algoritmo": "MOEA/D",
          "run": 7,
          "seed_moea": 7
        },
        {
          "objective_vector": [
            0.057713963963963964,
            0.22705314009661837,
            0.19755747126436782,
            0.054528101333071614,
            0.4851287099539269,
            0.2561706349206349
          ],
          "algoritmo": "RVEA",
          "run": 19,
          "seed_moea": 19
        },
        {
          "objective_vector": [
            0.05742296918767507,
            0.2318840579710145,
            0.21767241379310345,
            0.054528101333071614,
            0.48544747133826205,
            0.2558928571428571
          ],
          "algoritmo": "RVEA",
          "run": 2,
          "seed_moea": 2
        },
        {
          "objective_vector": [
            0.070446735395189,
            0.2286634460547504,
            0.22270114942528735,
            0.054528101333071614,
            0.4855465820207864,
            0.25033730158730155
          ],
          "algoritmo": "MOEA/D",
          "run": 18,
          "seed_moea": 18
        },
        {
          "objective_vector": [
            0.06264367816091954,
            0.2222222222222222,
            0.22341954022988506,
            0.051308021657377884,
            0.48559881602914384,
            0.251031746031746
          ],
          "algoritmo": "NSGA-III",
          "run": 5,
          "seed_moea": 5
        },
        {
          "objective_vector": [
            0.0663793103448276,
            0.23349436392914655,
            0.1932471264367816,
            0.054528101333071614,
            0.4856979267116682,
            0.2561327561327561
          ],
          "algoritmo": "NSGA-III",
          "run": 30,
          "seed_moea": 30
        },
        {
          "objective_vector": [
            0.06063218390804598,
            0.22061191626409019,
            0.20186781609195403,
            0.054528101333071614,
            0.4856979267116682,
            0.2603373015873016
          ],
          "algoritmo": "NSGA-III",
          "run": 18,
          "seed_moea": 18
        },
        {
          "objective_vector": [
            0.05982905982905983,
            0.22544283413848631,
            0.2025862068965517,
            0.054528101333071614,
            0.4857206953819779,
            0.25196608946608945
          ],
          "algoritmo": "RVEA",
          "run": 22,
          "seed_moea": 22
        },
        {
          "objective_vector": [
            0.059954102122776826,
            0.2222222222222222,
            0.22270114942528735,
            0.051308021657377884,
            0.4857206953819779,
            0.2562896825396825
          ],
          "algoritmo": "RVEA",
          "run": 7,
          "seed_moea": 7
        },
        {
          "objective_vector": [
            0.05834729201563372,
            0.22383252818035426,
            0.21767241379310345,
            0.054528101333071614,
            0.4857206953819779,
            0.25748015873015867
          ],
          "algoritmo": "RVEA",
          "run": 27,
          "seed_moea": 27
        },
        {
          "objective_vector": [
            0.06267806267806268,
            0.22383252818035426,
            0.20043103448275862,
            0.051308021657377884,
            0.4857434640522875,
            0.2571428571428571
          ],
          "algoritmo": "RVEA",
          "run": 13,
          "seed_moea": 13
        },
        {
          "objective_vector": [
            0.05723059743160246,
            0.2286634460547504,
            0.21336206896551724,
            0.054528101333071614,
            0.4857434640522875,
            0.2581150793650794
          ],
          "algoritmo": "RVEA",
          "run": 2,
          "seed_moea": 2
        },
        {
          "objective_vector": [
            0.06770833333333333,
            0.22544283413848631,
            0.19468390804597702,
            0.054528101333071614,
            0.4857662327225972,
            0.25658730158730153
          ],
          "algoritmo": "RVEA",
          "run": 26,
          "seed_moea": 26
        },
        {
          "objective_vector": [
            0.06257014590347924,
            0.22383252818035426,
            0.21551724137931033,
            0.054528101333071614,
            0.48589480874316937,
            0.2538690476190476
          ],
          "algoritmo": "RVEA",
          "run": 3,
          "seed_moea": 3
        },
        {
          "objective_vector": [
            0.06475225225225224,
            0.2286634460547504,
            0.20186781609195403,
            0.051308021657377884,
            0.4863126808100289,
            0.253313492063492
          ],
          "algoritmo": "RVEA",
          "run": 27,
          "seed_moea": 27
        },
        {
          "objective_vector": [
            0.06109234234234234,
            0.22544283413848631,
            0.21408045977011494,
            0.051308021657377884,
            0.4863126808100289,
            0.2545039682539682
          ],
          "algoritmo": "MOEA/D",
          "run": 7,
          "seed_moea": 7
        },
        {
          "objective_vector": [
            0.07279029462738301,
            0.23349436392914655,
            0.21695402298850575,
            0.05640970366511275,
            0.4913787099539269,
            0.2483928571428571
          ],
          "algoritmo": "RVEA",
          "run": 16,
          "seed_moea": 16
        },
        {
          "objective_vector": [
            0.07094594594594594,
            0.23027375201288244,
            0.21695402298850575,
            0.054528101333071614,
            0.4913787099539269,
            0.2509722222222222
          ],
          "algoritmo": "RVEA",
          "run": 30,
          "seed_moea": 30
        }
      ]
    },
    "_run_vectors": [
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.07829591249280368,
          0.2318840579710145,
          0.21336206896551724,
          0.051308021657377884,
          0.47860548591021107,
          0.2614484126984127
        ],
        "algoritmo": "NSGA-III",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06071220081727963,
          0.23510466988727857,
          0.21264367816091953,
          0.05895871545176089,
          0.4738126808100289,
          0.25922619047619044
        ],
        "algoritmo": "NSGA-III",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.07783564814814815,
          0.23671497584541062,
          0.21767241379310345,
          0.051308021657377884,
          0.4788787099539269,
          0.26025793650793644
        ],
        "algoritmo": "NSGA-III",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.0753501400560224,
          0.2431561996779388,
          0.1824712643678161,
          0.05895871545176089,
          0.4741314421943641,
          0.259563492063492
        ],
        "algoritmo": "NSGA-III",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.18893678160919541,
          0.05895871545176089,
          0.47319792671166827,
          0.2642857142857143
        ],
        "algoritmo": "SMS-EMOA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06845753899480068,
          0.23027375201288244,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26130952380952377
        ],
        "algoritmo": "SMS-EMOA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.47860548591021107,
          0.2591468253968254
        ],
        "algoritmo": "SMS-EMOA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06060606060606061,
          0.22544283413848631,
          0.21910919540229884,
          0.051308021657377884,
          0.4729133183327976,
          0.2640873015873016
        ],
        "algoritmo": "SMS-EMOA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.23027375201288244,
          0.21192528735632185,
          0.05895871545176089,
          0.4788787099539269,
          0.25783730158730156
        ],
        "algoritmo": "MOEA/D",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "MOEA/D",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19827586206896552,
          0.05895871545176089,
          0.4723554859102111,
          0.2638690476190476
        ],
        "algoritmo": "MOEA/D",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.0700280112044818,
          0.23510466988727857,
          0.21408045977011494,
          0.051308021657377884,
          0.47195770384656593,
          0.2642857142857143
        ],
        "algoritmo": "RVEA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06210826210826211,
          0.22544283413848631,
          0.21695402298850575,
          0.051308021657377884,
          0.4722108378870674,
          0.25783730158730156
        ],
        "algoritmo": "RVEA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06335616438356165,
          0.2222222222222222,
          0.20689655172413793,
          0.051308021657377884,
          0.4726287099539269,
          0.2620039682539682
        ],
        "algoritmo": "RVEA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06504065040650407,
          0.23510466988727857,
          0.1882183908045977,
          0.051308021657377884,
          0.47352807243115824,
          0.26650793650793647
        ],
        "algoritmo": "RVEA",
        "run": 1,
        "seed_moea": 1
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.05743243243243243,
          0.23027375201288244,
          0.19899425287356323,
          0.05895871545176089,
          0.4729474713382621,
          0.26803571428571427
        ],
        "algoritmo": "NSGA-III",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06571588366890381,
          0.2318840579710145,
          0.21839080459770116,
          0.05895871545176089,
          0.4723554859102111,
          0.2637896825396825
        ],
        "algoritmo": "NSGA-III",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.061130334486735875,
          0.23027375201288244,
          0.20905172413793102,
          0.05895871545176089,
          0.4851287099539269,
          0.2552579365079365
        ],
        "algoritmo": "NSGA-III",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06794231835829175,
          0.23027375201288244,
          0.19827586206896552,
          0.051308021657377884,
          0.4729474713382621,
          0.2672619047619047
        ],
        "algoritmo": "NSGA-III",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.07138694638694638,
          0.23027375201288244,
          0.1939655172413793,
          0.052446841924528934,
          0.47292470266795245,
          0.26948412698412694
        ],
        "algoritmo": "MOEA/D",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06486181613085167,
          0.22705314009661837,
          0.21408045977011494,
          0.05895871545176089,
          0.4723554859102111,
          0.2654563492063492
        ],
        "algoritmo": "MOEA/D",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "MOEA/D",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06421232876712328,
          0.23027375201288244,
          0.20977011494252873,
          0.051308021657377884,
          0.4723554859102111,
          0.2642857142857143
        ],
        "algoritmo": "MOEA/D",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.05602716468590832,
          0.23832528180354268,
          0.21264367816091953,
          0.05895871545176089,
          0.4729474713382621,
          0.26359126984126985
        ],
        "algoritmo": "RVEA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.05583756345177665,
          0.23027375201288244,
          0.20833333333333334,
          0.051308021657377884,
          0.47324346405228757,
          0.26636904761904756
        ],
        "algoritmo": "RVEA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06874298540965208,
          0.23832528180354268,
          0.20977011494252873,
          0.05895871545176089,
          0.4729474713382621,
          0.26359126984126985
        ],
        "algoritmo": "RVEA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.05742296918767507,
          0.2318840579710145,
          0.21767241379310345,
          0.054528101333071614,
          0.48544747133826205,
          0.2558928571428571
        ],
        "algoritmo": "RVEA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "RVEA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.05723059743160246,
          0.2286634460547504,
          0.21336206896551724,
          0.054528101333071614,
          0.4857434640522875,
          0.2581150793650794
        ],
        "algoritmo": "RVEA",
        "run": 2,
        "seed_moea": 2
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.05923344947735192,
          0.2222222222222222,
          0.1925287356321839,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "NSGA-III",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21048850574712644,
          0.054528101333071614,
          0.48540193399764275,
          0.25658730158730153
        ],
        "algoritmo": "NSGA-III",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.05670103092783505,
          0.22544283413848631,
          0.1925287356321839,
          0.051308021657377884,
          0.4732206953819779,
          0.2668452380952381
        ],
        "algoritmo": "NSGA-III",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19827586206896552,
          0.05895871545176089,
          0.4723554859102111,
          0.2638690476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06857785272625071,
          0.2318840579710145,
          0.20689655172413793,
          0.05895871545176089,
          0.47312962070073933,
          0.26442460317460315
        ],
        "algoritmo": "MOEA/D",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06257014590347924,
          0.22383252818035426,
          0.21551724137931033,
          0.054528101333071614,
          0.48589480874316937,
          0.2538690476190476
        ],
        "algoritmo": "RVEA",
        "run": 3,
        "seed_moea": 3
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.21192528735632185,
          0.05895871545176089,
          0.47319792671166827,
          0.26803571428571427
        ],
        "algoritmo": "NSGA-III",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.07394766780432309,
          0.22544283413848631,
          0.2449712643678161,
          0.051308021657377884,
          0.47292470266795245,
          0.2674603174603174
        ],
        "algoritmo": "SMS-EMOA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06655092592592593,
          0.22383252818035426,
          0.22270114942528735,
          0.051308021657377884,
          0.4851287099539269,
          0.253313492063492
        ],
        "algoritmo": "SMS-EMOA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.07413695529145443,
          0.22544283413848631,
          0.2406609195402299,
          0.054528101333071614,
          0.4723554859102111,
          0.2656746031746032
        ],
        "algoritmo": "SMS-EMOA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19827586206896552,
          0.05895871545176089,
          0.4723554859102111,
          0.2638690476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22544283413848631,
          0.21120689655172414,
          0.051308021657377884,
          0.47292470266795245,
          0.2656746031746032
        ],
        "algoritmo": "MOEA/D",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.23027375201288244,
          0.21839080459770116,
          0.051308021657377884,
          0.4851287099539269,
          0.2552579365079365
        ],
        "algoritmo": "RVEA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06729131175468483,
          0.22544283413848631,
          0.21264367816091953,
          0.054528101333071614,
          0.48541331833279755,
          0.25658730158730153
        ],
        "algoritmo": "RVEA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.07401315789473685,
          0.23510466988727857,
          0.1968390804597701,
          0.05895871545176089,
          0.4732206953819779,
          0.2642857142857143
        ],
        "algoritmo": "RVEA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06429780033840947,
          0.22544283413848631,
          0.21264367816091953,
          0.051308021657377884,
          0.4732206953819779,
          0.2656746031746032
        ],
        "algoritmo": "RVEA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.22705314009661837,
          0.21767241379310345,
          0.051308021657377884,
          0.4726287099539269,
          0.26170634920634916
        ],
        "algoritmo": "RVEA",
        "run": 4,
        "seed_moea": 4
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "NSGA-III",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.07707622298065984,
          0.2222222222222222,
          0.1903735632183908,
          0.051308021657377884,
          0.47326623272259727,
          0.2668452380952381
        ],
        "algoritmo": "NSGA-III",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06264367816091954,
          0.2222222222222222,
          0.22341954022988506,
          0.051308021657377884,
          0.48559881602914384,
          0.251031746031746
        ],
        "algoritmo": "NSGA-III",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06735751295336788,
          0.2286634460547504,
          0.20330459770114942,
          0.051308021657377884,
          0.4729930086788814,
          0.267063492063492
        ],
        "algoritmo": "NSGA-III",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.061804335090802576,
          0.22705314009661837,
          0.20186781609195403,
          0.05895871545176089,
          0.4729133183327976,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.065587734241908,
          0.22061191626409019,
          0.21264367816091953,
          0.054528101333071614,
          0.4851287099539269,
          0.2561706349206349
        ],
        "algoritmo": "NSGA-III",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.20114942528735633,
          0.051308021657377884,
          0.47297024000857174,
          0.2700396825396825
        ],
        "algoritmo": "SMS-EMOA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "SMS-EMOA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.07191201353637902,
          0.22544283413848631,
          0.24568965517241378,
          0.051308021657377884,
          0.4725295992714026,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.08043981481481481,
          0.23510466988727857,
          0.20330459770114942,
          0.04875401259632728,
          0.47324346405228757,
          0.2658730158730158
        ],
        "algoritmo": "RVEA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.0567986230636833,
          0.23027375201288244,
          0.20617816091954022,
          0.05640970366511275,
          0.47292470266795245,
          0.26628968253968255
        ],
        "algoritmo": "RVEA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06854379977246872,
          0.23510466988727857,
          0.21767241379310345,
          0.05895871545176089,
          0.4726287099539269,
          0.2599206349206349
        ],
        "algoritmo": "RVEA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.05880665519219736,
          0.22705314009661837,
          0.20689655172413793,
          0.04875401259632728,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "RVEA",
        "run": 5,
        "seed_moea": 5
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.0758347481607244,
          0.23510466988727857,
          0.20617816091954022,
          0.05895871545176089,
          0.4730465820207864,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.07599309153713299,
          0.23027375201288244,
          0.22270114942528735,
          0.051308021657377884,
          0.4723554859102111,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.0730593607305936,
          0.22705314009661837,
          0.20977011494252873,
          0.051308021657377884,
          0.4723554859102111,
          0.26587301587301587
        ],
        "algoritmo": "NSGA-III",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "NSGA-III",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.058873720136518766,
          0.2286634460547504,
          0.21192528735632185,
          0.051308021657377884,
          0.4729474713382621,
          0.2640873015873016
        ],
        "algoritmo": "NSGA-III",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06590509666080843,
          0.23027375201288244,
          0.19755747126436782,
          0.051308021657377884,
          0.47319792671166827,
          0.2653174603174603
        ],
        "algoritmo": "SMS-EMOA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.07687894434882386,
          0.22544283413848631,
          0.21192528735632185,
          0.052446841924528934,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06655092592592593,
          0.23510466988727857,
          0.22126436781609196,
          0.051308021657377884,
          0.48608499410693234,
          0.25922619047619044
        ],
        "algoritmo": "SMS-EMOA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06630500301386377,
          0.22544283413848631,
          0.21623563218390804,
          0.06051800409166196,
          0.4729133183327976,
          0.26587301587301587
        ],
        "algoritmo": "SMS-EMOA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "MOEA/D",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.2025862068965517,
          0.051308021657377884,
          0.4726287099539269,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.19468390804597702,
          0.051308021657377884,
          0.4732206953819779,
          0.26192460317460314
        ],
        "algoritmo": "MOEA/D",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.061804335090802576,
          0.2222222222222222,
          0.20186781609195403,
          0.051308021657377884,
          0.47319792671166827,
          0.26587301587301587
        ],
        "algoritmo": "MOEA/D",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06486181613085167,
          0.22705314009661837,
          0.21408045977011494,
          0.05895871545176089,
          0.4723554859102111,
          0.2654563492063492
        ],
        "algoritmo": "RVEA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06119571347997744,
          0.23510466988727857,
          0.20330459770114942,
          0.05895871545176089,
          0.4726287099539269,
          0.2616468253968254
        ],
        "algoritmo": "RVEA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.0664451827242525,
          0.2318840579710145,
          0.1896551724137931,
          0.05895871545176089,
          0.47326623272259727,
          0.2642857142857143
        ],
        "algoritmo": "RVEA",
        "run": 6,
        "seed_moea": 6
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06345177664974619,
          0.23510466988727857,
          0.20833333333333334,
          0.05895871545176089,
          0.4726287099539269,
          0.26170634920634916
        ],
        "algoritmo": "SMS-EMOA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06876061120543293,
          0.23510466988727857,
          0.20617816091954022,
          0.05640970366511275,
          0.4730465820207864,
          0.2658730158730158
        ],
        "algoritmo": "SMS-EMOA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "SMS-EMOA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.061130334486735875,
          0.22544283413848631,
          0.20905172413793102,
          0.051308021657377884,
          0.4851287099539269,
          0.25595238095238093
        ],
        "algoritmo": "MOEA/D",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.07634032634032634,
          0.23510466988727857,
          0.1939655172413793,
          0.051308021657377884,
          0.47264009428908177,
          0.2662103174603174
        ],
        "algoritmo": "MOEA/D",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.059726962457337884,
          0.22705314009661837,
          0.20905172413793102,
          0.051308021657377884,
          0.4738126808100289,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06109234234234234,
          0.22544283413848631,
          0.21408045977011494,
          0.051308021657377884,
          0.4863126808100289,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.072737686139748,
          0.22544283413848631,
          0.22270114942528735,
          0.054528101333071614,
          0.4851287099539269,
          0.253313492063492
        ],
        "algoritmo": "RVEA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06902654867256637,
          0.23027375201288244,
          0.2025862068965517,
          0.051308021657377884,
          0.4723554859102111,
          0.26587301587301587
        ],
        "algoritmo": "RVEA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06876061120543293,
          0.23510466988727857,
          0.20617816091954022,
          0.05640970366511275,
          0.4730465820207864,
          0.2658730158730158
        ],
        "algoritmo": "RVEA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06486181613085167,
          0.22705314009661837,
          0.21408045977011494,
          0.05895871545176089,
          0.4723554859102111,
          0.2654563492063492
        ],
        "algoritmo": "RVEA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06876061120543293,
          0.23027375201288244,
          0.20617816091954022,
          0.04875401259632728,
          0.4730465820207864,
          0.26656746031746026
        ],
        "algoritmo": "RVEA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.059422750424448216,
          0.22705314009661837,
          0.21408045977011494,
          0.051308021657377884,
          0.4729474713382621,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22544283413848631,
          0.21192528735632185,
          0.051308021657377884,
          0.47292470266795245,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.059954102122776826,
          0.2222222222222222,
          0.22270114942528735,
          0.051308021657377884,
          0.4857206953819779,
          0.2562896825396825
        ],
        "algoritmo": "RVEA",
        "run": 7,
        "seed_moea": 7
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06390328151986183,
          0.23832528180354268,
          0.20905172413793102,
          0.051308021657377884,
          0.4729930086788814,
          0.2651785714285714
        ],
        "algoritmo": "NSGA-III",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19899425287356323,
          0.05895871545176089,
          0.4723554859102111,
          0.26476190476190475
        ],
        "algoritmo": "NSGA-III",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.05742296918767507,
          0.2318840579710145,
          0.21767241379310345,
          0.054528101333071614,
          0.4857662327225972,
          0.2558928571428571
        ],
        "algoritmo": "NSGA-III",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06363105662580269,
          0.23027375201288244,
          0.19899425287356323,
          0.06051800409166196,
          0.4723554859102111,
          0.2624801587301587
        ],
        "algoritmo": "NSGA-III",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.07900614182021216,
          0.2222222222222222,
          0.1853448275862069,
          0.051308021657377884,
          0.47326623272259727,
          0.2675396825396825
        ],
        "algoritmo": "NSGA-III",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.0744927536231884,
          0.2318840579710145,
          0.20761494252873564,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.0673076923076923,
          0.2222222222222222,
          0.20833333333333334,
          0.052446841924528934,
          0.47264009428908177,
          0.26795634920634914
        ],
        "algoritmo": "NSGA-III",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06966033390903857,
          0.23027375201288244,
          0.20833333333333334,
          0.052446841924528934,
          0.4723554859102111,
          0.260813492063492
        ],
        "algoritmo": "NSGA-III",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19899425287356323,
          0.05895871545176089,
          0.4723554859102111,
          0.26476190476190475
        ],
        "algoritmo": "SMS-EMOA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.19755747126436782,
          0.051308021657377884,
          0.4729930086788814,
          0.2658730158730158
        ],
        "algoritmo": "SMS-EMOA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.20114942528735633,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06949352179034159,
          0.23027375201288244,
          0.20043103448275862,
          0.051308021657377884,
          0.4726628629593914,
          0.267063492063492
        ],
        "algoritmo": "SMS-EMOA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.07224118316268487,
          0.23349436392914655,
          0.20186781609195403,
          0.04875401259632728,
          0.4744046662380799,
          0.2658730158730158
        ],
        "algoritmo": "SMS-EMOA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.07126632595116411,
          0.23027375201288244,
          0.21623563218390804,
          0.051308021657377884,
          0.4723554859102111,
          0.26607142857142857
        ],
        "algoritmo": "MOEA/D",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21408045977011494,
          0.051308021657377884,
          0.47860548591021107,
          0.2626785714285714
        ],
        "algoritmo": "RVEA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21264367816091953,
          0.05895871545176089,
          0.4732206953819779,
          0.25803571428571426
        ],
        "algoritmo": "RVEA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 8,
        "seed_moea": 8
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22544283413848631,
          0.21192528735632185,
          0.051308021657377884,
          0.4788787099539269,
          0.258531746031746
        ],
        "algoritmo": "SMS-EMOA",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06609195402298851,
          0.22544283413848631,
          0.19468390804597702,
          0.051308021657377884,
          0.47293608700310724,
          0.2661706349206349
        ],
        "algoritmo": "MOEA/D",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "MOEA/D",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.07829591249280368,
          0.2318840579710145,
          0.21336206896551724,
          0.051308021657377884,
          0.47860548591021107,
          0.2614484126984127
        ],
        "algoritmo": "MOEA/D",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.065587734241908,
          0.22061191626409019,
          0.21264367816091953,
          0.054528101333071614,
          0.4851287099539269,
          0.2561706349206349
        ],
        "algoritmo": "MOEA/D",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "RVEA",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06091954022988506,
          0.23027375201288244,
          0.1968390804597701,
          0.051308021657377884,
          0.4723554859102111,
          0.26587301587301587
        ],
        "algoritmo": "RVEA",
        "run": 9,
        "seed_moea": 9
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06467236467236467,
          0.23027375201288244,
          0.1896551724137931,
          0.051308021657377884,
          0.4734403460837887,
          0.2599206349206349
        ],
        "algoritmo": "SMS-EMOA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06370875995449375,
          0.2222222222222222,
          0.21192528735632185,
          0.052446841924528934,
          0.47319792671166827,
          0.26587301587301587
        ],
        "algoritmo": "SMS-EMOA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06304728546409807,
          0.2318840579710145,
          0.20330459770114942,
          0.05895871545176089,
          0.47324346405228757,
          0.2642857142857143
        ],
        "algoritmo": "SMS-EMOA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.07142857142857142,
          0.23027375201288244,
          0.20833333333333334,
          0.04875401259632728,
          0.4726287099539269,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.07224118316268487,
          0.23510466988727857,
          0.21264367816091953,
          0.04875401259632728,
          0.4726287099539269,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "RVEA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22544283413848631,
          0.21192528735632185,
          0.051308021657377884,
          0.4788787099539269,
          0.258531746031746
        ],
        "algoritmo": "RVEA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06119571347997744,
          0.23510466988727857,
          0.20330459770114942,
          0.05895871545176089,
          0.4726287099539269,
          0.2616468253968254
        ],
        "algoritmo": "RVEA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19827586206896552,
          0.05895871545176089,
          0.4723554859102111,
          0.2638690476190476
        ],
        "algoritmo": "RVEA",
        "run": 10,
        "seed_moea": 10
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "NSGA-III",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.05696559503666102,
          0.22544283413848631,
          0.21192528735632185,
          0.051308021657377884,
          0.47292470266795245,
          0.26587301587301587
        ],
        "algoritmo": "NSGA-III",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06504065040650407,
          0.23510466988727857,
          0.1882183908045977,
          0.051308021657377884,
          0.47319792671166827,
          0.26442460317460315
        ],
        "algoritmo": "NSGA-III",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06854379977246872,
          0.24154589371980675,
          0.20114942528735633,
          0.051308021657377884,
          0.47264009428908177,
          0.26809523809523805
        ],
        "algoritmo": "SMS-EMOA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.0691550925925926,
          0.23349436392914655,
          0.20833333333333334,
          0.051308021657377884,
          0.47285639665702345,
          0.2658730158730158
        ],
        "algoritmo": "SMS-EMOA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.05830489192263936,
          0.24154589371980675,
          0.20186781609195403,
          0.05895871545176089,
          0.47348253509053895,
          0.2674801587301587
        ],
        "algoritmo": "SMS-EMOA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.19755747126436782,
          0.051308021657377884,
          0.4729930086788814,
          0.2658730158730158
        ],
        "algoritmo": "SMS-EMOA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06597819850831899,
          0.22705314009661837,
          0.20761494252873564,
          0.051308021657377884,
          0.4729133183327976,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06449771689497717,
          0.22705314009661837,
          0.20114942528735633,
          0.051308021657377884,
          0.4730465820207864,
          0.26442460317460315
        ],
        "algoritmo": "MOEA/D",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.08433734939759036,
          0.2318840579710145,
          0.20043103448275862,
          0.051308021657377884,
          0.4729930086788814,
          0.2660714285714285
        ],
        "algoritmo": "RVEA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.065587734241908,
          0.22061191626409019,
          0.21264367816091953,
          0.054528101333071614,
          0.4851287099539269,
          0.2561706349206349
        ],
        "algoritmo": "RVEA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06031468531468531,
          0.23510466988727857,
          0.20043103448275862,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06033977738722906,
          0.2222222222222222,
          0.19827586206896552,
          0.052446841924528934,
          0.47319792671166827,
          0.26587301587301587
        ],
        "algoritmo": "RVEA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.07045840407470289,
          0.22705314009661837,
          0.24568965517241378,
          0.04875401259632728,
          0.4723554859102111,
          0.26587301587301587
        ],
        "algoritmo": "RVEA",
        "run": 11,
        "seed_moea": 11
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.20330459770114942,
          0.05895871545176089,
          0.4723554859102111,
          0.26309523809523805
        ],
        "algoritmo": "NSGA-III",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06857483601669648,
          0.22705314009661837,
          0.20330459770114942,
          0.052446841924528934,
          0.47264009428908177,
          0.2676587301587301
        ],
        "algoritmo": "NSGA-III",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22544283413848631,
          0.21408045977011494,
          0.051308021657377884,
          0.48485548591021105,
          0.2564484126984127
        ],
        "algoritmo": "NSGA-III",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06743421052631579,
          0.23349436392914655,
          0.22844827586206898,
          0.054528101333071614,
          0.4847309278902817,
          0.2570833333333333
        ],
        "algoritmo": "NSGA-III",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.058873720136518766,
          0.2286634460547504,
          0.21192528735632185,
          0.051308021657377884,
          0.47326623272259727,
          0.2640873015873016
        ],
        "algoritmo": "MOEA/D",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.07413695529145443,
          0.22544283413848631,
          0.22916666666666666,
          0.051308021657377884,
          0.48485548591021105,
          0.2573412698412698
        ],
        "algoritmo": "RVEA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.05954415954415954,
          0.23027375201288244,
          0.21120689655172414,
          0.05895871545176089,
          0.4733948087431694,
          0.25922619047619044
        ],
        "algoritmo": "RVEA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.059422750424448216,
          0.22705314009661837,
          0.21408045977011494,
          0.051308021657377884,
          0.4729474713382621,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06304728546409807,
          0.2318840579710145,
          0.20474137931034483,
          0.05895871545176089,
          0.4729474713382621,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.07021996615905245,
          0.23832528180354268,
          0.19468390804597702,
          0.05895871545176089,
          0.4729930086788814,
          0.26359126984126985
        ],
        "algoritmo": "RVEA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06655092592592593,
          0.23510466988727857,
          0.22126436781609196,
          0.051308021657377884,
          0.4854662220079288,
          0.25922619047619044
        ],
        "algoritmo": "RVEA",
        "run": 12,
        "seed_moea": 12
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "NSGA-III",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.05954415954415954,
          0.23027375201288244,
          0.20761494252873564,
          0.05895871545176089,
          0.47193761384335153,
          0.2571428571428571
        ],
        "algoritmo": "NSGA-III",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.059422750424448216,
          0.22705314009661837,
          0.21408045977011494,
          0.051308021657377884,
          0.47326623272259727,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "SMS-EMOA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.07478991596638655,
          0.22705314009661837,
          0.20545977011494254,
          0.051308021657377884,
          0.4726742472945462,
          0.267063492063492
        ],
        "algoritmo": "SMS-EMOA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.07432432432432433,
          0.2318840579710145,
          0.20043103448275862,
          0.051308021657377884,
          0.4726742472945462,
          0.2658730158730158
        ],
        "algoritmo": "SMS-EMOA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06590509666080843,
          0.23510466988727857,
          0.1925287356321839,
          0.05895871545176089,
          0.47319792671166827,
          0.26442460317460315
        ],
        "algoritmo": "MOEA/D",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06590509666080843,
          0.23027375201288244,
          0.1925287356321839,
          0.051308021657377884,
          0.47319792671166827,
          0.2653174603174603
        ],
        "algoritmo": "MOEA/D",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06944444444444445,
          0.22705314009661837,
          0.20114942528735633,
          0.051308021657377884,
          0.4735394567663131,
          0.26609126984126985
        ],
        "algoritmo": "MOEA/D",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.0674061433447099,
          0.23510466988727857,
          0.22126436781609196,
          0.05895871545176089,
          0.47223092789028176,
          0.2642857142857143
        ],
        "algoritmo": "RVEA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "RVEA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.065587734241908,
          0.22061191626409019,
          0.21264367816091953,
          0.054528101333071614,
          0.4851287099539269,
          0.2561706349206349
        ],
        "algoritmo": "RVEA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06976065382370111,
          0.22544283413848631,
          0.21048850574712644,
          0.051308021657377884,
          0.48485548591021105,
          0.25803571428571426
        ],
        "algoritmo": "RVEA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06119571347997744,
          0.23510466988727857,
          0.20330459770114942,
          0.05895871545176089,
          0.4726287099539269,
          0.2616468253968254
        ],
        "algoritmo": "RVEA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06267806267806268,
          0.22383252818035426,
          0.20043103448275862,
          0.051308021657377884,
          0.4857434640522875,
          0.2571428571428571
        ],
        "algoritmo": "RVEA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.057451649601820254,
          0.23027375201288244,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.26309523809523805
        ],
        "algoritmo": "RVEA",
        "run": 13,
        "seed_moea": 13
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "NSGA-III",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.062356321839080464,
          0.22544283413848631,
          0.19755747126436782,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06173864894795127,
          0.24154589371980675,
          0.21192528735632185,
          0.05895871545176089,
          0.4728791653273331,
          0.26359126984126985
        ],
        "algoritmo": "NSGA-III",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "NSGA-III",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.05850456621004566,
          0.22705314009661837,
          0.1875,
          0.04875401259632728,
          0.4788787099539269,
          0.25930555555555557
        ],
        "algoritmo": "SMS-EMOA",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "MOEA/D",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.07175925925925926,
          0.23027375201288244,
          0.22054597701149425,
          0.051308021657377884,
          0.4723554859102111,
          0.2665674603174603
        ],
        "algoritmo": "MOEA/D",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06850892343120323,
          0.2222222222222222,
          0.22270114942528735,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.22705314009661837,
          0.21767241379310345,
          0.051308021657377884,
          0.4726287099539269,
          0.26170634920634916
        ],
        "algoritmo": "MOEA/D",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.061130334486735875,
          0.22544283413848631,
          0.20905172413793102,
          0.051308021657377884,
          0.4851287099539269,
          0.25595238095238093
        ],
        "algoritmo": "MOEA/D",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.05748122472559214,
          0.22705314009661837,
          0.19468390804597702,
          0.051308021657377884,
          0.4726287099539269,
          0.2637896825396825
        ],
        "algoritmo": "RVEA",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 14,
        "seed_moea": 14
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06486181613085167,
          0.22705314009661837,
          0.21408045977011494,
          0.05895871545176089,
          0.4723554859102111,
          0.2654563492063492
        ],
        "algoritmo": "NSGA-III",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.065587734241908,
          0.22061191626409019,
          0.21264367816091953,
          0.054528101333071614,
          0.4851287099539269,
          0.2561706349206349
        ],
        "algoritmo": "NSGA-III",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06857785272625071,
          0.22705314009661837,
          0.1968390804597701,
          0.051308021657377884,
          0.47312962070073933,
          0.26442460317460315
        ],
        "algoritmo": "SMS-EMOA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "SMS-EMOA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06976065382370111,
          0.22544283413848631,
          0.21048850574712644,
          0.051308021657377884,
          0.48485548591021105,
          0.25803571428571426
        ],
        "algoritmo": "SMS-EMOA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.07807308970099668,
          0.22705314009661837,
          0.20474137931034483,
          0.051308021657377884,
          0.4729474713382621,
          0.2637896825396825
        ],
        "algoritmo": "MOEA/D",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06140350877192982,
          0.23349436392914655,
          0.21264367816091953,
          0.054528101333071614,
          0.47326623272259727,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.077815506508206,
          0.23027375201288244,
          0.22988505747126436,
          0.04875401259632728,
          0.4747234276224151,
          0.27073412698412697
        ],
        "algoritmo": "RVEA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06031468531468531,
          0.23510466988727857,
          0.20043103448275862,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.07081911262798635,
          0.23510466988727857,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2625396825396825
        ],
        "algoritmo": "RVEA",
        "run": 15,
        "seed_moea": 15
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.07536231884057971,
          0.2318840579710145,
          0.20330459770114942,
          0.051308021657377884,
          0.47285639665702345,
          0.2662103174603174
        ],
        "algoritmo": "NSGA-III",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06441363373772387,
          0.22544283413848631,
          0.21767241379310345,
          0.054528101333071614,
          0.4860166880960034,
          0.25658730158730153
        ],
        "algoritmo": "NSGA-III",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06345177664974619,
          0.23027375201288244,
          0.20330459770114942,
          0.051308021657377884,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06626157407407407,
          0.24154589371980675,
          0.1853448275862069,
          0.051308021657377884,
          0.47292470266795245,
          0.26650793650793647
        ],
        "algoritmo": "SMS-EMOA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06857785272625071,
          0.2318840579710145,
          0.1968390804597701,
          0.05895871545176089,
          0.47312962070073933,
          0.26442460317460315
        ],
        "algoritmo": "SMS-EMOA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.05954415954415954,
          0.23027375201288244,
          0.20761494252873564,
          0.05895871545176089,
          0.47312158469945353,
          0.26130952380952377
        ],
        "algoritmo": "SMS-EMOA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06119571347997744,
          0.23510466988727857,
          0.20330459770114942,
          0.05895871545176089,
          0.4726287099539269,
          0.2616468253968254
        ],
        "algoritmo": "SMS-EMOA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "MOEA/D",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.07279029462738301,
          0.23349436392914655,
          0.21695402298850575,
          0.05640970366511275,
          0.4913787099539269,
          0.2483928571428571
        ],
        "algoritmo": "RVEA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.058873720136518766,
          0.2286634460547504,
          0.21192528735632185,
          0.051308021657377884,
          0.47326623272259727,
          0.2640873015873016
        ],
        "algoritmo": "RVEA",
        "run": 16,
        "seed_moea": 16
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.065587734241908,
          0.22061191626409019,
          0.21264367816091953,
          0.054528101333071614,
          0.4851287099539269,
          0.2561706349206349
        ],
        "algoritmo": "NSGA-III",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19899425287356323,
          0.05895871545176089,
          0.4723554859102111,
          0.26476190476190475
        ],
        "algoritmo": "NSGA-III",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06397306397306397,
          0.23510466988727857,
          0.20402298850574713,
          0.051308021657377884,
          0.47293608700310724,
          0.2642857142857143
        ],
        "algoritmo": "NSGA-III",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "NSGA-III",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.051308021657377884,
          0.48512870995392693,
          0.25672619047619044
        ],
        "algoritmo": "SMS-EMOA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.1867816091954023,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06570783981951495,
          0.23510466988727857,
          0.20330459770114942,
          0.051308021657377884,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06029579067121729,
          0.23027375201288244,
          0.21192528735632185,
          0.051308021657377884,
          0.47324346405228757,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "MOEA/D",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06140350877192982,
          0.23832528180354268,
          0.21264367816091953,
          0.06051800409166196,
          0.47326623272259727,
          0.2642857142857143
        ],
        "algoritmo": "RVEA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06246401842256765,
          0.23510466988727857,
          0.19540229885057472,
          0.05895871545176089,
          0.4738126808100289,
          0.2616468253968254
        ],
        "algoritmo": "RVEA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "RVEA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06155632984901278,
          0.23349436392914655,
          0.1875,
          0.05895871545176089,
          0.47320931104682307,
          0.2674801587301587
        ],
        "algoritmo": "RVEA",
        "run": 17,
        "seed_moea": 17
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06063218390804598,
          0.22061191626409019,
          0.20186781609195403,
          0.054528101333071614,
          0.4856979267116682,
          0.2603373015873016
        ],
        "algoritmo": "NSGA-III",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.05602716468590832,
          0.23832528180354268,
          0.21264367816091953,
          0.05895871545176089,
          0.47326623272259727,
          0.26359126984126985
        ],
        "algoritmo": "NSGA-III",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.07570523891767415,
          0.23027375201288244,
          0.21408045977011494,
          0.04875401259632728,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.05537190082644628,
          0.23671497584541062,
          0.22198275862068967,
          0.05895871545176089,
          0.4735997267759563,
          0.26130952380952377
        ],
        "algoritmo": "SMS-EMOA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06036972848064703,
          0.23510466988727857,
          0.19181034482758622,
          0.051308021657377884,
          0.4723554859102111,
          0.2646825396825397
        ],
        "algoritmo": "SMS-EMOA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.070446735395189,
          0.2286634460547504,
          0.22270114942528735,
          0.054528101333071614,
          0.4855465820207864,
          0.25033730158730155
        ],
        "algoritmo": "MOEA/D",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.0700280112044818,
          0.2286634460547504,
          0.21120689655172414,
          0.051308021657377884,
          0.4863126808100289,
          0.25803571428571426
        ],
        "algoritmo": "MOEA/D",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "MOEA/D",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.23027375201288244,
          0.21695402298850575,
          0.054528101333071614,
          0.49762870995392694,
          0.2531150793650794
        ],
        "algoritmo": "RVEA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22544283413848631,
          0.21120689655172414,
          0.051308021657377884,
          0.47292470266795245,
          0.2656746031746032
        ],
        "algoritmo": "RVEA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.23671497584541062,
          0.21192528735632185,
          0.05895871545176089,
          0.48512870995392693,
          0.2561706349206349
        ],
        "algoritmo": "RVEA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.051308021657377884,
          0.48512870995392693,
          0.25672619047619044
        ],
        "algoritmo": "RVEA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "RVEA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06678082191780822,
          0.2318840579710145,
          0.20114942528735633,
          0.051308021657377884,
          0.4730465820207864,
          0.2623412698412698
        ],
        "algoritmo": "RVEA",
        "run": 18,
        "seed_moea": 18
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19827586206896552,
          0.05895871545176089,
          0.4723554859102111,
          0.2638690476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.05722713864306785,
          0.23027375201288244,
          0.17097701149425287,
          0.051308021657377884,
          0.4729133183327976,
          0.266984126984127
        ],
        "algoritmo": "SMS-EMOA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22544283413848631,
          0.21336206896551724,
          0.051308021657377884,
          0.4729474713382621,
          0.26775793650793644
        ],
        "algoritmo": "SMS-EMOA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.05748122472559214,
          0.22705314009661837,
          0.19468390804597702,
          0.051308021657377884,
          0.4726287099539269,
          0.2637896825396825
        ],
        "algoritmo": "SMS-EMOA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.062252405206564804,
          0.22544283413848631,
          0.22916666666666666,
          0.051308021657377884,
          0.4729474713382621,
          0.2695436507936508
        ],
        "algoritmo": "MOEA/D",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.05839002267573696,
          0.22383252818035426,
          0.23419540229885058,
          0.051308021657377884,
          0.4729474713382621,
          0.2686507936507936
        ],
        "algoritmo": "MOEA/D",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06379310344827586,
          0.23027375201288244,
          0.20833333333333334,
          0.051308021657377884,
          0.47324346405228757,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.051308021657377884,
          0.48512870995392693,
          0.25672619047619044
        ],
        "algoritmo": "MOEA/D",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.07225913621262459,
          0.23349436392914655,
          0.20402298850574713,
          0.051308021657377884,
          0.4729474713382621,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06735751295336788,
          0.2318840579710145,
          0.21048850574712644,
          0.051308021657377884,
          0.4726742472945462,
          0.2658730158730158
        ],
        "algoritmo": "RVEA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.057713963963963964,
          0.22705314009661837,
          0.19755747126436782,
          0.054528101333071614,
          0.4851287099539269,
          0.2561706349206349
        ],
        "algoritmo": "RVEA",
        "run": 19,
        "seed_moea": 19
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.2623412698412698
        ],
        "algoritmo": "NSGA-III",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06598407281001138,
          0.23671497584541062,
          0.20905172413793102,
          0.05895871545176089,
          0.4794706953819779,
          0.25658730158730153
        ],
        "algoritmo": "NSGA-III",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06476828587381352,
          0.2286634460547504,
          0.21408045977011494,
          0.051308021657377884,
          0.4854360870031072,
          0.25595238095238093
        ],
        "algoritmo": "NSGA-III",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.057451649601820254,
          0.2318840579710145,
          0.21264367816091953,
          0.05895871545176089,
          0.47326623272259727,
          0.2642857142857143
        ],
        "algoritmo": "NSGA-III",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06452546296296297,
          0.23510466988727857,
          0.20833333333333334,
          0.05895871545176089,
          0.4727733579770706,
          0.26130952380952377
        ],
        "algoritmo": "SMS-EMOA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06119571347997744,
          0.23510466988727857,
          0.20330459770114942,
          0.05895871545176089,
          0.4726287099539269,
          0.2616468253968254
        ],
        "algoritmo": "MOEA/D",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06345177664974619,
          0.23027375201288244,
          0.20330459770114942,
          0.051308021657377884,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.20114942528735633,
          0.051308021657377884,
          0.47324346405228757,
          0.2653174603174603
        ],
        "algoritmo": "RVEA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.0639269406392694,
          0.23510466988727857,
          0.19468390804597702,
          0.05895871545176089,
          0.47264009428908177,
          0.266984126984127
        ],
        "algoritmo": "RVEA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06370875995449375,
          0.2222222222222222,
          0.22126436781609196,
          0.052446841924528934,
          0.4729133183327976,
          0.26587301587301587
        ],
        "algoritmo": "RVEA",
        "run": 20,
        "seed_moea": 20
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06770833333333333,
          0.2318840579710145,
          0.20545977011494254,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06934731934731934,
          0.23510466988727857,
          0.18606321839080459,
          0.051308021657377884,
          0.48038144219436407,
          0.2637301587301587
        ],
        "algoritmo": "NSGA-III",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19827586206896552,
          0.05895871545176089,
          0.4723554859102111,
          0.2638690476190476
        ],
        "algoritmo": "NSGA-III",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.07882882882882883,
          0.23510466988727857,
          0.20761494252873564,
          0.04875401259632728,
          0.4734108807457409,
          0.2700396825396825
        ],
        "algoritmo": "NSGA-III",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06830122591943959,
          0.22705314009661837,
          0.21192528735632185,
          0.05895871545176089,
          0.4727733579770706,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.20114942528735633,
          0.051308021657377884,
          0.4735394567663131,
          0.2653174603174603
        ],
        "algoritmo": "SMS-EMOA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.07829591249280368,
          0.2318840579710145,
          0.21336206896551724,
          0.051308021657377884,
          0.47860548591021107,
          0.2614484126984127
        ],
        "algoritmo": "SMS-EMOA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.07536231884057971,
          0.2318840579710145,
          0.1932471264367816,
          0.051308021657377884,
          0.47285639665702345,
          0.26829365079365075
        ],
        "algoritmo": "SMS-EMOA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.47860548591021107,
          0.26178571428571423
        ],
        "algoritmo": "SMS-EMOA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "SMS-EMOA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "MOEA/D",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06060606060606061,
          0.22544283413848631,
          0.20402298850574713,
          0.051308021657377884,
          0.47319792671166827,
          0.2640873015873016
        ],
        "algoritmo": "MOEA/D",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.20114942528735633,
          0.051308021657377884,
          0.47326623272259727,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.23027375201288244,
          0.22270114942528735,
          0.051308021657377884,
          0.48542470266795246,
          0.2617857142857143
        ],
        "algoritmo": "RVEA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06397306397306397,
          0.23510466988727857,
          0.20402298850574713,
          0.051308021657377884,
          0.47324346405228757,
          0.2642857142857143
        ],
        "algoritmo": "RVEA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06953828828828829,
          0.24154589371980675,
          0.20833333333333334,
          0.051308021657377884,
          0.47195770384656593,
          0.2610119047619047
        ],
        "algoritmo": "RVEA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 21,
        "seed_moea": 21
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.08051801801801801,
          0.23027375201288244,
          0.1968390804597701,
          0.051308021657377884,
          0.4729930086788814,
          0.26865079365079364
        ],
        "algoritmo": "NSGA-III",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06949352179034159,
          0.23027375201288244,
          0.20545977011494254,
          0.051308021657377884,
          0.4723554859102111,
          0.26587301587301587
        ],
        "algoritmo": "NSGA-III",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.07201309328968904,
          0.23027375201288244,
          0.21767241379310345,
          0.054528101333071614,
          0.4919706953819779,
          0.2539484126984127
        ],
        "algoritmo": "NSGA-III",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.05893965031020868,
          0.23349436392914655,
          0.21408045977011494,
          0.05895871545176089,
          0.4726742472945462,
          0.2668452380952381
        ],
        "algoritmo": "SMS-EMOA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.057451649601820254,
          0.2318840579710145,
          0.21767241379310345,
          0.05895871545176089,
          0.4729930086788814,
          0.2642857142857143
        ],
        "algoritmo": "SMS-EMOA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.05651176133103844,
          0.22705314009661837,
          0.22270114942528735,
          0.05895871545176089,
          0.47326623272259727,
          0.26595238095238094
        ],
        "algoritmo": "SMS-EMOA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.08655462184873951,
          0.22705314009661837,
          0.1910919540229885,
          0.051308021657377884,
          0.4729930086788814,
          0.26795634920634914
        ],
        "algoritmo": "MOEA/D",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.23027375201288244,
          0.20833333333333334,
          0.051308021657377884,
          0.4729474713382621,
          0.2658730158730158
        ],
        "algoritmo": "MOEA/D",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06331629755820557,
          0.23027375201288244,
          0.21264367816091953,
          0.051308021657377884,
          0.4735394567663131,
          0.2656746031746032
        ],
        "algoritmo": "RVEA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.055162241887905604,
          0.23510466988727857,
          0.17672413793103448,
          0.05895871545176089,
          0.4729474713382621,
          0.259563492063492
        ],
        "algoritmo": "RVEA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06031468531468531,
          0.23510466988727857,
          0.20043103448275862,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.05982905982905983,
          0.22544283413848631,
          0.2025862068965517,
          0.054528101333071614,
          0.4857206953819779,
          0.25196608946608945
        ],
        "algoritmo": "RVEA",
        "run": 22,
        "seed_moea": 22
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.065587734241908,
          0.22061191626409019,
          0.21264367816091953,
          0.054528101333071614,
          0.4851287099539269,
          0.2561706349206349
        ],
        "algoritmo": "NSGA-III",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.07783564814814815,
          0.23671497584541062,
          0.20833333333333334,
          0.051308021657377884,
          0.47860548591021107,
          0.26025793650793644
        ],
        "algoritmo": "NSGA-III",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06597819850831899,
          0.22705314009661837,
          0.20761494252873564,
          0.051308021657377884,
          0.47319792671166827,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06958762886597938,
          0.2222222222222222,
          0.21408045977011494,
          0.052446841924528934,
          0.47292470266795245,
          0.27073412698412697
        ],
        "algoritmo": "SMS-EMOA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.061804335090802576,
          0.22705314009661837,
          0.20186781609195403,
          0.05895871545176089,
          0.47319792671166827,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.05583756345177665,
          0.23027375201288244,
          0.20402298850574713,
          0.051308021657377884,
          0.47293608700310724,
          0.2642857142857143
        ],
        "algoritmo": "SMS-EMOA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19827586206896552,
          0.05895871545176089,
          0.4723554859102111,
          0.2638690476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "MOEA/D",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 23,
        "seed_moea": 23
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06476828587381352,
          0.2286634460547504,
          0.21408045977011494,
          0.051308021657377884,
          0.4854360870031072,
          0.25595238095238093
        ],
        "algoritmo": "NSGA-III",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "NSGA-III",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06828703703703703,
          0.22705314009661837,
          0.20186781609195403,
          0.051308021657377884,
          0.4730465820207864,
          0.26323412698412696
        ],
        "algoritmo": "NSGA-III",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06345177664974619,
          0.23027375201288244,
          0.20905172413793102,
          0.051308021657377884,
          0.47293608700310724,
          0.264484126984127
        ],
        "algoritmo": "SMS-EMOA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.08067226890756303,
          0.23349436392914655,
          0.20545977011494254,
          0.051308021657377884,
          0.4726742472945462,
          0.267063492063492
        ],
        "algoritmo": "SMS-EMOA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.47860548591021107,
          0.2601190476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.065587734241908,
          0.22061191626409019,
          0.21264367816091953,
          0.054528101333071614,
          0.4851287099539269,
          0.2561706349206349
        ],
        "algoritmo": "SMS-EMOA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22544283413848631,
          0.21192528735632185,
          0.051308021657377884,
          0.4788787099539269,
          0.258531746031746
        ],
        "algoritmo": "MOEA/D",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06913996627318718,
          0.23510466988727857,
          0.20617816091954022,
          0.051308021657377884,
          0.4738582181506482,
          0.26769841269841266
        ],
        "algoritmo": "MOEA/D",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "MOEA/D",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06590509666080843,
          0.23510466988727857,
          0.19755747126436782,
          0.05895871545176089,
          0.47319792671166827,
          0.26442460317460315
        ],
        "algoritmo": "RVEA",
        "run": 24,
        "seed_moea": 24
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19899425287356323,
          0.05895871545176089,
          0.4723554859102111,
          0.26476190476190475
        ],
        "algoritmo": "NSGA-III",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.05890804597701149,
          0.22544283413848631,
          0.21695402298850575,
          0.04875401259632728,
          0.4851287099539269,
          0.2539484126984127
        ],
        "algoritmo": "NSGA-III",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.22705314009661837,
          0.21767241379310345,
          0.051308021657377884,
          0.4726287099539269,
          0.26170634920634916
        ],
        "algoritmo": "NSGA-III",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06122448979591837,
          0.22544283413848631,
          0.22844827586206898,
          0.051308021657377884,
          0.4730988160291439,
          0.2606150793650793
        ],
        "algoritmo": "SMS-EMOA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.05909351692484222,
          0.2286634460547504,
          0.20114942528735633,
          0.051308021657377884,
          0.4738468338154934,
          0.2740079365079365
        ],
        "algoritmo": "SMS-EMOA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.23027375201288244,
          0.20761494252873564,
          0.051308021657377884,
          0.4732206953819779,
          0.26865079365079364
        ],
        "algoritmo": "SMS-EMOA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.1903735632183908,
          0.05895871545176089,
          0.47326623272259727,
          0.2642857142857143
        ],
        "algoritmo": "SMS-EMOA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.07491582491582492,
          0.23671497584541062,
          0.22844827586206898,
          0.051308021657377884,
          0.47195770384656593,
          0.264484126984127
        ],
        "algoritmo": "MOEA/D",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.07614213197969542,
          0.22705314009661837,
          0.20905172413793102,
          0.051308021657377884,
          0.47326623272259727,
          0.26517857142857143
        ],
        "algoritmo": "MOEA/D",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06452546296296297,
          0.23510466988727857,
          0.21264367816091953,
          0.05895871545176089,
          0.4732206953819779,
          0.2571428571428571
        ],
        "algoritmo": "RVEA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19899425287356323,
          0.05895871545176089,
          0.4723554859102111,
          0.26476190476190475
        ],
        "algoritmo": "RVEA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.08019406392694063,
          0.22544283413848631,
          0.23419540229885058,
          0.051308021657377884,
          0.47265147862423657,
          0.26795634920634914
        ],
        "algoritmo": "RVEA",
        "run": 25,
        "seed_moea": 25
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "NSGA-III",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06684027777777778,
          0.23349436392914655,
          0.1867816091954023,
          0.051308021657377884,
          0.4726742472945462,
          0.2649801587301587
        ],
        "algoritmo": "NSGA-III",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.22061191626409019,
          0.20761494252873564,
          0.051308021657377884,
          0.4732206953819779,
          0.2666468253968254
        ],
        "algoritmo": "NSGA-III",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06655092592592593,
          0.23510466988727857,
          0.22126436781609196,
          0.051308021657377884,
          0.4851287099539269,
          0.2550595238095238
        ],
        "algoritmo": "NSGA-III",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19827586206896552,
          0.05895871545176089,
          0.4723554859102111,
          0.2638690476190476
        ],
        "algoritmo": "NSGA-III",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.1853448275862069,
          0.051308021657377884,
          0.47264009428908177,
          0.2658730158730158
        ],
        "algoritmo": "SMS-EMOA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.059422750424448216,
          0.22705314009661837,
          0.20043103448275862,
          0.051308021657377884,
          0.47326623272259727,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22544283413848631,
          0.21336206896551724,
          0.051308021657377884,
          0.47860548591021107,
          0.2606150793650793
        ],
        "algoritmo": "SMS-EMOA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06735159817351598,
          0.22544283413848631,
          0.21695402298850575,
          0.051308021657377884,
          0.4729474713382621,
          0.267063492063492
        ],
        "algoritmo": "RVEA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06486181613085167,
          0.22705314009661837,
          0.21408045977011494,
          0.05895871545176089,
          0.4723554859102111,
          0.2654563492063492
        ],
        "algoritmo": "RVEA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06887052341597796,
          0.23349436392914655,
          0.21120689655172414,
          0.04875401259632728,
          0.47312962070073933,
          0.26650793650793647
        ],
        "algoritmo": "RVEA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.07204116638078902,
          0.23027375201288244,
          0.20833333333333334,
          0.051308021657377884,
          0.47293608700310724,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06770833333333333,
          0.22544283413848631,
          0.19468390804597702,
          0.054528101333071614,
          0.4857662327225972,
          0.25658730158730153
        ],
        "algoritmo": "RVEA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.07328805885681947,
          0.2286634460547504,
          0.21336206896551724,
          0.054528101333071614,
          0.4854360870031072,
          0.25706349206349205
        ],
        "algoritmo": "RVEA",
        "run": 26,
        "seed_moea": 26
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "NSGA-III",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06379310344827586,
          0.22544283413848631,
          0.20689655172413793,
          0.051308021657377884,
          0.4728028233151184,
          0.25950396825396826
        ],
        "algoritmo": "NSGA-III",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19899425287356323,
          0.05895871545176089,
          0.4723554859102111,
          0.26476190476190475
        ],
        "algoritmo": "NSGA-III",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.07260435038212816,
          0.23027375201288244,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.2640873015873016
        ],
        "algoritmo": "NSGA-III",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.2025862068965517,
          0.051308021657377884,
          0.4726287099539269,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19899425287356323,
          0.05895871545176089,
          0.4723554859102111,
          0.26476190476190475
        ],
        "algoritmo": "SMS-EMOA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.060814687320711415,
          0.2318840579710145,
          0.20689655172413793,
          0.04875401259632728,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "SMS-EMOA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.0642148277875073,
          0.22705314009661837,
          0.20689655172413793,
          0.051308021657377884,
          0.47319792671166827,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06539351851851852,
          0.23027375201288244,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.2646825396825397
        ],
        "algoritmo": "SMS-EMOA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.062214611872146115,
          0.2318840579710145,
          0.1961206896551724,
          0.05895871545176089,
          0.4738126808100289,
          0.2616468253968254
        ],
        "algoritmo": "MOEA/D",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06449771689497717,
          0.22705314009661837,
          0.1961206896551724,
          0.051308021657377884,
          0.4738126808100289,
          0.2623412698412698
        ],
        "algoritmo": "MOEA/D",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06412478336221837,
          0.21578099838969403,
          0.21264367816091953,
          0.051308021657377884,
          0.4851287099539269,
          0.25553571428571425
        ],
        "algoritmo": "MOEA/D",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "MOEA/D",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06509048453006422,
          0.23027375201288244,
          0.21264367816091953,
          0.052446841924528934,
          0.4730465820207864,
          0.260813492063492
        ],
        "algoritmo": "RVEA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22544283413848631,
          0.21192528735632185,
          0.051308021657377884,
          0.4851287099539269,
          0.2536706349206349
        ],
        "algoritmo": "RVEA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.2286634460547504,
          0.20186781609195403,
          0.051308021657377884,
          0.4863126808100289,
          0.253313492063492
        ],
        "algoritmo": "RVEA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06942102304665543,
          0.22544283413848631,
          0.1896551724137931,
          0.051308021657377884,
          0.4726287099539269,
          0.2636706349206349
        ],
        "algoritmo": "RVEA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.05834729201563372,
          0.22383252818035426,
          0.21767241379310345,
          0.054528101333071614,
          0.4857206953819779,
          0.25748015873015867
        ],
        "algoritmo": "RVEA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06370875995449375,
          0.2222222222222222,
          0.21192528735632185,
          0.052446841924528934,
          0.47319792671166827,
          0.26587301587301587
        ],
        "algoritmo": "RVEA",
        "run": 27,
        "seed_moea": 27
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4729474713382621,
          0.260813492063492
        ],
        "algoritmo": "NSGA-III",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.07876712328767123,
          0.23349436392914655,
          0.20545977011494254,
          0.051308021657377884,
          0.4729930086788814,
          0.26636904761904756
        ],
        "algoritmo": "NSGA-III",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.065587734241908,
          0.22061191626409019,
          0.21264367816091953,
          0.054528101333071614,
          0.4851287099539269,
          0.2561706349206349
        ],
        "algoritmo": "NSGA-III",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.23671497584541062,
          0.20833333333333334,
          0.051308021657377884,
          0.4848554859102111,
          0.2571428571428571
        ],
        "algoritmo": "NSGA-III",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.0740418118466899,
          0.2431561996779388,
          0.18893678160919541,
          0.04875401259632728,
          0.4736157987785278,
          0.26323412698412696
        ],
        "algoritmo": "NSGA-III",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06958762886597938,
          0.22544283413848631,
          0.20689655172413793,
          0.054528101333071614,
          0.4863126808100289,
          0.2547438672438672
        ],
        "algoritmo": "SMS-EMOA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.07987312572087658,
          0.23510466988727857,
          0.21982758620689655,
          0.04875401259632728,
          0.4735394567663131,
          0.2656746031746031
        ],
        "algoritmo": "SMS-EMOA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06815578465063,
          0.22061191626409019,
          0.22629310344827586,
          0.054528101333071614,
          0.48541331833279755,
          0.25936507936507935
        ],
        "algoritmo": "SMS-EMOA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.0768566493955095,
          0.23510466988727857,
          0.22054597701149425,
          0.04875401259632728,
          0.4735394567663131,
          0.2656746031746031
        ],
        "algoritmo": "SMS-EMOA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06436781609195402,
          0.23027375201288244,
          0.19827586206896552,
          0.051308021657377884,
          0.47265147862423657,
          0.2672619047619047
        ],
        "algoritmo": "MOEA/D",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06828703703703703,
          0.22705314009661837,
          0.20330459770114942,
          0.051308021657377884,
          0.47334257473481195,
          0.2662103174603174
        ],
        "algoritmo": "MOEA/D",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06958473625140292,
          0.22383252818035426,
          0.21551724137931033,
          0.05640970366511275,
          0.4851287099539269,
          0.25192460317460313
        ],
        "algoritmo": "RVEA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06033977738722906,
          0.2222222222222222,
          0.20617816091954022,
          0.052446841924528934,
          0.47319792671166827,
          0.26587301587301587
        ],
        "algoritmo": "RVEA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06770833333333333,
          0.22544283413848631,
          0.19468390804597702,
          0.054528101333071614,
          0.4857662327225972,
          0.25658730158730153
        ],
        "algoritmo": "RVEA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.072737686139748,
          0.22544283413848631,
          0.22270114942528735,
          0.054528101333071614,
          0.4855465820207864,
          0.253313492063492
        ],
        "algoritmo": "RVEA",
        "run": 28,
        "seed_moea": 28
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06597819850831899,
          0.22705314009661837,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06963470319634703,
          0.23510466988727857,
          0.20402298850574713,
          0.051308021657377884,
          0.4723554859102111,
          0.2630952380952381
        ],
        "algoritmo": "NSGA-III",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.058434081750143925,
          0.22705314009661837,
          0.19755747126436782,
          0.051308021657377884,
          0.4730465820207864,
          0.26442460317460315
        ],
        "algoritmo": "SMS-EMOA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06949352179034159,
          0.23027375201288244,
          0.20474137931034483,
          0.051308021657377884,
          0.47297024000857174,
          0.2691468253968254
        ],
        "algoritmo": "SMS-EMOA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19827586206896552,
          0.05895871545176089,
          0.4723554859102111,
          0.2638690476190476
        ],
        "algoritmo": "MOEA/D",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20761494252873564,
          0.051308021657377884,
          0.47265147862423657,
          0.2658730158730158
        ],
        "algoritmo": "MOEA/D",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06538237011091652,
          0.23510466988727857,
          0.20474137931034483,
          0.051308021657377884,
          0.4729474713382621,
          0.2599206349206349
        ],
        "algoritmo": "RVEA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.058434081750143925,
          0.2318840579710145,
          0.1961206896551724,
          0.05895871545176089,
          0.4738126808100289,
          0.2616468253968254
        ],
        "algoritmo": "RVEA",
        "run": 29,
        "seed_moea": 29
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "NSGA-III",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.0663793103448276,
          0.23349436392914655,
          0.1932471264367816,
          0.054528101333071614,
          0.4856979267116682,
          0.2561327561327561
        ],
        "algoritmo": "NSGA-III",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06701631701631701,
          0.22705314009661837,
          0.19827586206896552,
          0.051308021657377884,
          0.47264009428908177,
          0.267063492063492
        ],
        "algoritmo": "NSGA-III",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.19827586206896552,
          0.05895871545176089,
          0.4723554859102111,
          0.2638690476190476
        ],
        "algoritmo": "NSGA-III",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.0727489564698867,
          0.23510466988727857,
          0.19827586206896552,
          0.052446841924528934,
          0.47292470266795245,
          0.2662103174603174
        ],
        "algoritmo": "NSGA-III",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06701328711727325,
          0.23349436392914655,
          0.20402298850574713,
          0.054528101333071614,
          0.4726742472945462,
          0.2649801587301587
        ],
        "algoritmo": "SMS-EMOA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.2222222222222222,
          0.21408045977011494,
          0.051308021657377884,
          0.4723554859102111,
          0.2656746031746032
        ],
        "algoritmo": "SMS-EMOA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06425702811244981,
          0.2222222222222222,
          0.20761494252873564,
          0.051308021657377884,
          0.4726287099539269,
          0.26456349206349206
        ],
        "algoritmo": "MOEA/D",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.07094594594594594,
          0.23027375201288244,
          0.21695402298850575,
          0.054528101333071614,
          0.4913787099539269,
          0.2509722222222222
        ],
        "algoritmo": "RVEA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.0668859649122807,
          0.23510466988727857,
          0.1968390804597701,
          0.05895871545176089,
          0.4732206953819779,
          0.2642857142857143
        ],
        "algoritmo": "RVEA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.23027375201288244,
          0.21192528735632185,
          0.05895871545176089,
          0.4851287099539269,
          0.25297619047619047
        ],
        "algoritmo": "RVEA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.1968390804597701,
          0.051308021657377884,
          0.47326623272259727,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06345177664974619,
          0.23510466988727857,
          0.20905172413793102,
          0.05895871545176089,
          0.47293608700310724,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 30,
        "seed_moea": 30
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "NSGA-III",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "NSGA-III",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "NSGA-III",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "NSGA-III",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "NSGA-III",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "SMS-EMOA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.21192528735632185,
          0.05895871545176089,
          0.4726287099539269,
          0.2622023809523809
        ],
        "algoritmo": "SMS-EMOA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "SMS-EMOA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "SMS-EMOA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "SMS-EMOA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "SMS-EMOA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06831065759637188,
          0.23027375201288244,
          0.21048850574712644,
          0.06051800409166196,
          0.4722108378870674,
          0.2599206349206349
        ],
        "algoritmo": "SMS-EMOA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.23027375201288244,
          0.21192528735632185,
          0.05895871545176089,
          0.4851287099539269,
          0.25297619047619047
        ],
        "algoritmo": "SMS-EMOA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "MOEA/D",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "MOEA/D",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "MOEA/D",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.08088658606793321,
          0.23027375201288244,
          0.21479885057471265,
          0.04875401259632728,
          0.4727733579770706,
          0.2697420634920635
        ],
        "algoritmo": "MOEA/D",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "MOEA/D",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06616832779623477,
          0.23510466988727857,
          0.22341954022988506,
          0.051308021657377884,
          0.47223092789028176,
          0.2654761904761905
        ],
        "algoritmo": "MOEA/D",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.059726962457337884,
          0.22705314009661837,
          0.1961206896551724,
          0.051308021657377884,
          0.4738126808100289,
          0.26289682539682535
        ],
        "algoritmo": "MOEA/D",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.22705314009661837,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.0714699074074074,
          0.2318840579710145,
          0.20833333333333334,
          0.051308021657377884,
          0.4723554859102111,
          0.26378968253968255
        ],
        "algoritmo": "RVEA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.07196315486470926,
          0.22705314009661837,
          0.21336206896551724,
          0.051308021657377884,
          0.4723554859102111,
          0.26498015873015873
        ],
        "algoritmo": "RVEA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06475225225225224,
          0.22544283413848631,
          0.21695402298850575,
          0.054528101333071614,
          0.4851287099539269,
          0.2545039682539682
        ],
        "algoritmo": "RVEA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.0707683419988446,
          0.23671497584541062,
          0.21048850574712644,
          0.051308021657377884,
          0.4726628629593914,
          0.26795634920634914
        ],
        "algoritmo": "RVEA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06253585771658061,
          0.22705314009661837,
          0.20761494252873564,
          0.05895871545176089,
          0.4726287099539269,
          0.2638690476190476
        ],
        "algoritmo": "RVEA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06029579067121729,
          0.23027375201288244,
          0.21192528735632185,
          0.051308021657377884,
          0.4726287099539269,
          0.26289682539682535
        ],
        "algoritmo": "RVEA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06342434584755403,
          0.2318840579710145,
          0.2025862068965517,
          0.05895871545176089,
          0.4723554859102111,
          0.2622023809523809
        ],
        "algoritmo": "RVEA",
        "run": 31,
        "seed_moea": 31
      },
      {
        "objective_vector": [
          0.06742556917688267,
          0.21900161030595813,
          0.21767241379310345,
          0.054528101333071614,
          0.4851287099539269,
          0.2549801587301587
        ],
        "algoritmo": "RVEA",
        "run": 31,
        "seed_moea": 31
      }
    ],
    "statistical_tests": {
      "metric": "hv_2d",
      "n_runs": 31,
      "paired_by": "run/seed_moea (same instance + same feasible seed pool)",
      "friedman": {
        "statistic": 11.967273,
        "p_value": 0.007496,
        "significant_0_05": true
      },
      "pairwise_wilcoxon_holm": [
        {
          "a": "NSGA-III",
          "b": "SMS-EMOA",
          "wilcoxon_statistic": 177.5,
          "p_value_raw": 0.78232,
          "p_holm": 0.78232,
          "significant_0_05": false
        },
        {
          "a": "NSGA-III",
          "b": "MOEA/D",
          "wilcoxon_statistic": 79.0,
          "p_value_raw": 0.122798,
          "p_holm": 0.368394,
          "significant_0_05": false
        },
        {
          "a": "NSGA-III",
          "b": "RVEA",
          "wilcoxon_statistic": 97.0,
          "p_value_raw": 0.0091,
          "p_holm": 0.0546,
          "significant_0_05": false
        },
        {
          "a": "SMS-EMOA",
          "b": "MOEA/D",
          "wilcoxon_statistic": 95.0,
          "p_value_raw": 0.190413,
          "p_holm": 0.380826,
          "significant_0_05": false
        },
        {
          "a": "SMS-EMOA",
          "b": "RVEA",
          "wilcoxon_statistic": 99.5,
          "p_value_raw": 0.010723,
          "p_holm": 0.0546,
          "significant_0_05": false
        },
        {
          "a": "MOEA/D",
          "b": "RVEA",
          "wilcoxon_statistic": 100.0,
          "p_value_raw": 0.011053,
          "p_holm": 0.0546,
          "significant_0_05": false
        }
      ],
      "alpha": 0.05,
      "interpretation": "Friedman test detects a global difference (p=0.007496, alpha=0.05), but after Holm correction no pairwise difference remains significant (smallest adjusted p=0.0546: RVEA vs NSGA-III / SMS-EMOA / MOEA/D). Medians and IQRs overlap heavily (0.53057–0.53060), so practical difference is negligible on this one synthetic instance/budget. Reported: no clear winner."
    }
  },
  "determinismo": {
    "meta": {
      "fecha_utc": "2026-12-29T06:43:02+00:00",
      "python": "3.12.2",
      "ortools": "9.15.6755",
      "pymoo": "0.6.1.6",
      "numpy": "2.4.6",
      "plataforma": "Linux-6.14.0-33-generic-x86_64-with-glibc2.39",
      "instancia": "prepa-sintetica-42",
      "instance_id": "prepa-sintetica-42",
      "seed": 42,
      "repeticiones": 3,
      "presupuesto_evaluaciones": 160,
      "time_limit_reloj_s": 25.0,
      "hv_objectives": [
        "eficiencia_salas",
        "fragilidad"
      ],
      "hv_ref": [
        1.1,
        1.1
      ],
      "objective_names": [
        "huecos_alumno",
        "preferencias_docente",
        "traslados",
        "equidad_carga",
        "eficiencia_salas",
        "fragilidad"
      ],
      "hard_rules": 30,
      "semilla_deterministic_time": 1.0,
      "semilla_max_cut_rounds": 12,
      "semilla_cache_activa": 1,
      "metodo_evaluaciones": "Presupuesto fijo de 160 evaluaciones (cada evaluación = una llamada distinta a validate() sobre H01-H30); semilla CP-SAT canónica con max_deterministic_time=1.0, num_workers=1 y cacheada en el módulo; LNS determinism con random.Random(seed) sin time.monotonic() en el bucle.",
      "metodo_reloj": "optimizer.optimize(instance, seed=42, time_limit=25.0) sin cambios; CP-SAT con max_time_in_seconds, LNS y NSGA-II cortados por time.monotonic().",
      "limitacion": "Una sola instancia sintética (prepa-sintetica-42) con 61 sesiones y 30 reglas duras; la repetibilidad exacta se garantiza para la misma versión de Python/OR-Tools y el mismo presupuesto, no para otras versiones de los solvers ni para instancias distintas."
    },
    "corridas": [
      {
        "modo": "evaluaciones",
        "repeticion": 1,
        "seed": 42,
        "evaluaciones": 160,
        "front_size": 18,
        "hv_2d": 0.5155098321033789,
        "runtime_s": 3.274,
        "identical_to_first": true,
        "nota": "Presupuesto fijo de 160 evaluaciones (cada evaluación = una llamada distinta a validate() sobre H01-H30); semilla CP-SAT canónica con max_deterministic_time=1.0, num_workers=1 y cacheada en el módulo; LNS determinism con random.Random(seed) sin time.monotonic() en el bucle. Semilla CP-SAT obtenida por max_deterministic_time (rondas de corte acotadas, sin reloj) y reutilizada desde la caché; validas=52, violaciones_front=0."
      },
      {
        "modo": "evaluaciones",
        "repeticion": 2,
        "seed": 42,
        "evaluaciones": 160,
        "front_size": 18,
        "hv_2d": 0.5155098321033789,
        "runtime_s": 1.226,
        "identical_to_first": true,
        "nota": "Presupuesto fijo de 160 evaluaciones (cada evaluación = una llamada distinta a validate() sobre H01-H30); semilla CP-SAT canónica con max_deterministic_time=1.0, num_workers=1 y cacheada en el módulo; LNS determinism con random.Random(seed) sin time.monotonic() en el bucle. Semilla CP-SAT obtenida por max_deterministic_time (rondas de corte acotadas, sin reloj) y reutilizada desde la caché; validas=52, violaciones_front=0."
      },
      {
        "modo": "evaluaciones",
        "repeticion": 3,
        "seed": 42,
        "evaluaciones": 160,
        "front_size": 18,
        "hv_2d": 0.5155098321033789,
        "runtime_s": 1.232,
        "identical_to_first": true,
        "nota": "Presupuesto fijo de 160 evaluaciones (cada evaluación = una llamada distinta a validate() sobre H01-H30); semilla CP-SAT canónica con max_deterministic_time=1.0, num_workers=1 y cacheada en el módulo; LNS determinism con random.Random(seed) sin time.monotonic() en el bucle. Semilla CP-SAT obtenida por max_deterministic_time (rondas de corte acotadas, sin reloj) y reutilizada desde la caché; validas=52, violaciones_front=0."
      },
      {
        "modo": "reloj",
        "repeticion": 1,
        "seed": 42,
        "evaluaciones": 13,
        "front_size": 3,
        "hv_2d": 0.5133802278121329,
        "runtime_s": 24.73,
        "identical_to_first": true,
        "nota": "Comparador reloj: optimizer.optimize(seed=42, time_limit=25.0) con time.monotonic() en CP-SAT/LNS/NSGA-II/baselines; CP-SAT=BASELINE_REPAIR, LNS=6, NSGA-II=2, violaciones_front=0."
      },
      {
        "modo": "reloj",
        "repeticion": 2,
        "seed": 42,
        "evaluaciones": 72,
        "front_size": 14,
        "hv_2d": 0.5248781111735071,
        "runtime_s": 24.663,
        "identical_to_first": false,
        "nota": "Comparador reloj: optimizer.optimize(seed=42, time_limit=25.0) con time.monotonic() en CP-SAT/LNS/NSGA-II/baselines; CP-SAT=FEASIBLE, LNS=5, NSGA-II=5, violaciones_front=0."
      },
      {
        "modo": "reloj",
        "repeticion": 3,
        "seed": 42,
        "evaluaciones": 48,
        "front_size": 7,
        "hv_2d": 0.5305841792454344,
        "runtime_s": 24.589,
        "identical_to_first": false,
        "nota": "Comparador reloj: optimizer.optimize(seed=42, time_limit=25.0) con time.monotonic() en CP-SAT/LNS/NSGA-II/baselines; CP-SAT=FEASIBLE, LNS=4, NSGA-II=4, violaciones_front=0."
      }
    ],
    "runs": [
      {
        "modo": "evaluaciones",
        "repeticion": 1,
        "seed": 42,
        "evaluaciones": 160,
        "front_size": 18,
        "hv_2d": 0.5155098321033789,
        "runtime_s": 3.274,
        "identical_to_first": true,
        "nota": "Presupuesto fijo de 160 evaluaciones (cada evaluación = una llamada distinta a validate() sobre H01-H30); semilla CP-SAT canónica con max_deterministic_time=1.0, num_workers=1 y cacheada en el módulo; LNS determinism con random.Random(seed) sin time.monotonic() en el bucle. Semilla CP-SAT obtenida por max_deterministic_time (rondas de corte acotadas, sin reloj) y reutilizada desde la caché; validas=52, violaciones_front=0."
      },
      {
        "modo": "evaluaciones",
        "repeticion": 2,
        "seed": 42,
        "evaluaciones": 160,
        "front_size": 18,
        "hv_2d": 0.5155098321033789,
        "runtime_s": 1.226,
        "identical_to_first": true,
        "nota": "Presupuesto fijo de 160 evaluaciones (cada evaluación = una llamada distinta a validate() sobre H01-H30); semilla CP-SAT canónica con max_deterministic_time=1.0, num_workers=1 y cacheada en el módulo; LNS determinism con random.Random(seed) sin time.monotonic() en el bucle. Semilla CP-SAT obtenida por max_deterministic_time (rondas de corte acotadas, sin reloj) y reutilizada desde la caché; validas=52, violaciones_front=0."
      },
      {
        "modo": "evaluaciones",
        "repeticion": 3,
        "seed": 42,
        "evaluaciones": 160,
        "front_size": 18,
        "hv_2d": 0.5155098321033789,
        "runtime_s": 1.232,
        "identical_to_first": true,
        "nota": "Presupuesto fijo de 160 evaluaciones (cada evaluación = una llamada distinta a validate() sobre H01-H30); semilla CP-SAT canónica con max_deterministic_time=1.0, num_workers=1 y cacheada en el módulo; LNS determinism con random.Random(seed) sin time.monotonic() en el bucle. Semilla CP-SAT obtenida por max_deterministic_time (rondas de corte acotadas, sin reloj) y reutilizada desde la caché; validas=52, violaciones_front=0."
      },
      {
        "modo": "reloj",
        "repeticion": 1,
        "seed": 42,
        "evaluaciones": 13,
        "front_size": 3,
        "hv_2d": 0.5133802278121329,
        "runtime_s": 24.73,
        "identical_to_first": true,
        "nota": "Comparador reloj: optimizer.optimize(seed=42, time_limit=25.0) con time.monotonic() en CP-SAT/LNS/NSGA-II/baselines; CP-SAT=BASELINE_REPAIR, LNS=6, NSGA-II=2, violaciones_front=0."
      },
      {
        "modo": "reloj",
        "repeticion": 2,
        "seed": 42,
        "evaluaciones": 72,
        "front_size": 14,
        "hv_2d": 0.5248781111735071,
        "runtime_s": 24.663,
        "identical_to_first": false,
        "nota": "Comparador reloj: optimizer.optimize(seed=42, time_limit=25.0) con time.monotonic() en CP-SAT/LNS/NSGA-II/baselines; CP-SAT=FEASIBLE, LNS=5, NSGA-II=5, violaciones_front=0."
      },
      {
        "modo": "reloj",
        "repeticion": 3,
        "seed": 42,
        "evaluaciones": 48,
        "front_size": 7,
        "hv_2d": 0.5305841792454344,
        "runtime_s": 24.589,
        "identical_to_first": false,
        "nota": "Comparador reloj: optimizer.optimize(seed=42, time_limit=25.0) con time.monotonic() en CP-SAT/LNS/NSGA-II/baselines; CP-SAT=FEASIBLE, LNS=4, NSGA-II=4, violaciones_front=0."
      }
    ],
    "resumen": {
      "evaluaciones_identicas_primera": 3,
      "evaluaciones_total": 3,
      "reloj_identicas_primera": 1,
      "reloj_total": 3,
      "evaluaciones_por_repeticion": [
        160,
        160,
        160
      ],
      "evaluaciones_front_size": [
        18,
        18,
        18
      ],
      "evaluaciones_hv_2d": [
        0.5155098321033789,
        0.5155098321033789,
        0.5155098321033789
      ],
      "reloj_evaluaciones_por_repeticion": [
        13,
        72,
        48
      ],
      "reloj_front_size": [
        3,
        14,
        7
      ],
      "reloj_hv_2d": [
        0.5133802278121329,
        0.5248781111735071,
        0.5305841792454344
      ],
      "violaciones_front_todas": 0
    },
    "frentes_auditoria": {
      "evaluaciones": [
        [
          0.04647160068846815,
          0.2318840579710145,
          0.14942528735632185,
          0.052446841924528934,
          0.49302609021750776,
          0.26178571428571423
        ],
        [
          0.04647160068846815,
          0.2318840579710145,
          0.14942528735632185,
          0.051308021657377884,
          0.4992760902175078,
          0.26043831168831166
        ],
        [
          0.04647160068846815,
          0.23671497584541062,
          0.14942528735632185,
          0.051308021657377884,
          0.5055260902175078,
          0.25696608946608945
        ],
        [
          0.053069420539300055,
          0.2318840579710145,
          0.15373563218390804,
          0.051308021657377884,
          0.4935270009643201,
          0.26386904761904756
        ],
        [
          0.053069420539300055,
          0.2318840579710145,
          0.15660919540229884,
          0.051308021657377884,
          0.49327654559091394,
          0.26178571428571423
        ],
        [
          0.05622489959839357,
          0.2318840579710145,
          0.16163793103448276,
          0.052446841924528934,
          0.49260821815064826,
          0.25936507936507935
        ],
        [
          0.05622489959839357,
          0.2318840579710145,
          0.16091954022988506,
          0.052446841924528934,
          0.4929269795349834,
          0.2614484126984127
        ],
        [
          0.05565117613310384,
          0.23671497584541062,
          0.16163793103448276,
          0.051308021657377884,
          0.49260821815064826,
          0.26075396825396824
        ],
        [
          0.05421686746987952,
          0.2318840579710145,
          0.16954022988505746,
          0.052446841924528934,
          0.49260821815064826,
          0.25936507936507935
        ],
        [
          0.0563973063973064,
          0.2318840579710145,
          0.1724137931034483,
          0.052446841924528934,
          0.49260821815064826,
          0.25761904761904764
        ],
        [
          0.06598984771573604,
          0.23671497584541062,
          0.16163793103448276,
          0.052446841924528934,
          0.4922894567663131,
          0.257281746031746
        ],
        [
          0.061447811447811446,
          0.2318840579710145,
          0.1724137931034483,
          0.052446841924528934,
          0.49260821815064826,
          0.2567261904761905
        ],
        [
          0.060128429655575015,
          0.23349436392914655,
          0.17313218390804597,
          0.051308021657377884,
          0.49260821815064826,
          0.26075396825396824
        ],
        [
          0.07111477210323998,
          0.24154589371980675,
          0.1781609195402299,
          0.052446841924528934,
          0.4919934640522876,
          0.25519841269841265
        ],
        [
          0.06628787878787878,
          0.24154589371980675,
          0.18318965517241378,
          0.06051800409166196,
          0.49168608700310723,
          0.2525595238095238
        ],
        [
          0.07111477210323998,
          0.24154589371980675,
          0.1781609195402299,
          0.06051800409166196,
          0.49168608700310723,
          0.25450396825396826
        ],
        [
          0.07240437158469945,
          0.23832528180354268,
          0.1824712643678161,
          0.06051800409166196,
          0.49168608700310723,
          0.2531150793650793
        ],
        [
          0.07884399551066218,
          0.23349436392914655,
          0.1932471264367816,
          0.06051800409166196,
          0.49168608700310723,
          0.2550595238095238
        ]
      ],
      "reloj": [
        [
          0.05123568414707655,
          0.22544283413848631,
          0.1724137931034483,
          0.051308021657377884,
          0.4911054859102111,
          0.2581150793650794
        ],
        [
          0.050901687027341484,
          0.23510466988727857,
          0.17385057471264367,
          0.05895871545176089,
          0.4911054859102111,
          0.258989898989899
        ],
        [
          0.04695652173913043,
          0.23027375201288244,
          0.1939655172413793,
          0.05895871545176089,
          0.4911054859102111,
          0.25686507936507935
        ]
      ]
    }
  },
  "mexico_bridge": {
    "fuentes": [
      {
        "institucion": "Universidad Nacional Autónoma de México — Facultad de Ingeniería (SSA)",
        "pais": "México",
        "url": "https://www.ssa.ingenieria.unam.mx/horarios.html",
        "documento": "Horarios de asignaturas, semestre 2027-1; tablas HTML públicas de https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/1433.html (ANÁLISIS NUMÉRICO), https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/1644.html (BASES DE DATOS y LAB. BASES DE DATOS 6644), https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/406.html (INTELIGENCIA ARTIFICIAL) e índice https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/listaAsignatura.js; sello en la fuente: 'Horario Actualizado: 20:00:02 11-12-2026'. Fragmento de 57 filas, días Lun-Vie, con 'Mie' normalizado a 'Mié' y rangos 'HH:MM a HH:MM' normalizados a 'HH:MM-HH:MM'.",
        "fecha_consulta": "2026-12-28",
        "campos": {
          "codigo_asignatura": "verificado",
          "asignatura": "verificado",
          "grupo": "verificado",
          "dia": "verificado",
          "bloque": "verificado",
          "aula": "verificado",
          "docente_anonimizado": "verificado",
          "cupo_grupo_numerico": "no_disponible_en_fuente",
          "cupo_grupo_indicador": "no_disponible_en_fuente",
          "aforo_espacios": "no_disponible_en_fuente",
          "matricula": "no_disponible_en_fuente",
          "disponibilidad_docente": "no_disponible_en_fuente",
          "equipamiento": "no_disponible_en_fuente",
          "prerrequisitos": "no_disponible_en_fuente",
          "turno": "no_disponible_en_fuente"
        },
        "filas": 57,
        "archivo_local": "data/real/unam_fi_2027_1.csv",
        "hallazgos": [
          {
            "tipo": "auditoria_informativa",
            "detalle": "57/57 filas válidas y 0 descartadas; 0 hallazgos de simultaneidad de aula, docente anonimizado o grupo y de rango horario fuera de 07:00-22:00 (auditoría informativa sobre la fuente pública, no validación institucional ni fallo del optimizador).",
            "resumen": {
              "sala_simultanea": 0,
              "docente_simultaneo": 0,
              "grupo_simultaneo": 0,
              "hora_fuera_de_rango": 0,
              "total": 0
            }
          },
          {
            "tipo": "verificacion_cruzada",
            "detalle": "CSV, JSON de ingesta y JSON de auditoría coinciden al recalcularlos "
          },
          {
            "tipo": "alcance_campos",
            "detalle": "Verifica codigo_asignatura, asignatura, grupo, dia, bloque, aula y docente anonimizado a DOC-###. No publica cupo, matrícula, aforo, disponibilidad docente, equipamiento ni prerrequisitos."
          }
        ],
        "nota": "Fragmento real de 57 filas, semestre 2027-1, extraído de tablas HTML públicas (HTTP 200) y validado con real_ingest.validar_registros y real_audit.auditar_registros. Los nombres de profesores de la fuente se anonimizan de forma determinism a DOC-### antes de guardarse; no hay datos de alumnos. Fuente institucional pública de consulta académica; la página no declara una licencia de reutilización, por lo que se usa un fragmento pequeño con fines de demostración académica y atribución explícita, sin fines comerciales. Sin datos personales de alumnos; docentes anonimizados de forma determinism a DOC-###. Consultar la fuente antes de cualquier uso posterior: las Divisiones Académicas pueden modificar los grupos en cualquier momento."
      },
      {
        "institucion": "Universidad Nacional Autónoma de México — Facultad de Medicina (Secretaría de Servicios Escolares)",
        "pais": "México",
        "url": "https://www.facmed.unam.mx/registro/regresa/docs/GrupoAsignHoraFecha.pdf",
        "documento": "'RELACIÓN DE GRUPOS' (encabezado: BLOQUE HORARIO GRUPO CLAVE ASIGNATURA CUPO Fecha), PDF público de la Secretaría de Servicios Escolares, Facultad de Medicina, UNAM. Fechas impresas en el documento: 26/09/2017 y 27/09/2017. Fragmento de las 60 primeras filas, transcritas literalmente sin normalizar el rango horario.",
        "fecha_consulta": "2026-12-29",
        "campos": {
          "codigo_asignatura": "verificado",
          "asignatura": "verificado",
          "grupo": "verificado",
          "dia": "no_disponible_en_fuente",
          "bloque": "verificado",
          "aula": "no_disponible_en_fuente",
          "docente_anonimizado": "no_disponible_en_fuente",
          "cupo_grupo_numerico": "verificado",
          "cupo_grupo_indicador": "no_disponible_en_fuente",
          "aforo_espacios": "no_disponible_en_fuente",
          "matricula": "no_disponible_en_fuente",
          "disponibilidad_docente": "no_disponible_en_fuente",
          "equipamiento": "no_disponible_en_fuente",
          "prerrequisitos": "no_disponible_en_fuente",
          "turno": "no_disponible_en_fuente"
        },
        "filas": 60,
        "archivo_local": "data/real/unam_fm_cupo_grupos_2017.csv",
        "hallazgos": [
          {
            "tipo": "auditoria_no_aplicable",
            "detalle": "No se ejecuta real_ingest.validar_registros ni real_audit.auditar_registros porque el esquema no encaja: este CSV no tiene columna 'dia' de la semana (solo BLOQUE HORARIO numérico 1..11 con rango '7-9', que no es 'B0'..'B8' ni 'HH:MM-HH:MM'), ni 'aula', ni 'docente'. Forzar el parser inventaría día y salón; por eso solo se verifican los campos realmente presentes y la semántica del cupo."
          },
          {
            "tipo": "semantica_cupo",
            "detalle": "CUPO = 40 en las 60 filas del fragmento (bloques 1, 2, 3, 4, 5, 6, 7, 8, fechas 26/09/2017, 27/09/2017, 60 grupos y 13 claves de asignatura). Es cupo autorizado por grupo, NO matrícula observada ni aforo físico de aula; no se infiere matrícula ni día de la semana."
          },
          {
            "tipo": "verificacion_cruzada",
            "detalle": "CSV y JSON de capacidad coinciden al recalcularlos"
          }
        ],
        "nota": "Corresponde a F1 en data/real/fuentes_capacidad.md. Fragmento literal de 60 filas de un PDF de 2017 (HTTP 200): no se normaliza el rango horario ni se infiere día, salón o docente. Sin PII: solo códigos de bloque, grupo, clave, asignatura, cupo y fecha del documento. Documento institucional público de consulta académica; no declara licencia de reutilización. Se incluye un fragmento pequeño (60 filas) únicamente con fines de demostración académica y atribución explícita, sin fines comerciales. No contiene nombres de personas ni datos de alumnos: solo bloque horario, grupo, clave, asignatura, cupo y fecha del documento. El campo CUPO es el cupo autorizado por grupo (40 en todas las filas del fragmento), NO matrícula observada ni aforo de salón; la fuente no incluye día de la semana ni aula."
      },
      {
        "institucion": "UNAM, Facultad de Ingeniería",
        "pais": "México",
        "url": "https://www.ingenieria.unam.mx/sistemas/docs/2026II/Horarios.pdf",
        "documento": "«Horarios del programa de Posgrado» (Plan 4108), sello `9/1/26, 2:20 p.m.`, 16 páginas",
        "fecha_consulta": "2026-12-29",
        "campos": {
          "codigo_asignatura": "verificado",
          "asignatura": "verificado",
          "grupo": "verificado",
          "dia": "verificado",
          "bloque": "verificado",
          "aula": "verificado",
          "docente_anonimizado": "no_disponible_en_fuente",
          "cupo_grupo_numerico": "no_disponible_en_fuente",
          "cupo_grupo_indicador": "verificado",
          "aforo_espacios": "no_disponible_en_fuente",
          "matricula": "no_disponible_en_fuente",
          "disponibilidad_docente": "no_disponible_en_fuente",
          "equipamiento": "no_disponible_en_fuente",
          "prerrequisitos": "no_disponible_en_fuente",
          "turno": "no_disponible_en_fuente"
        },
        "filas": 0,
        "archivo_local": "data/real/fuentes_capacidad.md",
        "hallazgos": [
          {
            "tipo": "campos_observados",
            "id_fuente": "F2",
            "http": "200",
            "detalle": "Posgrado de FI (Plan 4108, sello 9/1/26, 16 páginas): «¿Cupo? Si hay cupo» es un indicador booleano por color de renglón, no un número de lugares; muchos Salón son «COMÚN ACUERDO» o vacíos. La fuente publica nombres completos de profesores (PII): no se transcriben al repositorio, por lo que docente_anonimizado se marca como no_disponible_en_fuente."
          },
          {
            "tipo": "limite_y_ausencias",
            "detalle": "Campos ausentes o limitación declarados en la ficha: No da el valor numérico de cupo ni matrícula; muchos Salón: COMÚN ACUERDO o vacío; sin disponibilidad docente ni equipamiento. Los nombres de profesor no se transcriben al repositorio."
          },
          {
            "tipo": "auditoria_no_aplicable",
            "detalle": "No se ejecuta real_audit.auditar_registros: el documento no fue transcrito a filas normalizadas codigo,asignatura,grupo,dia,bloque,aula,docente en data/real/, y forzar ese esquema inventaría valores (por ejemplo docente_anonimizado o día). Solo se declaran los campos observados en la ficha verificada."
          }
        ],
        "nota": "Entrada F2 de data/real/fuentes_capacidad.md (HTTP 200, consultada el 2026-12-29). filas=0 indica que no se transcribieron filas de este documento al repositorio; los valores citados en hallazgos se leen literalmente de la ficha verificada. Cada documento se analiza por separado: sus campos no se combinan con los de otros planteles."
      },
      {
        "institucion": "IPN, CECyT 6 «Miguel Othón de Mendizábal»",
        "pais": "México",
        "url": "https://www.cecyt6.ipn.mx/assets/files/cecyt6/docs/estudiantes/25-2/horarios/grupo-completo-vespertino.pdf",
        "documento": "«RELACIÓN DE HORARIOS POR GRUPO», ciclo 2025_2, sello `miércoles, 5 de febrero de 2025` (93 páginas)",
        "fecha_consulta": "2026-12-29",
        "campos": {
          "codigo_asignatura": "no_disponible_en_fuente",
          "asignatura": "verificado",
          "grupo": "verificado",
          "dia": "verificado",
          "bloque": "verificado",
          "aula": "verificado",
          "docente_anonimizado": "no_disponible_en_fuente",
          "cupo_grupo_numerico": "no_disponible_en_fuente",
          "cupo_grupo_indicador": "no_disponible_en_fuente",
          "aforo_espacios": "no_disponible_en_fuente",
          "matricula": "no_disponible_en_fuente",
          "disponibilidad_docente": "no_disponible_en_fuente",
          "equipamiento": "no_disponible_en_fuente",
          "prerrequisitos": "no_disponible_en_fuente",
          "turno": "verificado"
        },
        "filas": 0,
        "archivo_local": "data/real/fuentes_capacidad.md",
        "hallazgos": [
          {
            "tipo": "campos_observados",
            "id_fuente": "F3",
            "http": "200",
            "detalle": "IPN CECyT 6, ciclo 2025_2 (93 páginas): columnas Lunes–Viernes con rangos horarios, Salón y grupo; publica nombres completos de profesores (PII) que no se transcriben. Los códigos L-* sugieren laboratorio, pero no se infiere equipamiento a partir del nombre."
          },
          {
            "tipo": "limite_y_ausencias",
            "detalle": "Campos ausentes o limitación declarados en la ficha: Sin cupo, matrícula, disponibilidad docente ni lista de equipamiento (los códigos L-* sugieren laboratorio, pero no se infiere equipo a partir del nombre)."
          },
          {
            "tipo": "auditoria_no_aplicable",
            "detalle": "No se ejecuta real_audit.auditar_registros: el documento no fue transcrito a filas normalizadas codigo,asignatura,grupo,dia,bloque,aula,docente en data/real/, y forzar ese esquema inventaría valores (por ejemplo docente_anonimizado o día). Solo se declaran los campos observados en la ficha verificada."
          }
        ],
        "nota": "Entrada F3 de data/real/fuentes_capacidad.md (HTTP 200, consultada el 2026-12-29). filas=0 indica que no se transcribieron filas de este documento al repositorio; los valores citados en hallazgos se leen literalmente de la ficha verificada. Cada documento se analiza por separado: sus campos no se combinan con los de otros planteles."
      },
      {
        "institucion": "UNAM, CCH Naucalpan",
        "pais": "México",
        "url": "https://www.cch-naucalpan.unam.mx/mensajes/HorariosETES2027-1.pdf",
        "documento": "«Horarios y salones para Estudios Técnicos Especializados», ciclo 2027-1",
        "fecha_consulta": "2026-12-29",
        "campos": {
          "codigo_asignatura": "no_disponible_en_fuente",
          "asignatura": "no_disponible_en_fuente",
          "grupo": "verificado",
          "dia": "verificado",
          "bloque": "verificado",
          "aula": "verificado",
          "docente_anonimizado": "no_disponible_en_fuente",
          "cupo_grupo_numerico": "no_disponible_en_fuente",
          "cupo_grupo_indicador": "no_disponible_en_fuente",
          "aforo_espacios": "no_disponible_en_fuente",
          "matricula": "no_disponible_en_fuente",
          "disponibilidad_docente": "no_disponible_en_fuente",
          "equipamiento": "no_disponible_en_fuente",
          "prerrequisitos": "no_disponible_en_fuente",
          "turno": "no_disponible_en_fuente"
        },
        "filas": 0,
        "archivo_local": "data/real/fuentes_capacidad.md",
        "hallazgos": [
          {
            "tipo": "campos_observados",
            "id_fuente": "F4",
            "http": "200",
            "detalle": "UNAM CCH Naucalpan, ciclo 2027-1: horarios por grupo con día, horas y salón de Estudios Técnicos Especializados; sin cupo, matrícula, docente ni equipamiento declarado."
          },
          {
            "tipo": "limite_y_ausencias",
            "detalle": "Campos ausentes o limitación declarados en la ficha: Sin cupo, matrícula, docente, disponibilidad ni equipamiento declarado."
          },
          {
            "tipo": "auditoria_no_aplicable",
            "detalle": "No se ejecuta real_audit.auditar_registros: el documento no fue transcrito a filas normalizadas codigo,asignatura,grupo,dia,bloque,aula,docente en data/real/, y forzar ese esquema inventaría valores (por ejemplo docente_anonimizado o día). Solo se declaran los campos observados en la ficha verificada."
          }
        ],
        "nota": "Entrada F4 de data/real/fuentes_capacidad.md (HTTP 200, consultada el 2026-12-29). filas=0 indica que no se transcribieron filas de este documento al repositorio; los valores citados en hallazgos se leen literalmente de la ficha verificada. Cada documento se analiza por separado: sus campos no se combinan con los de otros planteles."
      },
      {
        "institucion": "UNAM, Dirección General de Difusión Cultural",
        "pais": "México",
        "url": "https://www.dgdc.unam.mx/assets/pdfs/renta-de-espacios.pdf",
        "documento": "«renta de espacios»",
        "fecha_consulta": "2026-12-29",
        "campos": {
          "codigo_asignatura": "no_disponible_en_fuente",
          "asignatura": "no_disponible_en_fuente",
          "grupo": "no_disponible_en_fuente",
          "dia": "no_disponible_en_fuente",
          "bloque": "no_disponible_en_fuente",
          "aula": "no_disponible_en_fuente",
          "docente_anonimizado": "no_disponible_en_fuente",
          "cupo_grupo_numerico": "no_disponible_en_fuente",
          "cupo_grupo_indicador": "no_disponible_en_fuente",
          "aforo_espacios": "verificado",
          "matricula": "no_disponible_en_fuente",
          "disponibilidad_docente": "no_disponible_en_fuente",
          "equipamiento": "verificado",
          "prerrequisitos": "no_disponible_en_fuente",
          "turno": "no_disponible_en_fuente"
        },
        "filas": 0,
        "archivo_local": "data/real/fuentes_capacidad.md",
        "hallazgos": [
          {
            "tipo": "campos_observados",
            "id_fuente": "F5",
            "http": "200",
            "detalle": "UNAM DGDC «renta de espacios»: 11 espacios de evento/renta con capacidades 63, 25, 232, 110, 60, 50, 40, 25, 25, 12 y 250 de pie, más metros cuadrados y equipamiento (AUDIO 5.1, pantallas, WI-FI, iluminación, aire acondicionado). No son aulas de docencia: no se trasladan a los salones de los horarios."
          },
          {
            "tipo": "limite_y_ausencias",
            "detalle": "Campos ausentes o limitación declarados en la ficha: Son 11 espacios de evento/renta (auditorios, foros, salas de maestría), no aulas de docencia; sin grupo, matrícula ni horarios de clase."
          },
          {
            "tipo": "auditoria_no_aplicable",
            "detalle": "No se ejecuta real_audit.auditar_registros: el documento no fue transcrito a filas normalizadas codigo,asignatura,grupo,dia,bloque,aula,docente en data/real/, y forzar ese esquema inventaría valores (por ejemplo docente_anonimizado o día). Solo se declaran los campos observados en la ficha verificada."
          }
        ],
        "nota": "Entrada F5 de data/real/fuentes_capacidad.md (HTTP 200, consultada el 2026-12-29). filas=0 indica que no se transcribieron filas de este documento al repositorio; los valores citados en hallazgos se leen literalmente de la ficha verificada. Cada documento se analiza por separado: sus campos no se combinan con los de otros planteles."
      },
      {
        "institucion": "UNAM, Facultad de Ciencias",
        "pais": "México",
        "url": "https://www.fciencias.unam.mx/vida-en-ciencias/instalaciones/cu/espacios/auditorios-y-salas",
        "documento": "«Auditorios y salas» (Ciudad Universitaria)",
        "fecha_consulta": "2026-12-29",
        "campos": {
          "codigo_asignatura": "no_disponible_en_fuente",
          "asignatura": "no_disponible_en_fuente",
          "grupo": "no_disponible_en_fuente",
          "dia": "no_disponible_en_fuente",
          "bloque": "no_disponible_en_fuente",
          "aula": "no_disponible_en_fuente",
          "docente_anonimizado": "no_disponible_en_fuente",
          "cupo_grupo_numerico": "no_disponible_en_fuente",
          "cupo_grupo_indicador": "no_disponible_en_fuente",
          "aforo_espacios": "verificado",
          "matricula": "no_disponible_en_fuente",
          "disponibilidad_docente": "no_disponible_en_fuente",
          "equipamiento": "no_disponible_en_fuente",
          "prerrequisitos": "no_disponible_en_fuente",
          "turno": "no_disponible_en_fuente"
        },
        "filas": 0,
        "archivo_local": "data/real/fuentes_capacidad.md",
        "hallazgos": [
          {
            "tipo": "campos_observados",
            "id_fuente": "F6",
            "http": "200",
            "detalle": "UNAM Facultad de Ciencias «Auditorios y salas»: 8 espacios con aforo numérico (420, 190, 169, 87, 50 y 34×3; aforo total declarado 1033 personas) y ubicación. Son auditorios y salas de actividades académicas y culturales, no aulas de los grupos."
          },
          {
            "tipo": "limite_y_ausencias",
            "detalle": "Campos ausentes o limitación declarados en la ficha: Sin equipamiento, horarios, grupos, matrícula ni disponibilidad. Son auditorios/salas de actividades académicas y culturales, no aulas de grupos."
          },
          {
            "tipo": "auditoria_no_aplicable",
            "detalle": "No se ejecuta real_audit.auditar_registros: el documento no fue transcrito a filas normalizadas codigo,asignatura,grupo,dia,bloque,aula,docente en data/real/, y forzar ese esquema inventaría valores (por ejemplo docente_anonimizado o día). Solo se declaran los campos observados en la ficha verificada."
          }
        ],
        "nota": "Entrada F6 de data/real/fuentes_capacidad.md (HTTP 200, consultada el 2026-12-29). filas=0 indica que no se transcribieron filas de este documento al repositorio; los valores citados en hallazgos se leen literalmente de la ficha verificada. Cada documento se analiza por separado: sus campos no se combinan con los de otros planteles."
      },
      {
        "institucion": "IPN, Dirección de Difusión Cultural",
        "pais": "México",
        "url": "https://www.ipn.mx/cultura/espacios/",
        "documento": "«Nuestros Espacios»",
        "fecha_consulta": "2026-12-29",
        "campos": {
          "codigo_asignatura": "no_disponible_en_fuente",
          "asignatura": "no_disponible_en_fuente",
          "grupo": "no_disponible_en_fuente",
          "dia": "no_disponible_en_fuente",
          "bloque": "no_disponible_en_fuente",
          "aula": "no_disponible_en_fuente",
          "docente_anonimizado": "no_disponible_en_fuente",
          "cupo_grupo_numerico": "no_disponible_en_fuente",
          "cupo_grupo_indicador": "no_disponible_en_fuente",
          "aforo_espacios": "verificado",
          "matricula": "no_disponible_en_fuente",
          "disponibilidad_docente": "no_disponible_en_fuente",
          "equipamiento": "verificado",
          "prerrequisitos": "no_disponible_en_fuente",
          "turno": "no_disponible_en_fuente"
        },
        "filas": 0,
        "archivo_local": "data/real/fuentes_capacidad.md",
        "hallazgos": [
          {
            "tipo": "campos_observados",
            "id_fuente": "F7",
            "http": "200",
            "detalle": "IPN Dirección de Difusión Cultural «Nuestros Espacios»: capacidades 864, 304, 48 y cupo de 20 a 30 personas, dimensión en m² y equipamiento de audio, iluminación y red inalámbrica. El horario publicado (9:00–15:00 y 16:00–19:00, Lun–Vie) es de atención de solicitudes, no disponibilidad docente."
          },
          {
            "tipo": "limite_y_ausencias",
            "detalle": "Campos ausentes o limitación declarados en la ficha: Espacios culturales, no aulas; el horario indicado es de ventanilla, no disponibilidad docente."
          },
          {
            "tipo": "auditoria_no_aplicable",
            "detalle": "No se ejecuta real_audit.auditar_registros: el documento no fue transcrito a filas normalizadas codigo,asignatura,grupo,dia,bloque,aula,docente en data/real/, y forzar ese esquema inventaría valores (por ejemplo docente_anonimizado o día). Solo se declaran los campos observados en la ficha verificada."
          }
        ],
        "nota": "Entrada F7 de data/real/fuentes_capacidad.md (HTTP 200, consultada el 2026-12-29). filas=0 indica que no se transcribieron filas de este documento al repositorio; los valores citados en hallazgos se leen literalmente de la ficha verificada. Cada documento se analiza por separado: sus campos no se combinan con los de otros planteles."
      },
      {
        "institucion": "SEP, Dirección General del Bachillerato",
        "pais": "México",
        "url": "https://dgb.sep.gob.mx/storage/recursos/2025/01/FOvLdkK1Uv-Formato_Anexo_instalaciones_RVOE_2025.doc",
        "documento": "Anexo «Instalaciones, Equipamiento y Material Didáctico» para RVOE (DGB/DO/SSCE/DIRE/2025)",
        "fecha_consulta": "2026-12-29",
        "campos": {
          "codigo_asignatura": "no_disponible_en_fuente",
          "asignatura": "no_disponible_en_fuente",
          "grupo": "no_disponible_en_fuente",
          "dia": "no_disponible_en_fuente",
          "bloque": "no_disponible_en_fuente",
          "aula": "no_disponible_en_fuente",
          "docente_anonimizado": "no_disponible_en_fuente",
          "cupo_grupo_numerico": "no_disponible_en_fuente",
          "cupo_grupo_indicador": "no_disponible_en_fuente",
          "aforo_espacios": "no_disponible_en_fuente",
          "matricula": "no_disponible_en_fuente",
          "disponibilidad_docente": "no_disponible_en_fuente",
          "equipamiento": "no_disponible_en_fuente",
          "prerrequisitos": "no_disponible_en_fuente",
          "turno": "no_disponible_en_fuente"
        },
        "filas": 0,
        "archivo_local": "data/real/fuentes_capacidad.md",
        "hallazgos": [
          {
            "tipo": "campos_observados",
            "id_fuente": "F8",
            "http": "200",
            "detalle": "SEP DGB, Anexo RVOE 2025: plantilla oficial VACÍA con encabezados «Número de aula | Capacidad | Dimensiones (m2 totales) | Tipo de ventilación | Tipo de iluminación», tablas de laboratorios/talleres y reglas m2/1.35, m2/2.16 y m2/2.6. Documenta el esquema que un plantel podría llenar, no datos reales: filas=0 y ningún campo verificado."
          },
          {
            "tipo": "limite_y_ausencias",
            "detalle": "Campos ausentes o limitación declarados en la ficha: Plantilla sin datos reales de ningún plantel: todas las celdas están vacías. Documenta el esquema oficial, no un dataset."
          },
          {
            "tipo": "sin_filas_de_datos",
            "detalle": "filas=0: este documento no aporta registros numéricos ni tabla transcrita al repositorio; solo se documenta su contenido/plantilla en fuentes_capacidad.md, por lo que no se ejecuta ninguna auditoría de traslapes."
          }
        ],
        "nota": "Entrada F8 de data/real/fuentes_capacidad.md (HTTP 200, consultada el 2026-12-29). filas=0 indica que no se transcribieron filas de este documento al repositorio; los valores citados en hallazgos se leen literalmente de la ficha verificada. Cada documento se analiza por separado: sus campos no se combinan con los de otros planteles."
      },
      {
        "institucion": "UNAM, Facultad de Ingeniería, SSA",
        "pais": "México",
        "url": "https://www.ssa.ingenieria.unam.mx/rsc/salones/Croquis_FI.pdf",
        "documento": "«Ubicación Salones y Laboratorios»",
        "fecha_consulta": "2026-12-29",
        "campos": {
          "codigo_asignatura": "no_disponible_en_fuente",
          "asignatura": "no_disponible_en_fuente",
          "grupo": "no_disponible_en_fuente",
          "dia": "no_disponible_en_fuente",
          "bloque": "no_disponible_en_fuente",
          "aula": "no_disponible_en_fuente",
          "docente_anonimizado": "no_disponible_en_fuente",
          "cupo_grupo_numerico": "no_disponible_en_fuente",
          "cupo_grupo_indicador": "no_disponible_en_fuente",
          "aforo_espacios": "no_disponible_en_fuente",
          "matricula": "no_disponible_en_fuente",
          "disponibilidad_docente": "no_disponible_en_fuente",
          "equipamiento": "no_disponible_en_fuente",
          "prerrequisitos": "no_disponible_en_fuente",
          "turno": "no_disponible_en_fuente"
        },
        "filas": 0,
        "archivo_local": "data/real/fuentes_capacidad.md",
        "hallazgos": [
          {
            "tipo": "campos_observados",
            "id_fuente": "F9",
            "http": "200",
            "detalle": "UNAM FI SSA «Ubicación Salones y Laboratorios»: convención de códigos de salón (NB103, B103), listado de Salas de Cómputo 1..4, edificios, auditorios y laboratorios por división. Sin capacidad, aforo, equipamiento por aula ni horarios: filas=0, ningún campo verificado."
          },
          {
            "tipo": "limite_y_ausencias",
            "detalle": "Campos ausentes o limitación declarados en la ficha: Sin capacidad, aforo, equipamiento por aula ni horarios."
          },
          {
            "tipo": "sin_filas_de_datos",
            "detalle": "filas=0: este documento no aporta registros numéricos ni tabla transcrita al repositorio; solo se documenta su contenido/plantilla en fuentes_capacidad.md, por lo que no se ejecuta ninguna auditoría de traslapes."
          }
        ],
        "nota": "Entrada F9 de data/real/fuentes_capacidad.md (HTTP 200, consultada el 2026-12-29). filas=0 indica que no se transcribieron filas de este documento al repositorio; los valores citados en hallazgos se leen literalmente de la ficha verificada. Cada documento se analiza por separado: sus campos no se combinan con los de otros planteles."
      },
      {
        "institucion": "UNAM, Facultad de Ingeniería, Coordinación de Administración Escolar",
        "pais": "México",
        "url": "https://escolar.ingenieria.unam.mx/ctp/",
        "documento": "CTP intersemestral 2027-1",
        "fecha_consulta": "2026-12-29",
        "campos": {
          "codigo_asignatura": "no_disponible_en_fuente",
          "asignatura": "no_disponible_en_fuente",
          "grupo": "no_disponible_en_fuente",
          "dia": "no_disponible_en_fuente",
          "bloque": "no_disponible_en_fuente",
          "aula": "no_disponible_en_fuente",
          "docente_anonimizado": "no_disponible_en_fuente",
          "cupo_grupo_numerico": "no_disponible_en_fuente",
          "cupo_grupo_indicador": "no_disponible_en_fuente",
          "aforo_espacios": "no_disponible_en_fuente",
          "matricula": "no_disponible_en_fuente",
          "disponibilidad_docente": "no_disponible_en_fuente",
          "equipamiento": "no_disponible_en_fuente",
          "prerrequisitos": "no_disponible_en_fuente",
          "turno": "no_disponible_en_fuente"
        },
        "filas": 0,
        "archivo_local": "data/real/fuentes_capacidad.md",
        "hallazgos": [
          {
            "tipo": "campos_observados",
            "id_fuente": "F10",
            "http": "200",
            "detalle": "UNAM FI Coordinación de Administración Escolar, CTP intersemestral 2027-1: regla de «cupo máximo autorizado por las divisiones académicas» y «cupo mínimo de 10 alumnos(as) registrados(as)». Normativa general de CTP, no cupos numéricos por grupo ordinario: filas=0."
          },
          {
            "tipo": "limite_y_ausencias",
            "detalle": "Campos ausentes o limitación declarados en la ficha: Normativa general, sin cupos numéricos por grupo; aplica a CTP, no a grupos ordinarios ni a FM."
          },
          {
            "tipo": "sin_filas_de_datos",
            "detalle": "filas=0: este documento no aporta registros numéricos ni tabla transcrita al repositorio; solo se documenta su contenido/plantilla en fuentes_capacidad.md, por lo que no se ejecuta ninguna auditoría de traslapes."
          }
        ],
        "nota": "Entrada F10 de data/real/fuentes_capacidad.md (HTTP 200, consultada el 2026-12-29). filas=0 indica que no se transcribieron filas de este documento al repositorio; los valores citados en hallazgos se leen literalmente de la ficha verificada. Cada documento se analiza por separado: sus campos no se combinan con los de otros planteles."
      }
    ],
    "cobertura_agregada": {
      "codigo_asignatura": [
        "UNAM, Facultad de Ingeniería",
        "Universidad Nacional Autónoma de México — Facultad de Ingeniería (SSA)",
        "Universidad Nacional Autónoma de México — Facultad de Medicina (Secretaría de Servicios Escolares)"
      ],
      "asignatura": [
        "IPN, CECyT 6 «Miguel Othón de Mendizábal»",
        "UNAM, Facultad de Ingeniería",
        "Universidad Nacional Autónoma de México — Facultad de Ingeniería (SSA)",
        "Universidad Nacional Autónoma de México — Facultad de Medicina (Secretaría de Servicios Escolares)"
      ],
      "grupo": [
        "IPN, CECyT 6 «Miguel Othón de Mendizábal»",
        "UNAM, CCH Naucalpan",
        "UNAM, Facultad de Ingeniería",
        "Universidad Nacional Autónoma de México — Facultad de Ingeniería (SSA)",
        "Universidad Nacional Autónoma de México — Facultad de Medicina (Secretaría de Servicios Escolares)"
      ],
      "dia": [
        "IPN, CECyT 6 «Miguel Othón de Mendizábal»",
        "UNAM, CCH Naucalpan",
        "UNAM, Facultad de Ingeniería",
        "Universidad Nacional Autónoma de México — Facultad de Ingeniería (SSA)"
      ],
      "bloque": [
        "IPN, CECyT 6 «Miguel Othón de Mendizábal»",
        "UNAM, CCH Naucalpan",
        "UNAM, Facultad de Ingeniería",
        "Universidad Nacional Autónoma de México — Facultad de Ingeniería (SSA)",
        "Universidad Nacional Autónoma de México — Facultad de Medicina (Secretaría de Servicios Escolares)"
      ],
      "aula": [
        "IPN, CECyT 6 «Miguel Othón de Mendizábal»",
        "UNAM, CCH Naucalpan",
        "UNAM, Facultad de Ingeniería",
        "Universidad Nacional Autónoma de México — Facultad de Ingeniería (SSA)"
      ],
      "docente_anonimizado": [
        "Universidad Nacional Autónoma de México — Facultad de Ingeniería (SSA)"
      ],
      "cupo_grupo_numerico": [
        "Universidad Nacional Autónoma de México — Facultad de Medicina (Secretaría de Servicios Escolares)"
      ],
      "cupo_grupo_indicador": [
        "UNAM, Facultad de Ingeniería"
      ],
      "aforo_espacios": [
        "IPN, Dirección de Difusión Cultural",
        "UNAM, Dirección General de Difusión Cultural",
        "UNAM, Facultad de Ciencias"
      ],
      "matricula": [],
      "disponibilidad_docente": [],
      "equipamiento": [
        "IPN, Dirección de Difusión Cultural",
        "UNAM, Dirección General de Difusión Cultural"
      ],
      "prerrequisitos": [],
      "turno": [
        "IPN, CECyT 6 «Miguel Othón de Mendizábal»"
      ]
    },
    "brecha_para_school_instance": [
      "Un solo plantel con identificadores coherentes: las fuentes verificadas pertenecen a dependencias distintas (UNAM FM, UNAM FI, IPN CECyT 6, UNAM CCH Naucalpan, UNAM DGDC, UNAM FCiencias, IPN Difusión Cultural, SEP DGB) y sus filas nunca se mezclan como si fueran el mismo plantel.",
      "Group.enrollment (matrícula real por grupo = alumnos inscritos): ninguna fuente pública verificada la publica. CUPO=40 de UNAM FM es cupo autorizado, NO matrícula observada, y no se infiere uno del otro.",
      "Group.min_enrollment (mínimo real por grupo): la regla de 10 alumnos de F10 aplica al CTP intersemestral de UNAM FI, no a grupos ordinarios ni a UNAM FM.",
      "Group.sessions / Meeting(day, block, duration) y turno: el PDF de UNAM FM da solo BLOQUE HORARIO numérico (1..11) con rango '7-9' y sin día de la semana; las fuentes con día y salón pertenecen a otros planteles.",
      "Room.capacity (aforo por aula de docencia del mismo plantel): F5, F6 y F7 documentan auditorios y salas de eventos/renta, no aulas de los horarios; no se trasladan a esos salones ni se copia CUPO=40 como capacidad de aula.",
      "Room.equipment y Room.accessible por aula de docencia: F5 y F7 solo describen espacios culturales/de renta; F8 (SEP DGB) es una plantilla vacía con los encabezados oficiales, sin valores de ningún plantel.",
      "Professor.unavailable, preferred, avoided, max_blocks_day, max_blocks_week, home_building y seniority: no hay declaración pública de disponibilidad docente (las fichas de CONALEP dieron HTTP 403/404); no se deriva unavailable de horarios ya asignados.",
      "Professor.id sin PII para las fuentes con día y salón: F2 y F3 publican nombres completos de profesores que no se transcriben al repositorio; habría que anonimizarlos a DOC-### con autorización institucional antes de cualquier mapeo.",
      "Course.semester, area, is_elective, prerequisites, requires_lab y equipment: no declarados de forma verificable para los grupos de un mismo plantel (no se infieren del nombre de la asignatura ni de un código de salón).",
      "Student (needs_accessible, works), SchoolEvent, HistoricalRecord y baseline (Schedule): sin datos públicos verificables y sin PII; Group.student_ids debe permanecer vacío ()."
    ],
    "esquema_importacion": {
      "Room.id": {
        "origen_requerido": "Código de salón/aula en horarios de un único plantel",
        "estado": "disponible_en_algunos_documentos",
        "fuentes": [
          "data/real/unam_fi_2027_1.csv",
          "F2",
          "F3",
          "F4"
        ],
        "ejemplo_real": "J205"
      },
      "Room.name": {
        "origen_requerido": "Nombre o clave pública del aula/salón del mismo plantel",
        "estado": "disponible_en_algunos_documentos",
        "fuentes": [
          "data/real/unam_fi_2027_1.csv",
          "F3",
          "F4"
        ],
        "ejemplo_real": "J205"
      },
      "Room.capacity": {
        "origen_requerido": "Aforo por aula de docencia del mismo plantel",
        "estado": "falta",
        "fuentes": [],
        "observacion": "F5/F6/F7 son auditorios y salas de eventos, no aulas de docencia; CUPO no es aforo."
      },
      "Room.equipment": {
        "origen_requerido": "Equipamiento declarado por aula de docencia (esquema F8 lleno)",
        "estado": "falta",
        "fuentes": [],
        "observacion": "F5/F7 solo documentan espacios culturales; F8 es una plantilla vacía."
      },
      "Room.accessible": {
        "origen_requerido": "Accesibilidad declarada por aula de docencia",
        "estado": "falta",
        "fuentes": []
      },
      "Room.building": {
        "origen_requerido": "Edificio del aula en catálogo del plantel (F9 da convención de códigos)",
        "estado": "falta",
        "fuentes": []
      },
      "Room.turno": {
        "origen_requerido": "Turno asignado al aula por la dependencia",
        "estado": "falta",
        "fuentes": [],
        "observacion": "F3 declara VESPERTINO para su propio plantel, no para UNAM FI."
      },
      "Course.id": {
        "origen_requerido": "Clave de asignatura del plantel",
        "estado": "disponible_en_algunos_documentos",
        "fuentes": [
          "data/real/unam_fi_2027_1.csv",
          "data/real/unam_fm_cupo_grupos_2017.csv"
        ],
        "ejemplo_real": "1433"
      },
      "Course.name": {
        "origen_requerido": "Nombre de asignatura publicado por el plantel",
        "estado": "disponible_en_algunos_documentos",
        "fuentes": [
          "data/real/unam_fi_2027_1.csv",
          "data/real/unam_fm_cupo_grupos_2017.csv"
        ],
        "ejemplo_real": "ANALISIS NUMERICO"
      },
      "Course.semester": {
        "origen_requerido": "Semestre o plan de estudios por asignatura",
        "estado": "falta",
        "fuentes": []
      },
      "Course.area": {
        "origen_requerido": "Área académica declarada por el plantel",
        "estado": "falta",
        "fuentes": []
      },
      "Course.is_elective": {
        "origen_requerido": "Carácter obligatorio/optativo declarado",
        "estado": "falta",
        "fuentes": []
      },
      "Course.prerequisites": {
        "origen_requerido": "Seriación oficial de asignaturas",
        "estado": "falta",
        "fuentes": []
      },
      "Course.requires_lab": {
        "origen_requerido": "Requerimiento de laboratorio declarado (no inferir del nombre)",
        "estado": "falta",
        "fuentes": []
      },
      "Course.equipment": {
        "origen_requerido": "Equipamiento requerido por asignatura",
        "estado": "falta",
        "fuentes": []
      },
      "Group.id": {
        "origen_requerido": "Clave única <curso>-<grupo> dentro de un plantel",
        "estado": "disponible_en_algunos_documentos",
        "fuentes": [
          "data/real/unam_fi_2027_1.csv",
          "data/real/unam_fm_cupo_grupos_2017.csv"
        ],
        "ejemplo_real": "1433-1"
      },
      "Group.course_id": {
        "origen_requerido": "Clave de asignatura del mismo plantel",
        "estado": "disponible_en_algunos_documentos",
        "fuentes": [
          "data/real/unam_fi_2027_1.csv"
        ],
        "ejemplo_real": "1433"
      },
      "Group.turno": {
        "origen_requerido": "Turno del grupo declarado por el plantel",
        "estado": "falta",
        "fuentes": []
      },
      "Group.professor_id": {
        "origen_requerido": "Profesor anonimizado DOC-### en horarios del plantel",
        "estado": "disponible_en_algunos_documentos",
        "fuentes": [
          "data/real/unam_fi_2027_1.csv"
        ],
        "ejemplo_real": "DOC-001"
      },
      "Group.enrollment": {
        "origen_requerido": "Matrícula real (alumnos inscritos) por grupo",
        "estado": "falta",
        "fuentes": [],
        "observacion": "Nunca usar CUPO=40 de UNAM FM como matrícula."
      },
      "Group.min_enrollment": {
        "origen_requerido": "Matrícula mínima real por grupo",
        "estado": "falta",
        "fuentes": []
      },
      "Group.student_ids": {
        "origen_requerido": "Prohibido: () para evitar PII de alumnos",
        "estado": "falta",
        "fuentes": []
      },
      "Group.sessions": {
        "origen_requerido": "Sesiones (day, block) con día de la semana en un mismo plantel",
        "estado": "disponible_en_algunos_documentos",
        "fuentes": [
          "data/real/unam_fi_2027_1.csv"
        ],
        "ejemplo_real": {
          "dia": "Lun",
          "bloque": "07:00-09:00"
        },
        "observacion": "Únicamente para el plantel de UNAM FI; UNAM FM no publica día."
      },
      "Professor.id": {
        "origen_requerido": "Seudónimo determinism DOC-### (sin nombre real)",
        "estado": "disponible_en_algunos_documentos",
        "fuentes": [
          "data/real/unam_fi_2027_1.csv"
        ],
        "ejemplo_real": "DOC-001"
      },
      "Professor.name": {
        "origen_requerido": "No almacenar nombre real; usar DOC-### o cadena vacía",
        "estado": "falta",
        "fuentes": []
      },
      "Professor.department": {
        "origen_requerido": "Departamento/academia declarada por el plantel",
        "estado": "falta",
        "fuentes": []
      },
      "Professor.unavailable": {
        "origen_requerido": "Declaración explícita de disponibilidad/indisponibilidad docente",
        "estado": "falta",
        "fuentes": []
      },
      "Professor.preferred": {
        "origen_requerido": "Preferencias horarias declaradas por docente",
        "estado": "falta",
        "fuentes": []
      },
      "Professor.avoided": {
        "origen_requerido": "Bloques evitados declarados por docente",
        "estado": "falta",
        "fuentes": []
      },
      "Professor.max_blocks_day": {
        "origen_requerido": "Carga máxima diaria declarada por la dependencia",
        "estado": "falta",
        "fuentes": []
      },
      "Professor.max_blocks_week": {
        "origen_requerido": "Carga máxima semanal declarada por la dependencia",
        "estado": "falta",
        "fuentes": []
      },
      "Professor.home_building": {
        "origen_requerido": "Edificio de adscripción declarado",
        "estado": "falta",
        "fuentes": []
      },
      "Professor.seniority": {
        "origen_requerido": "Antigüedad declarada (sin PII)",
        "estado": "falta",
        "fuentes": []
      },
      "Student": {
        "origen_requerido": "Necesidades de accesibilidad/turno/empleo sin PII",
        "estado": "falta",
        "fuentes": []
      },
      "SchoolEvent": {
        "origen_requerido": "Calendario de eventos institucionales del plantel",
        "estado": "falta",
        "fuentes": []
      },
      "HistoricalRecord": {
        "origen_requerido": "Series históricas de oferta y matrícula por grupo",
        "estado": "falta",
        "fuentes": []
      },
      "baseline": {
        "origen_requerido": "Horario vigente completo de un solo plantel como línea base",
        "estado": "falta",
        "fuentes": [],
        "observacion": "El fragmento de 57 filas de UNAM FI es parcial, no un horario completo."
      },
      "ejemplo_fila_real": {
        "archivo_local": "data/real/unam_fi_2027_1.csv",
        "institucion": "Universidad Nacional Autónoma de México — Facultad de Ingeniería (SSA)",
        "fila_cruda_sin_pii": {
          "codigo": "1433",
          "asignatura": "ANALISIS NUMERICO",
          "grupo": "1",
          "dia": "Lun",
          "bloque": "07:00-09:00",
          "aula": "J205",
          "docente": "DOC-001"
        },
        "mapeo_ilustrativo": {
          "Course.id": "1433",
          "Course.name": "ANALISIS NUMERICO",
          "Group.id": "1433-1",
          "Group.professor_id": "DOC-001",
          "Room.id": "J205",
          "dia": "Lun",
          "bloque": "07:00-09:00"
        },
        "no_se_llena_sin_fuente": [
          "Room.capacity",
          "Room.equipment",
          "Group.enrollment",
          "Professor.unavailable"
        ],
        "advertencia": "Ejemplo de mapeo de una fila real, NO de una SchoolInstance válida: faltan aforo, matrícula y disponibilidad docente del mismo plantel."
      }
    },
    "resumen": {
      "fuentes": 11,
      "instituciones_distintas": 11,
      "archivos_locales_analizados": [
        "README.md",
        "unam_fi_audit.json",
        "fuentes_capacidad.md",
        "mexico_bridge.json",
        "unam_fi_2027_1.csv",
        "unam_fi_2027_1.json",
        "unam_fm_cupo_grupos_2017.csv",
        "unam_fm_cupo_grupos_2017.json"
      ],
      "filas_fragmentos_tabulares": 117,
      "hallazgos_totales": 33,
      "unam_fi_audit": {
        "sala_simultanea": 0,
        "docente_simultaneo": 0,
        "grupo_simultaneo": 0,
        "hora_fuera_de_rango": 0,
        "total": 0
      },
      "coherencia_csv_json": {
        "unam_fi_2027_1": true,
        "unam_fm_cupo_grupos_2017": true
      },
      "campos_verificados_por_al_menos_una_fuente": [
        "codigo_asignatura",
        "asignatura",
        "grupo",
        "dia",
        "bloque",
        "aula",
        "docente_anonimizado",
        "cupo_grupo_numerico",
        "cupo_grupo_indicador",
        "aforo_espacios",
        "equipamiento",
        "turno"
      ],
      "campos_sin_verificacion": [
        "matricula",
        "disponibilidad_docente",
        "prerrequisitos"
      ],
      "brecha_items": 10,
      "intentos_no_verificables": [
        {
          "url": "https://www.siged.sep.gob.mx/SIGED/escuelas.html",
          "http": "521"
        },
        {
          "url": "https://www.siged.sep.gob.mx/SIGED/estadistica_educativa.html",
          "http": "521"
        },
        {
          "url": "https://sigedqa.sep.gob.mx/SIGED/escuelas.html?cct=%7B%7BcapacidadEscuela.clave%7D%7D",
          "http": "521"
        },
        {
          "url": "http://consulta.siiau.udg.mx/wco/sspseca.forma_consulta",
          "http": "504"
        },
        {
          "url": "http://webserver1.siiaa.siu.buap.mx/autoservicios/bwckschd.p_disp_dyn_sched",
          "http": "504"
        },
        {
          "url": "http://conaleptlahuac230.eninfinitum.mx/c7fd9d553a/activos/10580/DISPONIBILIDAD%20DE%20HORARIO%20MAESTROS.pdf",
          "http": "403"
        },
        {
          "url": "http://187.216.229.244/modulos/estructuras/docentes/fichas_disponibilidad/E301650074/E301650074.pdf",
          "http": "404"
        },
        {
          "url": "http://187.216.229.244/modulos/desempeno/motor.php?CASO=ficha_horarios",
          "http": "404"
        },
        {
          "url": "https://www.planeacion.sep.gob.mx/Doc/estadistica_e_indicadores/principales_cifras/principales_cifras_2024_2025.pdf",
          "http": "504"
        }
      ],
      "school_instance_construida": false,
      "lectura_adicional": "data/real/README.md"
    },
    "nota": "México sí publica horarios, cupos y aforos, pero en pedazos y en documentos distintos. Aquí está lo que se verificó, de qué institución y qué falta: cada documento de data/real/ se analiza por separado, se conserva su procedencia y se declaran los campos ausentes en lugar de rellenarlos. La única auditoría de traslapes se ejecuta sobre el CSV de UNAM FI, donde el esquema encaja; en UNAM FM (sin día ni salón) y en las fichas de capacidad se explica por qué no se fuerza el parser. Nunca se mezclan filas de dependencias distintas como si fueran un mismo plantel y nunca se infiere matrícula de un cupo (CUPO=40 es cupo autorizado, no inscritos). No se construye una SchoolInstance falsa: la instancia que ejecuta optimizer.optimize() sigue siendo 100 % sintética hasta que un solo plantel entregue matrícula, aforo por aula de docencia, equipamiento y disponibilidad docente con identificadores coherentes."
  },
  "semillas": {
    "meta": {
      "fecha_utc": "2026-12-29T05:31:08+00:00",
      "fecha": "2026-12-29T05:31:08+00:00",
      "python": "3.12.2",
      "ortools": "9.15.6755",
      "pymoo": "0.6.1.6",
      "lightgbm": "4.6.0",
      "plataforma": "Linux-6.14.0-33-generic-x86_64-with-glibc2.39",
      "semillas": [
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        42,
        99,
        2026
      ],
      "presupuesto_s": 30.0,
      "time_limit_s": 30.0,
      "metodo": "pipeline.run_pipeline(seed=s, time_limit=30.0) para cada semilla; cifras tomadas de demand, optimization y los reportes de validate() sin interpolación ni fabricación de datos.",
      "limitacion": "Datos 100 % sintéticos de una sola familia de instancias (preparatoria de dos turnos generada por generate_instance), sin validación institucional. El presupuesto de optimización es de reloj de pared para CP-SAT/LNS/NSGA-II; la variabilidad entre semillas afecta al frente y al tiempo, NO a la fiabilidad de 0 violaciones de las 30 reglas duras en las corridas válidas."
    },
    "corridas": [
      {
        "seed": 1,
        "valido": true,
        "violations_base": 483,
        "violations_mejor": 0,
        "front_size": 46,
        "mae_ml": 0.7583,
        "mae_ml_baseline": 1.0857,
        "uses_model": true,
        "mae_dl": 0.00535,
        "mae_lgbm": 0.00458,
        "uses_dl": false,
        "runtime_s": 29.966,
        "hv_2d": 0.540708,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=34.030s; CP-SAT=FEASIBLE, LNS=153, NSGA-II=11, evaluaciones=305. Demanda: modelo (MAE 0.7583 vs 1.0857); DL surrogate: descartado (MLP 0.00535 vs LightGBM 0.00458). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 2,
        "valido": true,
        "violations_base": 500,
        "violations_mejor": 0,
        "front_size": 92,
        "mae_ml": 0.8681,
        "mae_ml_baseline": 1.0571,
        "uses_model": true,
        "mae_dl": 0.00547,
        "mae_lgbm": 0.00516,
        "uses_dl": false,
        "runtime_s": 30.069,
        "hv_2d": 0.546025,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=33.795s; CP-SAT=FEASIBLE, LNS=166, NSGA-II=11, evaluaciones=365. Demanda: modelo (MAE 0.8681 vs 1.0571); DL surrogate: descartado (MLP 0.00547 vs LightGBM 0.00516). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 3,
        "valido": true,
        "violations_base": 490,
        "violations_mejor": 0,
        "front_size": 31,
        "mae_ml": 1.0604,
        "mae_ml_baseline": 1.3143,
        "uses_model": true,
        "mae_dl": 0.00462,
        "mae_lgbm": 0.00432,
        "uses_dl": false,
        "runtime_s": 29.831,
        "hv_2d": 0.537865,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=50.650s; CP-SAT=FEASIBLE, LNS=19, NSGA-II=9, evaluaciones=106. Demanda: modelo (MAE 1.0604 vs 1.3143); DL surrogate: descartado (MLP 0.00462 vs LightGBM 0.00432). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 4,
        "valido": true,
        "violations_base": 491,
        "violations_mejor": 0,
        "front_size": 46,
        "mae_ml": 0.9987,
        "mae_ml_baseline": 1.2857,
        "uses_model": true,
        "mae_dl": 0.00559,
        "mae_lgbm": 0.00546,
        "uses_dl": false,
        "runtime_s": 29.976,
        "hv_2d": 0.524916,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=34.310s; CP-SAT=FEASIBLE, LNS=182, NSGA-II=10, evaluaciones=232. Demanda: modelo (MAE 0.9987 vs 1.2857); DL surrogate: descartado (MLP 0.00559 vs LightGBM 0.00546). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 5,
        "valido": true,
        "violations_base": 492,
        "violations_mejor": 0,
        "front_size": 52,
        "mae_ml": 0.8682,
        "mae_ml_baseline": 1.1429,
        "uses_model": true,
        "mae_dl": 0.00485,
        "mae_lgbm": 0.00457,
        "uses_dl": false,
        "runtime_s": 30.025,
        "hv_2d": 0.528855,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=34.499s; CP-SAT=FEASIBLE, LNS=127, NSGA-II=9, evaluaciones=296. Demanda: modelo (MAE 0.8682 vs 1.1429); DL surrogate: descartado (MLP 0.00485 vs LightGBM 0.00457). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 6,
        "valido": true,
        "violations_base": 496,
        "violations_mejor": 0,
        "front_size": 22,
        "mae_ml": 0.8906,
        "mae_ml_baseline": 1.2571,
        "uses_model": true,
        "mae_dl": 0.0051,
        "mae_lgbm": 0.00505,
        "uses_dl": false,
        "runtime_s": 29.86,
        "hv_2d": 0.522256,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=56.375s; CP-SAT=FEASIBLE, LNS=14, NSGA-II=10, evaluaciones=78. Demanda: modelo (MAE 0.8906 vs 1.2571); DL surrogate: descartado (MLP 0.00510 vs LightGBM 0.00505). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 7,
        "valido": true,
        "violations_base": 498,
        "violations_mejor": 0,
        "front_size": 70,
        "mae_ml": 0.93,
        "mae_ml_baseline": 1.2571,
        "uses_model": true,
        "mae_dl": 0.00463,
        "mae_lgbm": 0.00447,
        "uses_dl": false,
        "runtime_s": 30.178,
        "hv_2d": 0.533709,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=34.348s; CP-SAT=FEASIBLE, LNS=170, NSGA-II=9, evaluaciones=264. Demanda: modelo (MAE 0.9300 vs 1.2571); DL surrogate: descartado (MLP 0.00463 vs LightGBM 0.00447). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 42,
        "valido": true,
        "violations_base": 485,
        "violations_mejor": 0,
        "front_size": 67,
        "mae_ml": 0.8043,
        "mae_ml_baseline": 1.0,
        "uses_model": true,
        "mae_dl": 0.00483,
        "mae_lgbm": 0.00461,
        "uses_dl": false,
        "runtime_s": 29.869,
        "hv_2d": 0.527701,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=34.592s; CP-SAT=FEASIBLE, LNS=138, NSGA-II=6, evaluaciones=222. Demanda: modelo (MAE 0.8043 vs 1.0000); DL surrogate: descartado (MLP 0.00483 vs LightGBM 0.00461). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 99,
        "valido": true,
        "violations_base": 485,
        "violations_mejor": 0,
        "front_size": 61,
        "mae_ml": 0.8881,
        "mae_ml_baseline": 1.1143,
        "uses_model": true,
        "mae_dl": 0.00529,
        "mae_lgbm": 0.00493,
        "uses_dl": false,
        "runtime_s": 29.983,
        "hv_2d": 0.544535,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=34.915s; CP-SAT=FEASIBLE, LNS=174, NSGA-II=13, evaluaciones=315. Demanda: modelo (MAE 0.8881 vs 1.1143); DL surrogate: descartado (MLP 0.00529 vs LightGBM 0.00493). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 2026,
        "valido": true,
        "violations_base": 484,
        "violations_mejor": 0,
        "front_size": 25,
        "mae_ml": 0.9349,
        "mae_ml_baseline": 1.2,
        "uses_model": true,
        "mae_dl": 0.00484,
        "mae_lgbm": 0.00447,
        "uses_dl": false,
        "runtime_s": 29.602,
        "hv_2d": 0.542864,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=42.459s; CP-SAT=FEASIBLE, LNS=44, NSGA-II=13, evaluaciones=113. Demanda: modelo (MAE 0.9349 vs 1.2000); DL surrogate: descartado (MLP 0.00484 vs LightGBM 0.00447). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      }
    ],
    "runs": [
      {
        "seed": 1,
        "valido": true,
        "violations_base": 483,
        "violations_mejor": 0,
        "front_size": 46,
        "mae_ml": 0.7583,
        "mae_ml_baseline": 1.0857,
        "uses_model": true,
        "mae_dl": 0.00535,
        "mae_lgbm": 0.00458,
        "uses_dl": false,
        "runtime_s": 29.966,
        "hv_2d": 0.540708,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=34.030s; CP-SAT=FEASIBLE, LNS=153, NSGA-II=11, evaluaciones=305. Demanda: modelo (MAE 0.7583 vs 1.0857); DL surrogate: descartado (MLP 0.00535 vs LightGBM 0.00458). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 2,
        "valido": true,
        "violations_base": 500,
        "violations_mejor": 0,
        "front_size": 92,
        "mae_ml": 0.8681,
        "mae_ml_baseline": 1.0571,
        "uses_model": true,
        "mae_dl": 0.00547,
        "mae_lgbm": 0.00516,
        "uses_dl": false,
        "runtime_s": 30.069,
        "hv_2d": 0.546025,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=33.795s; CP-SAT=FEASIBLE, LNS=166, NSGA-II=11, evaluaciones=365. Demanda: modelo (MAE 0.8681 vs 1.0571); DL surrogate: descartado (MLP 0.00547 vs LightGBM 0.00516). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 3,
        "valido": true,
        "violations_base": 490,
        "violations_mejor": 0,
        "front_size": 31,
        "mae_ml": 1.0604,
        "mae_ml_baseline": 1.3143,
        "uses_model": true,
        "mae_dl": 0.00462,
        "mae_lgbm": 0.00432,
        "uses_dl": false,
        "runtime_s": 29.831,
        "hv_2d": 0.537865,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=50.650s; CP-SAT=FEASIBLE, LNS=19, NSGA-II=9, evaluaciones=106. Demanda: modelo (MAE 1.0604 vs 1.3143); DL surrogate: descartado (MLP 0.00462 vs LightGBM 0.00432). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 4,
        "valido": true,
        "violations_base": 491,
        "violations_mejor": 0,
        "front_size": 46,
        "mae_ml": 0.9987,
        "mae_ml_baseline": 1.2857,
        "uses_model": true,
        "mae_dl": 0.00559,
        "mae_lgbm": 0.00546,
        "uses_dl": false,
        "runtime_s": 29.976,
        "hv_2d": 0.524916,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=34.310s; CP-SAT=FEASIBLE, LNS=182, NSGA-II=10, evaluaciones=232. Demanda: modelo (MAE 0.9987 vs 1.2857); DL surrogate: descartado (MLP 0.00559 vs LightGBM 0.00546). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 5,
        "valido": true,
        "violations_base": 492,
        "violations_mejor": 0,
        "front_size": 52,
        "mae_ml": 0.8682,
        "mae_ml_baseline": 1.1429,
        "uses_model": true,
        "mae_dl": 0.00485,
        "mae_lgbm": 0.00457,
        "uses_dl": false,
        "runtime_s": 30.025,
        "hv_2d": 0.528855,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=34.499s; CP-SAT=FEASIBLE, LNS=127, NSGA-II=9, evaluaciones=296. Demanda: modelo (MAE 0.8682 vs 1.1429); DL surrogate: descartado (MLP 0.00485 vs LightGBM 0.00457). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 6,
        "valido": true,
        "violations_base": 496,
        "violations_mejor": 0,
        "front_size": 22,
        "mae_ml": 0.8906,
        "mae_ml_baseline": 1.2571,
        "uses_model": true,
        "mae_dl": 0.0051,
        "mae_lgbm": 0.00505,
        "uses_dl": false,
        "runtime_s": 29.86,
        "hv_2d": 0.522256,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=56.375s; CP-SAT=FEASIBLE, LNS=14, NSGA-II=10, evaluaciones=78. Demanda: modelo (MAE 0.8906 vs 1.2571); DL surrogate: descartado (MLP 0.00510 vs LightGBM 0.00505). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 7,
        "valido": true,
        "violations_base": 498,
        "violations_mejor": 0,
        "front_size": 70,
        "mae_ml": 0.93,
        "mae_ml_baseline": 1.2571,
        "uses_model": true,
        "mae_dl": 0.00463,
        "mae_lgbm": 0.00447,
        "uses_dl": false,
        "runtime_s": 30.178,
        "hv_2d": 0.533709,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=34.348s; CP-SAT=FEASIBLE, LNS=170, NSGA-II=9, evaluaciones=264. Demanda: modelo (MAE 0.9300 vs 1.2571); DL surrogate: descartado (MLP 0.00463 vs LightGBM 0.00447). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 42,
        "valido": true,
        "violations_base": 485,
        "violations_mejor": 0,
        "front_size": 67,
        "mae_ml": 0.8043,
        "mae_ml_baseline": 1.0,
        "uses_model": true,
        "mae_dl": 0.00483,
        "mae_lgbm": 0.00461,
        "uses_dl": false,
        "runtime_s": 29.869,
        "hv_2d": 0.527701,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=34.592s; CP-SAT=FEASIBLE, LNS=138, NSGA-II=6, evaluaciones=222. Demanda: modelo (MAE 0.8043 vs 1.0000); DL surrogate: descartado (MLP 0.00483 vs LightGBM 0.00461). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 99,
        "valido": true,
        "violations_base": 485,
        "violations_mejor": 0,
        "front_size": 61,
        "mae_ml": 0.8881,
        "mae_ml_baseline": 1.1143,
        "uses_model": true,
        "mae_dl": 0.00529,
        "mae_lgbm": 0.00493,
        "uses_dl": false,
        "runtime_s": 29.983,
        "hv_2d": 0.544535,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=34.915s; CP-SAT=FEASIBLE, LNS=174, NSGA-II=13, evaluaciones=315. Demanda: modelo (MAE 0.8881 vs 1.1143); DL surrogate: descartado (MLP 0.00529 vs LightGBM 0.00493). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      },
      {
        "seed": 2026,
        "valido": true,
        "violations_base": 484,
        "violations_mejor": 0,
        "front_size": 25,
        "mae_ml": 0.9349,
        "mae_ml_baseline": 1.2,
        "uses_model": true,
        "mae_dl": 0.00484,
        "mae_lgbm": 0.00447,
        "uses_dl": false,
        "runtime_s": 29.602,
        "hv_2d": 0.542864,
        "nota": "Presupuesto optimize=30.0s (reloj de pared); tiempo total run_pipeline=42.459s; CP-SAT=FEASIBLE, LNS=44, NSGA-II=13, evaluaciones=113. Demanda: modelo (MAE 0.9349 vs 1.2000); DL surrogate: descartado (MLP 0.00484 vs LightGBM 0.00447). Auditoría: mejor solución validada con validate() sobre H01–H30; datos sintéticos, sin validación institucional."
      }
    ],
    "resumen": {
      "total_corridas": 10,
      "validas": 10,
      "semillas_no_validas": [],
      "tiempo_optimizacion_total_s": 299.359,
      "violaciones_base": [
        483,
        500,
        490,
        491,
        492,
        496,
        498,
        485,
        485,
        484
      ],
      "violaciones_mejor": [
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0
      ]
    }
  }
};
