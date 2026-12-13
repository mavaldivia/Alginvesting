# Pruebas detrás de `X5/X5V4_v2.pdf` (2026-11-28)

Exploratorias, solo BTCUSD. Se corren desde la raíz del proyecto, con el entorno `revenAI`. No modifican código:
las correcciones de X4 se aplican en memoria. `SALIDA` es una carpeta cualquiera para archivos temporales.
Necesitan los soportes guardados del piloto (`resources/x5/piloto/`). El 4 debe correr antes que el 5.

    caffeinate -i python X5/verificaciones_v4/1_bug_reposicion.py
    caffeinate -i python X5/verificaciones_v4/2_meses_corregidos.py SALIDA
    caffeinate -i python X5/verificaciones_v4/3a_suma_por_soporte.py SALIDA
    caffeinate -i python X5/verificaciones_v4/3b_saltos_y_suma.py SALIDA
    caffeinate -i python X5/verificaciones_v4/4_fo_x0_vs_grilla.py SALIDA
    caffeinate -i python X5/verificaciones_v4/5_x0_grilla_azar.py SALIDA
    caffeinate -i python X5/verificaciones_v4/6_numeros_diseno.py
    caffeinate -i python X5/verificaciones_v4/7_detector_minutos.py SALIDA

El 7 compara, vela por vela, el atajo de los minutos (actual y corregido) contra usar minutos siempre (`[X5V4-A2]`).

El 8 comprueba el simulador (`[X5V4-A3]`); resultados en `A3_resultados.md`. Un paso por corrida:
`atajo`, `suma`, `piloto`, `minuto`, `reales`, `proporcion` o `referencia`. El paso `bloques`, de cuando existía la hora parecida, está en el
commit `6fc1c49`.

    caffeinate -i python X5/verificaciones_v4/8_a3_simulador.py piloto resources/x5/v4_a3

El 9 mide el recorrido de cada vela contra operar sobre los ticks (`Data_ticks/BTCUSD.parquet`, `[X5V4-A3]`). Un paso por
corrida: `verificar` (el atajo sobre ticks contra tick por tick), `orden` (acierto del orden de los extremos por minuto) y
`simulacion` (132 casos, cerca de 25 minutos con 4 procesos); resultados en `A3_resultados.md`.

    caffeinate -i python X5/verificaciones_v4/9_a3_ticks.py simulacion resources/x5/v4_a3_ticks

Tercer argumento opcional: pares `A/factor_B` separados por coma (ej. `2/0.35,5/0.5`) en vez de los de `8_a3_simulador.py`; se usó en `[X5V4-A3b]`.

El 10 mide qué variables candidatas de `s_t` (`scripts/X5V4_estado.py`) se relacionan con el futuro y con el resultado de las
iteraciones recolectadas (`[X5V4-B1]`); necesita `resources/x5/v4/BTCUSD_s0/` y escribe tablas CSV en `resources/x5/v4_b1/`.

    caffeinate -i python X5/verificaciones_v4/10_b1_estado.py

El 11 hace lo mismo para las candidatas de `h_t` (`scripts/X5V4_escenario.py`, `[X5V4-B2]`): redundancia, relación con el
nivel del resultado, con la configuración ganadora y con el efecto de cada parámetro; escribe en `resources/x5/v4_b2/`.

    caffeinate -i python X5/verificaciones_v4/11_b2_escenario.py

Las cifras de los guiones 1 a 6 se midieron antes de que X0 pasara a `P_max = max(High)` (2026-11-29): con el
código actual, el 4 y el 5 ya no las reproducen tal cual (para eso, X0 del commit `d524cb0`).

El 12 pone números a las opciones de `[X5V4-C1]` (objetivo y riesgo): efecto de cada parámetro, con y sin tope, caída mensual y peso de la cola
(α y λ) sobre todas las iteraciones recolectadas; resultados en `C1_resultados.md`, tablas en `resources/x5/v4_c1/`.

    caffeinate -i python X5/verificaciones_v4/12_c1_riesgo.py

El 16 fija los rivales de las redes (`[X5V4-C2]`): la mejor configuración fija y un modelo simple (regresión y árboles sumados) como evaluador y como decisor,
con validación cruzada por bloques de `t` sobre el entrenamiento de `[X5V4-B4]` (el examen final no se abre); resultados en `C2_resultados.md`, tablas en `resources/x5/v4_c2/`.

    caffeinate -i python X5/verificaciones_v4/16_c2_rivales.py

El 17 mide el techo de lo óptimo (`[X5V4-C3]`): la política que elige la configuración conociendo el escenario del futuro `h_t` (y de qué parte de `h_t` viene la ganancia), la mejor de las 5 configuraciones de cada iteración
y cuánto del futuro se anticipa con el estado; importa funciones del 16 y aplica el criterio de corte de `decisiones.md`; resultados en `C3_resultados.md`.

    caffeinate -i python X5/verificaciones_v4/17_c3_techo.py

El 18 prueba dar más peso a los futuros de meses parecidos a hoy (`[X5V4-B5]`): elige la celda (pérdida máxima × tope) con J ponderado por el parecido del estado de partida (`s2_*`) y lo compara contra la mejor fija con la validación de P1 (semestres con purga) y un placebo;
importa `cargar`, `puntaje` y `mejor_celda` del 13; resultados en `B5_resultados.md`, tablas en `resources/x5/v4_b5/`.

    caffeinate -i python X5/verificaciones_v4/18_b5_pesos.py

El 19 prueba la red evaluadora (`[X5V4-C4]`): una red de propagación hacia adelante `(s_t, h_t, y)` → ΔP&L, mayor caída y casi quemar, contra los árboles de `[X5V4-C2]` en los mismos pliegues (se importa `16_c2_rivales.py`); 3 tamaños × 3 regularizaciones × 3 semillas, con el tramo interno de corte por tiempo. Resultados en `C4_resultados.md`, tablas `c4_*.csv` en `resources/x5/v4_c2/`; unos 4 minutos.

    caffeinate -i python X5/verificaciones_v4/19_c4_evaluadora.py

Desde `[X5V4-F4d]`, `14`, `16`, `17`, `19` y `21` aceptan `--activo` y `--semilla` (por defecto BTCUSD y 0); lo común está en `X5V4_corrida.py`.

El 20 compara el tope según cómo viene la cuenta (reglas A, B y C de `[X5V4-Q1]`) contra la fija de la demo sobre las mismas iteraciones de `BTCUSD_s0` (`[X5V4-Q3]`): `correr` simula (reanudable, 4 configuraciones por iteración, unos 8 h con 7 procesos para 10.000) y `analizar` aplica el criterio de cuatro condiciones con bootstrap en bloques de mes. Vive en la rama `x5v4-q2-tope-cuenta` porque importa `REGLAS_CUENTA` (aún no está en `master`); resultados en `Q_resultados.md`, tablas en `resources/x5/v4_q3/`.

    caffeinate -i python X5/verificaciones_v4/20_q3_regla_cuenta.py correr --semilla 0 --n 10000 --procesos 7
    caffeinate -i python X5/verificaciones_v4/20_q3_regla_cuenta.py analizar --semilla 0

El 21 compara la demo con el simulador en los mismos días (`[X5V4-P6]`): lee un zip de `resources/x1/entrega/` (compras y ventas del bróker, soportes de `cambios_{ACTIVO}.jsonl`, parámetros de `config.json`, tope de cada consola), corre `X4_v4_recolector` con los mismos soportes (cambiándolos cada hora) y el mismo tope, y compara compras y ventas por día, USD cerrados, Órdenes Abiertas máximas, cada compra emparejada (precio de compra contra soporte, ganancia) y el equity. Necesita `Data/` y `Data_minuto/` al día hasta la última hora del zip; escribe el detalle en `resources/x5/p6/`. Sin argumentos usa el zip más reciente y BTCUSD.

    caffeinate -i python X5/verificaciones_v4/21_p6_demo_vs_simulador.py [zip] [activo]
