# Alginvesting

Sistema de trading algorítmico personal. Identifica soportes y resistencias óptimos en activos financieros (crypto + acciones US) y ejecuta órdenes de compra de forma semi-automática vía MetaTrader5.

**No es un SaaS ni un producto para terceros.** Es una herramienta personal de inversión.

## Activos operados

`BTCUSD` · `ETHUSD` · `TSLA` · `GOOGL` · `NVDA` · `AMZN` · `MSFT`

---

## Arquitectura

El sistema está organizado en 5 módulos (X0→X4):

| Módulo | Propósito | Estado |
|--------|-----------|--------|
| **X0** | Descarga precios vía MT5 + algoritmo de búsqueda de soportes/resistencias óptimos | Operativo |
| **X1** | Loop semi-automático de trading: buy limits, trailing stop, control de pérdida máxima. | Operativo |
| **X2** | Score fundamental por activo (yfinance + CoinGecko + Fear & Greed) con historial diario | Operativo |
| **X3** | Features técnicas por precio/volumen (SMA, RSI, ATR, Bollinger, etc.) ([plan](docs/plans/x3_plan.md)) | Operativo |
| **X4** | Backtester histórico sobre datos reales, vela a vela con simulación intra-vela M1 ([plan](docs/plans/x4_plan.md) · [doc interactiva](docs/plans/documentacion.html)) | Operativo |

---

## X5 v5: loop autónomo de hipótesis por activo (foco actual)

Un loop por activo que formula una hipótesis, la prueba en todo el periodo con 3.000 USD simulados, aprende y sigue solo. Parte con BTCUSD y no envía órdenes reales. Plan en [`docs/plans/x5v5_plan.md`](docs/plans/x5v5_plan.md); ítems en [`docs/tracking/todos.md`](docs/tracking/todos.md), sección X5_V5. Estado: planificado; ya están la ficha por activo y la revisión de datos (`[X5V5-A1]`) y el motor que corre la hipótesis como política (`[X5V5-A2]`) y su referencia sobre ticks, que fijó el `A` mínimo en 3 para BTCUSD (`[X5V5-A3]`) y la tabla de estado `S_t` con precios, X3 y X2 (`[X5V5-A4]`) y el generador de niveles, donde la hipótesis reparte los N entre el mínimo y el máximo vistos (`[X5V5-A5]`) y el reloj `Δ` que decide cada cuánto se regeneran (`[X5V5-A6]`) y el formato de una hipótesis, con su revisor, su sello con huella y una guardia para la corrida (`[X5V5-B1]`) y la corrida de una hipótesis sobre todo el periodo, que guarda lo necesario para reconstruirla (`[X5V5-B2]`), las métricas con un puntaje por hipótesis (`[X5V5-B3]`) y H_0 de BTCUSD, ya corrida: termina el aprendizaje en 1.091 USD con peor caída de 88,9 % y puntaje −1,90 (`[X5V5-B4]`), las variantes por decisión, con un backtesting por combinación (`[X5V5-B5]`), la memoria por activo (`[X5V5-D1]`) y el panel privado en claude.ai, que dibuja una línea por hipótesis, muestra el tramo reservado punteado cuando Mauricio lo pide y dice qué falta publicar (`[X5V5-C1]`, `[X5V5-C2]`); el resto sin código todavía. Desde el 2026-12-23 (`[X5V5-R1]`) no hay tramo reservado: cada hipótesis corre de principio a fin y las 118 de hoy se rehicieron así; los pesos del criterio se recalcularon sobre ese periodo y quedaron propios de cada activo en su ficha (R1 cerrado el 2026-12-24), y lo que dice de tramo reservado y validación en este párrafo es de antes de R1. `[X5V5-D2]` cerró el primer ciclo guiado: H_1 (Δ de 7 días, 4.135 USD y peor caída de 78,9 %) y H_2 (niveles al azar con 20 semillas: promedio 2.473 USD, desvío 994); Δ de 7 días parece mejor que 24 horas, pero falta medir la suerte de la grilla. `[X5V5-C3]` sumó al panel la confiabilidad estadística de la ganadora de cada hipótesis (de 0 a 100 %, con la fórmula y la cuenta de cada número; H_2 da 52 % con sus 20 semillas). `[X5V5-D3]` armó el loop mismo: la skill `x5v5-loop` (formular, cerrar, publicar y avisar, seguir), `X5V5_iteracion.py` (corre, analiza con los números, arma el panel y el resumen, y guarda las hipótesis en git con un commit local cuando hay un aviso) y `X5V5_resumen.py` (`resumen.md` y avisos al celular); solo formular la hipótesis gasta tokens. Corrió 20 hipótesis de BTCUSD (H000 a H019, `[X5V5-D4]`): con el criterio v3 (`[X5V5-D5]`) la mejor de entonces era H015: 6.779 USD y peor caída de 54,6 % en la corrida guardada, contra 1.091 USD y 88,9 % de H_0; contra ticks el orden es el mismo que en minutos. El panel reparte los colores entre las hipótesis marcadas, con trazos distintos si pasan de 8 (`[X5V5-C4]`), y muestra una sola vez el criterio vigente con sus pesos y, por hipótesis, los tres términos del puntaje con su cuenta (`[X5V5-C6]`); `[X5V5-D7]` comprobó que un modelo cabe dentro de una hipótesis: una regresión lineal múltiple que decide `A` (molde en `X5/verificaciones_v5/D7/`) solo entrena con lo ya visto, da lo mismo sola, en lote y en paralelo, y alarga la corrida de 1,5 a 2,6 veces según cada cuánto reentrena. `[X5V5-D6]` validó la mejor en el tramo reservado, una sola vez: H015 `comb 0` quedó validada contra H_0 en las dos cuentas (la que venía y una nueva de 3.000 USD desde el 2026-06-19) y sin cuentas quemadas, pero ganó perdiendo menos (la cuenta que venía cayó 17,7 % y la nueva 43,2 %); el protocolo se congeló antes de abrir y la página lo marca como validada. `[X5V5-F1]` sumó ETHUSD con un solo comando (`X5V5_activos.py alta ETHUSD`): su ficha queda como propuesta hasta que Mauricio la revise. `[X5V5-F2]` sumó TSLA con un reloj `Δ` por sesión (solo actualiza en la vela de apertura de Nueva York, las velas H1 están en UTC) y velas fuera de la sesión regular sin órdenes nuevas ni fills en el simulador (los stops siguen); cada activo aprende con el primer 90 % de sus propios datos y reserva el 10 % final (`periodo` de `X5V5_activos.py`) y formula sus propias hipótesis: TSLA llega a 1.848 USD y peor caída de 59,0 % con A 12 y factor_B 0,7 (H002, contra 1.365 USD y 79,2 % de H000) y en ETHUSD cambiar A casi no mueve el puntaje (H000 en 1.005 USD y H001 en 1.014 USD); `[X5V5-F3]` sumó GOOGL, NVDA, AMZN y MSFT, cada una con su ficha propuesta (spread de compra medido con ticks dentro de la sesión), su H000 y tres hipótesis propias: en el aprendizaje GOOGL llega a 6.467 USD y peor caída de 38,7 % (H001, pérdida máxima de 130 USD: actúa por el tope de OA y no cortando posiciones), NVDA a 7.997 USD y 24,7 % (H002), MSFT a 3.100 USD y 34,9 % (H002, contra 2.347 USD y 63,9 % de H000) y AMZN no mejora la demo con las dos grillas; el salto en la apertura (el simulador llena las OE sobre la apertura a la más baja de ellas) cuesta entre 55 y 226 USD en todo el aprendizaje y se deja así; `[X5V5-F3]` sumó también ANT (Anthropic: debutó en Nasdaq el 2026-11-19 y el bróker tiene velas desde el 11-17), con solo 32 días de aprendizaje (2026-11-17 al 2026-12-18) y reserva desde el 2026-12-19: spread de compra de 0,04 USD medido con ticks, H000 en 3.680 USD con peor caída de 11,9 % y H001 (A) en 3.696 USD y 11,7 %, una diferencia que con un solo camino de precios no se distingue de la suerte; `[X5V5-F10]` movió la pérdida máxima de ANT (H002): con 400 USD el puntaje sube de 0,626 a 0,666 (3.455 USD y peor caída de 5,5 %), porque baja el tope de OA y no porque corte posiciones, y 400 es el borde de lo probado. `[X5V5-G1b]` corrió BTCUSD y ETHUSD a la vez durante 10 h 16 min (se cerró antes de las 24 horas planeadas): BTCUSD llegó a 62 hipótesis y la mejor del aprendizaje es H055 (19.850 USD de promedio y peor caída de 79 %), ETHUSD a 40 y la mejor que opera es H037 (8.766 USD y 17 %); ninguna está validada en el tramo reservado, y todas las fallas técnicas del día salieron de la primera hora de datos. falta que el aviso llegue al celular (depende de `[X5V5-E1]`).

| Fase | Qué logra |
|---|---|
| **A. Motor y datos** | El simulador de v4 cambia niveles y parámetros a mitad de corrida, sin mirar el futuro |
| **B. Una corrida completa** | Formato de hipótesis, guardado, métricas y H_0 de BTCUSD |
| **C. Panel** | Curvas y métricas de cada hipótesis en el PC y en el celular |
| **D. Loop** | Memoria, H_1 y H_2 guiadas, loop que sigue solo, criterio definitivo y validación |
| **E. Orca** | Supervisión desde el celular sin interrumpir |
| **F y G. Otros activos y prueba final** | Sumar un activo solo con sus datos y verificar todo de extremo a extremo |
| **Etapa 2** | Varios activos en una misma cuenta (futuro) |

---

## X5 v4: plan por fases

Detalle de cada ítem en [`docs/tracking/todos.md`](docs/tracking/todos.md), sección Otros, X5_V4. Se resuelve en orden.

| Fase | Ítems | Qué logra |
|---|---|---|
| **A. Recolector** | A1 a A7 (hechos: 50.000 iteraciones de BTCUSD recolectadas y revisadas) | `X4_v4_recolector` simula como X1, sortea iteraciones, guarda todo y junta los datos |
| **B. Datos** | B1 a B5 (hechos; B5, pesar los futuros por parecido al estado de hoy, no le ganó a la fija y se descartó) | Define `s_t` y `h_t`, arma las tablas y separa entrenamiento de prueba |
| **C. Parámetros rápidos** | C1a a C1e, C2 y C3 (hechos: el estado de hoy no mejora a la mejor fija y el techo con futuro conocido no es alcanzable), C4 (la red que evalúa empata en ΔP&L y pierde en mayor caída y casi quemar contra los árboles, también en la ronda 3; la sección se detiene; repetido con TSLA y ETHUSD en F4f, la red tampoco gana), C5 y C6 (en pausa) | Mide el techo, entrena la red que evalúa y la que decide, y verifica en el simulador |
| **D. Soportes** | D1 a D4 | Aprende el `η_t` óptimo y decide si X0 y los parámetros lentos siguen |
| **E. Ritmos y examen** | E1 y E2 | Fija C0, C1 y C2 y prueba todo con cuenta continua |
| **F. Producción** | F1 a F6 (F4 se parte en F4a a F4g para ETHUSD y TSLA: rangos, piloto, recolección, tablas, C4 y X3 opcional; F4a a F4f hechos, F4g opcional; ETHUSD y TSLA corren en la demo de Windows desde el 2026-12-15) | X1 usa la receta, demo, real, otros activos, límite de órdenes en X1 y, en acciones, si los fundamentales explican cuánto invertir (F6, por hacer) |
| **Q. Dinamismo según la cuenta** | Q1 y Q2 (hechos: regla de 3 variantes con su criterio, y la regla en el simulador, en la rama `x5v4-q2-tope-cuenta`, sin mezclar a master), Q3 (hecho: ninguna variante le ganó a la fija, se descartó), Q4 (descartado) | Probó en el simulador un tope de Órdenes Abiertas que baja si la cuenta cae desde su mejor punto y sube con techo si viene ganando: protege más pero cede ganancia, así que no pasa a X1 |

---

## Flujo principal

### Flujo actual (parámetros estáticos de `config.py`)

```
X0 — Etapa 1: Descarga/actualiza OHLCV H1 y M1, y ticks de VALORES_TICKS (Parquet), desde MT5
X0 — Etapa 2: Búsqueda de N soportes óptimos por activo → resources/conjuntos_N/{VALOR}_{N}.json
X1 — Loop: Lee soportes → Gestiona buy limits → Trailing stop → Cierra si pérdida > PERDIDA_MAX
             (parámetros de config.py — estáticos)
X2 — Diario: Score fundamental por activo → resources/x2/scores.json + x2_history.json
X3 — Incremental: Features técnicas → resources/x3/{VALOR}.csv (tras cada descarga H1 en X0)
```

### Estados de una orden

> **O0\*** = orden sobre un soporte por encima de precio − margen, aún sin convertirse en buy limit · **OE** = Orden en Espera (buy limit en un soporte) · **OA** = Orden Abierta (posición activa) · **OC** = Orden Cerrada (trade finalizado)
> Progresión: **O0\* → OE → OA → OC** (el asterisco marca que O0 es un estado opcional: no todas las órdenes lo atraviesan).

---

## Algoritmo de soportes (X0)

El optimizador evalúa cada nivel de precio candidato con una función objetivo:

```
FO = mean(z) - LAMBDA * cv(H_n)
```

donde `z = y * w * h_dist * v * f` (factores activables individualmente en `config.py`):

- `y` — aislamiento temporal del nivel (distancia a velas vecinas que lo contengan)
- `w` — recencia (`t^N_EXP`, velas recientes pesan más)
- `h_dist` — proximidad normalizada al soporte asignado
- `v` — volumen normalizado (`Tick_Volume / max`)
- `f` — fuerza del rechazo (proporción de mecha vs. cuerpo de la vela)
- `cv(H_n)` — penalización por concentración de soportes en una zona del rango

### Optimizaciones implementadas

- **Evaluación incremental de FO** (`_fo_incremental_batch`): recalcula solo las ~3n/N filas afectadas por cada cambio de soporte — 33.5x más rápido que recalcular todo.
- **Vectorización del loop de candidatos** (`calcular_FO_batch`): M evaluaciones de FO → 1 pasada numpy con broadcasting (M, n).
- **Inicialización inteligente** (`_inicializar_conjunto_smart`): cold start por cuantiles de precio ordenados por `y×w`, en lugar de uniforme aleatorio.
- **Priorización por historial** (`mejora_acumulada`): EMA de mejoras aceptadas por soporte — los más activos se evalúan primero.
- **Ciclos temporales independientes por activo**: cada activo corre su propio hilo con dos relojes anidados — cada `T_UPDATE_CICLO_X0` min (60 por defecto) re-descarga datos y recalcula distancias (ciclo `i`); cada `T_UPDATE_O0` min (15 por defecto) corre el optimizador con presupuesto de tiempo y flushea el `conjunto_N` a `resources/conjuntos_N/` (bloque `j`), sin esperar a los demás activos. `T_UPDATE_CICLO_X0` debe ser múltiplo exacto de `T_UPDATE_O0` (se valida al arrancar X0); el paso de bloque a ciclo se dispara por conteo de bloques, no por tiempo transcurrido, para no cortar un bloque a medio presupuesto. Todos comparten un `ProcessPoolExecutor` (paralelismo real del cómputo); un monitor en vivo (`rich.Live`) redibuja una línea fija por activo (`[C {i} | A {j}] {valor}_{N}: ...`) con su fase actual, incluyendo una barra `|████░░░░| N/T_UPDATE_O0min` que marca el avance del bloque en curso mientras está `[corriendo]`.
- **Warm start por combo `(valor, N, t*)`**: buscar los N soportes en `t` parte de la solución del mismo combo en un `t* <= t` (JSON de producción o cache `_bt.json` del backtesting) en vez de puntos aleatorios. Aplica a X0 y X4.

El optimizador (`nuevo_optimizador_2`) usa búsqueda local iterativa con ajuste cuadrático y saltos a cualquier zona del rango (`M_SALTO`), y acepta cualquier cambio que mejore la FO (sin umbral mínimo). Las OA son soportes fijos que entran a la FO sin limitar a los libres. En X4 cada búsqueda tiene un tope de `X4_TIEMPO_MAX_BUSQUEDA_SOPORTES_MIN` minutos. En backtesting corre a convergencia natural: si se agotan `MAX_ITERS` sin converger, no se detiene — reinicia el contador y abre un nuevo ciclo tomando la mejor solución hallada como punto de partida, sin tope de ciclos, salvo que se alcance `MAX_CAMBIOS` (cambios aceptados totales), en cuyo caso corta y retorna la mejor solución hallada con `convergio=False`. En producción en vivo recibe además un presupuesto de tiempo (`tiempo_limite_s`, ver `T_UPDATE_O0` abajo) y corta al agotarse; si converge antes, el tiempo sobrante se usa en barridos más finos (`M_AFINADO`).

---

## Score fundamental (X2)

`X2_fundamentals.py` genera un score `[0,1]` por activo con dos componentes:

- **score_cross** (corte transversal): normaliza métricas dentro del universo de activos del día. Acciones vía yfinance (ROE, márgenes, FCF, crecimiento, P/E, deuda, analistas). Crypto vía yfinance + CoinGecko + Fear & Greed, y CoinMetrics para el hash rate de BTCUSD.
- **score_tendencia**: compara valores crudos de hoy vs. hace `DIAS_TENDENCIA=30` días desde `x2_history.json`. Delta por campo, normalizado y ponderado.

Score final = `(1 - W_TENDENCIA) × score_cross + W_TENDENCIA × score_tendencia` (0.5 neutral si < 7 días de historia).

Guarda historial en `fundamentals/x2_history.json` por periodos (`periodo_inicio`/`periodo_fin`; extiende `periodo_fin` si el score no cambió, abre entrada nueva si cambió), guard de día para no ejecutar dos veces, flag `--forzar`. El guard se ignora automáticamente si algún activo de `VALORES` todavía no tiene score en `scores.json` (ej. recién agregado a mitad de día) — recalcula el universo completo en vez de esperar al día siguiente. Los pesos por activo son override-ables desde `config/active_parameters.json` (escrito por X5).

---

## Estructura del proyecto

```
scripts/
  X0_data_supports.py    # Descarga precios + algoritmo de soportes
  cobertura_datos.py     # Hasta qué fecha llegan los datos de cada activo
  windows/               # Scripts que se corren en Windows y dejan un zip (skill mac-to-windows)
  X1_trading.py          # Loop de trading semi-automático
  X1_prueba_f5.py        # Prueba en Windows (cuenta demo, X1 detenido) del límite de órdenes de X1 (F5): llena la cuenta de OE de prueba hasta el rechazo del bróker, fuerza los dos casos de `crear_ordenes_espera` y borra todo; deja el informe en resources/x1/logs/prueba_f5_*.json; `--diagnostico` es una prueba corta de `liberar_orden_lejana`
  X1_demo.py             # Registro y entrega de la demo de X1 en Windows: `correr` corre X1_trading.py sin cambios, guarda la consola en resources/x1/logs/ y, con un hilo, anota equity y OA/cupo de cada activo cada minuto (`equity_demo.csv`) y arma solo el zip semanal con el veredicto de P5 (SUBIR/ESPERAR/BAJAR/TECHO, mirando cada activo con su cupo); `empaquetar` deja un zip con consola, logs, estado de MT5, configuración, chequeo de las 4 pruebas de P2 y resumen de P5
  X1_hipotesis.py        # `X1 --hipotesis`: niveles, A, factor_B, pérdida máxima y tope desde la mejor hipótesis (X5/v5/mejores/)
  X5V5_exportar.py       # Exporta la mejor hipótesis de cada activo a X5/v5/mejores/ (en git)
  X2_fundamentals.py     # Score fundamental por activo
  X3_technical_features.py  # Features técnicas incrementales por activo
  horarios_mercado.py    # Horarios de mercado por activo: X0 lo llama en cada ciclo y guarda una foto del estado en resources/x0/horarios/{VALOR}.jsonl; `base` saca el horario real de las velas H1
  market_status.py       # Estado de mercado por activo (abierto/pre-market/cerrado; acciones USA por horario NY + tick fresco) y próximo cambio de estado, vía MT5
  X4_backtester.py       # Backtester histórico (vela a vela, con intra-vela M1)
  X4B_crear_version_backtesting.py  # Scaffolding de una versión de X4
  X4_v4_recolector.py    # Simulador de un periodo para X5 v4: soportes fijos, decide con reglas_ordenes, minutos reales y cada vela recorrida según su dirección (no muestrea ni guarda); `Params.limite_oe` opcional deja a lo más ese número de OE a la vez (X5 v5 usa 250, `LIMITE_OE_ACTIVO`, `[X5V5-F20]`); entre 1,3 y 3,5 veces más rápido desde `[X5V5-R6]` con las mismas decisiones y los mismos números (`tests/test_x5v5_velocidad.py` compara cada atajo con la forma de antes)
  X5V4_sampleo.py        # Sampleo de una iteración de X5 v4: t, t2, N, soportes al azar, configuraciones rápidas y velas trasladadas (no simula ni guarda)
  X5V4_recolectar.py     # Recolector de X5 v4: corre las iteraciones del sampleo con el simulador y las guarda en resources/x5/v4/{ACTIVO}_s{SEMILLA}/ (Parquet por lotes, atómico, reanudable y en paralelo)
  X5V4_resumen.py        # Resumen de una corrida de X5 v4: velocidad, tamaño en disco, peso del tope y cuentas quemadas (solo lee; sirve con la recolección en marcha)
  X5V4_control.py        # Control de calidad de una recolección de X5 v4: lotes, filas rotas, repetidos y rangos cubiertos (sale con código 1 si hay fallas)
  X5V4_estado.py         # Estado s_t de X5 v4: variables causales en días y en proporción al precio; lista base ESTADO_BASE (5 variables) y catálogo de 23 candidatas
  X5V4_escenario.py      # Escenario h_t de X5 v4: resumen del futuro [t2, t2 + T) en proporción al precio inicial (9 candidatas; lista base `ESCENARIO_BASE` de 4: `ret_T`, `vol_T`, `dd_max_T`, `eficiencia_T`)
  X5V4_tablas.py         # Tablas de entrenamiento de X5 v4: `contexto` (s_t, s_t2, h_t, parámetros, salidas y soportes por tramo de distancia) y `soportes_ml` (una fila por soporte), en resources/x5/v4/{ACTIVO}_s{SEMILLA}/entrenamiento/
  X5V4_separacion.py     # Separación por tiempo de las tablas de X5 v4: examen final con `t` desde `X5V4_FECHA_INTOCABLE` (se usa una sola vez) y el resto en bloques de tiempo para validar, sin hueco entre partes; escribe `entrenamiento/separacion.parquet`
  X5V4_objetivo.py       # Función biobjetivo de X5 v4: no quemar la cuenta (P(quemar), colchón) y ganar lo más posible (media); `evaluar`, `frontera` y `elegir`
  X5V5_activos.py        # Ficha por activo de X5 v5 (pesos del puntaje, `tol` de la confiabilidad, inicio (la corrida va de ahí hasta la última vela, sin tramo reservado desde `[X5V5-R1]`), 24/7 o por sesión con su horario (`sesion`), spread, umbral de aviso), huella de los datos (`corte`, `h1` y `m1`) y `revisar` (corte, vacíos, duplicados y horas sin minutos); `alta ACTIVO` deja listo un activo nuevo (ficha propuesta en `X5/v5/fichas/{ACTIVO}.json` con los rangos escalados desde BTCUSD y el origen de cada número, su `H000.py` con la receta de la demo y su memoria) y, si algo falla antes de abrir la memoria, no deja nada a medias (el deshacer es de mejor esfuerzo; `[X5V5-F1]`)
  X5V5_motor.py          # Motor de X5 v5: el simulador de v4 con la hipótesis como política (niveles, A, factor_B y pérdida máxima como funciones del tiempo y del estado, solo con datos hasta la vela anterior); reemplaza las OE con la receta de X1 incluida su pausa y cierra la cuenta si se quema; con `reloj=Reloj(delta_h)` los niveles solo se regeneran cada `Δ` horas del bróker (mínimo 1 hora) y guarda la hora prevista y la efectiva de cada actualización; con `Reloj(delta_h, aperturas)` (activos por sesión) solo actualiza en la vela de apertura, con `Δ` en días calendario, y con `fuera_de_sesion` no coloca ni llena OE en las velas sin sesión (`[X5V5-F2]`)
  X5V5_sesion.py        # Horario de sesión de los activos por sesión de X5 v5 (`[X5V5-F2]`): `SESION_USA` (Nueva York, 9:30 a 16:00), `en_sesion` (qué velas H1 en UTC tocan la sesión regular) y `aperturas` (la primera vela de sesión de cada día)
  X5V5_estado.py         # Tabla `S_t` de X5 v5 (`[X5V5-A4]`): una fila por vela H1 con precios, los indicadores de X3 (sin los de soportes) y X2 (score, media de 7 días y antigüedad, sin interpolar); la fila `t` trae lo de `t` y el motor lee la anterior; `revisar` Desde `[X5V5-O1]` suma la historia de X2 métrica por métrica (solo BTCUSD), cada una con su antigüedad
  X5V5_x2_historia.py    # Historia diaria de fear_greed, mcap, supply_ratio, vol_mcap y hash de BTCUSD (`[X5V5-O1]`) en resources/x2/historia_BTCUSD.parquet; se corre al actualizar los datos
  X5V5_niveles.py        # Generador de niveles de X5 v5 (`[X5V5-A5]`): la hipótesis reparte los N entre el mínimo y el máximo vistos con una `forma` (función del precio: `uniforme`, `tramo`, `normal`, `mezcla` o propia) y un modo regular o al azar con semilla; siempre dentro del rango y del tick, y las OA cuentan dentro de N; `contar` dice cuántos niveles quedaron en O0, OE y OA y por qué cada O0 no pasó a OE
  X5V5_hipotesis.py      # Formato de una hipótesis de X5 v5 (`[X5V5-B1]`): archivo `X5/v5/hipotesis/{ACTIVO}/H000.py` con `HIPOTESIS` (reglas de N, A, factor_B, pérdida máxima, D y Δ con valor inicial y rango) y `politica`; `revisar` rechaza lo incompleto o bajo los pisos de validez del activo (`A` desde su `a_minimo` y nunca bajo 0,5 USD; no hay máximos ni topes de búsqueda salvo `factor_B` hasta 1 y `N` hasta 250 niveles (`TOPE_N`, `[X5V5-F19]`), y el `nivel_riesgo` lo elige la hipótesis, desde el 2026-12-22), `sellar` anota su huella antes de correr y `vigilar` corta la corrida si la política sale de su rango (si el rango visto no tiene `n` precios distintos con tick de 0,01, como una acción en su primera hora de historia, acepta todos los que hay); con variantes (`[X5V5-B5]`) cada decisión acepta `opciones`, hasta 5.000 corridas en total y, en una hipótesis nueva, al menos 500 y las que caben en 2 horas según lo que tarda un backtesting en su activo (`[X5V5-R4]`, `SEG_BACKTESTING` en `X5V5_activos.py`; con niveles al azar la hipótesis elige cuántas semillas corre con `d.semillas`), y la política recibe también la combinación (`politica(e, p)`)
  X5V5_correr.py         # Corrida de una hipótesis de X5 v5 (`[X5V5-B2]`): la sella, parte con 3.000 USD y sus valores iniciales y la corre en el motor sobre todas las velas; guarda en resources/x5/v5/{ACTIVO}/{H}/ `corrida.json`, `curva`, `actualizaciones` y `eventos` (Parquet), de principio a fin, sin tramo reservado (`[X5V5-R1]`); se arma aparte y se renombra al final, y los errores técnicos van en `errores/`; con variantes corre todas las combinaciones en paralelo (`--procesos`), retoma si se corta, pasado el tope de 2 horas no lanza corridas nuevas (se lanzan barajadas), analiza las combinaciones que terminaron y deja lo que faltó en `pendientes.json` (`[X5V5-R5]`), y guarda `corridas.parquet`, `analisis.json` (con la confiabilidad de la ganadora, `[X5V5-C3]`) y la corrida completa de una sola; con niveles al azar cada combinación corre las semillas que elige la hipótesis (`d.semillas`) y su puntaje es el del criterio sobre ellas; `--realinear` rehace la corrida completa guardada si tras un cambio de criterio gana otra combinación; `--rehacer H` y `--rehacer-todas` rehacen con el mismo `.py`, datos y código las hipótesis que siguen en formato anterior (traen `reservado/`) y dejan la vieja en `{ACTIVO}/.previas/`; `--reanalizar` rehace `analisis.json` de una corrida ya guardada sin correr nada; fija `VECLIB_MAXIMUM_THREADS=1` antes de cargar numpy porque, con `fork`, ajustar un modelo grande en un hijo del pool se caía con segmentation fault (`[X5V5-D7]`); el progreso se ve como barra de `tqdm` (en terminal se sobrescribe; a un archivo, una línea cada 10 s) y se agrega además a `resources/x5/v5/progreso.log`, que se sigue con `tail -F` (`[X5V5-R9]`, `[X5V5-R10]`)
  X5V5_graficos.py       # Gráficos de cada componente por hipótesis (`[X5V5-B3]`): uno por componente de `COMPONENTES` (hoy valor de la cuenta y caída desde el máximo), un plano por cada par con la frontera y la mejor marcadas y `componentes.csv` (con el puntaje); `--hipotesis` elige cuáles; solo tramo de aprendizaje
  X5V5_metricas.py       # Métricas de cada hipótesis de X5 v5 (`[X5V5-B3]`), leídas de lo guardado: valor final, peor caída y cuánto duró, resultado por año, máximo de OA, compras, costo de spread y nivel de riesgo; criterio con versión (v4, el de hoy desde el 2026-12-24 (`[X5V5-F16]`, `[X5V5-F17]`): el puntaje de v3 con pesos `w_i = α_i / promedio(F_i)`, `α` = (1, ½, 1) en la ficha del activo, y solo cuenta como mejor la que opera al menos 12 compras al año (por combinación en una hipótesis con variantes; las demás quedan "sin operar" en el panel); v3: puntaje `w1 · F1 − w2 · F2 − w3 · F3` con valor final / capital, peor caída y error estándar entre semillas, pesos `1 / promedio(F_i)` sobre todo el periodo, fijos en la ficha del activo, y la mejor es la de mayor puntaje; v2: `ln(valor final / capital) − peor caída`; v1 biobjetivo: las mejores son la frontera de valor final y peor caída; v0: mayor valor final sin quemar la cuenta); con variantes, el puntaje de la hipótesis es el de su mejor combinación; `confiabilidad` (`[X5V5-C3]`) dice cuán seguros estamos de ese promedio (probabilidad de que el real esté a menos de `tol` del medido, Student con n − 1 grados de libertad; `tol` en la ficha) y cuántas semillas harían falta para llegar a 95 %
  X5V5_memoria.py        # Memoria de cada activo en X5 v5 (`[X5V5-D1]`): `resources/x5/v5/{ACTIVO}/memoria.json` con todas las hipótesis (también las malas) y sus métricas, la mejor según el criterio vigente, los errores técnicos aparte y las lecciones (parten con las de X5_V4); `reanudar` deja la memoria al día con el disco y dice si toca formular, correr o analizar, y un corte en cualquier paso retoma desde el último confirmado; `retirar` y `reponer` sacan del mapa una hipótesis mal formulada (su razón queda en la memoria y su carpeta en disco): no cuenta para la mejor, el panel ni el resumen, y `reanudar` no la revive (`[X5V5-F10b]`); `repetidas` retira las que quedan en el mismo punto y les borra la carpeta de corrida (`[X5V5-F12]`) y `descartar` borra la corrida de las que quedan fuera de las 8 mejores del activo, dejando su `H###.py` y su línea en la memoria (`[X5V5-F13]`)
  X5V5_panel.py          # Panel de X5 v5 (`[X5V5-C1]`, `[X5V5-C2]`): arma `meta.json`, `hipotesis.json`, `curvas.json` y `parametros.json` (evolución de A, factor_B, PERDIDA_MAX, tope, N y OA_max por hipótesis, `[X5V5-C8]`) en resources/x5/v5/panel/datos/ desde lo guardado (todo el periodo), no reescribe lo que no cambió y dice qué falta publicar en la página de claude.ai (huella por archivo en `publicacion.json`; `publicado --version V` anota lo publicado, `pendiente` solo mira); una corrida ilegible queda en `avisos` y no frena a las demás; `armar` toma un candado (`.panel.lock`) y cada escritura usa su propio temporal, así que dos cierres de iteración a la vez se turnan, y `--activo X` rearma solo ese activo sin borrar a los otros (`[X5V5-G1a]`); cada activo se arma por separado y uno roto queda marcado en sus `avisos` con lo de la vuelta anterior (`[X5V5-F1b]`); cada hipótesis lleva su `confiabilidad` (la de su combinación ganadora, o `una_corrida` si no tuvo semillas) y la página la muestra en la tabla y, con sus fórmulas, en la ficha; `meta.json` trae el criterio vigente (fórmula, y por término su peso, su `α`, su promedio y de dónde salió, desde la ficha del activo, más la regla de validez y la lista `sin_operar`) y cada hipótesis trae `f1`, `f2`, `f3` y `aportes` (`w_i · F_i`), que la página muestra en un bloque del criterio, en la tabla y en la ficha (`[X5V5-C6]`); trae solo las 8 mejores de cada activo, cada una con su `puesto` según el criterio y su `color` (`[X5V5-F13]`), con el reparto guardado en `colores.json` para que cada una conserve su color mientras siga entre las 8 (`[X5V5-C5]`); cada hipótesis trae también `parametros_c1` (A, factor_B, PERDIDA_MAX, tope, N y OA_max, con su valor al partir y cómo lo decide la hipótesis), que la página muestra al final de la ficha (`[X5V5-C10]`); cada hipótesis lleva además `reparto` (cómo reparte sus niveles, `[X5V5-C19]`): sale de `reglas.d.reparto`, que el revisor exige en las nuevas, o de `X5/v5/hipotesis/{ACTIVO}/repartos.json` en las selladas antes, y la ficha lo muestra con un glosario
  archivo_x5v5/          # Scripts de validación archivados por `[X5V5-R1]` (2026-12-23), ya sin tramo reservado que validar: `X5V5_validar.py` (`[X5V5-D6]`), `X5V5_brecha.py` (`[X5V5-G4]`) y `X5V5_panel_reservado.py` (`[X5V5-C2]`), con sus pruebas; no se usan (su `README.md` dice cómo volver a ponerlos)
  X5V5_resumen.py        # Resumen para el celular y regla de avisos de X5 v5 (`[X5V5-D3]`): reescribe `resources/x5/v5/{ACTIVO}/resumen.md` (plantilla breve: estado, fecha alcanzada, mejor contra H000, qué se aprendió y qué sigue) y dice qué avisar sin repetir (`resumen_estado.json`): `mejor` cuando cambia la mejor, `salto` si su valor final sube al menos `umbral_aviso_usd` de la ficha y `resumen` cada `resumen_cada` iteraciones (5); cada aviso cabe en una notificación (menos de 200 caracteres); no abre `reservado/`
  X5V5_iteracion.py      # Cierre de una iteración de X5 v5 sin gastar tokens (`[X5V5-D3]`): según la memoria corre la hipótesis (`X5V5_correr`), anota el análisis con los números (contra H000, la hipótesis base y la mejor de antes, por año, variantes y confiabilidad), arma el panel, reescribe `resumen.md` y, si hay algún aviso, guarda las hipótesis del activo (`H*.py` y `sellos.json`) con un commit local sin push (`--sin-commit` lo apaga); no publica en claude.ai ni manda el aviso: eso lo hace la sesión del loop (skill `.claude/skills/x5v5-loop/`); también fija `VECLIB_MAXIMUM_THREADS=1` al arrancar
  X5V5_monitor.py        # Monitor visual de los loops de X5 v5 (`[X5V5-C13]`): página local en `X5/v5/monitor/` (127.0.0.1, solo biblioteca estándar) con un cilindro de activos (el logo de cada uno, en `X5/v5/monitor/logos/`) que gira y el avance de `/ejecutar_loops`, leído de `resources/x5/v5/progreso.log` y `loop_vivo.json`; `iniciar`, `anotar`, `parar` y `estado` (la skill los llama sola); no modifica ningún otro `X5V5_*`; diseño en `docs/plans/x5v5_monitor.md`, pruebas en `tests/test_x5v5_monitor.py`
  X5V5_candado.py        # Una sola sesión de loops a la vez (`[X5V5-C14]`): el candado es del proceso `claude` de la sesión y además frena si hay un backtesting fuera de ella; `tomar`, `soltar`, `estado`; pruebas en `tests/test_x5v5_candado.py`
  X5V5_proximo.py        # Qué activo sigue en `/ejecutar_loops` (`[X5V5-C15]`): menos hipótesis, después el que está subiendo, después el más antiguo sin análisis, después alfabético; lo usan el paso 0 de la skill y el `PRÓXIMO` del monitor; `tests/test_x5v5_proximo.py`
  X5V5_ticks.py          # Motor de X5 v5 sobre ticks (`[X5V5-A3]`): la misma hipótesis (niveles que cambian, tope de la demo, pérdida máxima) con el reloj `Δ` de la hipótesis (`[X5V5-D4b]`), sobre el camino de ticks, con un atajo que salta los ticks que no cambian nada; `comparar` (una hipótesis, minutos contra ticks), `medir` (la familia de hipótesis por `A`) y `resumen` (criterio del `A` mínimo)
  X5_sampleo_config.py   # Parámetros configurables del sampleo: horizonte T (365 días), cantidades y rangos de los 8 parámetros C1; ETHUSD y TSLA tienen A y pérdida máxima propios (`POR_ACTIVO`, `de_activo`)
  X5_piloto.py           # Piloto de X5: soportes semanales guardados + grilla de A, factor_B, pérdida máxima y tope de OA sobre X4
  reglas_ordenes.py      # Receta única de órdenes: las decisiones de X1 sin bróker, para el simulador X5 v4 (X1 solo importa `cupo_oa`, para el tope de OA, y `limitar_oe`: con tope, las OE de un activo no pasan de (cupo − OA), `[X5V5-W5]`; `fraccion_tope` y `REGLAS_CUENTA`, el tope según la cuenta, solo existen en la rama `x5v4-q2-tope-cuenta`)
  config.py              # Parámetros centralizados (rutas, VALORES, n_sizes, algoritmo, trading)
  limpiar_estructura.py  # Limpieza segura de carpetas fuera de la arquitectura vigente (útil en Windows tras reorganizar; ver --help)
  estructura_valida.json # Estructura de referencia (validas/opacas) para limpiar_estructura.py
  agregar_valor.ipynb    # Interrogatorio para integrar un activo nuevo: escribe en config.py y X2_fundamentals.py
tests/                   # MetaTrader5 simulado, pruebas de la receta contra el loop de X1, del simulador X5 v4, de su sampleo y su guardado, de sus tablas de entrenamiento, su separación por tiempo y su función biobjetivo, de la descarga de ticks, del cierre por pérdida máxima de X1 y de los tramos de los análisis por activo (`python -m pytest tests -q`)
X5/                      # X5 nuevo: informe, contexto, propuesta v4 (transcripción y respuesta v2), la v4 contada en simple (X5V4_historia.pdf) y verificaciones_v4/ (pruebas; `14`, `16`, `17`, `19` y `21` aceptan `--activo` y `--semilla`) y v5/panel/ (la página del panel de X5 v5: `index.html`, `panel.css`, `panel.js`)
Data/                    # Parquet OHLCV H1 por activo — fuera de git (se generan en Windows)
Data_minuto/             # Parquet OHLCV M1 — para simulación intra-vela en X4 y X4_v4, fuera de git
Data_ticks/              # Parquet de ticks (Bid/Ask) de VALORES_TICKS — fuera de git
resources/               # Todo generado en Windows, fuera de git
  conjuntos_N/           # {VALOR}_{N}.json (producción) y {VALOR}_{N}_bt.json (cache backtesting)
  x0/logs/               # Logs de convergencia por combo {valor}_{N}.jsonl (append-only) + diag_conjunto_N/ (diagnóstico de crashes por tamaño de conjunto_N) + errores.log (traceback completo de errores del ciclo principal)
  x0/plots/              # Gráficos de X0 (Extremos, FO, Soportes, Zoom)
  x0/horarios/           # {VALOR}.jsonl (una foto del estado de mercado por ciclo de X0, desde Windows) y linea_base.json (horario observado en las velas H1)
  x1/logs/               # errores.log — traceback completo de errores del loop de trading + cambios_{VALOR}.jsonl (últimos 1000 reemplazos O0/OE por activo, foto ANTES/DESPUÉS, `X1_LOG_CAMBIOS_MAX`) + eliminadas_broker_{VALOR}.jsonl (OE que el bróker eliminó por su cuenta, ej. `[session closed]`)
  x2/                    # scores.json, x2_history.json, x2_last_run.json, historia_BTCUSD.parquet
  x3/                    # Features técnicas por activo {VALOR}.csv
  x4/version{V}/         # Config y resultados por versión de backtesting
  x5/piloto/             # Soportes semanales, logs y resultados.csv del piloto de X5
docs/
  context/               # decisiones.md, vision.md, guia_git_v2.md
  plans/                 # Planes de implementación por módulo (x2, x3, x4, x5v5) + reglas de órdenes (x5v4) + documentacion.html (doc interactiva por sección, ver /documentar)
  informes/              # Documentos en LaTeX/PDF hechos con /documentar_latex
  tracking/              # todos.md, done.md, records.md
Otros/                   # Fuera de foco hoy: docs supersedidos, Alginvesting_base/, prompts
  docs/context/          # guia_git.md, paso_a_paso_git.md, documentacion_V0.md
  docs/tracking/         # oportunidad de mejora.md
  Alginvesting_base/     # Versión anterior Windows/notebooks (solo lectura, referencia) — fuera de git
```

---

## Parámetros clave (`config.py`)

| Parámetro | Valor producción | Efecto |
|-----------|-----------------|--------|
| `N` (n_sizes) | 180 (todos los activos) | Cantidad de soportes activos por activo |
| `K` | 1 | Peso aislamiento futuro vs. pasado |
| `N_EXP` | 1.3 | Exponente de recencia |
| `M` | 30 | Candidatos evaluados por soporte en cada paso |
| `LAMBDA` | 1/5 | Penalización por dispersión desigual |
| `M_COARSE` | 5 | Candidatos en la fase coarse previa al refinamiento fino |
| `M_AFINADO` | (100, 300) | Solo en vivo: barridos más finos tras converger con `M`, hasta agotar el bloque de `T_UPDATE_O0` |
| `M_SALTO` | 60 | Candidatos de salto por soporte libre en todo `[p_min, p_max]` (sin respetar vecinos); 0 = solo búsqueda local |
| `X4_TIEMPO_MAX_BUSQUEDA_SOPORTES_MIN` | 6 (min) | Tope de cada búsqueda de soportes en X4 (cold start y recálculos); conserva la mejor solución al agotarse |
| `X4_TIEMPO_MAX_FASE_GRUESA_MIN` | 3,6 (min) | Tope de la fase gruesa (`M_COARSE`) dentro de esa búsqueda; la fase fina (`M`) usa el resto hasta los 6 min |
| `T_UPDATE_O0` | 15 (min) | Cadencia de flush del `conjunto_N` a `resources/conjuntos_N/` en producción |
| `T_UPDATE_CICLO_X0` | 60 (min) | Cadencia de refresco de data/X2/X3/distancias en producción |
| `N_MAX_MODELS` | `len(VALORES)` (7) | Tope de combos corriendo a la vez en el pool de procesos compartido (None/0 = sin tope) |
| `NIVEL_RIESGO` | 10 (de 0 a 100) | Tope de Órdenes Abiertas de X1 con un solo número: `TOPE_OA_FRACCION` = 0,5 + 3,5 × nivel / 100. Zonas: verde 0–14 (sin quema simulada), amarilla 15–21, roja 22+ (con N de 160 a 180 soportes, `[X5V4-P7]`). X1 lo aplica por activo desde `[X5V4-P2]` (probado en demo, en `master`) y deja a lo más (cupo − OA) OE puestas (`[X5V5-W5]`, probado solo sobre el MetaTrader5 simulado); `TOPE_OA_FRACCION = None` lo apaga |
| `NIVEL_RIESGO_ACTIVO` | `{'ETHUSD': 0, 'TSLA': 0}` | Nivel propio de un activo (tope 0,50 con 0); los que no están usan `NIVEL_RIESGO` (BTCUSD, tope 0,85). `tope_oa_fraccion(valor)` da la fracción de cada uno y X1 y `X1_demo.py` la usan (`[X5V4-F4]`) |
| `X5V4_FECHA_INTOCABLE` | 2026-04-01 | X5 v4: las iteraciones con `t` desde esta fecha son el examen final (se usa una sola vez); el resto se parte en `X5V4_BLOQUES_VALIDACION` = 3 bloques de tiempo |
| `FECHA_INICIAL` | 2022-01-01 | Inicio de la ventana de precios usada para buscar soportes |
| `VALORES_TICKS` | `VALORES[:]` | Activos de los que X0 descarga ticks a `Data_ticks/` (lista vacía = ninguno) |
| `FECHA_INICIAL_TICKS` | 2026-06-01 | Desde cuándo trae ticks la primera descarga |
| `W_TENDENCIA` | 0.20 | Peso del score_tendencia en X2 |
| `DIAS_TENDENCIA` | 30 | Ventana de comparación histórica en X2 |

---

## Flujo Mac ↔ Windows

```
Mac (Claude Code)           GitHub              Windows (ejecución)
─────────────────     ───────────────     ──────────────────────────
Desarrollo + refactor  →  git push   →    git pull
                                          python scripts/X0_data_supports.py
                                          python scripts/X1_trading.py
                                          python scripts/X2_fundamentals.py
```

MT5 solo disponible en Windows. El desarrollo ocurre en Mac. `Data/`, `Data_minuto/`, `Data_ticks/` y `resources/` están fuera de git: se generan y mantienen desde Windows. El backtesting (X4) se ejecuta en Mac, con copias de `Data/` y `Data_minuto/`; Windows se usa solo para lo que requiere MT5. Ver [`docs/context/guia_git_v2.md`](docs/context/guia_git_v2.md).

---

## Setup

```bash
conda activate revenAI
```

Requiere MetaTrader5 instalado (solo Windows) con cuenta de broker configurada.

Librerías clave: `MetaTrader5`, `yfinance`, `pandas`, `pyarrow`, `numpy`, `matplotlib`, `mplfinance`, `rich`

---

## Ejecución (Windows)

```bash
# Solo actualizar precios (sin recalcular soportes)
python scripts/X0_data_supports.py --opcion 0

# Recalcular soportes sin actualizar precios
python scripts/X0_data_supports.py --opcion 1

# Actualizar precios + recalcular soportes (por defecto)
python scripts/X0_data_supports.py --opcion 2

# Por defecto corre en loop infinito (cada activo, de forma independiente).
# --ciclos limita cuántos ciclos hace cada activo antes de terminar (0 = infinito).
python scripts/X0_data_supports.py --ciclos 5

# Backfill puntual: trae historial H1 completo desde una fecha vía MT5
# (copy_rates_range, sin el tope de 1000 velas), mergea con el Parquet existente y termina
python scripts/X0_data_supports.py --backfill 2015-01-01

# Solo ticks de VALORES_TICKS (Data_ticks/), y termina
python scripts/X0_data_supports.py --ticks

# Solo datos en vueltas, con 1 hora de pausa y sin buscar soportes
python scripts/X0_data_supports.py --solo-datos

# Ejecutar loop de trading
python scripts/X1_trading.py

# Operar la mejor hipótesis de X5 v5 de cada activo (sin probar contra MT5 real; paso a paso en docs/plans/windows_w1_w3.md)
python scripts/X1_trading.py --hipotesis

# Revisar los datos de un activo para X5 v5: corte y avisos (solo lee)
python scripts/X5V5_activos.py revisar BTCUSD

# Revisar una hipótesis de X5 v5 (qué le falta o le sobra) y sellarla antes de su primera corrida
python scripts/X5V5_hipotesis.py revisar BTCUSD H000
python scripts/X5V5_hipotesis.py sellar BTCUSD H000

# Correr una hipótesis de X5 v5 sobre todo el periodo y guardarla en resources/x5/v5/BTCUSD/H000/ (BTCUSD completo: ~35 s)
caffeinate -i python scripts/X5V5_correr.py --activo BTCUSD --hipotesis H000
# Hipótesis con variantes (más de una corrida): en paralelo con todos los núcleos, o con --procesos N
caffeinate -i python scripts/X5V5_correr.py --activo BTCUSD --hipotesis H001 --procesos 8
# Rehacer solo el análisis (confiabilidad incluida) de una corrida con variantes ya guardada, sin correr nada
caffeinate -i python scripts/X5V5_correr.py --activo BTCUSD --hipotesis H002 --reanalizar
caffeinate -i python scripts/X5V5_correr.py --activo BTCUSD --hipotesis H003 --realinear   # tras un cambio de criterio

# Métricas de todas las corridas de un activo y cuál es la mejor según el criterio (solo tramo de aprendizaje; lee lo guardado)
caffeinate -i python scripts/X5V5_metricas.py --activo BTCUSD --criterio 1
caffeinate -i python scripts/X5V5_graficos.py --activo BTCUSD   # gráficos por componente en resources/x5/v5/BTCUSD/graficos/

# Memoria del activo: estado, mejor, lecciones y qué sigue (deja la memoria al día con lo que haya en disco)
python scripts/X5V5_memoria.py --activo BTCUSD
python scripts/X5V5_memoria.py --activo BTCUSD analizar H001 --que-paso "..." --aprendizaje "..." --sigue "..."
python scripts/X5V5_memoria.py --activo BTCUSD leccion "..." --origen H001
python scripts/X5V5_memoria.py --activo BTCUSD recalcular --criterio 4   # vuelve a decidir la mejor sin repetir corridas

# Panel de X5 v5: arma los datos de las corridas del aprendizaje y dice qué hay que publicar en la página de claude.ai
python scripts/X5V5_panel.py
python scripts/X5V5_panel.py publicado --version <versión>   # después de publicar con publish_files en modo patch

# Loop de X5 v5 (`[X5V5-D3]`): una iteración sin tokens (corre la hipótesis abierta, analiza, panel y resumen); la skill `/x5v5-loop BTCUSD 5` hace cinco, y `/ejecutar_loops` elige un activo en cada ciclo (o solo el que se le pase)
caffeinate -i python scripts/X5V5_iteracion.py --activo BTCUSD

# Monitor de los loops (`[X5V5-C13]`): `/ejecutar_loops` lo levanta y lo baja solo; a mano, para mirar su estado en texto
python scripts/X5V5_monitor.py estado

# Revisar la tabla de estado `S_t` de un activo: filas, columnas por grupo y primera fila completa (solo lee)
python scripts/X5V5_estado.py revisar BTCUSD

# Una hipótesis de X5 v5 en minutos y en ticks, mes a mes (ticks desde 2026-01-01; tarda unos 20 a 120 s por mes)
python scripts/X5V5_ticks.py comparar --activo BTCUSD --niveles grilla --n 180 --delta-h 24 --a 3

# Medición de [X5V5-A3]: 40 hipótesis por 6 meses contra ticks (cerca de una hora, 4 procesos de ~1 GB); resultados en X5/verificaciones_v5/A3/A3_resultados.md
python scripts/X5V5_ticks.py medir --activo BTCUSD --salida X5/verificaciones_v5/A3

# Demo del tope de OA: X1 con la consola guardada, y el zip para entregar a Claude
python scripts/X1_demo.py correr
python scripts/X1_demo.py empaquetar

# Score fundamental (guard de día, no re-ejecuta si ya corrió hoy)
python scripts/X2_fundamentals.py

# Score fundamental forzado (ignora guard de día)
python scripts/X2_fundamentals.py --forzar
```

---

## Changelog

- **2027-01-02** — docs(x5-v5): cierra W7, las mejores corridas ya tienen la regla del cupo
- **2027-01-01** — docs(x5-v5): regla de concentración de niveles y reinicio de activos en el TO DO
- **2027-01-01** — test(x1): la prueba de --hipotesis ya no depende de la hipótesis ganadora (W8)
- **2026-12-30** — feat(x5-v5): hipótesis ANT H049, TSLA H052 y MSFT H050 (cortada) del loop, y registro de la sesión
- **2026-12-30** — chore(x5-v5): script para rehacer las corridas con la regla del cupo (W7) y cupo en el chequeo de Windows (W6)
- **2026-12-30** — fix(x1,x5-v5): con tope de OA las OE no pasan de (cupo − OA), en la receta, el simulador y X1 (W5)
- **2026-12-30** — docs(x5-v5): W4 cerrado (X1 --hipotesis en la demo) y W5 anotado, el tope de OA no frena las OE puestas
- **2026-12-30** — feat(x5-v5): el panel explica cómo reparte los niveles cada hipótesis
- **2026-12-30** — docs(x5-v5): chequeo previo en Windows de W4 aprobado
- **2026-12-29** — fix(x2): el hash de BTCUSD sale de CoinMetrics
- **2026-12-29** — feat(x5-v5): el monitor muestra "definiendo hipótesis" con su tiempo (C18)
- **2026-12-29** — feat(x5-v5): operar en X1 la mejor hipótesis de cada activo y modo solo datos de X0
- **2026-12-29** — docs(tracking): planificar modos de Windows (W1 a W3) y cerrar C17
- **2026-12-29** — feat(x5-v5): logos reales de los activos en el monitor de los loops y cierre de C13
- **2026-12-29** — feat(x5-v5): monitor visual de los loops (C13), enganchado a /ejecutar_loops, con umbrales de sin señal medidos
- **2026-12-29** — docs(tracking): monitor visual de los loops (C13) como primer TO DO y registro de la sesión de TSLA H045
- **2026-12-29** — feat(x5-v5): barra de progreso tqdm en las corridas y archivo fijo para seguirla
- **2026-12-29** — docs(tracking): actualización semanal de datos como TO DO periódico (O7) y re-corrida de ganadoras (O8)
- **2026-12-29** — docs(tracking): cierra O2, velas, X2 y X3 al día en el Mac para los 8 activos
- **2026-12-29** — docs(tracking): registro de la sesión de AMZN, H042 con nivel de riesgo 20 pasa a ser la mejor y R9 anotado
- **2026-12-29** — docs(tracking): O2 como primer TO DO y registro de sesión
- **2026-12-29** — docs(tracking): registro de sesión, estado de O2 y F11 y skill mac-to-windows en done
- **2026-12-29** — feat(x5-v5): hipótesis nuevas de ANT, ETHUSD, GOOGL, MSFT, NVDA y TSLA con sus lecciones; MSFT H042 y TSLA H044 pasan a ser las mejores, el loop se detiene a pedido
- **2026-12-29** — feat(x5-v5): mínimo de backtestings por hipótesis de 500 a 2.000, mismo tope de 2 horas (R8)
- **2026-12-28** — fix(x1): el límite de órdenes ya no cancela OE de activos con la sesión cerrada
- **2026-12-28** — feat(x5-v5): leyenda de hipótesis en columna a la derecha de cada gráfico del panel
- **2026-12-28** — docs(x5-v5): cierre de F15, factor_B se queda con tope 1
- **2026-12-28** — feat(x5-v5): SEG_BACKTESTING medido de nuevo con el simulador de R6; caben 1.392 corridas en BTCUSD y 1.224 en ETHUSD (R7)
- **2026-12-24** — feat(x5-v5): N máximo 250 por activo, el simulador limita las OE a 250 y se borran NVDA H009 y H011 y ETHUSD H037 (F18, F19, F20)
- **2026-12-24** — feat(x5-v5): mínimo de 500 backtestings por hipótesis con tope de 2 horas por activo, y R5 y R6 anotados (R4)
- **2026-12-24** — feat(x5-v5): 17 ciclos de /ejecutar_loops en seis activos y TO DO R4 de mínimo de backtestings
- **2026-12-24** — fix(x5-v5): OA_max confirmado como tope de OA y no OA abiertas, con la descripción y la columna «Máx. OA abiertas» del panel aclaradas (C11)
- **2026-12-24** — feat(x5-v5): criterio v4 con pesos α = (1, ½, 1), mínimo de 12 compras al año y α visibles en el panel; tope de factor_B en 1 (F14, F16, F17)
- **2026-12-24** — feat(x5-v5): F13 cerrado con el borrado aplicado (274 a 49 MiB), repetidas retiradas sin carpeta y C11 y C12 anotados en el TO DO (F13)
- **2026-12-24** — feat(x5-v5): skill /ejecutar_loops, hipótesis repetidas retiradas y solo las 8 mejores por activo (F12)
- **2026-12-24** — feat(x5-v5): título del gráfico de caída y parámetros C1 en la ficha del panel, C8, C9 y C10 cerrados
- **2026-12-24** — feat(x5-v5): gráfico de evolución de un parámetro C1 en el panel, C9 y C10 anotados, regla del ID más reciente (C8)
- **2026-12-24** — chore(x5-v5): borradas las 118 corridas viejas de .previas y 2 restos .corriendo (255 MiB), R3 cerrado y F13 con las 8 mejores sin excepción (R3)
- **2026-12-24** — feat(x5-v5): pesos del criterio propios de cada activo sobre el periodo completo, 30 corridas realineadas y panel actualizado (R1)
- **2026-12-23** — feat(x5-v5): sin tramo reservado, 118 hipótesis rehechas de principio a fin y R1 dividido en R2 y R3 (R1)
- **2026-12-23** — feat(x5-v5): retirar hipótesis mal formulada, conflicto de versión del panel probado, R1 y F12 planificados (F10b, G3)
- **2026-12-23** — docs(x5-v5): F10 cerrado, H002 de ANT mueve la pérdida máxima y 400 USD queda como mejor (F10)
- **2026-12-23** — docs(todos): F11 pasa al final de X5_V5 mientras Windows junta datos de horarios
- **2026-12-23** — feat(x0): registro de horarios de mercado por activo en cada ciclo de X0, línea base desde las velas H1 y F9 cerrado (F11)
- **2026-12-23** — feat(x5-v5): brecha entre aprendizaje y tramo final por hipótesis, y F7 retirado (G4)
- **2026-12-23** — docs(x5-v5): F7 reescrito para sellar la mejor vigente de BTCUSD, en espera de G4
- **2026-12-23** — feat(x5-v5): cierre de G1, lista de pruebas del día y comprobación del panel corregida
- **2026-12-23** — feat(x5-v5): día de la prueba de BTCUSD y ETHUSD (10 h), hipótesis nuevas y cierre de G1b
- **2026-12-22** — docs(x5-v5): revisión egm del alta de ANT, cupo de OA blando y ítems F10 y F10b al TO DO (F8)
- **2026-12-22** — feat(x5-v5): sin máximos en las hipótesis, piso de A en 0,5, fichas revisadas, aviso de mejor corregido y ANT en market_status (F4, F5, F9, G2)
- **2026-12-22** — docs(x5-v5): agrega al TO DO ocho ítems sueltos de F3 y del ensayo de G1 (F4 a F9, G2, G3)
- **2026-12-22** — feat(x5-v5): panel con candado, script de evidencia y ensayo de la prueba de extremo a extremo (G1a)
- **2026-12-22** — feat(x5-v5): ANT entra al loop con 32 días de aprendizaje, spread medido con ticks y H000, H001; se cierra F3 (F3)
- **2026-12-22** — feat(x5-v5): acciones GOOGL, NVDA, AMZN y MSFT entran al loop (F3)
- **2026-12-22** — feat(x5-v5): el sello de validación cubre la ficha JSON, congelar exige ficha revisada y se cierra F1b (F1b)
- **2026-12-22** — docs(x5-v5): registra el reemplazo de Data, Data_minuto y Data_ticks con 8 activos al 2026-12-22 (done y records)
- **2026-12-22** — feat(x5-v5): ETHUSD entra al loop con alta por comando, ficha en JSON y panel que aísla cada activo (F1, F1b)
- **2026-12-22** — fix(x5-v5): X5V5_ticks aplica el reloj Δ de la hipótesis y se quita la envoltura de D4 (D4b)
- **2026-12-22** — feat(x5-v5): panel con las 8 mejores hipótesis en color y el resto en gris dentro de Otros (C5)
- **2026-12-22** — docs(x5-v5): define O1 como reconstrucción de X2 métrica por métrica (7 de BTCUSD), con columnas propias en S_t
- **2026-12-21** — docs(x5-v5): cierra C6 (panel con pesos y objetivos) en done.md y registro de sesión 422
- **2026-12-21** — docs(records): sesión 420, decisiones del criterio v3 de D5 y panel con pesos (C6)
- **2026-12-21** — feat(x5-v5): criterio v3 de tres objetivos, con H015 como mejor de BTCUSD (D5)
- **2026-12-21** — docs(x5-v5): TO DO de las 8 mejores hipótesis en color y el resto en Otros, en el panel (C5)
- **2026-12-21** — docs(todos): skills egm y firecrawl en cada ítem pendiente
- **2026-12-21** — docs(x5-v5): colores del panel y modelos en las hipótesis, en el plan, la skill del loop y los TO DO
- **2026-12-21** — docs(x5-v5): loop corre cinco iteraciones seguidas en BTCUSD (H003 a H007); D3 queda a la espera del aviso al celular (E1)
- **2026-12-20** — feat(x5-v5): panel de hipótesis en claude.ai con tramo reservado punteado y qué falta publicar (C1, C2)
- **2026-12-20** — docs(records): registra la sesión de la memoria del activo (D1)
- **2026-12-20** — feat(x5-v5): memoria por activo con historial, mejor, lecciones de X5_V4 y reanudación tras un corte (D1)
- **2026-12-20** — feat(x5-v5): H_0 de BTCUSD corrida y puntaje por hipótesis (criterio v2), con hipótesis con variantes anotada como B5 (B4)
- **2026-12-20** — feat(x5-v5): criterio v1 biobjetivo, componentes de la métrica por separado y gráficos por componente con la frontera
- **2026-12-20** — feat(x5-v5): métricas de cada hipótesis y criterio v0 de mejor, con frontera de valor final y peor caída (B3)
- **2026-12-20** — feat(x5-v5): correr una hipótesis sobre todo el periodo y guardar curva, niveles y eventos, con el reservado aparte (B2)
- **2026-12-20** — feat(x5-v5): formato de una hipótesis con revisor, sello con huella y guardia de límites (B1)
- **2026-12-20** — feat(x5-v5): reloj Δ del motor, cada cuánto se regeneran los niveles, con hora prevista y efectiva (A6)
- **2026-12-20** — docs(todos): X5_V5 en dos bloques, el loop primero y lo que lo rodea después
- **2026-12-20** — feat(x5-v5): A mínimo de 3 medido contra ticks y regla hora > minuto > ticks donde faltan ticks (A3)
- **2026-12-18** — feat(x5-v5): generador de niveles donde la hipótesis reparte los N y las OA cuentan dentro de N (A5)
- **2026-12-18** — feat(x5-v5): tabla de estado S_t con precios, X3 y X2 (media de 7 días, sin mirar el futuro) y el motor lee la fila anterior (A4)
- **2026-12-18** — feat(x5-v5): motor sobre ticks con niveles que cambian y tope, y criterio del A mínimo fijado (A3, medición en curso)
- **2026-12-17** — feat(x5-v5): motor que corre la hipótesis como política, igual al simulador y a X1 (A2)
- **2026-12-17** — feat(x5-v5): ficha por activo, huella de los datos y revisión de BTCUSD (A1)
- **2026-12-17** — docs(x5-v5): plan del loop autónomo por activo y TO DO con X5_V5 y Otros
- **2026-12-17** — docs(x5-v4): registro de la sesión con TSLA en F4 (tablas, biobjetivo, rivales y red que no gana)
- **2026-12-17** — docs(x5-v4): conteo de 4 semanas de P5 sigue desde el 2026-12-15 pese al tope 0,50 de ETHUSD y TSLA
- **2026-12-17** — docs(x5-v4): tope por activo probado en Windows (cupos 10, 7 y 7) anotado en el TO DO
- **2026-12-17** — feat(x5-v4): tope de OA por activo (ETHUSD y TSLA en 0,50) y resultados de ETHUSD en F4
- **2026-12-17** — feat(x5-v4): resumen de la demo de X1 por activo con su propio cupo (P5) y sección Otros en el TO DO
- **2026-12-17** — docs(x5-v4): F4f cerrado (la red no gana en ETHUSD), ETHUSD y TSLA en la demo de Windows y conteo de P5 reiniciado el 15-dic
- **2026-12-16** — docs(x5-v4): estado de BTCUSD, ETHUSD y TSLA y ETHUSD en ejecución en F4f
- **2026-12-15** — feat(x5-v4): F4c y F4e cerrados con ETHUSD y TSLA; en TSLA la red no gana (F4f)
- **2026-12-13** — feat(x5-v4): F4b cerrado y F4d, análisis por activo con tramos según cada corrida
- **2026-12-13** — feat(x5-v4): F4a, rangos propios de ETHUSD y TSLA en el sampleo
- **2026-12-12** — docs(x5-v4): P6 corrido (el simulador opera como la demo) y pospuesto; ETHUSD y TSLA pasan primero
- **2026-12-12** — docs(x5-v4): secuencia F4a a F4g para repetir C4 con ETHUSD y TSLA, y qué pasa con X2 y X3
- **2026-12-11** — docs(x5-v4): datos de BTCUSD, ETHUSD y TSLA al día en el Mac, desbloquean P6 y F4
- **2026-12-11** — docs(x5-v4): P6 con script que compara la demo con el simulador y F4 con ETHUSD y TSLA en paralelo
- **2026-12-11** — refactor(x4): X5-6, X4 y config sin modo --x5 ni bloques del X5 anterior, docs recortadas a X4
- **2026-12-11** — docs(x5): X5-1 cerrado, la meta pasa a control de riesgo y se cierra la sección X5
- **2026-12-10** — feat(x5-v4): zonas de riesgo con 160 a 180 soportes y techo de demo en 21 (P7)
- **2026-12-10** — docs(x5-v4): ronda 3 de la red evaluadora C4 (no gana, la sección de redes se detiene hasta tener un activo nuevo)
- **2026-12-10** — docs(x5): informe de X5 rehecho con lo aprendido en la v4 y to do X5-1 con la lectura pendiente
- **2026-12-09** — docs(x5-v4): registro de sesión de Q3 con la regla descartada y corridas largas en otro terminal
- **2026-12-09** — docs(x5-v4): Q3 cerrado (la regla según la cuenta se descarta), informes actualizados y to dos P6 y P7
- **2026-12-08** — docs(x5-v4): informe de la v4 contado en simple, muestra de /documentar_latex y registro de sesión
- **2026-12-08** — docs(x5-v4): registro de sesión de Q2 con el código en rama aparte y los documentos en master
- **2026-12-08** — docs(x5-v4): Q2 cerrado con el tope según la cuenta en el simulador (rama x5v4-q2-tope-cuenta, sin mezclar a master) y registro de sesión
- **2026-12-07** — docs(x5-v4): regla de Q1 (tope según la cuenta) con 3 variantes y criterio aprobado, anotados antes de calcular
- **2026-12-07** — docs(todos): etiqueta [NW] (No Windows) en los ítems de X5_V4, X5 y X5_V4_pausa que se avanzan en el Mac mientras corre la demo de X1
- **2026-12-07** — docs(x5-v4): registro de sesión de F5 probado en Windows y cerrado, con la demo de P5 en marcha
- **2026-12-07** — feat(x5-v4): F5 probado en la demo de Windows (veredicto OK) y unido a master con el arreglo del comentario de liberar_orden_lejana
- **2026-12-07** — fix(x1): comentario de 32 caracteres hacía fallar en silencio el borrado de liberar_orden_lejana (MT5 acepta 31); el simulador ahora rechaza comentarios largos
- **2026-12-07** — feat(x5-v4): prueba de F5 en Windows (caso 1 falla) y modo --diagnostico para ver por qué X1 no libera la OE más lejana
- **2026-12-07** — docs(x5-v4): F5 separado en x5v4-f5-codigo con su prueba de Windows (X1_prueba_f5.py), el resto unido a master sin el código de F5 y registro de sesión
- **2026-12-07** — docs(x5-v4): F5 queda abierto hasta probarlo en Windows (prueba corta antes de P5), master traído a la rama y registro de sesión
- **2026-12-07** — docs(x5-v4): P2 unido a master (tope de OA en X1), cierre en done.md y registro de sesión
- **2026-12-07** — docs(x5-v4): to do F6, fundamentales en acciones para decidir cuánto invertir, y registro de sesión
- **2026-12-07** — docs(x5-v4): revisión del zip de P2w (4 de 4 pruebas OK, cupo 2) y to dos de P2, F5, P5 y Q1
- **2026-12-07** — feat(x5-v4): pesar los futuros por parecido al estado de hoy no le gana a la mejor fija en BTCUSD (B5)
- **2026-12-06** — docs(x5-v4): registro de sesión del corte de MT5 (Terminal: Not found) que dio las 93 entradas en la prueba 4 de P2w y su arreglo en x5v4-p2-tope-oa
- **2026-12-06** — feat(x5-v4): rivales de las redes y techo con el futuro conocido, sin señal del estado (C2, C3)
- **2026-12-06** — docs(x5-v4): registro de sesión sobre la prueba 4 (sin errores) de P2w y los 93 errores de X1 en la demo de Windows
- **2026-12-06** — feat(x5-v4): separación por t con examen final desde 2026-04-01 y bloques de validación, sin hueco entre partes (B4)
- **2026-12-05** — docs(x1): registro de sesión de la eliminación de OE de activos fuera de VALORES (OE > O0), ya en master
- **2026-12-05** — feat(x5-v4): X1_demo.py registra la demo solo (equity cada minuto, zip semanal y veredicto de subir o bajar el NIVEL_RIESGO) y plan de qué mirar en P5
- **2026-12-05** — docs(x5-v4): registro de sesión con F5 pendiente hasta terminar la corrida de P2w en Windows
- **2026-12-05** — docs(x5-v4): registro de sesión y nota de F5 con la rama unida al arreglo de equity 0.00 de P2w
- **2026-12-05** — fix(x5-v4): X1 salta el ciclo si MT5 devuelve equity 0.00 (antes cupo 0 y cancelaba todas las OE) y el chequeo de la demo muestra Prueba 1 a 4 con horas estimadas (P2w)
- **2026-12-05** — feat(x5-v4): X1 no cancela una OE para poner otra más lejana al chocar con el límite de órdenes (F5)
- **2026-12-04** — feat(x5-v4): X1_demo.py guarda la consola de X1 y empaqueta en un zip lo que Claude revisa de la demo (P2w)
- **2026-12-04** — feat(x5-v4): README y registro de sesión con el tope de OA en X1 (P2)
- **2026-12-04** — feat(x5-v4): X1 con tope de Órdenes Abiertas y pérdida máxima 250 en BTCUSD (P2)
- **2026-12-04** — feat(x5-v4): sampleo con tope 0,5 a 4,0 (nivel de riesgo 0 a 100) y registro del efecto de N sobre las zonas
- **2026-12-04** — feat(x5-v4): la quema empieza sobre tope 1,0 y el tope se maneja con NIVEL_RIESGO por zonas (P3)
- **2026-12-04** — feat(x5-v4): tablas de entrenamiento, política tabulada y función biobjetivo; plan replanificado hacia demo (B3, P1, P4)
- **2026-12-04** — feat(x5-v4): lista base de 4 variables del escenario h_t aprobada (B2)
- **2026-12-04** — feat(x5-v4): cierre de la recolección de 50.000 iteraciones de BTCUSD (A7)
- **2026-12-04** — feat(x5-v4): estudio de riesgo de las 50.000 iteraciones y C1 dividido en decisiones acotadas (C1a a C1e)
- **2026-12-03** — feat(x5-v4): escenario h_t con 9 candidatas y evidencia para elegir la lista (B2)
- **2026-12-03** — feat(x5-v4): control de calidad de las 25.000 iteraciones y estado s_t con su lista base (A7, B1)
- **2026-12-03** — docs(todos): sección main declarada en el TO DO (X5_V4) para /todos main
- **2026-12-02** — feat(x5-v4): resumen de la corrida corta y tamaño de la recolección fijado en 25.000 (A6)
- **2026-12-02** — feat(x5-v4): guardado de iteraciones en Parquet por lotes, reanudable y en paralelo (A5)
- **2026-12-02** — feat(x5-v4): sampleo de una iteración con horizonte y rangos configurables (A4)
- **2026-12-02** — feat(x5-v4): mínimo de A = 1 medido contra ticks y cierre del ítem A3b
- **2026-12-02** — feat(x5-v4): recorrido de la vela medido contra ticks y ítem A3b para fijar el mínimo de A
- **2026-12-01** — fix(x1): cierre por pérdida máxima vende el volumen de la posición (X5V4-F2)
- **2026-12-01** — feat(x0,x5-v4): ticks en Data_ticks y simulador con minutos reales por dirección
- **2026-11-30** — feat(x0,x4): precios H1 y minutos en Parquet y cierre de P0-1
- **2026-11-30** — chore(git): docs/context/prompts.md fuera de git
- **2026-11-30** — feat(x5-v4): comprobación del simulador y minutos reales o de hora parecida
- **2026-11-30** — feat(x5-v4): núcleo del simulador X4_v4_recolector y sus pruebas
- **2026-11-29** — feat(x5-v4): receta única de órdenes y pruebas contra el loop de X1
- **2026-11-29** — feat(x5-v4): plan por fases, informe de respuesta y P_max = max(High) en X0
- **2026-11-28** — docs(records): sesión 321, parámetros C1 de búsqueda y de operación
- **2026-11-25** — feat(x5-p): piloto de operación sobre soportes guardados y X4 de nuevo importable
- **2026-11-22** — docs(x5): informe de 17 págs y contexto consolidado del X5 nuevo, plan en todos y X4 coordinado con X5
- **2026-11-21** — docs(x5): carpeta X5/ con docs v3 y resources del X5 anterior a X5_otros
- **2026-11-21** — refactor(x5): X5 anterior a X5_otros fuera de git y X0/X1 revertidos a antes de Q5-5b
- **2026-11-21** — docs(x5-v3): cuestionamiento de X5_alt_v2 con informe LaTeX, md de respaldo y propuesta de rumbo
- **2026-11-21** — feat(q5-5b): publicador de C1, lectura en X0/X1, tope de OA y registro de validación
- **2026-11-19** — feat(q5-5a): variables de estado de Q1 como módulo x5_alt_variables.py con pruebas de causalidad
- **2026-11-19** — feat(q5-5): aprendizaje por ventanas (RLM + Gradient Ascent), compuerta y fix de KPIs de trades
- **2026-11-18** — docs(records): próximos pasos tras X4_bckt_ventanas.py (prueba corta en Windows antes de Q5-5)
- **2026-11-18** — feat(q5-3c): ventana semanal y orquestador de t* en X4_bckt_ventanas.py
- **2026-11-18** — feat(q5-3b): umbral de pérdida por tramos de lotajes_m y tope de Órdenes Abiertas (r = 0,5) en X4/X4S
- **2026-11-18** — docs(q5-3b): decisiones de riesgo por cuenta (r = 0,5 fijo, tope solo sobre Órdenes Abiertas y umbral por tramos) y plan de implementación
- **2026-11-18** — docs(q5): aprendizaje por ventanas semanales, Q5-3 cerrado y Q5-3b aplazado
- **2026-11-17** — docs(q5-3b): ítem de riesgo por cuenta (umbral por tramos de lotajes_m y tope de órdenes) pendiente de decidir
- **2026-11-15** — feat(q5-3): X4S reanudable con --reanudar (estado por bloque) y tope de búsqueda de soportes en backtesting de 15 a 6 min
- **2026-11-14** — feat(q5-3): duraciones en tiempo de cómputo (no de reloj) y resumen.json por vuelta en X4S
- **2026-11-14** — feat(q5-3): X4S con cuenta de 3000 USD, lote por posición, premio por tramo y registro por vuelta
- **2026-11-10** — feat(q5-2): serie causal de cada C1, estructura de variables y 16 vueltas Sobol
- **2026-11-05** — feat(x1): registra en eliminadas_broker_{VALOR}.jsonl las OE que el bróker elimina con la sesión cerrada ([session closed]), causa confirmada del vacío de OE de TSLA tras el gap
- **2026-11-04** — docs(q5): estructura de variables de cada C1 que admite cambios y registro para analizar las vueltas
- **2026-11-04** — docs(q5-1b): documenta que la consola de V4 se perdió y el método para reconstruir el tramo dic-2022/ene-2023 desde los archivos de datos al terminar la corrida
- **2026-11-03** — feat(x0,x4): saltos en el optimizador de soportes (M_SALTO) para cubrir zonas nuevas bajo/sobre las OA, tope de 15 min por búsqueda en X4 (9 min la fase gruesa) y `--reset` que limpia `resources_{versión}`
- **2026-11-03** — fix(x1): coloca el 20% superior del reemplazo O0/OE de menor a mayor
- **2026-11-03** — feat(x4): reporte tras cada búsqueda de soportes con total, rango de precios y desglose OK (ya OA, ya OE, por activar) vs. O0
- **2026-11-03** — feat(x4): resumen diario del backtester con rango y cantidad de OA/OE, precio y rango de 24 h, y P&L total, flotante y cerrado (24 h y acumulado)
- **2026-11-03** — docs(q5-1): registra cold start medido en Mac y corrida local de V4
- **2026-11-03** — feat(q5-1): empaquetador de la medición de X4 en un zip y comandos de reanudación sin pisar la salida
- **2026-11-03** — docs(x5-q5): cierra decisiones de Q5-1 y agrega instrucciones de medición para Windows
- **2026-11-02** — docs(x5-q5): documenta backtesting inteligente con parámetros C1/C2, cuenta de 3000 USD y decisiones pendientes de Mauricio
- **2026-11-02** — feat(x5-q4): cierra Q4 con los 7 parámetros dinámicos, config_smart.py, PDF de funciones y plan del backtesting inteligente
- **2026-11-02** — feat(x5-q4): A suma ln_razon_vol_30d con pesos 0.7/0.3 e implementa Sección factor_B
- **2026-11-02** — feat(x5-q4): implementa Sección A, cierra Q4-6d y fija los coeficientes que Q5 siempre calibra
- **2026-11-02** — feat(x5-q4): agrega ln_razon_vol_30d como tercera variable de N con pesos fijos 0.6/0.2/0.2
- **2026-11-02** — feat(transversal): market_status.py agrega pre-market por horario NY y declara el próximo cambio de estado
- **2026-10-30** — fix(x0): Ctrl+C baja el pool desde el proceso principal en vez de dejar X0 pegado con workers muertos
- **2026-10-30** — fix(transversal): market_status.py usa frescura de tick de X1 en vez de sesiones MT5 inexistentes en la API Python
- **2026-10-30** — feat(x0): afina M tras converger en el bloque y avisa reemplazos X1 sin entrantes colocables
- **2026-10-30** — feat(x1): registra en JSONL los últimos 1000 reemplazos O0/OE por activo con foto antes/después
- **2026-10-30** — feat(x1): agrega dos saltos de línea antes de los prints que parten con el activo
- **2026-10-28** — fix(x1): quita paréntesis literales del formato de activo en prints (₿ BTCUSD)
- **2026-10-23** — docs(x5-alt-v2): agrega revisión crítica independiente de la planificación y los notebooks Q1-Q4
- **2026-10-23** — docs(x5-q4): marca Q4-5 y Q4-6 como hechos y registra salidas de la Sección N
- **2026-10-23** — feat(x5-q4): cambia drawdown de N a 30d, fija w_1=0.7 y sube span del suavizado a 12
- **2026-10-23** — docs(x5-q5): define recolección aleatoria con control pareado y aclara s y puntos grises en Q4
- **2026-10-23** — feat(x5-q4): cambia la variable de drawdown de N a drawdown_7d y agrega gráficos de 365 días
- **2026-10-22** — docs(x5-q4): explica en el notebook qué es alpha del suavizado de s_t y su relación con span
- **2026-10-21** — docs(x5-q5): documenta la prueba de tres niveles de agregación (valor, tipo_valor, agregado)
- **2026-10-21** — feat(transversal): agrega market_status.py que detecta vía MT5 el estado de mercado de cada activo
- **2026-10-19** — docs(x5-q4): aclara pesos w1/w2, piso/techo del target y agrega gráfico de q_t e y*_t en la sección 4
- **2026-10-19** — fix(x1): la pausa por trailing stop deja activa la promoción O0→OE por precio

- **2026-10-18** — docs(x5-q4): agrega definición matemática de las variables explicativas en secciones 4-8 y 11
- **2026-10-18** — docs(x5-q4): incorpora LAMBDA y PERDIDA_MAX como parámetros dinámicos en scaffold y TO DOs
- **2026-10-18** — fix(x0-x1): X0 fija las OA con el soporte puro y comparte soporte_de_orden con X1
- **2026-10-17** — docs(x5-q4): extiende estándar de reporte a las secciones 0-3 y lo documenta como plantilla reutilizable
- **2026-10-17** — fix(x5_alt_export): corrige PermissionError de limpiar_exp en Windows/OneDrive
- **2026-10-17** — docs(x5_q4): rediseña Sección 4 (N) y stubs 5-8 con estándar explicativo
- **2026-10-17** — feat(x5-q4): agrega la celda de export a zip que faltaba en la Sección 10
- **2026-10-17** — feat(x5-q4): suaviza N vía EMA causal sobre el índice compuesto s_t
- **2026-10-17** — feat(x5_alt_v2): reorganiza I/O de X5_Qi con carpetas exp_Qi + zip
- **2026-10-17** — docs(x5_alt_v2): verifica bloque inicial mandatorio de VALORES en X5_Q1-Q4
- **2026-10-16** — fix(x2): día-guard ya no bloquea el cálculo de un activo nuevo en VALORES
- **2026-10-16** — feat(x5-q4): calibra N = f(drawdown, volatilidad) con sigmoide acotada
- **2026-10-16** — feat(x5-q4): celda de inspección visual del target sintético por percentil causal
- **2026-10-16** — docs(x5_alt_v2): cierra Q4-2 en todos.md y ajusta ícono MSFT
- **2026-10-16** — feat(x1): formato uniforme (ícono) (valor) en todos los prints
- **2026-10-16** — fix(x0): reparte el tiempo límite real entre fases coarse/fine en vez de duplicarlo
- **2026-10-16** — fix(x1): informacion() ya no crashea con JSON de soportes faltante
- **2026-10-16** — fix(config): ícono de MSFT más acorde al resto de ICONOS_VALOR
- **2026-10-16** — refactor(activos): centraliza ICONOS_VALOR en config.py y acorta warning de X1
- **2026-10-16** — fix(x1): JSON de soportes faltante no bloquea el loop completo
- **2026-10-16** — feat(activos): agrega MSFT al sistema vía agregar_valor.ipynb
- **2026-10-16** — feat(activos): agregar_valor.ipynb + X0/X5_Q ya no hardcodean tickers
- **2026-10-16** — feat(x0): backfill automático de historia inicial para cualquier activo
- **2026-10-16** — feat(x1): tabla alineada por activo con ícono para el reemplazo O0/OE
- **2026-10-16** — feat(x1): total de OE vigentes antes de cada reemplazo en los logs
- **2026-10-16** — fix(x5-q2): activo en título de gráficos + progreso/ETA entre gráficos
- **2026-10-15** — feat(x5-alt-v2): plan y scaffold de Fase 2 — parámetros como funciones dinámicas
- **2026-10-15** — feat(x5-alt-v2): default de los 6 activos en notebooks Q1/Q2/Q3
- **2026-10-15** — fix(x1): reemplazo de O0/OE ya no pierde OE netas por el gate de delta
- **2026-10-12** — docs(x5-alt-v2): agrega doc interactiva y PDF LaTeX de Q1/Q2/Q3
- **2026-10-12** — feat(x5-alt-v2): Q3-4/Q3-EXEC/TRANS-1 — tabla final y cierre de X5_alt_v2
- **2026-10-12** — feat(x5-alt-v2): Q3-5/Q3-6/Q3-7 — hipótesis A/factor_B, K/N_EXP/LAMBDA y vector X→Y consolidado
- **2026-10-12** — feat(x5-alt-v2): Q3-3/Q3-8/Q3-2 — alcance, vista unificada e hipótesis N=f(drawdown_activo)
- **2026-10-12** — feat(x5-alt-v2): Q3-1 — arranque de X5_Q3, carga tabla de Q1 + export de métricas de Q2
- **2026-10-12** — docs(x5-alt-v2): valida Q2-EXEC con corrida multi-activo (6 activos) en Windows
- **2026-10-10** — feat(x5-alt-v2): Q2-13/Q2-11/Q2-5 — regímenes, síntesis consolidada y export estructurado
- **2026-10-10** — feat(x5-alt-v2): Q2-10/Q2-12/Q2-14 — coseno rolling, redundancia y KPIs de DS
- **2026-10-10** — feat(x5-alt-v2): Q2-8/Q2-6/Q2-9 — retorno pasado, ceteris paribus y estabilidad histórica
- **2026-10-10** — feat(x5-alt-v2): Q2-7 — no linealidades y umbrales + export CSV
- **2026-10-10** — feat(x5-alt-v2): Q2-4 — coseno vector-precio vs. vector-variable + ranking extendido
- **2026-10-10** — feat(x5-alt-v2): Q2-3 — núcleo clásico variable↔precio (nivel+retorno) + export de métricas a CSV
- **2026-10-10** — feat(x5-alt-v2): Q2-2 — gráficos a doble eje precio+variable
- **2026-10-10** — feat(x5-alt-v2): Q2-1 — arranque de X5_Q2.ipynb, carga la tabla de X5_Q1
- **2026-10-10** — docs(x5-alt-v2): cierra gate [Q1-EXEC] — X5_Q1 verificado y movido a done.md
- **2026-10-10** — feat(x5-alt-v2): exportar outputs de X5_Q1 a zip (Windows → Mac)
- **2026-10-10** — feat(x5-alt-v2): Q1-2 — guardar tabla extendida en resources/x5_alt/{valor}_tabla_estado_v2.csv
- **2026-10-10** — feat(x5-alt-v2): Q1-9 — catálogo de documentación por variable
- **2026-10-10** — feat(x5-alt-v2): Q1-7 — variables de tendencia/régimen (ADX, bull/bear/sideways, ruptura de rango)
- **2026-10-10** — feat(x5-alt-v2): Q1-6/10 — variables de ruido y fundamentales de estado
- **2026-10-10** — feat(x5-alt-v2): Q1-8 — variables de liquidez (spread relativo, volumen normalizado)
- **2026-10-10** — feat(x5-alt-v2): Q1-3/4/5 — técnicos por ATR, drawdown y volatilidad del activo
- **2026-10-10** — feat(x5-alt-v2): X5_Q1.ipynb — tabla base por activo, parametrizado por `valores` (lista)
- **2026-10-10** — docs(tracking): reordena TO DOs de X5_alt_v2 por dependencia (el orden del documento pasa a ser el orden de ejecución)
- **2026-10-10** — docs(x5-alt-v2): pre-registra hipótesis parámetro↔variable (PRE-1)
- **2026-10-10** — docs(x5-alt-v2): sección X5_alt_v2 en todos.md (Q1/Q2/Q3 con dependencias e ítems de ejecución) + X5_P1/X5_P2 congelados en `scripts/otros_strings/`
- **2026-10-10** — fix(x1): buy limits ajustados por spread ask/bid, identidad OE/OA por soporte puro (comment `P0=`)
- **2026-10-08** — feat(x1): notificación única de mercado cerrado/reabierto + log de ejecuciones compactado
- **2026-10-08** — feat(x1): pausa de reemplazo O0/OE según cercanía P_MAX/P_SL del trailing stop
- **2026-09-30** — fix(x1): reintento de order_send restringido solo a retcode 10006
- **2026-09-29** — feat(x0): barra de progreso del bloque (T_UPDATE_O0) en el monitor en vivo
- **2026-09-29** — fix(x1): reintentos ante retcodes transitorios de order_send
- **2026-09-29** — fix(x1): reemplazo de OE espera confirmación real antes de eliminar
- **2026-09-28** — fix(x1): gate de mercado prueba todas las entrantes, no solo la más cercana
- **2026-09-28** — fix(x0): reintento en guardado de conjunto_N ante lock de OneDrive
- **2026-09-28** — fix(x1): reemplazo pospuesto solo notifica en transición, no por retcode
- **2026-09-28** — fix(x1): no eliminar OE si el mercado no acepta colocar nuevas
- **2026-09-28** — fix(x1): propaga sl_activo_global dentro del mismo ciclo
- **2026-09-25** — fix(x0): T_UPDATE_CICLO_X0 múltiplo exacto de T_UPDATE_O0
- **2026-09-25** — fix(x1): print informativo en vez de error en lock transitorio de OneDrive
- **2026-09-25** — fix(x0): reset accidental de conjunto_N con OA activas
- **2026-09-25** — fix(x1): reconecta MT5 también cuando falla positions_get por activo
- **2026-09-25** — fix(x1): distancia_ok O0→OE invariante al lotaje configurado
- **2026-09-25** — feat(x0): reemplaza delta adaptativo por ciclos temporales (T_UPDATE_O0/T_UPDATE_CICLO_X0)
- **2026-09-23** — fix(x1): reconexión ante caída de MT5
- **2026-09-23** — fix(x0): visibilidad de cola en monitor rich.Live
- **2026-09-22** — feat(x0): monitor en vivo con rich.Live
- **2026-09-22** — fix(x1): OE no reabre soporte con OA activa
- **2026-09-22** — fix(x1): Falta_USD sin escalar por lotaje
- **2026-09-22** — fix(x1): TradeOrder.volume_initial en vez de .volume
- **2026-09-21** — feat(x0): ciclos independientes por activo
- **2026-09-21** — feat(x1): lotaje en prints de activos
- **2026-09-21** — feat(x1): reemplazo de OE en 3 pasos + poda por saturación
- **2026-09-21** — fix(x0): monitor de progreso a línea única con \r
- **2026-09-21** — fix(x1): escalar A/B/PERDIDA_MAX por lotaje real de cada orden
- **2026-09-18** — config: PERDIDA_MAX 200 y LOTAJES_M 2 para todos los activos
- **2026-09-18** — config: n_sizes/n_sizes_ejecucion a 180 para todos los activos
- **2026-09-18** — docs: definición exacta de parámetros configurables (A, B, PERDIDA_MAX, LOTAJES_M, LAMBDA, K, N_EXP, N)
- **2026-09-18** — fix(x0): wrap de líneas en monitor por ancho de terminal
- **2026-09-18** — feat(x5-alt): sección ceteris paribus histórico en X5_P2 (sin ejecutar)
- **2026-09-17** — fix(x0): monitor ANSI robusto en Windows
- **2026-09-17** — fix(x0): monitor ANSI en Windows
- **2026-09-17** — fix(x5-alt): KeyError 'date' en X5_P1 (schema x2_history)
- **2026-09-17** — feat(x5-alt): sección variable vs. precio en X5_P2 (sin ejecutar)
- **2026-09-17** — feat: script limpieza de estructura obsoleta
- **2026-09-13** — feat(x5-alt): X5_P2 notebook oficial + carga tabla maestra
- **2026-09-13** — docs(x5-alt): prioridad máxima notebook X5_P2
- **2026-09-13** — docs(x5-alt): incorporar spec X5_P2.ipynb y reemplazar TODOs
- **2026-09-12** — refactor: mover a Otros/ lo fuera de foco (X5 original, docs legado)
- **2026-09-12** — feat(x5-alt): X5_P2 script — carga tabla maestra de X5_P1
- **2026-09-12** — feat(x5-alt): X5_P1 notebook — tabla maestra H1 (precio+X3+X2)
- **2026-09-12** — docs(x5): plan X5_alt + traspaso de TODOs
- **2026-09-06** — docs: documentacion.html — control de nivel de entendimiento + comentario por subsección
- **2026-09-06** — docs: X4_X5.html — doc interactiva de X4 y X5 con niveles, glosario y algoritmos en Python
- **2026-09-06** — feat: skill /documentar — genera/actualiza docs/plans/documentacion.html por secciones
- **2026-09-05** — fix(x0): cache bt de soportes con escritura atómica (crash en X5 --recolectar)
- **2026-09-05** — feat(x0): tope MAX_CAMBIOS=50000 en nuevo_optimizador_2 — corta y toma la mejor solución si no converge
- **2026-09-05** — fix(x1): liberar_orden_lejana no toca OE de mercado cerrado
- **2026-09-05** — feat(x5): head retorno_acumulado_dia — optimiza retorno acumulado en el tiempo, no promedio por trade
- **2026-08-31** — feat(x5): notebook de análisis exploratorio ceteris paribus del store
- **2026-08-31** — feat(x5): features de precio px_ret/px_accel para entrenamiento
- **2026-08-31** — fix(x0): UTC-aware en backfill + detección automática de vacíos BTC/ETH
- **2026-08-31** — fix(x0): retry + last_error en backfill_historico ante cache MT5 vacío
- **2026-08-31** — fix(x0): retry+atomic en descargar_datos + backfill histórico MT5
- **2026-08-31** — fix(x0): rango de precio degenerado en obtener_df_extremos
- **2026-08-31** — fix(x4,x5): store OC desalineado + target retorno en USD
- **2026-08-31** — fix(x5): `_cargar_store` tolera BOM (`encoding='utf-8-sig'`, evita 0 OC si el store se migró/guardó con Excel) + los 3 prompts de `--recolectar` (todos/uno, cuál activo, reiniciar) detectan modo no interactivo con `try/except EOFError` en vez de `sys.stdin.isatty()`, poco confiable en la terminal integrada de VS Code
- **2026-08-31** — fix(x4,x5): revertido decimal a `.` en `{activo}_store*.csv` (se mantiene solo `;` como separador de campo, sin coma decimal)
- **2026-08-31** — fix(x4,x5): `{activo}_store*.csv` usa `;` como separador de campo — escritura en X4 (`_append_x5_store`), lectura en X5 (`_cargar_store`); acotado exclusivamente al store, no toca Data/Data_minuto/resources/x3
- **2026-08-29** — fix(x0,x1): loop principal solo se detiene manualmente (KeyboardInterrupt) + traceback completo en `resources/{x0,x1}/logs/errores.log` en cada error capturado (antes solo `str(e)`); en X1 el try/except ahora envuelve el ciclo completo, no solo el loop por activo
- **2026-08-29** — fix(x1): mensaje de resumen de trailing stop incluye el precio nuevo del SL ("Cambio de SL de {n} operaciones del valor {valor} al precio {sl_nuevo}")
- **2026-08-29** — fix(x1): retry lectura JSON soportes 12x/5s (`leer_lista_N` ante `PermissionError`, antes 10x/2s)
- **2026-08-29** — fix(x1): sección B de `informacion()` — `Falta_sube_USD` ahora siempre positivo y ordenado ascendente (columna explícita `Precio_activacion_OE_OA = Precio_OE + a/L`, filtra soportes bloqueados que ya cumplían `distancia_ok`)
- **2026-08-29** — fix(x0): json_act y las 3 validaciones de tamaño de conjunto_N usan `raise` en vez de `sys.exit()` (SystemExit escapaba de `except Exception` en `buscar_soportes` y mataba el script completo sin rastro); json_act reintenta hasta 3 veces ante OSError transitorio en la lectura (candado de OneDrive)
- **2026-08-29** — fix(x0): reinicio en ciclo si no converge en 10k iter: `nuevo_optimizador_2` (usada también por X4) ya no retorna con `convergio=False` al agotar `MAX_ITERS` — abre un nuevo ciclo tomando la mejor solución hallada como warm start, sin tope de ciclos
- **2026-08-26** — fix: X0 — OSError Errno 22 en logs de convergencia y cache bt (sync de OneDrive/acceso concurrente): log de convergencia pasa a JSONL append-only (elimina la lectura del historial completo); cache de warm start (`*_bt.json`) agrega retry con backoff en la lectura
- **2026-08-26** — fix: X0 — diagnóstico en las 4 guardas `sys.exit()` por tamaño de `conjunto_N` (crash silencioso tras ~10-15 ciclos: `SystemExit` en un worker de `ProcessPoolExecutor` escapa de todo `except Exception` y mata el proceso sin traceback); vuelca contexto a `resources/x0/logs/diag_conjunto_N/`
- **2026-08-26** — fix: X1 — sección B de `informacion()` mostraba los soportes pendientes más lejanos al precio en vez de los más cercanos (ordena por valor absoluto de `Falta_sube_USD`)
- **2026-08-26** — fix: X1 — colapsa prints de cambio de SL en 1 línea por activo ("Cambio SL de {n} operaciones del valor {valor}") en vez de 1 línea por orden
- **2026-08-16** — fix: X1 — throttle de prints de retcode MT5 no identificado (evita spam si el bróker deshabilita autotrading, ej. retcode 10026, o cualquier otro error que se repita cada ciclo)
- **2026-08-16** — feat: X1 — `informacion()` reporta por activo A) cuánto debe bajar P0 para ejecutar la OE más cercana (OE→OA) y B) cuánto debe subir P0 para declarar el soporte no declarado más cercano (→OE), usando estado real de MT5 (`positions_get`/`orders_get`) en vez de la clasificación teórica por distancia sobre `lista_N`
- **2026-08-16** — fix: X1 — aviso al arrancar si falta el JSON de soportes para el N configurado de algún activo (antes el desfase quedaba silencioso, saltando el activo cada ciclo)
- **2026-08-16** — fix: X1 — colapsa prints de buy limits bloqueados a 1 línea por activo (antes 1 línea por soporte bloqueado)
- **2026-08-16** — fix: X5/X4 — OSError Errno 22 al recontar trades en el print periódico de `--recolectar` (relectura de trades.json sin protección); reemplazado por contador en memoria
- **2026-08-16** — fix: X5/X4 — OSError Errno 22 en trades.json/events.json por lock de OneDrive (_flush_json_list ahora escribe atómico y reintenta lectura)
- **2026-08-16** — fix: X1 — trailing_stop se salta si el mercado está cerrado (evita spam de retcode 10018) + prints de retcode indican el activo
- **2026-08-16** — fix: X1 — notación unificada [OE > OA] / [OA > OC]: detecta y notifica la ejecución de buy limits (OE→OA) y agrega ganancia real al print de cierre (OA→OC)
- **2026-08-16** — fix: X1 — positions_get/orders_get=None (glitch de conexión MT5) ya no se confunde con 0 posiciones reales, evitando falsos [A→C]
- **2026-08-04** — fix: X1 — bloqueo temporal de buy limits lejanos ante retcode MT5 10040 (límite de órdenes de la cuenta), libera espacio priorizando soportes cercanos entre todos los activos
- **2026-08-04** — fix: X1/X0 — json_act guarda de forma atómica (evita leer JSON truncado por escritura concurrente) + retry ante JSONDecodeError en X1
- **2026-08-04** — fix: X5 --recolectar retoma el checkpoint si una pasada quedó interrumpida (antes reiniciaba a fecha_inicio siempre, ignorando la opción "no reiniciar") + persistir stop_out en checkpoint
- **2026-08-02** — fix: config_x5_default.py se carga directo (sin copia a resources/x5/) + backoff exponencial en borrado de checkpoints ante lock de OneDrive
- **2026-08-02** — fix: X5 no abre el visor de imágenes en modo oficial (evita locks de archivo que rompían el borrado de checkpoints)
- **2026-08-02** — fix: X5 reintento con backoff en borrado de checkpoints ante lock transitorio de OneDrive (WinError 5)
- **2026-08-02** — fix: X5 lotaje mínimo fijo (LOTAJES_M=1), fixes intra-vela (store bias), print A→C y reinicio simétrico demo/oficial
- **2026-08-02** — feat: X5 muestra rango OA/OE en "Soportes recalculados" + define estado O0*
- **2026-08-02** — feat: X5 recolectar oficial 1 activo (guiado, sin pausas)
- **2026-08-01** — fix: recálculo X5 no disparaba en acciones (hora_recalculo)
- **2026-08-01** — fix: X5 cold start + prints demo trazables a config_x5.py
- **2026-08-01** — fix: X5 demo — aísla Performance del namespace demo
- **2026-08-01** — fix: B como fracción de A en sampling aleatorio de X5
- **2026-08-01** — feat: X5 demo — prints por cada cambio de soportes y ciclo OE→OA→OC
- **2026-08-01** — feat: X5 demo — pregunta reinicio 0/1 y borra todos los checkpoints
- **2026-08-01** — fix: X1 indica activo en cierre externo
- **2026-08-01** — feat: warm start por combo (valor, N, t*) en X0 y X5 + gráfico de cada búsqueda de soportes y rango `t0 → tf` visible en el modo demo
- **2026-07-24** — feat: X5 `--recolectar --demo` — recorrido guiado paso a paso de 1 activo (lo pregunta al inicio; IDs D01-D09 con pausa en la 1a aparición + banner "se repetirá hasta la convergencia"; store/modelo demo aislado `_demo`; reanudable por activo vía estado persistente) + módulo compartido `scripts/x5_demo.py`; X4 emite D01-D07 desde el backtest
- **2026-07-23** — config X1 por activo + N=250: A/B/PERDIDA_MAX pasan a dict por activo (formato X5), n_sizes/n_sizes_ejecucion → 250; X1 y X5._params_baseline indexan por activo; TIPO_EJECUCION queda "est"
- **2026-07-23** — chore: alinea guardar/update-push a master + registro sesión (diagnóstico gráfico GitHub, replicación dev→master)
- **2026-07-23** — feat: X5 --recolectar regenera params cada N días (default 5) dentro del backtest — EXPLORE aleatorio / EXPLOIT inferencia as-of-t, acoplado a recálculo cold-start de soportes; mantiene EXPLORATION_RATE
- **2026-07-23** — fix: X5 --recolectar recalcula soportes con los params del ciclo (cold start, sin cache heredado) + store CSV robusto a interrupción (on_bad_lines skip + cierre de línea)
- **2026-07-22** — fix: X5/X4 crean config_x5.py por defecto desde plantilla versionada (scripts/config_x5_default.py) si falta en clone fresco
- **2026-07-20** — fix: X1/X4 recupera cobertura cercana al precio al reemplazar buy limits (umbral promedio)
- **2026-07-20** — fix: X1 coloca nuevos buy limits de mayor a menor (soporte más alto primero)
- **2026-07-20** — fix: X5 --recolectar desacople de versiones X4 (usa config_x5 con 6 activos, corrige KeyError GOOGL/TSLA/NVDA/AMZN)
- **2026-07-18** — chore: X1 elimina prints ruidosos por ciclo (resumen revisión SL y mercado cerrado) tras mejora de frecuencia
- **2026-07-18** — feat: X1 pausa gestión de buy limits con SL activo (foco trailing) + fix: mercado_abierto detecta sesión cerrada por frescura de tick + print revisión SL 1 línea/valor
- **2026-07-18** — fix: X1 print de diagnóstico en trailing stop (revisión cambio SL con timestamp) + fix TS syntax error en config
- **2026-07-18** — fix: consola UTF-8 en Windows para prints con glifos → ═ ✔ (config reconfigura stdout + encoding en subprocess X4/X5)
- **2026-07-18** — fix: X4/X5 leen x2_history como lista (corrige AttributeError en --recolectar) + tuning config n_sizes/A/B
- **2026-07-18** — feat: X5 pipeline de targets, recolección paralela por activo, CLI 3 modos + docs/PDF extendido
- **2026-07-17** — feat: X4 --x5 captura X3/X2 y escritura al store
- **2026-07-17** — fix: skill /record usa cat >> en vez de Edit para append
- **2026-07-17** — feat: X4 --x5 modo explore/exploit + [MES_BT] markers
- **2026-07-17** — docs: cerrar X5 --recolectar en tracking + fix skill /todos
- **2026-07-17** — feat: X5 --recolectar orquestador del pipeline
- **2026-07-17** — docs: record sesión 89 (cierre)
- **2026-07-17** — feat: X5 config_x5.py + estructura resources/x5/
- **2026-07-17** — docs: plan pipeline X5→X4 recolección de datos (5 todos)
- **2026-07-16** — docs: métricas ML en x5_plan (fórmulas + schema + señales de alerta)
- **2026-07-16** — feat: X5 métricas ML (MAE, MSE, MAPE, R2) train/test por activo
- **2026-07-16** — fix: X1 SL actualizado muestra activo
- **2026-07-16** — fix: X1 race condition SL + columna Falta_USD en Por declarar
- **2026-07-15** — docs: registrar sesión 82 + done.md X1
- **2026-07-15** — fix: dic_seguimiento almacena tickets en vez de objetos MT5
- **2026-07-15** — fix: X1 no elimina OE cuando mercado está cerrado
- **2026-07-07** — feat: implementar X5_macro_brain.py — surrogate model completo
- **2026-07-07** — docs: schema active_parameters.json en x5_plan + records sesión 78
- **2026-07-07** — docs: transformer explainer + PERDIDA_MAX como param aprendido en X5
- **2026-07-07** — docs: arquitectura dinámica NN en x5_plan y x5_plan_redes_neuronales
- **2026-07-07** — docs: alinear x5_plan + redes_neuronales, features temporales, x5_macrobrain
- **2026-07-06** — docs: ciclo por vela en X5 — aprendizaje continuo y modo --vela
- **2026-06-30** — docs: x5 plan redes neuronales + mejoras explicación
- **2026-06-27** — docs: sugerencias arquitectura y gaps en x5_plan
- **2026-06-26** — feat: stop-out en X4 + equity en prints de checkpoint
- **2026-06-25** — refactor: eliminar PRUEBA_TRAILING_STOP de X1 y config
- **2026-06-25** — refactor: agrupar prints de órdenes en X1
- **2026-06-25** — fix: corregir regex en X4B_crear_version_backtesting
- **2026-06-24** — docs: simplificar guia_git_v2 con git add -A
- **2026-06-24** — docs: guia_git_v2 + fix tracking resources + update CLAUDE.md
- **2026-06-24** — fix: suprimir stdout en workers para proteger monitor ANSI
- **2026-06-22** — X4: implementar X4_backtester.py + migrar paths prod
- **2026-06-20** — docs: agregar ítems X4B y X4.py al TO DO
- **2026-06-20** — docs: actualizar plan X4 con comentarios de sesión
- **2026-06-19** — docs: paso_a_paso_git + guia_git simplificada para Windows
- **2026-06-19** — refactor: reestructurar directorios del proyecto
- **2026-06-18** — X3: implementar X3_technical_features.py
- **2026-06-18** — X1: robustez — try/except por activo + fixes sys.exit
- **2026-06-18** — config: APALANCAMIENTO por activo + métricas de cuenta en x4_plan
- **2026-06-15** — X0: fijar OA en bt + guard en optimizador
- **2026-06-14** — X0: descargar Data_minuto/ con velas M1 en Etapa 1
- **2026-06-14** — X0: pintar OA en negro en plot Soportes + leyenda
- **2026-06-14** — X0: fix dist_max batch + sort/dedup CSVs
- **2026-06-14** — X0+X2: llamar X2 en cada ciclo + historial por periodos
- **2026-06-14** — X0: mostrar LAMBDA y FO warm start antes del optimizador
- **2026-06-14** — gitignore: actualizar rutas (Data/, Data_minuto/, limpiar conjuntosN old)
- **2026-06-14** — X0: revert optimizador a base + S6 + reiniciar_x0 + plots en docs/X0
- **2026-06-14** — X4: plan de implementación en docs/x4_plan.md
- **2026-06-14** — X0: FO inicial en monitor + cambios_netos vs warm start
- **2026-06-13** — Prioridad_0: tiempo ejecución scripts + `[listo Xs]` en monitor
- **2026-06-12** — X2: score_tendencia + historial con campo `raw` + validadores
- **2026-06-12** — X2: implementar X2_fundamentals.py (yfinance + CoinGecko + Fear & Greed)
- **2026-06-12** — docs: guía git Mac→Windows (`docs/guia_git.md`)
- **2026-06-12** — X0: separar rutas prod vs bt (`conjuntos_N/prod/` y `conjuntos_N/bt/`)
- **2026-06-11** — S1: evaluación incremental de la FO (33.5x speedup en hot path)
- **2026-06-11** — S6: vectorización del loop de candidatos M con numpy broadcasting
- **2026-06-11** — S2: inicialización inteligente del conjunto N por cuantiles de precio
- **2026-06-11** — S4: priorización de soportes por historial de mejoras (EMA)
- **2026-06-11** — N_MAX_MODELS + flag `--loop` en X0 + logs de convergencia por combo
- **2026-06-10** — Fix crítico en condición de mejora + monitor de progreso en vivo
- **2026-06-09** — Cache de backtesting (`_bt_warm_start` / `_bt_guardar`) + sin sufijo `_beta`
- **2026-06-08** — Diseño simulación intra-vela para X4 + visión X0→X6 en docs/vision.md
- **2026-06-08** — DELTA_INICIAL adaptativo entre corridas + órdenes activas fijas en optimizador
- **2026-06-07** — Factores `v` (volumen) y `f` (fuerza del rechazo) en scoring de soportes
- **2026-06-07** — Renombrar Transversal.py → config.py + centralizar todos los parámetros
- **2026-06-07** — Migrar conjuntosN2 de pickle a JSON
- **2026-06-07** — Vectorizar calcular_distancias (~19x) + asignar_soporte (~45-178x)
- **2026-06-06** — Paralelizar búsqueda de soportes por (valor, N) con ProcessPoolExecutor
