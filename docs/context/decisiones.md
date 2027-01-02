# Decisiones técnicas — Alginvesting

## 2026-06-03 — Migración de notebooks a .py

**Decisión:** migrar X0 y X1 de `.ipynb` a `.py`.
**Razón:** facilita control de versiones, ejecución en Windows sin Jupyter, y mantiene el código más limpio para refactors con Claude Code.
**Descartado:** mantener notebooks para todo — dificulta el diff en git y el flujo Mac→Windows.
**Excepción:** módulos nuevos con componente visual importante pueden iniciar como `.ipynb` durante exploración.

## 2026-06-03 — Alginvesting_base como solo lectura

**Decisión:** `Alginvesting_base/` se agrega al `.gitignore` del nuevo proyecto y se trata como referencia histórica inmutable.
**Razón:** es el repo clonado desde Windows (versión anterior). Mezclar código nuevo con ese directorio genera confusión.

## 2026-06-03 — Migración X0: eliminación de versiones obsoletas del optimizador

**Decisión:** en `X0_data_supports.py` se conservó solo `nuevo_optimizador_2`. Se eliminaron `buscar_soportes_optimos` v1–v5, `nuevo_optimizador_0/1`, `obtener_df_extremos` V1, y funciones de OC/SL (pertenecen a X1).
**Razón:** el notebook acumuló versiones históricas del algoritmo. Solo V2 del optimizador se llamaba en la ejecución real.
**Parámetro `prueba260417`:** era un flag siempre `True` → se eliminó y se dejó solo el branch activo (ajuste cuadrático + fallback idxmax).

## 2026-06-03 — Data/ y conjuntosN2/ fuera de git (revertida 2026-06-07, ver más abajo)

**Decisión:** los archivos generados (CSVs de precios y pickles de soportes) no se trackean en git.
**Razón:** son artefactos de ejecución, se regeneran corriendo X0 en Windows. Incluirlos en git es ruido y pesa.

## 2026-06-07 — Vectorización de `calcular_distancias` por bloques

**Decisión:** reemplazar el doble loop Python (`for i / for j` con `.loc` escalar) por `_vecino_mas_cercano`, que vectoriza con numpy procesando la serie en bloques de filas (`BLOQUE_DISTANCIAS = 2000`).
**Razón:** con `FECHA_INICIAL='2024-01-01'` las series superan 20k velas (BTCUSD ≈ 21k). El loop puro tardaba ~34s por (valor, N); vectorizado toma ~1.8s — mismos resultados byte a byte.
**Descartado:** construir la matriz booleana (n × n) completa de una sola vez — para n≈21k son ~450M elementos, demasiada memoria considerando que corre en paralelo (`ProcessPoolExecutor`) para ~48 pares (valor, N). El procesamiento por bloques acota la memoria a `block_size × n` por iteración.

## 2026-06-07 — Vectorización de `asignar_soporte` con búsqueda binaria

**Decisión:** reemplazar `df['Low'].apply(lambda x: min(soportes, key=...))` por `np.searchsorted` sobre el array ordenado de soportes, comparando solo contra el vecino izquierdo y derecho.
**Razón:** `calcular_FO` (que llama `asignar_soporte`) se invoca miles de veces por iteración del optimizador (hasta N×M ≈ 13.000 con N=130, M=100). El `apply` original es O(n×N) — con n≈40k velas y N=130 son ~5M comparaciones en Python puro por llamada. La búsqueda binaria baja esto a O(n log N), vectorizado en numpy: ~45-178x más rápido (0.26s → 0.0014s por llamada en BTCUSD), mismos resultados byte a byte verificados contra datos reales.
**Nota sobre empates:** en un empate exacto de distancias, el original depende del orden de iteración del `set` de Python (arbitrario, basado en hash) mientras la versión nueva elige el soporte menor. En la práctica esto no ocurre: `conjunto_N` se construye solo con floats continuos (`np.random.uniform`, `np.linspace`, `np.polyfit`) y `ordenes_activas=[]` en el único call site — la probabilidad de un empate exacto en float64 es ≈0.

## 2026-06-07 — Documentación del efecto de cada parámetro del algoritmo en CLAUDE.md

**Decisión:** agregar la sección "Parámetros del algoritmo — efecto de cada uno" (N, K, N_EXP, M, LAMBDA, DELTA_INICIAL) directamente en `CLAUDE.md`, no en un doc aparte de `docs/`.
**Razón:** es contenido de referencia que se necesita consultar en cada sesión de trabajo sobre el algoritmo (tuning, debugging de resultados) — `CLAUDE.md` se carga siempre, un doc en `docs/` requeriría abrirlo a mano.
**Nota:** la descripción de cada parámetro es matemática/direccional (qué pasa al subir o bajar el valor); las decisiones de "cuál es el valor correcto" siguen siendo criterio del usuario, no se proponen valores nuevos.

## 2026-06-07 — Data/ vuelve a trackearse en git (revierte la decisión del 2026-06-03)

**Decisión:** sacar `Data/` del `.gitignore` y trackear los CSVs de precios en git.
**Razón:** `descargar_datos` solo trae las últimas 1000 velas H1 de MT5 (~41 días) y hace merge + `drop_duplicates` con el CSV existente. Si el CSV no existe (ej. checkout nuevo en Windows sin `Data/`), se pierde toda la historia previa a esa ventana — en este caso, ~2 años desde `FECHA_INICIAL=2024-01-01`. Versionar `Data/` en git asegura que esa historia viaje con el repo y no dependa de copiar carpetas a mano entre máquinas.
**Costo aceptado:** ~14MB iniciales (10 activos) que crecerán con cada actualización — el repo va a pesar más con el tiempo.

## 2026-06-07 — `conjuntosN2/` migra de pickle a JSON

**Decisión:** reemplazar `pickle_act` por `json_act` en `X0_data_supports.py` y `X1_trading.py`. Los archivos pasan de `{valor}_{N}_beta.pkl` / `{valor}_{N}.pkl` a `.json`.
**Razón:** `conjunto_N` es solo un `set` de ~50-130 floats (niveles de precio) — formato binario no aporta nada aquí. JSON permite abrir el archivo y revisar los soportes a simple vista, útil para validar resultados de X0 sin cargar Python. La conversión es trivial: `sorted(set)` al guardar, `set(list)` al cargar donde se necesita como set (X0); X1 ya consumía la lista directamente.
**Descartado:** Parquet — formato columnar pensado para datasets tabulares grandes, sobredimensionado para una lista de ~100 floats.
**Nota:** se quitó `*.pkl` de `.gitignore` (quedaba redundante; `conjuntosN2/` ya está ignorado como carpeta y pickle deja de usarse en el proyecto).

## 2026-06-07 — `transversal.py` se renombra a `config.py` y centraliza todos los parámetros

**Decisión:** renombrar `Transversal.py` → `config.py` y mover ahí los parámetros que estaban hardcodeados directamente en `X0_data_supports.py` (rutas, `VALORES`, `FECHA_INICIAL`, `K`, `N_EXP`, `BLOQUE_DISTANCIAS`, `M`, `LAMBDA`, `MAX_ITERS`, `DELTA_INICIAL`, flags `GRAFICAR_*`) y en `X1_trading.py` (rutas, `VALORES`, `A`, `B`, `TS`, `PERDIDA_MAX`, `PRUEBA_TRAILING_STOP`, `LOTAJES`, `UNITS`).
**Razón:** la sesión anterior (ver `docs/records.md`, SECCIÓN 3) había quedado en limitar `config.py` solo a parámetros de X0, pero al retomar el TO DO Mauricio prefirió consolidar todo en un único archivo — más simple y consistente con la convención ya declarada en `CLAUDE.md` ("parámetros clave centralizados").
**Cambios:** `BASE_DIR`/`CARPETA_DATA`/`CARPETA_N2` ahora se calculan solo en `config.py` (X0 y X1 los importan ya resueltos); se quitó el import `from pathlib import Path` de `X1_trading.py` por quedar sin uso. `VALORES` tenía orden distinto entre X0 (`..., TSLA, GOOGL, ...`) y X1 (`..., GOOGL, TSLA, ...`) — se unificó al orden de X0 (el orden no afecta el resultado, solo la secuencia de iteración).
**Nota:** `DELTA_INICIAL` se trasladó tal cual mantenía el código previo, pero sigue sin conectarse a `nuevo_optimizador_2` (la función usa su propio default `delta_inicial=1e-4`, que coincide en valor) — comportamiento preexistente, no se modificó como parte de este cambio.

## 2026-06-07 — Criterio para mergear `dev` → `master` (primera versión estable)

**Decisión:** el merge se hace recién después de validar `dev` corriendo en Windows (X0 + X1 contra MT5 real, sin errores, durante un período de prueba) — no por alcanzar un ítem puntual del TO DO ni por el estado actual del código. La estrategia será un merge commit normal (`git merge dev`), preservando el historial completo de los 8 commits de `dev`.
**Razón:** `dev` reemplazó casi toda la estructura de `master` (migración de notebooks a `.py`, paralelización, vectorización, JSON) — el código se desarrolla en Mac pero corre en Windows con MT5, que no está disponible en Mac. La validación funcional real solo puede hacerse ahí, así que es la condición de entrada más confiable para llamar a esta versión "estable".
**Descartado:** mergear ahora ("ya está lista") o condicionar el merge a resolver otro ítem del TO DO primero (ej. revisión de FO, backtesting) — ninguno de los dos prueba que el pipeline funciona end-to-end en el entorno real de ejecución. Tampoco hacer squash de los commits de `dev`: se prefiere conservar el historial detallado de la migración.

## 2026-06-08 — Simulación intra-vela para X4: diseño y descarte de X1.5 como módulo separado

**Decisión:** la lógica de simulación intra-vela (antes llamada X2_Intravela / X1.5_intravela) no se implementa como script independiente, sino como subrutina embebida en X4_backtester.py.
**Razón:** el único caso de uso es el backtesting — no tiene sentido separarlo. El archivo X2_Intravela original no se reutiliza; solo se rescata la idea de datos por minuto.

**Nuevo directorio:** `Data_minuto/` — CSVs OHLCV M1 por activo, descargados desde MT5 e incrementados igual que `Data/`. Fuera de git (regenerables desde MT5).

**Trigger — cuándo simular intra-vela (en orden de evaluación):**
1. `hay_soporte_en_rango = Low <= max(soportes_activos)` — si el precio no bajó hasta ningún soporte, no abre ninguna orden → sin edge case.
2. `puede_activar_ts = (High - Low) > A / (LOTAJES[valor] * UNITS[valor])` — rango mínimo para que el trailing stop se active dentro de la vela.
3. `puede_activar_perdida_max = (High - Low) > PERDIDA_MAX / (LOTAJES[valor] * UNITS[valor])` — rango mínimo para que la pérdida máxima se active dentro de la vela.
→ Se simula intra-vela si `hay_soporte_en_rango and (puede_activar_ts or puede_activar_perdida_max)`.

**Método de escalado:** tomar 60 registros M1 consecutivos aleatorios de `Data_minuto/` (aunque existan datos reales para esa hora, siempre se toman aleatorios) y aplicar escalado lineal para que el OHLC resultante calce con el de la vela horaria.
**Descartado:** usar los datos M1 reales de esa hora específica — implica alinear timestamps M1 con H1, mayor complejidad, y no aporta validez estadística sobre una muestra aleatoria dado el propósito (simular la forma del movimiento, no reproducirlo exactamente).

## 2026-06-26 — X5 y X6 fusionados en X5_macro_brain.py

**Decisión:** eliminar `X5_model_training.py` y `X6_macro_brain.py` como módulos separados. El módulo unificado se llama `X5_macro_brain.py`.
**Razón:** X5 predecía resultados de trades; X6 usaría esas predicciones para ajustar params de config. Colapsar ambos evita una capa intermedia sin beneficio claro: el modelo puede aprender directamente (X2, X3, config_params, contexto) → retorno esperado, y luego optimizar sobre config_params en inferencia.

**Diseño de X5 — surrogate + optimización:**
- El modelo aprende a predecir retorno dado `(X2, X3, config_params, órdenes abiertas del activo)`.
- En inferencia: se fija el contexto actual (X2+X3) y se buscan los `config_params` que maximizan el retorno predicho (gradient descent o búsqueda discreta).
- **Datos de entrenamiento**: una fila por trade cerrado (OC). Snapshot de features capturado en tres momentos: OE (buy limit colocada), OA (orden abierta/activada), OC (orden cerrada). Y = rentabilidad de la operación + P&L abierto del activo + P&L cerrado del activo en el momento OC.
- **Parámetros que X5 controla**: `n_sizes_ejecucion[v]`, `K`, `N_EXP`, `LAMBDA`, `A`, `B`, `LOTAJES_M[v]` (entero ≥ 1).

**Cambio de config asociado:** `LOTAJES` pasa a ser derivado: `LOTAJES[v] = LOTAJES_M[v] * MIN_LOTAJES[v]`. `MIN_LOTAJES` = mínimos fijos del broker. `LOTAJES_M` = multiplicador por activo que X5 ajusta.

**Descartado:** mantener dos módulos separados (predictor + ajustador) — capa extra sin beneficio si el modelo aprende directamente la relación. También descartado por ahora: RL con X4 como simulador — más potente pero requiere X4 maduro y un simulador fiel; queda como evolución natural si el surrogate no generaliza bien.

## 2026-06-30 — El store de X5 lo generan backtesters dedicados, no X1 live

**Decisión:** X1 con `TIPO_EJECUCION = "est"` no produce ningún output hacia X5. Los datos de entrenamiento de X5 los generan **X5 backtesters dedicados** — uno por activo, independientes entre sí — que simulan la lógica de X1 sobre el historial H1 con el loop explore/exploit y capturan los snapshots OE+OA+OC en `resources/x5/{ACTIVO}_store.csv`.
**Razón:** separar el live trading del proceso de generación de datos permite controlar la exploración (params aleatorios vs. óptimos) sin afectar la operativa real. X1 live con params estáticos genera datos sesgados hacia una sola combinación de parámetros — inútil para entrenar un surrogate model que necesita variedad de `(contexto, params, resultado)`.
**Descartado:** capturar trades en X1 live y usarlos como training data — introduce sesgo de selección severo (todos los trades con los mismos params estáticos) y acopla el ciclo de vida del modelo al de la operativa real.

## 2026-06-30 — `TIPO_EJECUCION` como switch entre parámetros estáticos y dinámicos (X5)

**Decisión:** agregar `TIPO_EJECUCION = "est"` a `config.py` y a cada `config_V*.py` de backtesting. Valor `"est"` = X1/X0/X4 usan parámetros de `config.py`; valor `"din"` = leen `config/active_parameters.json` generado por X5. Con `"din"`, si `model_status[activo] == "untrained"` para un activo concreto, ese activo cae back a `config.py` automáticamente — la transición es independiente por activo dentro de una misma corrida.
**Razón:** X5 se construye en dos fases. Fase 1: X1 sigue con parámetros estáticos mientras X5 acumula datos y se entrena. Fase 2: se activa `"din"` manualmente cuando X5 esté entrenado y validado. El parámetro hace ese switch explícito y reversible sin tocar código.
**Descartado:** activar dinámico por activo de forma automática al cruzar el umbral de trades — opaco y difícil de auditar. El cambio manual de `"est"` → `"din"` deja trazabilidad clara de cuándo se activó el modo dinámico.

## 2026-06-07 — `DELTA_INICIAL` adaptativo entre corridas, presionado vía `LAMBDA_DELTA`

**Decisión:** conectar `DELTA_INICIAL` (hasta ahora sin uso real — ver nota en la decisión "renombra a config.py") a `nuevo_optimizador_2`, y hacerlo adaptativo *entre* corridas sucesivas de cada combo (valor, N): si existe un estado previo en `{valor}_{N}_delta.json`, se usa `delta_actual = LAMBDA_DELTA * delta_previo` (con `LAMBDA_DELTA = 0.9`); si no existe (primera corrida, cold start), se usa `DELTA_INICIAL` de `config.py` como semilla sin presionar. El valor usado en cada corrida se persiste al converger en un archivo de estado separado por combo (`{valor}_{N}_delta.json`, formato `{"delta_inicial": valor}` vía `json.dump`/`json.load` directo — no `json_act`, que asume listas/sets de soportes y aplica `sorted()`).
**Razón:** cuando un combo (valor, N) ya tiene un warm start cargado desde `{valor}_{N}_beta.json` (conjunto de soportes cercano al óptimo), el optimizador parte con menos margen de mejora por recorrer, así que exigir una mejora relativa cada vez más chica (`delta` decreciente) no dispara un costo proporcional en iteraciones — se puede "presionar" la precisión sin pagar el precio que pagaría un cold start. Multiplicar siempre por `LAMBDA_DELTA ∈ (0,1)` garantiza `delta >= 0` por construcción (decae asintóticamente a 0, nunca lo cruza).
**Descartado:** guardar `delta_inicial` junto a `conjunto_N` en el mismo JSON (cambiaba su estructura de lista a dict, obligando a tocar `json_act`, `promover_a_productivo`, `leer_lista_N` y la lectura en X1 — mayor radio de impacto sobre el flujo productivo de trading). También un único archivo de estado consolidado para todos los combos: con `ProcessPoolExecutor` corriendo en paralelo, escrituras concurrentes sobre un solo archivo introducen riesgo de carrera; un archivo por combo lo evita naturalmente, igual que ya hace `{valor}_{N}_beta.json`.
**Nota:** esto deja pendiente el ítem original del TO DO (schedule decreciente *dentro* de una misma corrida, partiendo alto y bajando si nada supera el umbral) — lo implementado es un mecanismo distinto y complementario, a nivel de corridas sucesivas, no de iteraciones dentro de una corrida.

## 2026-07-18 — X5: pipeline de targets, recolección paralela y CLI simplificada

Revisión completa de `X5_macro_brain.py` (ver `docs/plans/x5_opus_review.md`). Cuatro decisiones:

**1. Pipeline de targets completo.**
**Decisión:** X4 (`_construir_fila_oc`/`_construir_fila_periodica`) ahora escribe los 3 targets: `retorno_pct`, `pnl_flotante_activo` (P&L flotante de las OA, calculado en `_contexto_portfolio_x5`) y `pnl_cerrado_activo` (= `est_a['GC']`). X5 alinea `TARGET_CERRADO='pnl_cerrado_activo'`.
**Razón:** antes X4 solo escribía `retorno_pct`; los targets `pnl_flotante`/`pnl_cerrado` no existían en el store → en LightGBM se omitían (0 filas) y en FTT se entrenaban contra `np.zeros` (ruido). Los registros periódicos quedaban inertes (sin su Y `pnl_flotante_activo`).
**Alcance:** el head `flotante` de LightGBM entrena con `('oc','periodico')`; en FTT los 3 heads comparten el tensor de filas `oc` (periódicas para flotante en FTT quedan como TO DO — los heads no pueden usar subconjuntos de filas distintos con un X compartido).

**2. Recolección paralela por activo.**
**Decisión:** `X5 --recolectar` lanza un worker por activo (`ThreadPoolExecutor`), cada uno corre ciclos de `X4 --x5 --activo {activo}` y auto-entrena al cruzar `X5_MIN_TRADES_TRAIN`. X4 aísla los recursos por activo en `resources_{version}_{activo}` (checkpoint/equity), evitando colisión entre procesos.
**Razón:** el diseño anterior corría los activos secuencialmente dentro de un proceso. El usuario quería backtesting paralelo con corrección de params por activo. El store (`{ACTIVO}_store.csv`) ya es por activo; solo faltaba aislar checkpoint/equity de X4.
**Descartado:** paralelizar con `multiprocessing` los entrenamientos — el grueso del trabajo (backtest) ya está en subprocess de X4, así que threads bastan (GIL liberado en subprocess y en rutinas nativas de LGBM/torch).

**3. CLI simplificada (3 modos + casilla).**
**Decisión:** de 5 flags a 3 modos mutuamente excluyentes (`--recolectar`, `--infer`, `--status`) + casilla `--train` (solo con `--infer`). Se eliminó `--vela`.
**Razón:** `--vela` era un alias exacto de `--infer` (su lógica de captura/online nunca se implementó). `--train` era "entrena+infiere" → se vuelve modificador de `--infer`.

**4. Merge en `active_parameters.json`.**
**Decisión:** `_escribir_active_parameters` hace read-modify-write (merge por activo) con escritura atómica (tmp + replace), en vez de overwrite total.
**Razón:** en EXPLOIT paralelo varios procesos llaman `--infer --activo X`; el overwrite borraría los demás activos. Merge + escritura atómica lo evita (carrera residual benigna: peor caso, un ciclo usa baseline).

**Otros:** `config/active_parameters.json` agregado a `.gitignore` (output generado, como `resources/`). Documento LaTeX `docs/plans/x5_documento.tex` (+PDF) que fusiona ambos planes con diagramas TikZ, compilable con tectonic.

## 2026-07-20 — X1/X4: regla de reemplazo de buy limits (lógica replicada, no compartida)

Al reemplazar soportes, la OE más cercana al precio (aún no ejecutada) se cancelaba pero el primer soporte de reemplazo entraba al menos `a` bajo el precio (filtro de distancia), dejando un hueco de cobertura cerca del precio.

**Decisión:** regla aditiva de reemplazo. `limpiar_ordenes_pendientes_no_validas` (X1) / `_paso_A` (X4) retornan el precio más alto entre las OE canceladas; el paso de creación (`crear_ordenes_espera` / `_paso_F`) coloca todo soporte bajo `umbral = (precio + max_saliente)/2`, además del filtro `a`. Tope en el punto medio para no colocar buy limits pegados al precio.

**Decisión (deuda técnica):** la lógica quedó **replicada** en X1 y X4, no extraída a un módulo compartido. El usuario asumía que X4 se colgaba de funciones importadas de X1; no es así — X4 reimplementa `_paso_A`/`_paso_F` y no puede importar X1 porque X1 hace `import MetaTrader5` a nivel de módulo (no disponible en el entorno de backtest).

**Descartado (por ahora):** extraer la lógica pura de buy limits a un módulo común que X1 y X4 importen, desacoplando el `import MetaTrader5` (lazy o inyectado). Es lo correcto a futuro pero toca arquitectura y agrega superficie de riesgo en código live. Costo de la deuda: cualquier cambio a la regla de buy limits debe editarse en dos lugares (X1 y X4) manteniéndolos en paridad, o X5 (vía X4) diverge de la ejecución real.

## 2026-07-23 — X5 --recolectar: soportes se recalculan con los params del ciclo, sin cache

Al revisar por qué `--recolectar` avanzaba tan rápido se detectaron dos desconexiones: (1) `_procesar_valor_N` (X0) calculaba soportes con las globales `K/N_EXP/LAMBDA` importadas de `config.py` producción, de modo que los params que X5 explora por ciclo nunca afectaban el cálculo de soportes; (2) el cache bt (`_bt_warm_start`) se heredaba entre ciclos, arrancando el optimizador ya convergido con soportes de params distintos.

**Decisión:** cada ciclo de X5 re-optimiza los soportes desde cero con sus propios params. `_procesar_valor_N` acepta `params_soporte={K,N_EXP,LAMBDA}` (override de las globales) y `cold_start` (ignora warm start del cache/JSON y el delta adaptado, parte de inicialización inteligente con delta semilla). `_recalcular_soportes`/`_worker_recalcular` (X4) los pasan en modo x5; `ejecutar_backtest` borra el cache bt (`*_bt.json`, `*_bt_delta.json`) al inicio de cada ciclo con reset. El cache bt sigue existiendo solo como canal worker→proceso principal dentro del recálculo del día actual. X0 producción no pasa los args nuevos → comportamiento idéntico.

**Trade-off aceptado:** la recolección es mucho más lenta (cada recálculo diario vuelve a converger desde cold start, ×días ×ciclos), pero los datos del store quedan consistentes: los soportes de cada fila reflejan los params K/N_EXP/LAMBDA que se registran junto a ella.

**Elegido sobre warm start intra-ciclo:** se descartó reusar el soporte del día anterior dentro del mismo ciclo (params constantes, sería correcto y más rápido) porque el usuario pidió explícitamente que todo se recalcule fresco con los params del momento.

**Implicación operativa:** el store `{ACTIVO}_store.csv` generado antes de este fix está contaminado (params de soporte registrados no corresponden a los soportes usados). Recomendado regenerar desde cero antes de entrenar.

## 2026-07-23 — X5 --recolectar: regeneración de params cada N días dentro del backtest (explore/exploit as-of-t)

Antes los params de un ciclo se elegían **una sola vez** (`ejecutar_x5_ciclo`) y todo el run desde `fecha_inicio` a hoy usaba ese set. Eso da poca variedad de tuplas (contexto, params, resultado) por pasada. Se movió la selección de params al **interior del backtest**, acoplada a la cadencia de recálculo de soportes.

**Decisión:** cada `delta_recalculo_soportes` días (default subido de 1 → 5 en config_x5) se regeneran los params y se recalculan los soportes cold-start hasta t con ellos. Por activo, en cada punto:
- **Sin modelo entrenado** → EXPLORE: params aleatorios uniformes dentro de `X5_PARAM_RANGES` (config_x5).
- **Con modelo** → EXPLOIT con prob. `(1 - EXPLORATION_RATE)`: inferencia **as-of-t** (el modelo ve el contexto X2/X3/temporal/portfolio del día simulado, que X4 ya computa por vela), si no EXPLORE. Se mantiene `EXPLORATION_RATE` (30%) aun con modelo para no colapsar el store sobre la propia política del modelo (sesgo de selección; Sugerencia 1 de `x5_plan.md`).

**Elegido sobre alternativas:**
- *Cadencias separadas (recálculo diario, params cada 5 días)* → descartado: los soportes de una fila quedarían calculados con params distintos a los que el store le atribuye (inconsistencia de datos).
- *Recomendación única por ciclo con `X5 --infer`* → descartado: `--infer` usa contexto "now", semánticamente inválido para un tramo simulado en el pasado.

**Implementación:** X5 expone `cargar_modelo_para_activo` (carga el modelo 1 vez por ciclo, fijo durante el ciclo) e `inferir_con_contexto(activo, tipo, bundle, contexto, param_ranges)` (rangos inyectables de config_x5 vía `_RANGES_OVERRIDE`; **sin airbag** en recolección, para que el store capture también las consecuencias de regímenes de caída). `_inferir_params` acepta ahora `contexto` opcional (el path live no cambia: contexto "now" + airbag). X4 arma el contexto con `_contexto_inferencia_x5` y decide en `_seleccionar_params_x5`/`_aplicar_seleccion_x5`, llamado en el cold start y en cada trigger de recálculo. Eliminados `_generar_params_exploit` (shell-out a `--infer`) y `_imprimir_ciclo_x5`.

**Trade-off aceptado:** el EXPLOIT in-loop infiere en cada punto de 5 días (Optuna/gradient ascent × ~150 puntos por pasada). Aceptable porque los ciclos tempranos son 100% EXPLORE (barato) y el EXPLOIT solo entra una vez entrenado. Si escala mal, bajar `X5_N_OPTUNA_TRIALS` para la inferencia in-loop.

## 2026-08-01 — Warm start por combo (valor, N, t*) en X0 y X5 + visibilidad de la búsqueda de soportes

Tres necesidades del modo demo de X5 y del algoritmo de soportes: (1) ver el gráfico de cada búsqueda, (2) saber con qué ventana de precios se buscó, (3) reusar soluciones previas como punto de partida.

**Decisión 1 — warm start por (valor, N, t\*):** si existe una solución del combo `(valor, N)` calculada en un `t* <= t`, se usa como solución inicial del optimizador para resolver `t`. Aplica a X0 (producción: JSON `{VALOR}_{N}.json`, `t*` = mtime; backtesting: cache `{VALOR}_{N}_bt.json`, `t*` = clave más reciente ≤ t) y a X5, donde estaba desactivado.

Esto **revierte parcialmente** la decisión del 2026-07-23 ("soportes se recalculan con los params del ciclo, sin cache"). Para no perder lo que esa decisión protegía, se separaron los dos efectos que estaban fusionados en el flag `cold_start`:
- `warm_start` (nuevo, default `True`) → de dónde sale la **solución inicial**.
- `cold_start` (ahora solo eso) → si se hereda el **delta adaptado** del combo. X5 lo mantiene en `True`: con params nuevos, heredar la presión acumulada dejaría al optimizador satisfecho de entrada y no re-optimizaría.

Así el conjunto N sigue re-convergiendo con los params del tramo (la consistencia store↔soportes se mantiene), pero partiendo de un punto cercano en vez de aleatorio. Medido sobre BTCUSD N=8, 38.730 velas: 15,3s → 6,5s (mismo FO). `ejecutar_backtest` ya no borra `*_bt.json` entre ciclos (sí `*_bt_delta.json`). Reversible con `X5_WARM_START_SOPORTES = False` en `config_x5`.

**Riesgo asumido:** la solución previa se calculó con otros `K/N_EXP/LAMBDA`, así que el punto de partida sesga hacia esa cuenca del óptimo. Se aceptó a cambio del costo: sin warm start, cada tramo (×días ×ciclos ×activos) vuelve a converger desde cero.

**Decisión 2 — gráfico por búsqueda (solo demo):** `graficar_soportes_demo` en X0 guarda un PNG con los precios de `t0 → tf` y los N niveles, separados visualmente por dónde quedó el precio en `tf` (verde = soportes bajo el precio, rojo = resistencias sobre él). `_procesar_valor_N` acepta `ruta_plot` y grafica también en modo bt (antes solo producción). Se gatilla únicamente con el demo activo (`X5_DEMO_PLOTS`) para no pagar matplotlib por recálculo × activo × día en la recolección paralela. Archivos en `resources/x5/demo_plots/{ACTIVO}/{ACTIVO}_c{ciclo}_N{N}_{t}.png`; `x5_demo.abrir_archivo` los abre en el visor del sistema (`X5_DEMO_ABRIR_PLOTS`). Backend matplotlib fijado a `Agg` porque `_procesar_valor_N` corre en workers spawn.

**Decisión 3 — metadata de la búsqueda:** `_procesar_valor_N` pasa de retornar `(duracion, convergio)` a un dict con `t0/tf/n_velas/warm_start_n/warm_start_t/FO/duracion/plot`. X4 lo reporta en cada recálculo (bloque detallado en demo, una línea si no) y X0 lo usa en su resumen final. Motivo: el `t` del backtest no dice con qué ventana de precios se buscó — `t0` viene de `FECHA_INICIAL` (config producción), no de `fecha_inicio` de X4.

## 2026-08-04 — Fix: X5 --recolectar (sin reiniciar) volvía a `fecha_inicio` aunque el activo ya tuviera avance

**Síntoma reportado:** al elegir "no reiniciar" (acumular) en `X5 --recolectar` para un solo activo, cada ciclo igual arrancaba el backtest desde `fecha_inicio` (2024-01-01), como si nunca se hubiera procesado nada.

**Causa:** `ejecutar_x5_ciclo` (`X4_backtester.py`) llamaba `ejecutar_backtest(cfg, reset=True, x5_mode=True, ...)` con `reset` **hardcodeado a `True`**. La pregunta de reinicio de `X5_macro_brain.py` (0/1) solo controlaba si se borraba el store/modelo acumulado antes del loop de ciclos (`_borrar_checkpoints_activo`); nunca llegaba a `ejecutar_backtest`. Por diseño (`docs/plans/x5_plan.md`), cada ciclo debía partir de cero para generar pasadas independientes con params distintos (diversidad de exploración) — pero eso también borraba el progreso de una pasada que se cortó a mitad de camino (proceso interrumpido, Ctrl+C, crash), aunque el usuario quisiera conservarlo.

**Fix:** `ejecutar_backtest` ahora decide el `reset` internamente en `x5_mode`, comparando el checkpoint existente contra el último timestamp disponible en los datos H1:
- Sin checkpoint, o checkpoint ya en `stop_out`, o `ts_ultimo_procesado >= ts_max` (la pasada anterior llegó al final) → pasada nueva desde `fecha_inicio` (mismo comportamiento de siempre, preserva la diversidad entre pasadas completas).
- Checkpoint con `ts_ultimo_procesado < ts_max` (pasada interrumpida a mitad de camino) → retoma desde ahí: mismo capital, soportes, OE/OA y `ts_ultimo_recalculo`.

Efecto lateral aceptado (positivo): si llegan velas H1 nuevas después de que una pasada ya había "terminado" (ts_max creció), la siguiente invocación la retoma y simula las velas nuevas en vez de recalcular todo desde cero.

**Fix relacionado:** `_guardar_checkpoint` no persistía el flag `stop_out` (se seteaba en memoria pero nunca se escribía a disco) — sin esto, una cuenta quemada se habría "retomado" como si tuviera capital sano. Ahora se persiste.

**Alcance:** el cambio vive en `ejecutar_backtest`/`ejecutar_x5_ciclo` (X4_backtester.py), así que aplica por igual a `--recolectar` en paralelo (`_recolectar`) y al recorrido guiado de un activo (`_recolectar_guiado`, oficial o `--demo`) — ambos llaman el mismo subprocess `X4_backtester.py --x5 --activo {activo}`. Modo producción de X4 (`--version` sin `--x5`) no se toca: su `reset` sigue viniendo solo de `--reset`.

## 2026-08-26 — cv(H_n) incluye P_min/P_max del período como anclas de borde

**Síntoma reportado:** si el precio rompe el rango donde vienen operando los soportes (ej. BTC subiendo de una meseta de meses a un nuevo máximo en un día), todos los soportes quedan muy por debajo del precio nuevo. `cv(H_n)` no lo detectaba porque solo mide dispersión entre soportes consecutivos — es ciego a qué tan lejos queda el soporte extremo del precio máximo/mínimo real.

**Decisión:** en `calcular_FO` y `calcular_FO_batch` (`X0_data_supports.py`), `H_n` se calcula ahora sobre `[P_min] + soportes_ordenados + [P_max]` en vez de solo los soportes — agrega 2 gaps de borde (soporte extremo ↔ precio extremo del período). P_min/P_max se derivan de `df_extremos['Low']` (mismo dato que ya recibe cada función), sin agregar parámetros nuevos a las firmas ni tocar los otros call sites de `calcular_FO`.

**Ventana usada — acumulado desde `FECHA_INICIAL`, no rolling:** se evaluó una ventana rodante (ej. últimos 90 días) pero se descartó por dos razones:
1. **Efecto borde:** un p_max rodante puede caer, de un día para otro, solo porque el día que contenía el máximo salió de la ventana — sin que el precio se haya movido. Eso metería ruido en la FO no relacionado a la señal real.
2. **Puede quedar por debajo de un soporte real:** los soportes se generan acotados por el rango histórico completo (`nuevo_optimizador_2`, vía `p_min`/`p_max` ya calculados ahí desde `df_extremos['Low']`). Un p_max rodante más chico que el soporte más alto rompe el supuesto de que las anclas están en el borde — o hay que forzar `max(p_max_ventana, max(soportes))`, que en ese caso anula el gap justo cuando se quiere que reaccione.

Con el acumulado, p_min/p_max son monótonos y por construcción siempre están en el borde (los soportes nunca los superan), así que el problema de arriba no existe. Costo aceptado: un extremo histórico muy viejo (ej. un ATH de hace años) queda anclado en la FO aunque ya no sea relevante al régimen actual — no se resolvió, se prioriza correctitud sobre reactividad.

**Descartado:** término aparte que penalice solo rupturas reales (en vez de extender `cv(H_n)`) — más quirúrgico pero requiere re-tunear `LAMBDA` de cualquier forma y agrega un tercer término a calibrar; se prefirió la extensión mínima de la fórmula existente.

**Validado:** con datos sintéticos, `cv(H_n)` de `calcular_FO` coincide byte a byte con el cálculo manual de las anclas, y `calcular_FO_batch` da la misma FO que `calcular_FO` para el mismo soporte movido (consistencia FO_base ↔ batch, mismo criterio que ya aplicaba `dist_max_global`).

**Aislamiento del demo:** con el cache bt persistiendo entre ciclos, el demo habría sembrado el cache de la recolección real (ambos usaban `bt_{activo}`). `ejecutar_x5_ciclo` ahora sufija los recursos de X4 con `X5_DEMO_SUFFIX` → `bt_{activo}_demo`, en línea con el store y el modelo demo.

## 2026-08-31 — Fix: filas `oc` del store X5 con columnas desalineadas (~80% corruptas en BTCUSD)

**Síntoma reportado:** al explorar `BTCUSD_store.csv` (5,426 filas `oc` + 4,743 `periodico`) para preparar el entrenamiento, 4,321 filas `oc` (79.6%) tenían valores fuera de rango o vacíos en columnas que deberían ser triviales (`hora_oa` con un valor de ~43,700 en vez de 0–23; `x2_score_oa` de 61.6 en vez de [0,1]; `retorno_pct` y `pnl_cerrado_activo` — los targets del modelo — vacíos). Las 4,743 filas `periodico` estaban intactas (0% corrupción).

**Causa:** `_append_x5_store` (`X4_backtester.py`) escribía el header del CSV una sola vez, al crear el archivo, pero en cada append posterior instanciaba `csv.DictWriter(f, fieldnames=list(fila.keys()), ...)` — usando las claves de esa fila puntual como `fieldnames`, no el header ya fijado en el archivo. Un CSV no lleva nombres de columna por fila, solo posición: si el diccionario `fila` de una fila `oc` traía sus claves en otro orden (los snapshots `x2_oe`/`x3_oe`/`x2_oa`/`x3_oa` se capturan al abrir la posición y quedan guardados en `pos` hasta que cierra — pueden venir de otra versión del código o con otro set de features disponible en ese momento), los valores se escribían corridos respecto al header ya existente, sin ningún error (`extrasaction='ignore'` silenciaba el desajuste). Las filas `periodico` no sufrían esto porque su bloque `_oa` siempre se fuerza a `''` de forma uniforme y su snapshot `x2_oe`/`x3_oe` se calcula en el instante, nunca se hereda de una apertura anterior.

**Efecto secundario:** `_n_oc` (`X5_macro_brain.py`) contaba las 5,426 filas `oc` sin filtrar por validez, así que `_seleccionar_tipo` daba `'ftt'` (>5,000) para BTCUSD cuando en realidad solo había 1,105 filas con `retorno_pct` válido — apenas sobre el mínimo de LightGBM (500), muy lejos de lo que necesita el FT-Transformer.

**Fix:**
- `_append_x5_store`: `fieldnames` ahora se lee del header real del archivo (primera línea, vía `csv.reader`) en cada append; solo se usa `list(fila.keys())` cuando el archivo se crea por primera vez.
- `_n_oc`: cuenta solo `tipo_registro == 'oc'` con `retorno_pct` no nulo.
- `_preparar_features`: descarta filas `oc` con `retorno_pct` vacío **antes** de filtrar por el target del head en cuestión. Necesario porque el head `flotante` entrena con `('oc', 'periodico')` y `pnl_flotante_activo` **no** viene vacío en las filas `oc` corruptas — viene con un valor presente pero desalineado (mismo bug), así que el filtro genérico `target_num.notna()` no las detectaba y el head `flotante` se habría entrenado igual con las 4,321 filas corruptas.

**No resuelto (decisión pendiente del usuario):** las 4,321 filas `oc` ya corruptas en `BTCUSD_store.csv` (y potencialmente en el resto de `resources/x5/{ACTIVO}_store.csv`, no verificado) no son recuperables — no hay forma confiable de reconstruir el corrimiento por fila. Quedan en el CSV tal cual; `_n_oc` las ignora al contar pero siguen ocupando espacio y podrían confundir una inspección manual futura. Pendiente decidir si se purgan o se dejan como registro histórico.

**Resolución adoptada:** en vez de reparar/purgar filas puntuales, el usuario decidió reiniciar completo el store y demás archivos escritos por X5 para BTCUSD (`resources/x5/BTCUSD_store.csv`, modelos, checkpoints, `bt_BTCUSD/`) y recolectar de cero ya con el fix aplicado. Se mantiene el enfoque en un solo activo (BTCUSD) hasta validar el pipeline completo antes de escalar a los otros 5.

## 2026-08-31 — Target de X5 cambiado de `retorno_pct` (% de capital) a `retorno_usd`

**Motivo:** `retorno_pct = retorno_usd / capital`, donde `capital` es el capital ficticio de la cuenta de backtesting de X5 — deliberadamente enorme para no imponer restricciones de margen durante la recolección (ver "Backtesting como generador de datos" en `docs/plans/x5_plan.md`). Con `LOTAJES_M` fijo en `(1, 1)` (no varía como parámetro de X5, a diferencia de lo que sugería la tabla aspiracional del plan), `retorno_pct` terminaba siendo `retorno_usd` dividido por una constante gigante — un target con magnitud ~1e-5 dominado por esa constante, no por la señal real del trade. `retorno_usd` (ya calculado en `_registrar_trade`, `X4_backtester.py:342`) es el target más directo y interpretable dado que el lotaje no varía.

**Cambios:**
- `X4_backtester.py`: `_construir_fila_oc`/`_construir_fila_periodica` escriben la columna `retorno_usd` en vez de `retorno_pct`; `oc_recientes` (alimenta `retorno_promedio_ultimas_5_oc`) ahora acumula `retorno_usd`.
- `X5_macro_brain.py`: `TARGET_RETORNO = 'retorno_usd'`; `_n_oc` y el filtro de filas `oc` corruptas en `_preparar_features` migrados a la nueva columna.
- `mean_retorno_pct_abierto`/`std_retorno_pct_abierto` (retorno flotante de órdenes abiertas, relativo al precio de entrada — no al capital) **no cambian**: no sufren el problema del capital ficticio porque nunca dividieron por `capital`.
- Pendiente (fuera de alcance de este cambio): `docs/plans/x5_plan.md` todavía describe el target como `retorno_pct` en ~26 menciones — no se reescribió el documento completo, solo se corrigió el código real.

## 2026-09-05 — Nuevo head `retorno_acumulado_dia`: la elección de params optimiza retorno acumulado en el tiempo, no promedio por trade

**Motivo:** el notebook de análisis exploratorio (`X5_analisis_exploratorio.ipynb`) mostró que `A` (ganancia mínima en USD para activar el primer SL ganador) tenía alto impacto en `retorno_usd` **promedio por operación cerrada**. Pero ese no es el objetivo real: un `A` alto puede ganar en retorno promedio por trade y perder en cuántas veces cierra (muchas posiciones nunca llegan al umbral), perdiendo en el acumulado — el clásico P (retorno promedio) vs P×Q (retorno promedio × frecuencia = lo que realmente se acumula en el tiempo). Tanto `_inferir_lgbm` (Optuna) como `_inferir_ftt` (gradient ascent) optimizaban únicamente el head `retorno` (por trade), sin ver este efecto.

**Problema de atribución detectado durante el diseño:** una orden puede abrirse bajo el tramo T (params fijos entre recálculos de soportes, `X5_RECALC_SOPORTES_CADA`) y cerrar varios tramos después — X4 evalúa el trailing/breakeven de **todas** las OA abiertas con el `A`/`B` **actual** en cada vela (`X4_backtester.py`, gestión de OA), no el vigente cuando cada una se abrió. Sumar `retorno_usd` de las OC agrupadas por tramo de cierre le daría crédito de más a ese tramo.

**Decisión — target por variación de equity, no por suma de trades cerrados:** `_construir_tramos` (`X5_macro_brain.py`) reconstruye los tramos por changepoints en `PARAM_STORE_COLS`, ordenando oc+periodico por `timestamp_oc`. El target `retorno_acumulado_dia` no suma `retorno_usd`: mide `Δ(pnl_cerrado_activo + pnl_flotante_activo)` entre el inicio de un tramo y el inicio del siguiente, por día. Como pasar de "flotante" a "cerrado" no cambia esa suma, cada tramo se lleva crédito exactamente por el movimiento de cuenta ocurrido mientras sus propios params estaban vigentes, sin importar cuándo abrió o cerró cada posición. Validado contra el store real de BTCUSD: 194 tramos, 17 (8.8%) sin ninguna OC — invisibles para el análisis por trade, visibles (y penalizados) acá.

**Descartado:** sumar `retorno_usd` de las OC agrupadas por tramo de cierre — es más simple pero tiene el sesgo de atribución cross-tramo descrito arriba.

**Head siempre LightGBM, incluso en fase FTT:** con datos reales, 5.426 OC colapsan en 194 tramos — un tramo agrupa en promedio ~5 días de trades. El n de tramos nunca se acerca a `X5_MIN_TRADES_FTT` (5.000), así que no se justifica meter 'acumulado' en el FT-Transformer. Se entrena aparte (`_entrenar_acumulado`, `{activo}_lgbm_acumulado.pkl` + features.json propio) y se llama siempre desde `_entrenar()`, independiente de si el resto del modelo ya es lgbm o ftt. Nuevo umbral `X5_MIN_TRAMOS_TRAIN = 30` en `config.py`.

**Inferencia y fallback:** `cargar_modelo_para_activo` retorna ahora `(tipo, bundle, acumulado)`. `inferir_con_contexto` optimiza SIEMPRE `acumulado` vía Optuna (model-agnostic — funciona igual si el resto del modelo es lgbm o ftt) cuando está disponible; si el activo todavía no junta `X5_MIN_TRAMOS_TRAIN` tramos, cae al comportamiento anterior (Optuna sobre `retorno` en fase lgbm, gradient ascent sobre `retorno` en fase ftt). Se extrajo `_optimizar_optuna` como helper reusable (antes vivía inline en `_inferir_lgbm`). `X4_backtester.py` (`_seleccionar_params_x5`) actualizado a la tupla de 3 elementos.

**Validación:** con modelos sintéticos de signo opuesto (uno prefiere `A` bajo, el otro `A` alto), se confirmó que `inferir_con_contexto` usa `acumulado` cuando está disponible y cae a `retorno` cuando no. La Sección 5.6/5.7 del notebook exploratorio replica el mismo cálculo de tramos (implementación propia, standalone — no importa de `X5_macro_brain.py`, son consumidores distintos) para comparar visualmente el ranking de cada parámetro en ambas lecturas; con el store real de BTCUSD, el parámetro de mayor efecto cambia de `N_EXP` (por trade) a `LAMBDA` (acumulado) — evidencia directa de que ambas preguntas no son intercambiables.

## 2026-09-21 — X0: ciclos independientes por activo (antes: un solo ciclo sincronizado para todos)

**Motivo:** el loop de `X0_data_supports.py` era un único "CICLO" que esperaba a que los 6 activos convergieran (`ProcessPoolExecutor` + `as_completed` bloqueante) antes de volver a descargar datos/X3/X2 y relanzar la búsqueda de soportes para todos. Un activo que converge rápido quedaba esperando a los más lentos en vez de aprovechar datos más frescos de inmediato. El monitor además imprimía una sola línea (`\r`) con los 6 activos separados por `|`, difícil de leer.

**Decisión — loop por activo, no por lote global:**
- `_ciclo_activo` (nuevo, reemplaza `buscar_soportes`/`_seleccionar_combos`): un hilo por activo, cada uno con su propio contador de ciclo (`ciclos_estado`). Al converger, ese activo re-descarga sus datos (H1+M1), recalcula X3, y arranca su siguiente ciclo de inmediato — sin esperar a los demás. Los 6 hilos comparten un único `ProcessPoolExecutor` (paralelismo real para el cómputo pesado del optimizador); las llamadas a MT5 se serializan con un `threading.Lock` (`mt5_lock`) porque la API no es thread-safe para llamadas concurrentes.
- `_monitor_log` (reemplaza `_monitor_tabla`): en vez de redibujar una línea con `\r`, imprime una línea nueva por activo cada vez que su estado cambia, tageada con su ciclo (`BTCUSD [c3] 12/40 FO=...`). El diseño previo evitaba deliberadamente el redraw multi-línea por desincronización en Windows si algo más escribía a stdout de por medio (ver comentario histórico en el código) — un log que solo agrega líneas no tiene ese problema, porque nunca sobrescribe.
- **X2 se desacopla del ciclo por activo** (`_x2_watchdog`, hilo propio con reintento cada 1h): su scoring normaliza cada activo contra el mínimo/máximo del universo completo (`VALORES`), así que no existe una versión "solo para un activo" sin cambiar el modelo de scoring. Ya trae guard de un día, así que el watchdog es casi siempre no-op.
- `N_MAX_MODELS` cambia de significado: antes seleccionaba qué combos correr ese ciclo global (top-delta); ahora es el `max_workers` del `ProcessPoolExecutor` compartido (tope de combos corriendo a la vez). Con 6 activos × 1 N cada uno (config actual), el comportamiento efectivo no cambia (6 = todos).
- `--ciclos N` pasa a contar ciclos por activo (cada hilo se detiene solo al llegar a N), no un contador global compartido.

**Descartado:** mantener el redraw multi-línea en vivo (revivía el problema de desincronización en Windows que motivó el diseño de una sola línea) y disparar X2 por activo (no tiene sentido matemático dado el scoring cross-sectional).

**Validado:** smoke test local (`--opcion 1 --ciclos 1`, sin MT5) — los 6 activos arrancaron su ciclo 0 en paralelo e imprimieron su diagnóstico de forma independiente; el watchdog de X2 corrió en paralelo sin bloquear a los activos.

## 2026-09-22 — X0: monitor vuelve a redraw multi-línea en vivo, esta vez con `rich.Live` (revierte parte de la decisión del 2026-09-21)

**Motivo:** Mauricio pidió que el monitor vuelva a mostrar una línea fija por combo que se **reemplaza** en el lugar (no una línea nueva por cambio de estado como hacía `_monitor_log`), con las fases del ciclo completo visibles ahí: calculando distancias, optimizador corriendo, convergencia, actualizando data hora/minuto, actualizando X2/X3. Antes de tocar código se le mostró el historial completo de este mismo patrón fallando 3 veces en el proyecto (`_monitor_tabla`: ANSI deshabilitado en cmd.exe → fix con `os.system('')`; luego desync por wrap de línea en terminales angostas → fix con `shutil.get_terminal_size()`; finalmente abandonado ayer por seguir desincronizándose). Eligió retomarlo igual, pero con `rich` en vez de ANSI a mano.

**Por qué esta vez es distinto (validado empíricamente, no solo en teoría):**
- `rich.live.Live` + `rich.console.Console` compartidos por todo el proceso principal: cualquier `console.print()` concurrente con el redraw se coordina automáticamente (Rich pausa el live, imprime la línea "normal" arriba, redibuja el bloque abajo) — no hay math de cursor a mano que desincronizar.
- El ancho de terminal (causa del segundo bug histórico) lo calcula y maneja Rich internamente en cada frame — no hay padding fijo que rompa con líneas largas o ventanas angostas.
- `redirect_stdout=True`/`redirect_stderr=True` (default de `Live`) es una red de seguridad adicional: incluso un `print()` suelto que se escape de la conversión manual (o de una librería de terceros, ej. `MetaTrader5`) queda coordinado igual, en vez de corromper el redraw.
- Validado con un test de concurrencia real (6 hilos con `print()` crudo intercalado + redraw cada 10ms) sin ninguna línea corrompida ni mezclada — el mecanismo serializa correctamente incluso sin pasar por `console.print`.

**Cambios:**
- `X0_data_supports.py`: nuevo `console = Console()` a nivel de módulo — reemplaza todos los `print()` que podían correr en paralelo con el loop (descargas, `_info_previa_combo`, `_resumen_combo`, banner de ciclo, `_log_error`, `json_act`, `obtener_ordenes_activas_mt5`). `_monitor_log` → `_live_monitor` (mismo polling de `estado_compartido`/`ciclos_estado`, pero llama `live.update(...)` en vez de `print()`). Nuevo `_construir_tabla_viva` arma un `rich.console.Group` de una `Text` por combo + una línea global de X2 (X2 sigue desacoplado del ciclo por activo — scoring cross-sectional, sin cambios ahí — pero ahora tiene su propia línea en vez de compartir la de un combo cualquiera). Nuevas fases en `estado_compartido`: `'actualizando data (hora)'`, `'actualizando data (minuto)'`, `'actualizando X3'` (seteadas desde `_ciclo_activo`, antes de cada llamada correspondiente); `'convergencia'` reemplaza al antiguo `f'listo {duracion}s'` final de `_procesar_valor_N`.
- **Información inicial solo en ciclo 0 por activo:** `_ciclo_activo` gatea tras `es_primer_ciclo = (ciclo == 0)` el banner `── valor: ciclo N ──`, el `verbose` de `descargar_datos`/`descargar_datos_minuto`/`actualizar_features` (X3), y las llamadas a `_info_previa_combo`/`_resumen_combo`. De ciclo 1 en adelante no se imprime ninguna línea nueva — todo el estado vive en la línea en vivo del combo. `descargar_datos`, `descargar_datos_minuto` (`X0_data_supports.py`) y `actualizar_features` (`X3_technical_features.py`) ganan parámetro `verbose: bool = True`; esta última también `console=None` opcional (usa `print` si no se pasa, para no acoplar X3 a `rich` cuando se llama fuera de X0).
- `_x2_watchdog` ahora corre el subprocess de X2 con `capture_output=True` (antes heredaba stdout directo) — un subprocess escribiendo directo a la consola es un proceso de SO distinto, invisible para la coordinación de `Live`, así que su output se captura y se imprime de una vez por `console.print` al terminar. Reporta su estado (`actualizando` / `ok` / `ERROR`) en un dict simple (`x2_estado`, mismo proceso, sin necesidad de `Manager`).
- Nueva dependencia: `rich` (instalado en `revenAI` en Mac; falta instalarlo también en el `revenAI` de Windows antes de correr X0 ahí — `pip install rich`).

**Descartado:** seguir con ANSI a mano ruteado por un coordinador propio (mismo tipo de bug que ya falló 3 veces, sin la robustez ya probada de una librería) y un archivo de estado aparte + `watch`/`Get-Content -Wait` en otra ventana (más simple y con cero riesgo de desync, pero exige una segunda ventana — Mauricio prefirió todo en una sola terminal).

**Validado:** test aislado de concurrencia (arriba). Smoke test integrado con datos reales (`Data/BTCUSD.csv`/`ETHUSD.csv`, warm start copiado de `resources/conjuntos_N/` a un directorio scratch — no se tocó el real) corriendo `_ciclo_activo` con `opcion=1`, 2 ciclos por activo, a través de `ProcessPoolExecutor` real y el `Live` real de principio a fin: sin excepciones, `_info_previa_combo`/`_resumen_combo` aparecieron una sola vez (ciclo 0), ciclo 1 mostró `Convergencia`/`cambios=... [corriendo]` sin líneas nuevas. Pendiente que Mauricio confirme visualmente el redraw en una terminal real de Windows (Mac no tiene TTY real en este entorno de desarrollo, y tampoco MT5).

## 2026-09-24 — X0: optimizador de soportes pasa de delta adaptativo a ciclos temporales

**Decisión:** eliminar `DELTA_INICIAL`/`FACTOR_DELTA` (umbral mínimo de mejora relativa, adaptativo y persistido en `{VALOR}_{N}_delta.json`/`{VALOR}_{N}_bt_delta.json`) de `nuevo_optimizador_2` y `_procesar_valor_N` — se acepta cualquier cambio que mejore la FO, sin umbral. Aplica tanto a producción en vivo como a backtesting/X5 (comparten el mismo código vía `_procesar_valor_N`). En producción en vivo, `_ciclo_activo` reemplaza la cadencia "converger y avanzar" por dos relojes de tiempo real: cada `T_UPDATE_O0` minutos (15 por defecto) se flushea el conjunto de soportes vigente a `resources/conjuntos_N/` para que X1 lo lea; cada `T_UPDATE_CICLO_X0` minutos (60 por defecto) se refresca data H1/M1, X2, X3 y se recalculan distancias antes de seguir optimizando, con warm start desde el conjunto vigente (no reinicio aleatorio). `nuevo_optimizador_2` gana un parámetro opcional `tiempo_limite_s` para correr en bloques acotados en el tiempo; en backtesting/X5 se sigue llamando sin ese límite (`tiempo_limite_s=None`), corriendo a convergencia natural o hasta los topes de seguridad `MAX_ITERS`/`MAX_CAMBIOS`, que se mantienen sin cambios. `_procesar_valor_N` se descompuso en `_preparar_valor_N` (carga + warm start + `obtener_df_extremos`, 1 vez por hora en vivo) y `_optimizar_y_guardar_valor_N` (corre el optimizador + guarda, 1 vez por bloque de 15 min en vivo o 1 vez por combo en bt/X4) para que el flujo en vivo reutilice la misma preparación entre bloques sin recalcular distancias cada 15 min — `_procesar_valor_N` queda como wrapper delgado de ambas, sin cambio de contrato para X4/X5 (que la siguen llamando igual, solo sin el parámetro `cold_start` que desapareció junto con el delta).

**Razón:** la cadencia de actualización de soportes visible para X1 pasa a ser predecible y desacoplada de cuánto tarde el optimizador en converger — antes un "ciclo" duraba lo que tomara converger (sin relación con el reloj), ahora X1 ve cambios cada `T_UPDATE_O0` minutos siempre, y los datos se refrescan cada `T_UPDATE_CICLO_X0` minutos siempre.

**Descartado:** mantener `DELTA_INICIAL`/`FACTOR_DELTA` con el refinamiento adaptativo persistido entre corridas (delta se reduce por `FACTOR_DELTA` cada vez que el optimizador converge, se guarda en `{VALOR}_{N}_delta.json`).

**Efecto colateral:** los 3 ítems de `docs/tracking/todos.md` → "X0 — Validación post-revert" (validaban la lógica de delta/convergencia eliminada) quedaron obsoletos y se retiraron del TO DO.

## 2026-09-25 — X1: gap de activación O0→OE deja de escalar por el lotaje configurado

**Decisión:** `crear_ordenes_espera` (`distancia_ok`, `X1_trading.py:418`) evalúa el gap `(P0 - Pi) * L >= A` con `L = MIN_LOTAJES[valor] * UNITS[valor]` (lotaje mínimo del activo) en vez de `L = LOTAJES[valor] * UNITS[valor]` (lotaje configurado, dependiente de `LOTAJES_M`). `crear_ordenes_espera`/`reemplazar_ordenes_espera` pierden el parámetro `L` — ya no lo necesitan, se calcula internamente desde `MIN_LOTAJES`/`UNITS` globales, mismo estilo que ya usa `trailing_stop`. `informacion()` pierde los parámetros `lotajes`/`units` (quedaban sin otro uso tras el cambio) y replica la misma fórmula para `Precio_activacion_OE_OA`.

**Motivo:** surgió al revisar una captura de MT5 (AMZN) con una OA sin SL aparentemente "debajo" de dos OE pendientes — investigado y no era bug (los soportes se reubican por ciclo de X0, SL=0 es diseño hasta que la ganancia alcanza el umbral). Al explicar la fórmula de `distancia_ok` en el camino, Mauricio notó que escalar por `L = LOTAJES[valor] * UNITS[valor]` hace que el gap de activación de una OE dependa de `LOTAJES_M` (cuántos lotes mínimos se opera) — pero ese gap debería ser una propiedad del activo (qué tan lejos del soporte vale la pena declarar la orden), no del tamaño de la posición que se abriría ahí. `trailing_stop`/`controlar_perdida_max` no cambian: ahí `L` sí debe ser el lotaje real de cada OA (`orden.volume`), porque miden P&L real de una posición que ya existe — no hay la misma ambigüedad.

**Efecto numérico** (con `A=3` sin cambios en `config.py`): el gap efectivo pasa de depender de `LOTAJES_M` (hoy =2 para los 6 activos, uniforme) a no depender de él — BTCUSD 150→300, ETHUSD 15→30, TSLA/GOOGL/NVDA/AMZN 1.5→3 (todos ×2 hoy porque `LOTAJES_M=2` es parejo; si se cambia `LOTAJES_M` a futuro, estos gaps ya no se moverán con él).

**Descartado:** distancia en precio crudo sin ningún escalado (`(P0-Pi) >= A` directo, sin `L`) — hubiera requerido recalibrar `A` manualmente por activo, porque `A=3` flat hoy solo funciona gracias al escalado por `L`; sin `UNITS` en la fórmula el gap de BTCUSD/ETHUSD habría colapsado a 3 (esencialmente sin filtro para cripto), efecto no buscado.

**Pendiente / gap conocido, no tocado en esta sesión:** `X4_backtester.py` tiene su propia reimplementación de `distancia_ok` para backtesting (`_paso_A`/`_paso_F`, ya documentada como fuera de paridad con X1 en `docs/tracking/done.md` sección X1 — ítem "no eliminar OE si no se pueden reponer") que no importa `crear_ordenes_espera` y no se actualizó en esta sesión — sigue usando `LOTAJES[valor]*UNITS[valor]`, pendiente si se quiere mantener paridad.

**Validado:** `python3 -m py_compile` sobre `X1_trading.py`/`config.py`. Sin test de integración (requiere MT5, no disponible en Mac) — pendiente validar en Windows antes de dar por buena la corrida en vivo.

## 2026-09-29 — X1: reemplazo de OE deja de eliminar antes de confirmar colocación real

**Decisión:** `reemplazar_ordenes_espera` (`X1_trading.py:485`) ya no elimina ninguna OE saliente antes de haber colocado con éxito al menos una orden real. Nuevo flujo: (1) probe real — intenta `order_send` (no dry-run) sobre las entrantes "colocables" (pasan `_distancia_ok`), de menor a mayor precio, y se detiene en la primera que el broker acepte; si ninguna es aceptada, no se toca ninguna OE; (2) confirmado el probe, coloca el `X1_REEMPLAZO_FRACCION_INICIAL` (20%) de mayor precio de las colocables restantes, de mayor a menor; (3) recién ahí elimina TODAS las OE salientes, de mayor a menor; (4) coloca el 80% restante, de mayor a menor. Se eliminó `_mercado_acepta_colocar` (dry-run vía `mt5.order_check`) y `_reemplazo_pospuesto_prev` (ya no aplica, no hay estado de "pospuesto" que notificar). `ejecutar_orden`/`_ejecutar_con_liberacion` cambian su retorno de `bool` a `(ok, retcode, comment)` para que el caller pueda reportar el retcode real de un fallo. El gate de distancia (antes inline en `crear_ordenes_espera`) se extrajo a `_distancia_ok`, compartido por ambas funciones. Cualquier fallo de colocación en los pasos (2)/(4) — después de que el probe ya confirmó que el mercado acepta — se imprime explícito con retcode/comment, porque ahí un fallo puntual es una anomalía real y no ruido esperable.

**Motivo:** bug reportado repetidamente (última vez 2026-09-28) y con 3 intentos previos fallidos (`06cad8e`, `5efd7e7`, `6c7bc97`) — todos atacaban la precisión del pre-check (`mt5.order_check`, un dry-run) sin cambiar el hecho de que el código eliminaba una primera tanda de OE salientes (20%) apenas el dry-run pasaba, ANTES de intentar colocar las entrantes de verdad. `order_check` puede aceptar y el `order_send` real fallar igual para todas las entrantes (condición transitoria del broker entre ambas llamadas) — momento en que esa tanda quedaba eliminada sin reemplazo. El log que motivó esta sesión mostraba exactamente eso: "reemplazo abortado — ninguna OE nueva pudo colocarse" ocurriendo después de que el gate ya había pasado. La única forma de no perder OE es no depender de una predicción: colocar de verdad primero, borrar después.

**Descartado:** seguir refinando el pre-check dry-run (intentado 3 veces, mismo síntoma cada vez — no ataca la causa). También se descartó colocar TODAS las entrantes antes de borrar nada (sin la división 20/80): perdía la garantía original de "nunca dejar la zona cercana al precio sin OE activas mientras se espera la colocación" que si tiene sentido preservar, ya que actualmente ninguna OE se toca hasta recién el paso (3).

**Validado:** `python3 -m py_compile` sobre `X1_trading.py`. Sin test de integración (requiere MT5, no disponible en Mac) — pendiente validar en Windows en la próxima corrida en vivo.

## 2026-10-17 — X5_Q4: suavizado EMA causal del índice compuesto antes de la sigmoide (regla para los 5 parámetros)

**Decisión:** `indice_compuesto`/`calibrar_parametro` (`scripts/x5_alt_funciones.py`) ganan un parámetro opcional `span_suavizado` — aplica un EMA causal (`suavizar_ema`, `pandas.ewm(adjust=False)`, sin leakage) sobre el índice combinado `s_t` **antes** de calcular `percentil_causal`/ajustar la sigmoide, para que el fit y los diagnósticos (R², elasticidad) ya reflejen la serie suavizada. `X5_Q4.ipynb` Sección 4 (`N`) lo usa con `SPAN_SUAVIZADO_N = 6` (barras H1). Regla general documentada en `docs/plans/plan_x5_alt_v2.md` §3.1: el movimiento de cada uno de los 5 parámetros dinámicos (`N`, `A`, `factor_B`, `K`, `N_EXP`) debe ser suave en el tiempo salvo que el estado del activo cambie de forma sostenida (ej. una caída fuerte de precio en un día) — cada sección de `Q4` define su propio `SPAN_SUAVIZADO_{PARAM}`.

**Motivo:** la revisión visual de `Q4-6` (gate de validación de `N` con Mauricio) mostró `N̂_t` saltando hasta ±70 en una hora en períodos sin novedad real (ej. 15 al 17-oct-2026, BTCUSD) — causado por `x3_drawdown_20`, que resetea seguido contra su máximo rolling de 20 barras, combinado con que la mayoría de `s_t` cae en la zona empinada de la sigmoide. Validado en Mac contra el crash histórico más fuerte de la muestra (BTCUSD, -19% en 24h, jun-2022): con `span=6` el índice sigue llegando a piso/techo en pocas horas (el drawdown real se mantiene extremo muchas barras seguidas), solo se filtra el ruido bar-a-bar — `std` de `|Δ N̂_t|` bar-a-bar bajó de 13.35 a 5.22 con `span=6`.

**Descartado:** rate-limitar `N̂_t` ya calibrado (limitar el cambio máximo por barra con una regla de excepción aparte para movimientos "reales") — más complejo y desacoplado del propio ajuste (`curve_fit` seguiría viendo el índice ruidoso). El EMA causal sobre `s_t` logra el mismo resultado sin reglas de excepción: un drawdown sostenido ya "convence" al EMA en pocas horas por sí solo.

**Validado:** sanity check en Mac con serie sintética (`calibrar_parametro` con y sin `span_suavizado`, confirma que reduce el ruido del índice sin romper el ajuste) y comparación visual EMA vs. original sobre datos reales de BTCUSD (tramo normal + crash jun-2022). Pendiente: re-ejecutar `X5_Q4.ipynb` completo en Windows (`Q4-5`) y que Mauricio revise visualmente el resultado con suavizado antes de validar `Q4-6`.

## 2026-10-17 — X5_Q4/X5_Q5: estándar de documentación "sobre el agua" (modelo del iceberg) y relación Data Scientist Senior / manager

**Decisión:** se establece una separación explícita entre `Q1`/`Q2`/`Q3` (infraestructura de investigación — "bajo el agua": Mauricio no necesita revisar cada celda, solo confiar en que son técnicamente rigurosos y reproducibles) y `Q4`/`Q5` (notebooks de decisión — "sobre el agua": Mauricio se involucra directamente, revisa, cuestiona y decide). A partir de la Sección 4 de `X5_Q4.ipynb`, cada parámetro dinámico se documenta con la secuencia obligatoria Pregunta → Motivación → Metodología → Fundamento matemático → Ejecución → Resultados → Interpretación → Conclusión → Implicancias — explicando ecuaciones, variables, coeficientes y métricas estadísticas (z-score, percentil causal, EMA causal, mínimos cuadrados, R², elasticidad) en lenguaje llano antes/después de cada bloque de código, sin sacrificar rigor matemático. El fundamento matemático se explica en detalle la primera vez que aparece (Sección 4, `N`) y se referencia sin repetir en las secciones siguientes (`A`, `factor_B`, `K`, `N_EXP`) cuando el mecanismo es idéntico — evita duplicar explicaciones, no evita explicar. Mismo estándar aplica a `X5_Q5.ipynb` cuando se construya (también "sobre el agua": compara el resultado económico del parámetro dinámico vs. el estático, tan decisorio como `Q4`). En la conversación con Claude, se adopta además el marco "Data Scientist Senior (Claude) / manager técnico (Mauricio)": Claude diseña y ejecuta la investigación, pero debe explicar conceptos/métricas estadísticas que Mauricio no maneja de formación (no es Data Scientist), sin tratarlo como alguien sin base técnica ni como un experto en la disciplina.

**Razón:** Mauricio puede seguir matemática compleja pero necesita que se le explique el fundamento conceptual de técnicas estadísticas (correlación, significancia, validación cruzada, etc.) para poder cuestionar y decidir sobre la investigación en vez de solo mirar resultados. El estándar debe ser transversal porque `N` es apenas el primero de ~6-7 parámetros dinámicos a investigar — sin un estándar fijado desde el principio, cada parámetro reinventaría su propio nivel de documentación.

**Descartado:** aplicar el mismo nivel de capa pedagógica a `Q1`/`Q2`/`Q3` (duplicaría trabajo sobre notebooks que ya cumplieron su función descriptiva y no son el espacio de decisión) y reescribir `Q4` desde cero en vez de agregar la capa explicativa sobre el código/resultados ya existentes.

**Validado:** aplicado en la práctica sobre la Sección 4 (`N`) de `X5_Q4.ipynb` — reestructurada en subsecciones 4.0-4.8 con el estándar completo — y sobre los encabezados stub de las Secciones 5-8 (`A`, `factor_B`, `K`, `N_EXP`), que ya incorporan la plantilla (qué controla en producción, hipótesis, variables, qué se reportará) a la espera de implementarse una a la vez.

## 2026-10-17 — X5_Q4: estándar "sobre el agua" se extiende a todo el notebook y queda documentado como plantilla reutilizable

**Decisión:** el estándar de la entrada anterior no quedaba aplicado de punta a punta — las Secciones 0-3 (preparación, carga de outputs de `Q1`/`Q2`/`Q3`, alcance, utilidades compartidas) seguían escritas como notas técnicas de script, no como parte del reporte. Se reescribieron esas 4 secciones markdown con la misma narrativa ejecutivo-técnica que ya tenía la Sección 4 (`N`), y se corrigió jerga sin explicar ("Gate de arranque" → "requisito antes de correr este notebook"; "wiring a producción" → "conectar... al sistema de producción real"; "leakage" se mantiene pero con su traducción conceptual entre paréntesis la primera vez que aparece). El estándar completo —filosofía, estructura narrativa, manejo de jerga, ejemplo de referencia— se extrajo a un documento reutilizable: [`docs/context/estandar_reportes_investigacion.md`](estandar_reportes_investigacion.md), para no tener que releer el prompt original al construir `X5_Q5.ipynb` o cualquier parámetro dinámico futuro.

**Razón:** Mauricio señaló explícitamente que la mejora de la sesión anterior no se sentía consistente de principio a fin — las primeras secciones seguían siendo demasiado técnicas. El criterio de éxito es poder leer el notebook completo, sin saltos de tono, como una presentación de investigación.

**Descartado:** implementar en esta misma sesión las Secciones 5-8 (`A`, `factor_B`, `K`, `N_EXP`) o la Sección 9 (resumen consolidado) — siguen *pendientes de implementar* (`Q4-7` en adelante, `docs/tracking/todos.md`), fuera del alcance de este ajuste, que es exclusivamente de documentación/presentación sobre lo ya implementado. También se descartó aplicar el mismo trabajo a `X5_Q5.ipynb` en esta sesión — el notebook todavía no existe y su construcción está bloqueada por `[Q5-1]` (diseño pendiente del backtesting condicional por régimen); el estándar queda documentado para aplicarlo recién cuando se cree.

**Validado:** revisión celda por celda de `X5_Q4.ipynb` completo (30 celdas) y `jupyter nbconvert --to notebook` para confirmar que el notebook sigue siendo JSON válido tras la edición manual del `.ipynb`.


## 2026-10-17 — Identidad única de soporte para OA entre X0 y X1

**Decisión:** `soporte_de_orden` vive en `config.py` y es la única forma de obtener el soporte de una OE/OA; X0 fija las OA con el soporte puro, no con `price_open` (= soporte + spread).

**Razón:** X0 fijaba `price_open` y X1 leía el comment `P0=`; dos niveles distintos para la misma orden hacían que X1 colocara una OE extra a un spread de la OA (ETHUSD, pares a 0.70).

**Descartado (por ahora):** separación mínima entre soportes/OA en X1 como segunda defensa.

## 2026-10-21 — X5_Q5: se prueba la calibración en tres niveles de agregación

**Decisión:** `Q5` compara el ajuste de cada parámetro dinámico (`w`, `punto_medio`, `pendiente`) en tres niveles: por `valor`, por `tipo_valor` (cryptos / acciones) y todos agregados. Detalle en `docs/plans/plan_x5_alt_v2.md` §9.1 y TODO `Q5-3`.

**Razón:** `Q4` calibra solo por activo, con pocos datos por ajuste; agrupar reduce el sobreajuste pero pierde especificidad. No se asume cuál nivel es mejor.

**Descartado:** fijar el nivel a priori; elegir por `R²` dentro de muestra (siempre favorece al más granular).

## 2026-10-23 — X5_Q4: la variable de drawdown de `N` pasa de `x3_drawdown_20` a `drawdown_7d`

**Decisión:** `VARIABLES_N = ['drawdown_7d', 'x3_atr_pct']` en la Sección 4 de `X5_Q4.ipynb`. La columna exportada pasa de `peso_x3_drawdown_20` a `peso_drawdown_7d`.

**Razón:** en BTCUSD (caída ene-feb 2026, 90k a 60k) `q_t` seguía alto en los rebotes, porque `drawdown_20` mira solo 20 horas y se resetea a ~0. En los 6 activos, `falso_sano` (barras en caída profunda con `q_t > 0.5`) bajó de 0.462 a 0.362, `sano_ok` subió de 0.907 a 0.999 y el cambio medio de `q_t` por hora pasó de 0.035 a 0.013. Tabla completa en la Sección 4.1 del notebook.

**Descartado:** `x3_drawdown_50` (mejora poca: `falso_sano` 0.436); `drawdown_30d` (menor `falso_sano`, 0.259, pero la métrica usa el máximo de 30 días y favorece a esa variable, y en GOOGL `w_1` saltó a 0.1). Pendiente: TSLA queda en `falso_sano` ~0.48 con cualquier ventana.


## 2026-10-23 — X5_Q5: diseño del backtesting por recolección aleatoria con control estático pareado

**Decisión:** `Q5` no optimiza dentro del backtest. Cada ciclo completo de backtesting por activo sortea (Sobol o uniforme, en rangos acotados) los coeficientes `{w_i, span, punto_medio, pendiente}` de los 5 parámetros (`N`, `A`, `factor_B`, `K`, `N_EXP`) y los **cambia cada ventana fija (7 días como valor inicial; 3 y 14 como variantes a probar)**. Por ventana se registra `retorno_aleatorio - retorno_estático`, donde el estático es la configuración actual corrida una sola vez sobre las mismas fechas (control pareado, cancela el efecto del mercado de esa ventana). Las órdenes se atribuyen a la ventana en que se abrieron; el modelo recibe además el estado del activo al inicio de la ventana y el efecto de la ventana previa (arrastre de posiciones). Con los registros se entrena después un modelo sustituto (surrogate) coeficientes a diferencia de retorno, y se busca con él la configuración óptima sin nuevos backtests. Métrica: retorno total (se reporta también el drawdown máximo, sin optimizar sobre él). Validación: walk-forward en el tiempo para entrenar y evaluar, más un tramo final por activo que ni el modelo ni la búsqueda ven (se evalúa una sola vez). Varios ciclos completos por activo. `X4_backtester.py` recibe los coeficientes sin reimplementar la lógica de X0/X1.

**Razón:** el retorno de una ventana mezcla el efecto de los coeficientes con el comportamiento del activo esos días; el sorteo aleatorio evita el sesgo sistemático y el control pareado reduce el ruido.

**Descartado:** optimizar durante el backtest (aprendiendo en línea); coeficientes fijos por ciclo completo (pocos registros); control sin pareado con solo covariables de estado (opción B: difícil de separar con poco historial por activo).

## 2026-10-23 — X5_Q5: proceso continuo de vueltas de backtesting, un activo, traspaso a producción con compuerta manual

**Decisión:** el diseño de recolección (entrada anterior de hoy) corre como proceso continuo por activo (se diseña con uno solo). Cada vuelta recorre el backtest desde `FECHA_INICIAL` hasta la última vela disponible al iniciar (la duración de cada vuelta depende del cómputo real y se medirá; la cola nueva de la siguiente vuelta equivale a lo que tardó la anterior). Muestreo: aleatorio en las primeras vueltas; cuando el modelo sustituto (surrogate) valida en datos no vistos, pasa a sortear cerca de las mejores zonas, dejando siempre un porcentaje aleatorio de exploración. Evaluación para promover una configuración: solo sobre la cola nueva posterior a su elección (fuera de muestra); la historia ya vista se usa para entrenar, no para decidir. Traspaso a producción: el proceso escribe la configuración candidata en un archivo aparte; Mauricio la aprueba antes de que X0/X1 (`TIPO_EJECUCION="din"`, `config/active_parameters.json`) la lean; se pasa a automático con reglas de seguridad solo cuando haya historial de que supera al estático en datos nuevos.

**Razón:** cada vuelta reprocesa la misma historia, así que lo único realmente fuera de muestra es la cola nueva; evaluar sobre lo ya visto sobreestima el desempeño. Con dinero real conviene empezar con compuerta humana.

**Descartado:** muestreo guiado desde la primera vuelta (riesgo de quedar atrapado con pocos registros); walk-forward sobre toda la historia como criterio de promoción (contaminación por repetición); tramo reservado fijo (se "quema" con consultas frecuentes); traspaso automático sin compuerta.


## 2026-10-23 — X5_Q4: `SPAN_SUAVIZADO_N` sube de 6 a 12

**Decisión:** `SPAN_SUAVIZADO_N = 12` en `X5_Q4.ipynb` Sección 4 (alpha 0.154).

**Motivo:** revisión visual de `Q4-6`: `N̂_t` caía fuerte, subía poco y aun así volvía a crecer fuerte. Con `w_1=0.9`/`w_2=0.1` (export del 18-oct) el ATR casi no pesa; el problema es la pendiente alta de la sigmoide (elasticidad 68-100 en el punto medio), que amplifica el ruido de `s_t`.

**Descartado:** acotar la grilla de `w_1` (más intrusivo, cambia lo que el ajuste puede elegir).

## 2026-10-23 — X5_Q4: `drawdown_30d` y `w_1 = 0.7` fijo en la Sección N

**Decisión:** la variable de drawdown de `N` pasa de `drawdown_7d` a `drawdown_30d` (columna de la tabla de Q1). `w_1 = 0.7` / `w_2 = 0.3` fijos para los 7 activos (`W1_N`, `grid_pesos=np.array([W1_N])`); ya no se elige por grilla de R².

**Motivo:** BTCUSD ene-feb 2026: con `drawdown_7d` el máximo de 90k sale de la ventana a los 7 días y `q_t` vuelve a ~0.68 con el precio ~30% bajo el máximo. Con `drawdown_30d` sigue adverso hasta fines de febrero (`falso_sano` baja en los 7 activos, `sano_ok` ~igual). `w_1` por R² no mide información económica (el target es el percentil del propio `s_t`) y oscilaba entre extremos (0.9 casi siempre, 0.1 en GOOGL con 30d).

**Descartado:** `drawdown_60d` (recuperación demasiado lenta, `sano_ok` cae en BTC/ETH); rango mínimo de `w_1` en la grilla (sigue sin criterio económico).

**Pendiente:** `w_1`, ventana del drawdown y `span` del suavizado se calibran en Q5 con resultados de backtesting (ver `Q5-2`).

## 2026-10-30 — X1: log por activo de los últimos 1000 reemplazos O0/OE

**Decisión:** `reemplazar_ordenes_espera` registra cada reemplazo (el que imprime la tabla resumen) en `resources/x1/logs/cambios_{VALOR}.jsonl`, una línea JSON por evento, con tope `X1_LOG_CAMBIOS_MAX = 1000` por activo. Foto ampliada: estado ANTES y DESPUÉS (O0/OE/OA), `lista_N`, mtime del JSON de X0, P0/spread/tick del servidor, fallas con retcode, bloqueados y totales de la cuenta.

**Motivo:** el 2026-10-30 las OE de AMZN entre ~224 y ~244 no estaban ni como OE ni como OA tras el gap de la apertura y no quedó rastro de qué las quitó: X1 solo imprime a consola y no detecta OE que desaparecen sin pasar por OA. Con ANTES/DESPUÉS releído de MT5 se puede ver entre qué dos reemplazos desaparecieron.

**Descartado:** registrar los reemplazos abortados por mercado que no acepta órdenes (no se pidió; la tabla resumen es el criterio del evento); registrar también promociones O0→OE de `crear_ordenes_espera` y la poda (multiplica el volumen, sobre todo en cripto); un JSON único reescrito en cada evento (reescribe MBs por evento).

**Pendiente:** los cambios de OE fuera de un reemplazo (promociones, poda, desapariciones por el broker) solo se ven por diferencia entre eventos consecutivos.

## 2026-10-30 — X0: afinar `M` tras converger dentro del bloque de `T_UPDATE_O0`

**Decisión:** en producción (`_optimizar_y_guardar_valor_N` con `tiempo_limite_s`), si la última fase converge antes de agotar el bloque, se repite el optimizador con `M_AFINADO = (100, 300)` (`config.py`) hasta agotar el tiempo. bt/X5 (sin presupuesto) no cambian. `convergio` queda en `True` solo si también convergió con el `M` más fino.

**Motivo:** GOOGL convergía en el bloque 1 de cada hora; los bloques 2-4 usan los mismos datos (la preparación es horaria), arrancan de ese óptimo y terminaban sin cambios en segundos. X1 solo reemplaza OE cuando hay salientes (`lista_N` cambió), por lo que dejaba de reemplazar mientras X0 estaba ocioso. No se confirmó con logs de Windows (los locales son del 2026-09-21 con N=180).

**Descartado:** perturbar soportes al converger (iterated local search): escapa de óptimos locales, pero introduce aleatoriedad y más recambio de OE; se prefirió el barrido determinista. Diagnosticar primero con logs: no se pidió.

**Pendiente:** la ganancia de FO de `M=100/300` puede ser mínima y no cambiar `lista_N`; si tras unas horas en Windows X1 sigue sin reemplazos, retomar la perturbación. `M=300` usa ~5 matrices de `M × n_velas` float64 por worker (~150 MB con 12.000 velas).

**Diagnóstico abierto (GOOGL sin reemplazos en X1):** hipótesis alternativa — con salientes que no tienen entrantes bajo el umbral, `reemplazar_ordenes_espera` sale en silencio y el caso (b) no corre porque `hay_salientes` sigue True. Se agregó un aviso throttled en `X1_trading.py` (`reemplazo_sin_colocables`) para confirmarlo; si aparece, evaluar que (b) corra también cuando el reemplazo no es posible.

## 2026-10-30 — X0: Ctrl+C baja el pool desde el proceso principal

**Decisión:** los workers del `ProcessPoolExecutor` de X0 ignoran SIGINT (`_ignorar_sigint`, `initializer`). Ante `KeyboardInterrupt` el principal setea `stop_event` y llama `_detener_pool` (lee `executor._processes`, `shutdown(wait=False, cancel_futures=True)`, `terminate()` de cada worker) antes del `__exit__` del `with executor`. El entry point espera los hilos con `join(timeout=0.5)` en loop en vez de `join()`.

**Motivo:** en Windows el Ctrl+C llega a todos los procesos de la consola. Los workers morían, el pool quedaba en `BrokenProcessPool` y los hilos de `_ciclo_activo` reintentaban sin que `stop_event` estuviera seteado; el `join()` sin timeout y el `shutdown(wait=True)` previo al `except` dejaban el proceso colgado.

**Descartado:** señal compartida (`multiprocessing.Event`) para que el optimizador corte solo — obliga a cambiar la firma de `_optimizar_y_guardar_valor_N`, que comparten X4/X5; dejar que los workers mueran con Ctrl+C — es el estado roto actual. Matar workers a mitad de bloque no pierde datos: `json_act` y los cache bt escriben con tmp + `os.replace`.

**Pendiente:** `_processes` es API privada de `concurrent.futures` (estable hasta 3.11 en `revenAI`). No se pudo probar en Windows; la simulación en Mac solo cubre el patrón hilos + pool.

## 2026-11-02 — X5_Q4: `N` suma una tercera variable, `ln(vol_alcista_30d / vol_bajista_30d)`

**Decisión:** el índice de `N` pasa de 2 a 3 variables: `drawdown_30d`, `-x3_atr_pct` y `ln_razon_vol_30d = ln(vol_alcista_30d / vol_bajista_30d)` (razón entre la desviación estándar de los retornos log positivos y la de los negativos en 720 barras H1). Razón > 0 (subidas más variables que bajadas) sube `N`; < 0 lo baja. Pesos fijos `PESOS_N = [0.6, 0.2, 0.2]` (antes `w_1=0.7`, `w_2=0.3`). Es la única excepción al límite de 1-2 variables por parámetro (`plan_x5_alt_v2.md` §5); `A`, `factor_B`, `K` y `N_EXP` siguen con 1-2. `calibrar_parametro` recibe `pesos_fijos` y con 3 variables lo exige.

**Motivo:** pedido de Mauricio: que `N` suba cuando el crecimiento es más variable que el decrecimiento y baje en el caso contrario. Las dos columnas ya existían en la tabla de Q1 (`vol_alcista_30d`, `vol_bajista_30d`), no se calcula nada nuevo. Chequeo preliminar con `exp_Q1` (7 activos, Mac): correlación de `z(ln_razon_vol_30d)` con `z(drawdown_30d)` 0.32-0.49 y con `z(-x3_atr_pct)` -0.03 a 0.20 (no es redundante); peso efectivo con `[0.6, 0.2, 0.2]` ≈ `[0.69-0.72, 0.15-0.18, 0.12-0.15]` (el drawdown domina porque está correlacionado con las otras dos); correlación con el retorno log 1h de la misma barra 0.005-0.033 y con el de la barra siguiente -0.019 a 0.009.

**Descartado:** asimetría (skewness) de los retornos (mezcla forma de cola con variabilidad, más ruidosa); razón de medias de subidas/bajadas (mide tamaño medio, no variabilidad); ventanas de 7 y 60 días (30 días iguala a `drawdown_30d`); pesos `0.5/0.25/0.25` y `1/3` cada uno; agregar la variable a Q1 y re-correr Q2/Q3 (ya está en Q1; el chequeo vive en la Sección 4.3.2 de Q4); semidesviación respecto de 0 (habría exigido una función nueva en lugar de reutilizar las columnas de Q1).

**Pendiente:** correr `X5_Q4.ipynb` en Windows y validar (`Q4-6c`/`Q4-6d`), con la celda 4.3.2 como chequeo. Los pesos se calibran en `Q5` junto con `w_1`/ventana del drawdown/`span`. La correlación casi nula con el retorno no invalida la variable (`N` no es una hipótesis de predicción de retorno), pero tampoco es evidencia a favor.


## 2026-11-02 — X5_Q5: todo parámetro dinámico calibra siempre `w_1..w_n`, `span`, `punto_medio` y `pendiente`; ventanas de 30 días fijas

**Decisión:** en `Q5`, cada parámetro dinámico (`N`, `A`, `factor_B`, `K`, `N_EXP` y, si entran, `LAMBDA`, `PERDIDA_MAX`) calibra siempre los pesos `w_1, ..., w_n` (`Σ=1`), el `span` del suavizado, `punto_medio` y `pendiente`, con una búsqueda eficiente (Sobol/uniforme y luego guiada por el modelo sustituto, sin grilla completa). Con `k=1` el peso es 1 y quedan tres coeficientes. Las ventanas de 30 días de `drawdown_30d` y `ln_razon_vol_30d` quedan fijas por ahora.

**Razón:** pedido de Mauricio; evita decidir a mano qué coeficientes se calibran por parámetro.

**Reemplaza:** la lista de `N` en `Q5-2` (`w_1`, ventana del drawdown, `span`) y el "Pendiente" de las entradas del 2026-10-23 (`drawdown_30d`/`w_1`) y del 2026-11-02 (tercera variable). La ventana del drawdown sale de la calibración.

**Descartado:** calibrar la ventana del drawdown (7d/30d/60d) en `Q5`; es discreta y obliga a recalcular la variable. Se reabre solo si se decide.

## 2026-11-02 — X5_Q4: `A` suma `ln_razon_vol_30d` con pesos fijos 0.7/0.3

**Decisión:** `A` pasa de `k=1` a `k=2`: `x3_atr_pct` y `ln_razon_vol_30d = ln(vol_alcista_30d / vol_bajista_30d)`, ambas sin invertir (volatilidad alta y razón > 0 suben `A`), pesos fijos `[0.7, 0.3]` (`PESOS_A`, `pesos_fijos` de `calibrar_parametro`). Rango `(2.0, 20.0)` USD, EMA `span=12` como en `N`.

**Motivo:** pedido de Mauricio, antes de ejecutar la Sección A en Windows (`Q4-8`). El sentido de la razón lo eligió Mauricio entre dos opciones. Chequeo previo en Mac con `exp_Q1` (7 activos): R² 0.63-0.91 y pendiente positiva en todos; la redundancia con el ATR ya estaba medida en 4.3.2 (|corr| ≤ 0.2).

**Descartado:** sentido opuesto (razón < 0 sube `A`): el argumento (si las caídas son las que más se mueven, exigir más distancia al soporte) solo cubre el rol de creación de Órdenes en Espera, no el de activación del trailing; explorar `w_1` por grilla (los pesos se calibran en `Q5`, ver entrada del 2026-11-02 sobre `Q5`).

**Pendiente:** correr `Q4-8` y validar en `Q4-9`. `A` sigue único, sin separar `A_OE`/`A_TRAILING`.

## 2026-11-02 — X5_Q5: backtesting inteligente con coeficientes fijos durante todo el horizonte; reemplaza el diseño por ventanas

**Decisión:** para cada combinación valor × parámetro dinámico (`N`, `A`, `factor_B`, `K`, `N_EXP`, `LAMBDA`, `PERDIDA_MAX`) cada vuelta de backtesting sortea los coeficientes `{w_i, span, punto_medio, pendiente}` y los mantiene fijos desde `FECHA_INICIAL` (2022-01-01) hasta la última vela histórica. Premio de la vuelta = valor de la cuenta de ese valor al final (cerrado + P&L abierto), dividido por el número de velas. Después de cada vuelta se aprende, se corrigen los coeficientes y empieza otra; los valores corren en paralelo (un proceso por valor). Cada vuelta guarda KPIs de performance. Se desarrolla sobre `X4_backtester.py` y `X4B_crear_version_backtesting.py` y sobre las salidas de `Q4`.

**Razón:** pedido de Mauricio. El premio es el resultado económico de la cuenta del valor en todo el horizonte, no una diferencia por ventana.

**Reemplaza:** las dos entradas del 2026-10-23 sobre `Q5` en lo que se refiere a la recolección: coeficientes sorteados cada ventana de 7 días (3/14 como variantes) con control estático pareado, y los ítems `Q5-1`/`Q5-2` de `todos.md`. Los ítems nuevos son `Q5-1` a `Q5-6`.

**Se mantiene:** vuelta continua hasta la última vela, muestreo aleatorio al inicio y guiado después con exploración fija, evaluación para promover solo sobre la cola nueva, traspaso a producción con compuerta manual (2026-10-23); calibrar siempre `w_i`, `span`, `punto_medio` y `pendiente` (2026-11-02).

**Descartado:** ventana configurable con el horizonte completo como caso límite, y mantener el diseño anterior en paralelo; Mauricio eligió solo horizonte completo.

**Riesgos que se asumen:** una observación por valor y vuelta (el diseño por ventanas daba cientos); el caché de soportes de X4 está indexado por `N`, y con `N_t` dinámico cambia en cada recálculo; `μ`/`σ` de `Q4` usan todo el histórico (look-ahead). `Q5-1` mide la duración de una vuelta y resuelve el caché antes de construir.

## 2026-11-02 — X5_Q4: cierre de la fase, pisos y techos en `config_smart.py`, y variables de `K`, `LAMBDA` y `PERDIDA_MAX`

**Decisión:** (1) los pisos y techos de todos los parámetros dinámicos viven en `scripts/config_smart.py`, separados en cripto y acciones, y `X5_Q4.ipynb` los relee en cada corrida; (2) `LAMBDA` usa `(0.05, 0.5)`; (3) `PERDIDA_MAX` usa `drawdown_7d` con `k=1` y rango `(100, 300)` USD; (4) `K` usa `-|ruptura_rango|`; (5) `Q4` se da por cerrado con 7 parámetros, asumiendo la revisión de Mauricio de las salidas.

**Razón:** (1) pedido de Mauricio para moverlos en tiempo real sin tocar código; (2) contiene el valor productivo 0.2; (3) es la variable de evidencia alta y estable en los 7 activos de `Q2` (Pearson medio +0.115 con el retorno de la hora siguiente) que no usa `N`, y la continuación que implica sugiere cortar antes con drawdown profundo; (4) una ruptura al alza y una a la baja son ambas un nivel que no se sostuvo, y el signo invertido deja la pendiente esperada positiva.

**Descartado:** `(0.001, 0.02)` para `LAMBDA` (deja el estático 0.2 fuera de la banda); `x3_atr_pct` para `PERDIDA_MAX` (sin evidencia estable y ya usada en tres parámetros); `ruptura_rango` con signo para `K` (trata la ruptura al alza y a la baja como señales opuestas).

**Hallazgos que quedan abiertos:** la evidencia "alta" de `Q3-4` para `ruptura_rango` (Pearson 0.50) es mecánica: se define con el cierre de la propia barra y coincide con el retorno de esa hora (0.4996 contra -0.003 con la hora siguiente en BTCUSD), así que `K` descansa en la hipótesis, igual que `N_EXP` y `LAMBDA`. `K` es la serie menos suave (cambia 6.8% del rango por barra en promedio, el resto 0.4%-3.6%) y `LAMBDA` la segunda; el `span` se calibra en `Q5`. `PERDIDA_MAX` sigue pausado como posible capa externa de riesgo (`x5_contexto_conversacion.md` §10).

## 2026-11-02 — X5_Q5: parámetros C1/C2, cadencias, cuenta de 3000 USD, aprendizaje con RLM y compuerta por tramo reservado

**Decisión:** (1) los 7 parámetros configurables son de primera categoría (C1) y salen de una función de los de segunda categoría (C2: `span`, `punto_medio`, `pendiente` y pesos `w_i`, normalizados `w̃_i = w_i / Σ w_j`); (2) `N`, `K`, `N_EXP` y `LAMBDA` se recalculan cada `n_velas` velas H1 (`N_VELAS` en `config_smart.py`: 168 crypto, 35 acción) con búsqueda nueva de soportes, y `A`, `factor_B` y `PERDIDA_MAX` en cada vela; (3) cada C1 se lleva al valor permitido más cercano de su grilla (`PASOS_*` en `config_smart.py`); (4) cada valor opera con una cuenta de 3000 USD, `Z = cerrado + P&L abierto`, `lotajes_m = max(1, (Z − 6000) // 3000 + 2)` y `perdida_max_USD = p · Z` por orden abierta, sin escalar por lotaje; (5) tras cada vuelta, Regresión Lineal Múltiple (RLM) del premio del tramo de aprendizaje (`Z_tongo = Z al corte / velas hasta el corte`) sobre los C2 (`GRADO` en `config_smart.py`, 1 por defecto) y Gradient Ascent para mover cada C2, con Sobol en las primeras vueltas; (6) el último tramo de la historia (20% por defecto) no se usa para aprender y es la compuerta de promoción, más confirmación con velas nuevas antes de producción; (7) el stop-out no corta la vuelta; (8) cada valor se calibra de forma independiente y la prueba de tres niveles de agregación (`Q5-6`) queda pausada.

**Razón:** pedido de Mauricio. Las dos cadencias separan lo que cambia el problema de soportes (cada `n_velas`) de lo que solo cambia la ejecución (cada vela). La cuenta de 3000 USD con lotaje y pérdida máxima ligados a `Z` hace que el premio refleje el riesgo real que el sistema tomaría. El tramo reservado permite validar desde ya, sin esperar meses de velas nuevas, y evita juzgar con la misma historia con la que se aprendió.

**Reemplaza:** el sorteo Sobol permanente y el modelo sustituto de `Q5-4`/`Q5-5` (Sobol queda solo al inicio y el aprendizaje pasa a RLM + Gradient Ascent); `X5_CAPITAL_BT = 1_000_000` sin restricción de margen (3000 USD con margen real); `PERDIDA_MAX` en USD fijos (fracción `p` de `Z`, `PERDIDA_MAX_PCT` en `config_smart.py`; `PERDIDA_MAX` en USD se mantiene para que `X5_Q4.ipynb` siga reproducible); el corte de la vuelta por stop-out de `X4_backtester.py:1199-1224`; "cola nueva" como única compuerta (ahora tramo reservado primero y velas nuevas como confirmación); la cadencia fija `X5_RECALC_SOPORTES_CADA = 168` y `delta_recalculo_soportes` en el modo inteligente.

**Se mantiene:** vuelta completa desde `FECHA_INICIAL` con C2 fijos, premio por vela, vuelta estática de control, traspaso a producción con compuerta manual (`Q5-5b`), calibrar siempre `w_i`, `span`, `punto_medio` y `pendiente`.

**Descartado:** movimientos aleatorios locales en vez de Sobol al inicio (Mauricio eligió Sobol); premio fijo 0 y re-capitalización a 3000 USD ante stop-out (Mauricio eligió seguir con la cuenta negativa); escalar `perdida_max` con `volume / MIN_LOTAJES` (lo que describe el comentario de `config.py:234`): en el backtesting inteligente solo importa `p · Z`; grado 2 por defecto (352 coeficientes contra 26 regresores y una observación por vuelta).

**Supuestos y pendientes:** `perdida_max_USD = p · max(Z, 0)` cuando `Z < 0` (evita un umbral negativo que cierre posiciones en ganancia), a confirmar en `Q5-3`; `N_VELAS['accion'] = 35` asume ~7 velas H1 por día × 5 días, sin verificar; los pasos por defecto de `PASOS_*` los ajusta Mauricio; falta definir si `lotajes_m` fija el volumen al crear la Orden en Espera o al activarse (`Q5-1`); el comentario de `config.py:234` y `pars_configurables.md` no coinciden sobre cómo escala `PERDIDA_MAX` con el lote (`Q5-1` lo verifica). Detalle en `docs/plans/plan_x5_alt_v2.md` §9.

**Registro y ejecución (agregado por Mauricio, mismo día):** toda vuelta registra siempre sus datos (`{valor}_vueltas.csv`, `{valor}_seguimiento.csv`, `{valor}_aprendizaje.csv` en `resources/x5_alt/q5/`, más lo que ya escribe X4) y, cada `n_velas` después de la búsqueda de soportes, imprime un resumen con status, cerrado, P&L abierto y demás (formato en `plan_x5_alt_v2.md` §9.10). Los 7 valores corren en paralelo, un proceso por valor, sin sincronizarse entre sí (§9.11). **Pendiente:** CPU y memoria de los 7 procesos a la vez y retención de las curvas de `equity` (`Q5-1` y `Q5-3`).

## 2026-11-03 — X5_Q5-1: script nuevo sobre X4, lote al crear la OE, reglas de X1 con `m > 1` e inicio fijo del backtest

**Decisión:** (1) el backtesting inteligente es un script nuevo (`X4S_backtesting_inteligente.py`, nombre provisional) que importa de `X4_backtester.py`; (2) `lotajes_m(Z)` se fija al crear la Orden en Espera (OE); (3) con `m > 1`, X4 sigue las reglas de X1: `A`, `B` y `distancia_ok` invariantes en precio (escalan por `m = lote / MIN_LOTAJES`, `distancia_ok` con `MIN_LOTAJES`), y `PERDIDA_MAX` realizada `p · max(Z, 0)` por orden, con `p · Z / m` como valor a entregar a X1; (4) el backtest parte siempre el 2022-03-01 (`FECHA_INICIO_BT`, 60 días de calentamiento) y las búsquedas de soportes usan datos desde `FECHA_INICIAL` (2022-01-01); (5) la intra-vela se siembra por `(valor, ts)`.

**Razón:** (1) mantiene intacto el flujo de recolección de X5 (`--x5`) y respeta el principio de que X4/X5 importan y no duplican; (2) es lo que hace X1: el buy limit lleva su volumen al colocarse, y cada OE/OA de X4 ya guarda `'lote'`; (3) X1 escala los tres por `m` (`X1_trading.py:898-902`, `:962-967`) y X4 no escala nada, así que solo coincidían con `m = 1`, el caso de toda la recolección de X5; el `p · Z` realizado mantiene lo decidido el 2026-11-02; (4) la ventana de X0 crece desde `FECHA_INICIAL`, así que partir el backtest en esa fecha deja el cold start sin datos; (5) sin semilla, dos vueltas con los mismos C2 dan premios distintos.

**Descartado:** modo `--smart` dentro de `X4_backtester.py` y versión creada con `X4B` (plantilla fija de 2 activos, sin MSFT, una carpeta por vuelta); fijar el volumen al activarse a Orden Abierta (X1 tendría que cancelar y recolocar las OE cada vez que cambia `Z`).

**Correcciones de documentación:** `pars_configurables.md` decía que `A` y `PERDIDA_MAX` comparan contra `L` real sin escalar; el código de X1 escala por `m`. `X5_RECALC_SOPORTES_CADA` no lo usa X4 (usa `delta_recalculo_soportes`).

**Pendiente:** cuántas vueltas por valor son aceptables (depende de la duración medida en Windows); `p · Z / m` coincide con X1 solo en posiciones abiertas con el `m` vigente, a revisar en `Q5-5b`.

## 2026-11-03 — X1: etapa 1 del reemplazo de OE se coloca de menor a mayor

**Decisión:** en `reemplazar_ordenes_espera`, el 20% de mayor precio de las colocables (`tanda_20`) se coloca de menor a mayor en vez de mayor a menor. El resto del flujo (probe, eliminación de salientes de mayor a menor, 80% restante de mayor a menor) no cambia.

**Razón:** mientras corre la etapa 1 las salientes siguen vivas, y las entrantes nuevas quedan a pocos USD de una saliente por el warm start de X0. Colocando la más alta al final, la entrante más cercana al precio convive con la saliente más alta solo el rato entre su colocación y la eliminación inmediatamente posterior, en vez de toda la etapa 1. Motivado por dos OE pegadas de BTC que pasaron a OA juntas. La cobertura cerca del precio no se pierde: las salientes siguen vivas hasta la etapa 2.

**Descartado:** cancelar la saliente vecina justo antes de colocar cada entrante (reabre el hueco de cobertura si la colocación falla después de cancelar, el problema que se resolvió el 2026-09-29); gate de separación mínima respecto de OA/OE vivas (ataca la fuente persistente de pares OA+OE pegados, no la ventana temporal; pendiente si el log de Windows muestra que ese fue el caso).

**Efecto lateral:** las entrantes más bajas del 20% quedan ahora más rato junto a sus salientes vecinas, que se cancelan al final. Están más lejos del precio, así que el riesgo de ejecución simultánea es menor.

**Validado:** `python3 -m py_compile X1_trading.py`. Sin test en vivo (requiere MT5, no disponible en Mac).

## 2026-11-03 — X0/X4: saltos en el optimizador de soportes, tope de 15 min en X4 y `--reset` que limpia la versión

**Decisión:** (1) `nuevo_optimizador_2` suma a la búsqueda local entre vecinos un movimiento de salto: `M_SALTO = 60` candidatos repartidos en todo `[p_min, p_max]` por soporte libre; se elige el mejor entre local y salto. Las órdenes activas (OA) son soportes fijos que entran a la FO pero ya no limitan a los libres; `dic_N` se reordena tras cada cambio solo para indexar. Aplica a X0 en vivo y a X4/X5 (un solo código, X4 importa de X0). `M_SALTO = 0` lo desactiva. (2) X4/X5: cada búsqueda de soportes (cold start incluido) tiene un tope de `X4_TIEMPO_MAX_BUSQUEDA_SOPORTES_MIN = 15` min, contando la preparación; la fase gruesa (M=5) tiene su propio tope de 9 min (`X4_TIEMPO_MAX_FASE_GRUESA_MIN`) y la fina (M=30) usa lo que quede hasta los 15; al agotarse conserva la mejor solución hallada y no corre los barridos `M_AFINADO` (solo en vivo). (3) `--reset` en modo versión vacía `resources_{version}` completo (checkpoint, trades, events, equity, caché de soportes y logs); no toca el log global de X0 ni los `salida_*.txt`.

**Razón:** (1) el optimizador solo movía cada soporte entre sus vecinos en el orden de precios y las OA actuaban como paredes: tras una caída fuerte con 30 OA en la zona baja, los 150 soportes libres quedaron encerrados sobre la OA más alta y no hubo soportes en el precio actual (V4, BTCUSD, 2022-03 a 2023-01: `OE=0` y `trades=0` por meses, FO −1,45 dominada por `cv(H_n)` = 7,24 por el hueco entre `p_min` y el soporte más bajo). La FO es independiente del orden; solo el generador de candidatos lo imponía. (2) la duración de una vuelta de Q5 depende de cuánto tarda cada búsqueda. (3) el caché `_bt.json` está indexado por fecha y sirve de warm start incluso con `--reset`, y los CSV/JSON se seguían agregando.

**Descartado:** resembrar soportes en la zona descubierta (sigue habiendo orden entre soportes; hay que fijar cuántos y cuáles); "saltos ordinales" (cada libre se mueve entre sus vecinos libres, las OA solo en la FO): más simple y más rápido (989 s) pero converge más lento, FO −0,214 contra −0,052 de los saltos globales con 100.000 cambios (con 28 soportes bajo 33.026 contra 79); dejar el comportamiento como estaba.

**Validado** (BTCUSD, estado de V4 al 2023-01-10, 30 OA fijas, precio 17.200, misma semilla): base `FO −1,4479`, 0 soportes bajo 33.026, 0 activables; saltos globales (100.000 cambios, 1.972 s) `−0,0518`, 79 bajo 33.026, 19 en 16–20k, 6 activables; con el tope real de 15 min (`_procesar_valor_N`, 900 s) `−0,1910`, 31 bajo 33.026, 8 en 16–20k. Ninguna variante converge: las tres agotan `MAX_CAMBIOS` y gran parte de los cambios son microajustes (la base mejora 4·10⁻¹⁰ en 100.000 cambios).

**Pendiente:** con el tope de 15 min solo, la fase M=5 consumía casi todo el tiempo en microajustes y la fina M=30 casi no corría (FO −0,191 contra −0,052). Por eso se agregó el tope de 9 min a la fase gruesa (decisión de Mauricio, 2026-11-03); no probado todavía, solo `ast.parse`. Sigue disponible el criterio de parada por tasa de mejora (ítem S7 de "Definir si hacer") si 9 min de ruido resulta mucho. Además, un corte por tiempo hace que el resultado dependa de la velocidad del equipo (relevante para la reproducibilidad de Q5-3).

## 2026-11-04 — X5_alt_v2 (Q5): la estructura de variables de cada C1 es un dato y puede cambiar entre vueltas

**Decisión:** (1) el máximo de variables por parámetro es tentativo (puede haber 3, 4 o más); (2) la lista de variables de cada C1 sale de un archivo de estructura con todas las variables que alguna vez usó y cuáles están activas; (3) agregar una variable entra con `w = 0` (función idéntica a la anterior), quitarla fija `w = 0`, cambiarla es agregar y quitar; en esos tres casos las vueltas anteriores siguen siendo observaciones válidas de la Regresión Lineal Múltiple (RLM); (4) solo redefinir una variable que se queda (fórmula, ventana, `piso`/`techo`, forma de la sigmoide) crea una `version_estructura` nueva, con arranque por bloques, variable indicadora de versión y los premios viejos como benchmark. Detalle en `plan_x5_alt_v2.md` §9.12.

**Razón:** el sistema aprende sobre los C2 (`w_i`, `span`, `punto_medio`, `pendiente`), atados a variables concretas. Si cambiar variables obligara a empezar de cero, cada ajuste de estructura costaría todas las vueltas acumuladas (una observación por vuelta contra 26 o más dimensiones). Como la función usa `w̃_i = w_i / Σ w_j`, un peso en 0 desactiva una variable y el modelo anterior queda contenido en el nuevo.

**Descartado:** cambiar de variable como reinicio completo de Sobol; poner un pool de variables por C1 desde el inicio para que el aprendizaje elija (sube las dimensiones sin evidencia y va contra elegir variables con argumento); decidir los cambios de variables con el premio del tramo reservado (dejaría de ser fuera de muestra).

**Pendiente:** cuántas vueltas de exploración requiere una variable nueva antes de volver al Gradient Ascent (se mide); medir si las filas de una versión anterior ayudan o agregan ruido en el caso de redefiniciones.

## 2026-11-05 — X1: las OE tocadas con la sesión cerrada las elimina el bróker; X1 solo lo registra

**Decisión:** (1) X1 no cambia su manejo de pre-market: sigue usando `mercado_abierto` (`trade_mode` + tick fresco) y no importa `market_status.py`. (2) Se agrega `_registrar_eliminadas_broker`: cada `X1_ELIMINADAS_BROKER_CADA_S` = 60 s lee `mt5.history_orders_get` de las últimas `X1_ELIMINADAS_BROKER_VENTANA_H` = 24 h y guarda las buy limit canceladas/rechazadas/expiradas cuyo comment trae un motivo entre corchetes en `resources/x1/logs/eliminadas_broker_{VALOR}.jsonl` (tope `X1_LOG_CAMBIOS_MAX`), deduplicando por ticket.

**Razón:** el 2026-11-05 el precio de TSLA cayó de 383 a ~352 y 10 OE (361,68 a 381,55) desaparecieron sin convertirse en OA. El historial de MT5 las muestra canceladas con `[session closed]`, cada una al ser tocada entre las 06:00 y las 09:38 hora NY: con la sesión de trading cerrada (pre-market y los primeros ~10 min de la sesión regular; la primera ejecución exitosa fue a las 09:40:22) el bróker no puede abrir la posición y elimina la orden en vez de dejarla pendiente. El 2026-11-04 hubo otras 10 en el mismo patrón (gap 397 a 382), no verificable porque el historial exportado parte tras ese hecho. X1 no lo sabía: sus logs solo registran cancelaciones propias.

**Descartado:** cancelar las OE cercanas al precio antes de las 04:00 NY y recrearlas tras la apertura (el estado final es el mismo: los soportes quedan como O0 sobre el precio, y se suma riesgo y operaciones); reconstruir las entradas con órdenes de mercado al abrir (cambia la semántica de entrar en el soporte); tratar el vacío como falla de X0 o del gate `_distancia_ok` (los logs muestran que los soportes existían y que las OE estaban colocadas la tarde anterior).

**Distinción útil:** las notificaciones "No se puede ejecutar la orden pendiente" del 2026-11-05 a las 12:51-12:53 (hora Chile; seis activos, incluidos BTCUSD y ETHUSD) son otro mecanismo, probablemente margen libre negativo: esas órdenes siguen pendientes, no se eliminan.

**Pendiente:** confirmar el margen con el Diario de MT5 de esa hora; la cuenta ronda 986-995 entre órdenes pendientes y posiciones, cerca de un tope de ~1000 que no está confirmado.

**Validado:** `python3 -m py_compile X1_trading.py config.py` y prueba en Mac con MT5 simulado sobre el historial real exportado: detecta exactamente las 10 OE, sin falsos positivos entre las ~760 restantes, respeta el throttle y no duplica tras un reinicio. Sin prueba en vivo (requiere MT5): falta confirmar en Windows que `history_orders_get` devuelve el comment con el sufijo.

## 2026-11-10 — X5_alt_v2 (Q5-1b): se descarta la comparación del resumen de V4 contra el print antiguo

**Decisión:** se elimina el ítem `Q5-1b` del TO DO. No se reconstruye el tramo 2022-12-27 a 2023-01-10 de la corrida completa de V4 y la sección NUEVO de `scripts/resumen_v4_ene2023.txt` queda marcada como descartada. La corrida de medición de `Q5-1` terminó el 2026-11-06 (hecha en Mac, BTCUSD hasta 2026-11-03 18:00, sin stop-out).

**Razón:** Mauricio juzgó que la comparación antiguo/nuevo ya no es relevante. Además la consola de la corrida se perdió, así que el desglose por búsqueda (duración y cortes por el tope de 15 min) no se podía recuperar de todos modos.

**Descartado:** reconstruir el tramo desde `trades.json`, `events.json` y `equity_global.csv`. Los archivos de la corrida siguen en `resources/x4/versionV4/resources_V4/` por si se retoma; queda un respaldo en el scratchpad de la sesión.

## 2026-11-10 — X5_alt_v2 (Q5-1/Q5-4): 16 vueltas Sobol para comenzar

**Decisión:** el bloque inicial de muestreo Sobol por valor es de 16 vueltas (el plan sugería 32). `Q5-1` se cierra con la medición de una vuelta: unas 56 h de reloj (Mac, BTCUSD, `N` = 180 fijo), con 245 búsquedas de soportes de unos 13,8 min en promedio, cerca del tope de 15 min.

**Razón:** con ~56 h por vuelta, 32 vueltas serían unos 75 días por valor; 16 son unos 37 días y dan una primera lectura antes de comprometer el doble.

**Consecuencia abierta:** 16 vueltas no superan los 27 coeficientes de la Regresión Lineal Múltiple (RLM) de grado 1, así que a las 16 no se pasa a RLM de forma automática. Se decide después, con las 16 vueltas a la vista (análisis descriptivo de `Q5-7`): seguir con Sobol hasta 32 o pasar a RLM con regularización ridge. Queda registrado en el ítem `Q5-4` y en `plan_x5_alt_v2.md` §9.5.

**Descartado:** mantener 32 como bloque inicial.

## 2026-11-10 — X5_alt_v2 (Q5-2): `μ`/`σ` causales (ventana expansiva), rangos de sorteo cerca de `Q4`, pasos actuales

**Decisión:** (1) en el backtest `μ` y `σ` de cada variable se recalculan en cada vela con solo los datos hasta `t` (ventana expansiva), no con todo el historial; (2) el sorteo Sobol de los C2 se hace cerca de la calibración de `Q4`, no en rangos anchos; (3) se mantienen los `PASOS_*` actuales de `config_smart.py`. El rango de `PERDIDA_MAX_PCT` queda para `Q5-3`.

**Razón:** (1) con `μ`/`σ` de todo el histórico, el backtest de marzo de 2022 usaría datos de 2026 que aún no existían (look-ahead) y el premio saldría inflado. (2) 16 vueltas en 26 dimensiones, a ~56 h cada una, no alcanzan para cubrir rangos anchos: se gastarían en configuraciones inútiles (ej. `pendiente` casi 0).

**Descartado:** fijar `μ`/`σ` con un tramo inicial (ese tramo también mira el futuro y 2022 fue un año atípico para BTC); sorteo en rangos anchos.

**Consecuencia:** los `μ`/`σ` congelados de `Q4` ya no se usan en el backtest; quedan solo para la prueba de `Q5-2` que reproduce las columnas `*_hat` de `Q4`. El archivo de estructura de §9.12 guarda nombre, signo, ventana y estado activo de cada variable, pero no `μ`/`σ`.

## 2026-11-14 — X5_alt_v2 (Q5-3): cuenta de la vuelta, tramo reservado, curvas y registro

**Decisión:** (1) la vuelta estática de control usa `p = 0.067` fijo (`P_ESTATICO`), con la misma semántica `p · Z` que la dinámica; (2) `perdida_max_USD = p · max(Z, 0)`; (3) el tramo reservado es el último 20% de las velas y el corte es por número de velas, no por fecha (`FRACCION_RESERVADA`); (4) se conservan completas las curvas de `equity` de la vuelta estática y de las 3 con mejor premio de aprendizaje (`CURVAS_MEJORES`), del resto solo se borran los `equity_*.csv`; (5) `N_VELAS` queda en 168 (crypto) y 35 (acción), sin cambios, la de acciones sigue sin confirmar en Windows.

**Razón:** (1) parte igual al estático actual de 200 USD sobre 3000 USD. (2) un umbral negativo cerraría incluso posiciones en ganancia. (3) en una vuelta de ~42.000 velas el corte por velas es exacto y no depende de huecos de datos. (4) ~5 MB de `equity` por vuelta, unas 30 vueltas por valor y 7 valores serían ~1 GB. (5) sin evidencia para moverlos.

**Decisiones de implementación (Claude):** la vela donde se recalculan los soportes queda congelada, como en X4 (la búsqueda ya vio su cierre); `A`, `B` y `p` de la vela `t` salen de la fila `t-1` (lo que se conoce al abrirla), `N`/`K`/`N_EXP`/`LAMBDA` de la fila de la vela donde se busca; la vuelta termina en la última fila de la tabla de `Q1` (hoy 2026-10-17 en BTCUSD) para no operar con C1 congelados; con `N` dinámico se copia al caché del `N` nuevo la última solución del `N` anterior, que X0 recorta o completa (el warm start no se pierde); la búsqueda y la intra-vela se siembran por `(valor, ts)`; lo que imprime X4 va a `x4.log` de la vuelta y a pantalla solo el resumen por bloque; `version_estructura` es la combinación de versiones de los C1 (agregar una variable no la cambia).

**Descartado:** extraer el paso por vela de `ejecutar_backtest` (`_procesar_candle` ya es la unidad reutilizable); modo `--smart` en X4; reutilizar el caché de soportes entre vueltas (las haría depender del orden en que corren).

**Consecuencia abierta:** `premio_aprendizaje = Z al corte / velas` incluye los 3000 USD iniciales y `premio_reservado` no, así que no son comparables tal cual (ver `plan_x5_alt_v2.md` §9.6). La reproducibilidad exacta solo vale si ninguna búsqueda toca el tope de 15 min; en una vuelta completa con `N = 180` es lo esperable (13,8 min promedio), y habrá que mirarlo con las réplicas de `Q5-4`.

**Validado:** `python scripts/test_x4s_backtesting_inteligente.py` (10 pruebas sobre BTCUSD real, N = 20) y `python scripts/test_x5_alt_funciones.py` (14). Con `m = 1`, X4 nuevo y anterior dan estado, trades y eventos idénticos sobre una serie sintética de 900 velas. Sin prueba de una vuelta completa, de acciones ni en Windows.

## 2026-11-14 — X5_alt_v2 (Q5-3): las duraciones se miden en tiempo de cómputo, no de reloj

**Decisión:** la `duracion` de cada búsqueda de soportes (`_procesar_valor_N`, `X0_data_supports.py`) y la duración y el ETA de la vuelta (`X4S_backtesting_inteligente.py`) usan `time.monotonic()`. El log de convergencia de X0 (`resources/x0/logs`) conserva `time.time()` en sus marcas de inicio y fin. El resumen en pantalla rotula `A`, `B` y `p` como promedios del bloque y el umbral como el de la última vela.

**Razón:** la corrida corta de BTCUSD (1.080 velas, 2026-11-14) marcó 406 min de reloj, pero el Mac estuvo suspendido casi todo el tiempo (`pmset -g log`: despierto unos 70 min). El tope de 15 min por búsqueda ya usaba `time.monotonic()`, que en macOS no cuenta la suspensión, y la duración reportada usaba `time.time()`, que sí: cinco de siete búsquedas marcaron entre 1.988 y 8.463 s sin que el tope las cortara. Con la misma medición, las 56 h del 2026-11-06 pueden incluir suspensión y no sirven para dimensionar las vueltas de `Q5-4`.

**Descartado:** reportar ambos relojes (ruido en el resumen); cambiar el log de convergencia (sus marcas son fechas reales y sirven para detectar pausas).

**Consecuencia:** la duración medida en `Q5-1` queda pendiente de repetir con cómputo real; la vuelta completa de `Q5-3` la entrega. Recomendado correr con `caffeinate -i`, enchufado y con la tapa abierta.

**Registro adicional:** al cerrar, cada vuelta escribe `resources/x5_alt/q5/{valor}/{vuelta}/resumen.json` (`escribir_resumen_json`, `X4S_backtesting_inteligente.py`): fila de la vuelta, resumen final, tiempos de cómputo y de reloj (la diferencia es la pausa), cada búsqueda de soportes, cada bloque, equity de fin de mes, entorno (commit, equipo) y config vigente. Pensado para revisar una vuelta sin la consola. Si la vuelta se corta a medias no se escribe; `{valor}_seguimiento.csv` sí queda con los bloques hechos.

## 2026-11-15 — X5_alt_v2 (Q5-3): X4S se puede reanudar

**Decisión:** `X4S_backtesting_inteligente.py` escribe `{valor}/{vuelta}/estado_x4s.pkl` al inicio de cada bloque (después de la búsqueda de soportes) y `--reanudar` lo carga y sigue desde la vela siguiente. Guarda el estado completo (X4, series vela a vela, retornos, búsquedas, contadores) más el tamaño de los archivos que crecen por vela; al reanudar trunca `equity_*.csv`, `trades.json`, `events.json`, las filas de la vuelta en `{valor}_seguimiento.csv` y las claves del caché de soportes posteriores al snapshot. Una huella de los C1, la semilla y la cuenta impide reanudar con insumos distintos. `--reanudar` con carpeta vacía o inexistente empieza una vuelta nueva (para que el lanzador de `Q5-4` lo pase siempre); con datos y sin snapshot falla.

**Razón:** una vuelta dura 40–55 h y la primera (BTCUSD `q4_s0`) no se podía retomar: X4S solo guardaba `checkpoint.json` al terminar y nunca lo cargaba, y ese archivo no tiene las series ni los registros de la vuelta. Un corte a las 30 h obligaba a empezar de cero.

**Descartado:** reconstruir las series desde `trades.json`/`equity_global.csv`/`seguimiento.csv` al reanudar (frágil: un corte entre dos escrituras los deja desfasados); reutilizar `checkpoint.json` de X4 (no cubre lo que X4S agrega). Pickle en vez de JSON: el estado lleva claves float, `Timestamp` y arrays de numpy que JSON no devuelve tal cual, y el archivo es local y propio.

**Consecuencia:** la vuelta reanudada da el mismo resultado que la ininterrumpida (equity, trades, eventos, caché y seguimiento idénticos en las pruebas) porque las semillas salen de (semilla, valor, ts); solo difieren las búsquedas cortadas por el tope de tiempo. Se pierde el bloque en curso. Las vueltas lanzadas antes de este cambio no tienen snapshot y no se pueden reanudar. Pruebas: `test_reanudar_*` en `scripts/test_x4s_backtesting_inteligente.py`.

## 2026-11-15 — Tope de tiempo de la búsqueda de soportes en X4/X5: 15 → 6 min

**Decisión:** `X4_TIEMPO_MAX_BUSQUEDA_SOPORTES_MIN` pasa de 15 a 6 (Mauricio) y `X4_TIEMPO_MAX_FASE_GRUESA_MIN` de 9 a 3,6 (Claude: misma proporción, 60 %). Con la fase gruesa en 9 > 6 min se habría comido todo el presupuesto y la fase fina (`M`) nunca habría corrido.

**Razón:** en la vuelta `q4_s0` de BTCUSD casi todas las búsquedas llegaban al tope de 15 min (900 s, "cortada por tope de tiempo"), así que el tope manda sobre la duración de la vuelta (242 bloques × 15 min ≈ 60 h de búsqueda; con 6 min ≈ 24 h).

**Consecuencia:** las búsquedas cortadas conservan una solución menos refinada (FO final peor) y, como el corte depende del reloj, la reproducibilidad exacta solo vale si ninguna búsqueda lo toca. Las vueltas hechas con 15 min (`q4_s0`) no son comparables con las nuevas. Se recomienda mirar `n_busquedas_cortadas` y la FO final de las primeras vueltas antes de fiarse del aprendizaje.

## 2026-11-17 — X5_alt_v2 (Q5): el aprendizaje pasa de vueltas completas a ventanas semanales

**Decisión:** (Mauricio) el aprendizaje de los C2 se hace con **ventanas**: una semana de backtest que parte en `t*`, con cuenta nueva de 3000 USD, `lotajes_m = 1`, una sola búsqueda de soportes en `t*` (tope de 10 min) y label `Y = cerrado + P&L abierto − 3000`. Los `t*` se eligen por bisección sobre `[0, T]`, con `T = T_tot − semana` (0 y `T`, `T/2`, `T/4` y `3T/4`, …); los C2 salen de Sobol al comienzo y del aprendizaje después. Cada ventana registra además el retorno porcentual medio y la desviación estándar de los retornos porcentuales de cierre de la semana. **Sin vuelta completa**: la validación es fuera de muestra por `t*` (20% de las ventanas reservado; la cola temporal con una semana de margen de esta entrada fue reemplazada el 2026-11-18, ver abajo; estático y `Q4` corridos en esas mismas ventanas). Reemplaza el aprendizaje de `Q5-4`/`Q5-5` y `plan_x5_alt_v2.md` 9.5/9.6; ítems `Q5-3c`, `Q5-4`, `Q5-5` reescritos.

**Razón:** una vuelta completa son 40–55 h por una observación contra 26 C2 (32 vueltas ≈ 75 días por valor); una ventana son ~10–12 min y cientos de observaciones por valor. La bisección deja cobertura pareja en cualquier punto de corte.

**Descartado:** conservar la vuelta completa como validación del candidato (Mauricio eligió reemplazarla); correr ambos esquemas en paralelo como ítem aparte.

**Consecuencia abierta:** (1) no se ejercitan `lotajes_m(Z)` dinámico, `N_VELAS` ni la composición de ganar temprano; (2) cómo entran `ret_medio` y `ret_vol` al modelo queda por definir (controles aditivos o interacciones C2 × régimen); se miden después de `t*`, así que no sirven para elegir C2 en producción salvo estimándolas; (3) pendiente decidir si se cierra `Q5-3` sin la vuelta completa en Windows; (4) la ventana de acciones (7 días de calendario, 35–50 velas) y `ret_vol` como desviación estándar muestral, confirmados el 2026-11-18; (5) el esquema vuelve a una ventana de 7 días como la descartada el 2026-11-02, ahora con `t*` por bisección, cuenta nueva y variables de mercado registradas.

## 2026-11-18 — X5_alt_v2 (Q5): 20% de las ventanas al azar y validación cruzada, en vez de cola temporal

**Decisión:** (Mauricio) el conjunto reservado es el 20% de las ventanas (no el último 20% del calendario), elegido al azar con semilla fija entre los `t*` de la bisección. Además se usa validación cruzada (cross-validation) de 5 pliegues, con 20% al azar cada uno, sobre las ventanas de aprendizaje para elegir la penalización ridge y el `GRADO` de la RLM (reajusta solo la RLM, sin backtests extra). La compuerta (candidato contra estático y `Q4`) se evalúa solo en las ventanas reservadas. (Claude, por defecto) se excluyen del aprendizaje las ventanas que se solapen en velas con una reservada.

**Razón:** lo que importa para la validación es el número de registros fuera de muestra, no la fracción del calendario; con un tramo final de ~8 ventanas el ruido de `Y` es alto y se valida en un solo régimen.

**Descartado:** cola temporal del último 20% con una semana de margen (propuesta del 2026-11-17).

**Consecuencia abierta:** al ser al azar, la validación no mide el desempeño hacia adelante en el tiempo, solo dentro de la historia 2022–2026; solo queda eso y la confirmación con velas nuevas de `Q5-5b`. Semanas vecinas comparten régimen, así que la estimación puede salir algo optimista aun sin solape de velas.

## 2026-11-18 — X5_alt_v2 (Q5): arranque solo con BTCUSD y KPIs de truncamiento de la ventana

**Decisión:** (Mauricio) el aprendizaje por ventanas arranca solo con BTCUSD; los demás valores se lanzan después, midiendo antes CPU y memoria. Cada ventana registra `frac_oa_abiertas_cierre` y `sin_trades`; el largo de la ventana (`VENTANA_DIAS = 7`) se revisa con esos datos. Pospuestos para después de ver resultados: criterio de "no hay señal" de la RLM y tratamiento de las colas pesadas de `Y`.

**Razón:** una semana trunca el ciclo de las órdenes (OE sin llenar dan `Y = 0`; OA abiertas se valoran a mercado sin cerrar su trailing stop) y premia la rotación rápida; medirlo cuesta una columna. Con un solo proceso no hay competencia por CPU contra el tope de 10 min.

## 2026-11-18 — X5_alt_v2 (Q5): ventanas sin tope de órdenes ni umbral por tramos (Q5-3b aplazado)

**Decisión:** (Mauricio) por ahora las ventanas corren sin tope de órdenes activas ni umbral de pérdida por tramos de `lotajes_m`. `Q5-3b` queda aplazado y `Q5-3c` ya no depende de él. (Claude, a confirmar) `PERDIDA_MAX` sigue siendo un C1 aprendido y rige como en `Q5-3`: `p · max(Z, 0)` por orden. Confirmado también que `ret_medio` y `ret_vol` son siempre de la ventana misma (retornos hora a hora, de `t*` a `t*+7 días`), nunca de los 7 días previos a `t*`.

**Razón:** Mauricio aún no define qué hacer con el riesgo por cuenta; con `Z ≈ 3000` y `lotajes_m = 1` el umbral por tramos casi coincide con `p · Z`, así que lo que se difiere es sobre todo el tope de órdenes.

**Consecuencia abierta:** `Y` no tiene cota inferior: una semana de caída fuerte puede abrir decenas de Órdenes Abiertas (OA), como las 45 del bloque 9 de BTCUSD, y dar un `Y` muy negativo que domine la RLM (ver las colas pesadas pospuestas en `Q5-5`). Como `ret_medio` y `ret_vol` se miden después de `t*`, no sirven para elegir C2 en producción salvo estimándolas.

## 2026-11-18 — X5_alt_v2 (Q5-3b): tope de Órdenes Abiertas por cuenta, `r = 0,5` fijo y umbral por tramos

**Decisión:** (Mauricio) se retoma `Q5-3b`. Umbral de pérdida por tramos, `perdida_max_USD = p · 3000 · m` (`m = lotajes_m(Z)`), en vez de `p · Z` continuo. Tope de Órdenes Abiertas (OA) `máx. OA = r · Z / umbral` con `r = 0,5` fijo en `config_smart.py` (no es un C1, el sorteo Sobol se mantiene en 26 dimensiones). El tope cuenta solo las OA: se mantiene la escalera de Órdenes en Espera (OE) y se cancelan al llenarse el cupo. Bajo `Z ≈ 264` (umbral 132 USD / 0,5) el tope da 0 y la cuenta deja de operar.

**Razón:** con `p · Z` el riesgo se medía por posición, no por cuenta: en el bloque 9 de BTCUSD (2022-05-03) había 45 OA con umbral de 81 USD (3.645 USD posibles contra `Z = 1.759`). `r` es un peor caso: si todas las OA permitidas llegaran a su umbral a la vez, la pérdida sería como máximo `r · Z`; no liquida nada por sí mismo.

**Descartado:** `r = 1,0` (peor caso cercano a toda la cuenta); `r` como C1 aprendido (27 dimensiones); contar OA + OE contra el tope (límite duro, pero reduce la escalera de ~100 niveles de OE a unos pocos).

**Reemplaza:** el aplazamiento de `Q5-3b` del mismo día (ventanas sin tope ni umbral por tramos): las ventanas de `Q5-3c` corren con ambos. Implementado y probado en X4/X4S (19/19 y 14/14 pruebas).

**Consecuencia abierta:** al contar solo OA, una vela que cae a través de muchos soportes llena varias OE a la vez y puede pasarse del tope; el tope solo bloquea OE nuevas y cancela las colocadas, no cierra las OA abiertas. X1 no se toca hasta `Q5-5b` (hoy `lotajes_m(Z)` y el umbral solo existen en X4/X4S).

## 2026-11-18 — X5_alt_v2 (Q5-3c y Q5-4): ventana semanal y orquestador en `X4_bckt_ventanas.py`

**Decisión:** (Mauricio) la ventana semanal y el orquestador viven en un archivo nuevo, `scripts/X4_bckt_ventanas.py`, y no como modo de `X4S_backtesting_inteligente.py`. Importa de X4S los helpers (`cargar_insumos`, `c1_dinamicos`, `c1_estaticos`, `construir_cfg`, `agregar_fila_csv`, `registrar_version_estructura`) y de X4 el paso por vela y la búsqueda de soportes; X4S no se modifica. (1) Selector de `t*`: siempre uno con `visitas(t*) = min_t visitas(t)`; los empates se resuelven por orden de bisección (0, `T`, `T/2`, ...). Al visitarlos todos empieza otra ronda y los `t` nuevos por datos nuevos (0 visitas) entran primero. Sin criterio de término: corre hasta Ctrl+C (`--max_ventanas` y `--max_horas` opcionales). (2) Un `t*` es reservado si un hash fijo de (semilla, valor, `t*`) cae bajo `FRACCION_RESERVADA` (0,20); en cada ronda corren la estática y Q4. Las réplicas salen de las rondas: la ronda `r > 1` repite la estática y Q4 con otra semilla de la intra-vela (`replica_de`), lo que mide el ruido de `Y`; no hay ventanas de réplica aparte. (3) Los C2 de aprendizaje se sortean con Sobol con scramble; la ventana `k` usa el punto `k` (cuenta de ventanas `sobol` registradas). (4) Tope de 10 min de la búsqueda vía `cfg.TIEMPO_MAX_BUSQUEDA_MIN` (`TIEMPO_MAX_BUSQUEDA_VENTANA_MIN` en `config_smart.py`); edición de 2 líneas en `X4_backtester.py`, la fase gruesa mantiene el 60 %. Sin ese atributo X4 se comporta como siempre. (5) Solo `--activo` por proceso; el lanzador de los 7 valores queda para después de medir CPU y memoria. (Claude, por defecto) (6) `t*` es la vela donde se buscan los soportes y queda congelada como en X4; la semana operada son las velas siguientes y `C_0` es el cierre de `t*` (el plan decía "cierre previo a `t*`": se desplaza una vela). (7) Una visita a un `t*` reservado cuenta una vez por ronda (estática y Q4), y una a medias se retoma antes que otras del mismo mínimo. (8) `ret_medio` y `ret_vol` se registran como fracción por hora (no porcentaje).

**Razón:** con cientos de ventanas por valor el selector tiene que ser determinista y reconstruible desde `{valor}_ventanas.csv`, sin archivo de estado: volver a lanzar reanuda. La regla del mínimo mantiene la cobertura pareja de la historia en cada corte, aun cuando se agregan datos. Hacer las rondas réplicas del control evita pagar réplicas aparte de la estática.

**Descartado:** el modo ventana dentro de X4S; un tope fijo de ventanas o de horas por valor; ventanas de réplica separadas (3 sobre la estática); guardar `entra_aprendizaje` como columna al correr cada ventana.

**Consecuencia abierta:** (1) `entra_aprendizaje` no se guarda: `ventanas_de_aprendizaje(df)` lo calcula al leer, porque una reservada visitada después cambia el estado de ventanas de aprendizaje ya registradas (dos ventanas se solapan si sus `t*` distan menos de `VENTANA_DIAS`). (2) Por la regla del mínimo las ventanas solapadas con una reservada se corren igual, aunque no entren al aprendizaje: pasada la primera ronda densa (~`T/168` ventanas) una parte creciente de las ventanas nuevas gasta ~10 min sin aprender. (3) El Sobol tiene 30 dimensiones libres con la estructura actual de BTCUSD, no 26 como decía el plan.

## 2026-11-19 — X5_alt_v2 (Q5-4/Q5-5): las filas de `{valor}_ventanas.csv` no suman X2 ni X3 a `t*`

**Decisión:** (Mauricio) las variables X del aprendizaje supervisado por ventanas son los C2 (más `ret_medio` y `ret_vol`, aún por definir en `Q5-5`); no se agrega un snapshot de X2 ni de X3 a `t*` como columnas aparte. X2 y X3 ya participan en `C1 = f(C2)` como variables de las funciones dinámicas (`x3_atr_pct`, `x3_bb_width`, `x3_adx_14`, ...), y por esa vía llegan a `Y`.

**Razón:** duplicarlas como X de la fila sumaría dimensiones sin evidencia que lo pida; con ~30 dimensiones libres y decenas de ventanas, cada columna extra empeora la RLM.

**Descartado:** (A) X3 a `t*` más `fear_greed` histórico en todas las filas, con X2 completo hacia adelante; (B) solo X3 a `t*`.

**Consecuencia abierta:** si se retoma, X3 es reconstruible para cualquier `t*` desde `Data/` (función de precios hasta `t*`), pero X2 no: `x2_history.json` solo cubre 2026-06-12 a 2026-09-21 y los fundamentales de yfinance son una foto actual, así que usarlos en `t*` pasados metería look-ahead. Solo `fear_greed` (alternative.me, con historial diario) sería reconstruible, sin verificar.

## 2026-11-19 — X5_alt_v2 (Q5-4/Q5-5): Q5-4 desdoblado y decisiones previas al aprendizaje por ventanas

**Decisión:** (Mauricio) (1) `Q5-4` se cierra para BTCUSD (el orquestador ya corre y hay 24 ventanas registradas); el lanzador de los 7 valores pasa al ítem nuevo `Q5-4b`, que no bloquea a `Q5-5`. Prioridad: avanzar con BTCUSD; la prueba de una acción se hace en paralelo y queda en segundo plano. (2) `ret_medio` y `ret_vol` entran a la Regresión Lineal Múltiple (RLM) como controles aditivos, `Y = f(C2) + g(ret_medio, ret_vol)`: 29 coeficientes en grado 1. (3) El candidato de las ventanas reservadas son los C2 que propone la RLM + Gradient Ascent y se promueve si supera a la estática y a `Q4` en la diferencia de `Y` por `t*`, sin margen mínimo. (4) Valores por defecto: 32 ventanas Sobol antes de pasar al aprendizaje, paso del gradiente de 10 % del rango de cada C2, `GRADO = 1` con regularización ridge.

**Razón:** (1) en BTCUSD el orquestador no necesita el lanzador y bloquear `Q5-5` por él frena lo único que acumula evidencia. (2) con controles aditivos los C2 óptimos no dependen del régimen y se resta el efecto de la semana; las interacciones C2 × régimen (81 coeficientes) no se pueden estimar con decenas de ventanas y exigirían predecir el régimen en producción.

**Descartado:** mantener `Q5-4` entero; `ret_medio`/`ret_vol` solo registrados o como interacciones; exigir un margen mínimo sobre la estática; candidato = C2 de la ventana Sobol con mejor `Y`.

**Consecuencia abierta:** con las primeras 24 ventanas de BTCUSD (11 de aprendizaje): la estática le gana a `Q4` en 6 de 6 `t*` reservados (`Y` mediana 152 contra 97 USD), así que "basta superar" es una barra que se pasa con `A` bajo; la estática usa `A = 3` (piso de `A`) y la ventana de una semana premia la rotación (todos los trades cerrados ganan, las pérdidas solo aparecen como P&L abierto); 3 ventanas sin Órdenes en Espera bajo el precio dan `Y = 0` sin informar sobre los C2. Registrado como `[DECIDE MAURICIO]` en `Q5-5`.

## 2026-11-19 — X5_alt_v2 (Q5-5): implementación del aprendizaje por ventanas y la compuerta

**Decisión:** (Claude, dentro del plan aprobado por Mauricio) (1) Paso del Gradient Ascent normalizado: el C2 de mayor efecto (derivada × rango) se mueve `PASO_GRADIENTE` = 10 % de su rango y los demás en proporción a su efecto. (2) Cada propuesta `rlm` parte de los C2 de la última ventana `rlm` (los de `Q4` la primera), no de la mejor observada. (3) Cada C2 se recorta a su rango del sorteo Sobol; los pesos, al intervalo alcanzable de `w̃` y se renormalizan a suma 1 (no hay proyección euclidiana al símplex). (4) La penalización ridge se elige por validación cruzada de 5 pliegues sobre regresores estandarizados; el gradiente se calcula por diferencias centrales, así que `GRADO = 2` funciona sin cambios. (5) El candidato de la compuerta es la propuesta vigente con todas las ventanas de aprendizaje, fase `candidato_{n:03d}`, ronda 1 y misma semilla que los controles (comparación pareada); (Mauricio) supera si la **mediana** de la diferencia de `Y` es positiva contra la estática y contra `Q4`.

**Razón:** (1) un paso de 10 % en cada C2 con el signo del gradiente movería también los coeficientes que son ruido (con 26 regresores y decenas de ventanas, casi todos). (2) con `Y` ruidoso, partir de la mejor observada persigue valores afortunados. (5) la media la domina un solo `t*`: el 2025-01-17 la estática hizo +2.653 USD sobre una mediana de 152.

**Descartado:** paso de signo en cada C2; partir de la ventana con mejor `Y` residual; proyección euclidiana al símplex con cajas; evaluar el candidato en cada visita reservada (triplicaría el costo de los controles): se evalúa con `--evaluar_candidato`, cuando Mauricio lo pide.

**Consecuencia abierta:** (1) con `GRADO = 1` el modelo es lineal y el ascenso termina en una esquina del rango de sorteo; el grado 2 (por el error de la validación cruzada) permite óptimos interiores. (2) `Y` de cola pesada y las ventanas sin Órdenes en Espera bajo el precio siguen dentro de la RLM (decisiones pendientes en `Q5-5`). (3) Evaluar el candidato cuesta ~10 min por `t*` reservado (~1 h con 6 `t*`).

## 2026-11-19 — X5_alt_v2 (Q5-5a): variables de estado de Q1 como módulo importable

**Decisión:** (Claude, implementación) las 8 funciones de la tabla de estado pasan de `X5_Q1.ipynb` a `scripts/x5_alt_variables.py` con nombres públicos (sin guion bajo inicial), más `construir_tabla_estado(tabla_base)` que las aplica en el orden del notebook. La carga se separa de la matemática (`cargar_precio`, `cargar_registros_x2`, `armar_tabla_base(df_precio, registros_x2)`) para poder recortar velas en las pruebas. El notebook mantiene sus secciones y llama a las mismas funciones; `METADATA_VARIABLES` queda en el notebook. Con un activo sin registros de X2 los scores se convierten a `float` (antes quedaban `object` y `np.sign` fallaba).

**Razón:** producción necesita la tabla al día para `serie_c1` (`Q5-5b`) y una sola implementación evita que el notebook y X0/X1 diverjan; la prueba de causalidad (recortar velas no cambia las filas anteriores) exige poder construir la tabla desde datos en memoria.

**Descartado:** duplicar las funciones en el publicador de `Q5-5b`; reemplazar las celdas por una sola llamada a `construir_tabla_estado` (se perdería el resumen por sección del notebook).

## 2026-11-19 — X5_alt_v2 (Q5-5b): traspaso a X0/X1 solo en cuenta demo, sin espera ni aprobación manual

**Decisión:** (Mauricio) (1) los C1 llegan a X0/X1 por un publicador (opción A): un script en Windows calcula cada hora `serie_c1` con la tabla de `Q5-5a` y escribe `config/active_parameters.json` por valor; X0 y X1 solo lo leen. (2) X1 aplica el tope de Órdenes Abiertas `floor(0,5 · Z / umbral)` con la `Z` real de la cuenta y mantiene el lote fijo (opción 2); `lotajes_m(Z)` dinámico queda fuera. (3) `K`, `N_EXP` y `LAMBDA` pasan a ser por valor y dinámicos, armados desde el JSON como `params_soporte`. (4) Mientras el aprendizaje sea suficiente y se valide la metodología se opera solo en backtesting y cuenta demo: la candidata que pasa la compuerta histórica (`Q5-5`) se publica sin espera de velas nuevas ni aprobación manual.

**Razón:** (1) X1 no importa matemática de Q5 y el lazo de trading no depende de X3/X2. (2) la candidata se validó con el tope; sin él, en vivo habría más OA abiertas a la vez. (3) Q5 calibra esos tres por valor y los recalcula cada `N_VELAS` velas, como al resto de los C1. (4) la espera de 4 semanas y la aprobación manual protegían plata real; en demo la propia corrida ya es la prueba con velas nuevas.

**Descartado:** C1 en línea dentro de X0/X1 (opción B); solo C1 sin tope de OA; `lotajes_m(Z)` dinámico en X1; exigir velas nuevas y aprobación manual antes de la demo; comparar solo contra `Q4` en la compuerta.

**Consecuencia abierta:** al pasar a plata real hay que retomar la espera de velas nuevas (sugerencia sin evidencia: 4 semanas, 672 velas en crypto) y la aprobación manual. La estática y `Q4` siguen como controles de la compuerta histórica; en vivo, la vara de cada candidata nueva es la candidata vigente. Se guarda el historial de candidatas para volver a la anterior.

## 2026-11-19 — X5_alt_v2 (Q5-5b): implementación del traspaso (publicador, `params_din.py`, X0/X1)

**Decisión:** (Claude, dentro del plan aprobado por Mauricio) (1) La candidata vive en `config/candidatas/{valor}_candidata.json` (en git) más `{valor}_historial.jsonl`, no en `resources/x5_alt/q5/`: `resources/` está fuera de git y no llega a Windows. `X4_bckt_ventanas.py --evaluar_candidato` la escribe sola si supera a la estática y a `Q4`; llegar a Windows exige commit, push y pull. (2) `publicador_c1.py` respeta las cadencias de Q5: `A`, `factor_B` y `p` salen de la última vela cerrada en cada corrida; `N`, `K`, `N_EXP` y `LAMBDA` solo se refrescan cada `N_VELAS` velas o al cambiar de candidata y el resto del tiempo se arrastran del archivo anterior (cambiar `N` cada hora cambia el archivo de soportes y el warm start). Se asume que la última fila de `Data/` es la vela en formación y se usa la anterior, como `c1_operacion`. (3) `config/active_parameters.json` pasa a un esquema propio (`esquema: "q5"`, entradas bajo `valores`); un archivo del X5 original se ignora. (4) `params_din.py` lo leen X0 y X1: un activo cae a `config.py` si no hay entrada, `model_status != "trained"` o `calculado_en` pasó de `PARAMS_DIN_EDAD_MAX_MIN` (120 min). (5) X0 lee los C1 al inicio de cada ciclo horario y los mantiene toda la hora; al cambiar `N` copia el conjunto más reciente al archivo del `N` nuevo (warm start). Mientras ese archivo no exista, X1 usa el más reciente de los otros `{valor}_{N}.json`. (6) `c1_dinamicos`, `C1_BUSQUEDA` y `C1_OPERACION` pasan de `X4S` a `x5_alt_funciones.py` para que el publicador no importe X4/X0. (7) (Mauricio) Tope de OA en X1: `Z` es la cuenta virtual de cada valor, como la que valida Q5: 3000 USD + P&L realizado desde `cuenta_desde` (deals de MT5 del símbolo, comisión y swap incluidos, releído cada `X1_Z_CADA_S` = 60 s) + P&L abierto del valor. `cuenta_desde` es el epoch en que el publicador publicó el valor por primera vez, se arrastra siempre y se reinicia borrando la entrada. Cupo = `floor(R_TOPE_OA · Z / umbral)` con `umbral = PERDIDA_MAX publicado · LOTAJES / MIN_LOTAJES` (`params_din.cupo_oa`, misma fórmula que `X4_backtester._paso_F`); con las OA en el cupo X1 cancela las OE y no crea nuevas, sin cerrar OA. Solo con entrada publicada (`"din"`).

**Razón:** una sola implementación de la matemática de Q5 (X0/X1 no la importan; solo la importa el publicador), y X1 no se queda sin soportes durante el cambio de `N`.

**Descartado:** Z = equity de la cuenta de MT5 / 7 (asume que los 7 valores pesan igual y no reproduce lo validado); guardar la candidata en `resources/`; recalcular `N`/`K`/`N_EXP`/`LAMBDA` cada hora; que el publicador corra dentro de X0 (la lectura de `Data/` compartida causaría carreras con la descarga y ataría X0 a la matemática de Q5).

**Consecuencia abierta:** (1) `LOTAJES_M` estaba en 2 para los 7 valores y las ventanas de Q5 se validaron con `lotajes_m = 1`; el 2026-11-19 (Mauricio) vuelve a 1 en `config.py` para la prueba en demo, junto con `TIPO_EJECUCION = "din"`. Antes de la prueba: con `"est"` X0/X1 corren igual que siempre salvo el lote, que baja a la mitad. (2) Sin validar en Windows: publicador con `Data/` y X2 reales, X0 con `N` distinto al de `config.py`, X1 leyendo los C1 y el tope de OA (`history_deals_get`, no se puede probar en Mac; el monitor de X0 muestra el `N` vigente). (3) La compuerta sigue comparando contra estática y `Q4`, no contra la candidata vigente; si se quiere que cada candidata deba superar a la anterior hay que correr la vigente en los `t*` reservados.

## 2026-11-20 — X5_alt_v2 (Q5-5b): registro único de la validación en Windows (`registro_din.py`)

**Decisión:** (Mauricio pidió que Windows registre todo en un archivo único para pasárselo a Claude; el formato lo eligió Claude) El publicador, X0 y X1 escriben en `resources/validacion_din/eventos.jsonl` (`RUTA_REGISTRO_DIN`), una línea JSON por evento con `ts` (hora local), `proceso`, `evento`, `valor` y los datos. Se eligió JSON Lines y no un JSON con una lista: tres procesos escriben a la vez y una lista obligaría a releer y reescribir el archivo entero en cada evento (con riesgo de corromperlo); con una línea por evento basta anexar, y `pandas.read_json(ruta, lines=True)` lo lee entero. Eventos: `inicio` (commit, configuración vigente), `reloj_servidor` (desfase del tick de BTCUSD con el reloj local: valida el supuesto de UTC de `cuenta_desde` y `d.time`), `publicado`/`sin_candidata` (publicador), `c1_leidos`/`usa_config` (cada publicación nueva o caída a `config.py` que lee cada proceso), `soportes_sembrados`/`soportes_respaldo`/`soportes_faltantes`, `x0_ciclo`/`x0_bloque`, `x1_z` (foto de realizado, flotante, Z, umbral, cupo y OA por valor cada `REGISTRO_DIN_Z_CADA_S` = 300 s y en cada cambio del tope), `x1_realizado` (primera lectura y cada deal nuevo, con el recuento de `history_deals_get`), `x1_apertura`/`x1_cierre`/`x1_perdida_max`/`x1_oe_eliminadas_por_tope` y `error` (con traceback, también el de los `errores.log`). Un fallo al escribir (archivo bloqueado) no detiene al proceso.

**Descartado:** un archivo por proceso (Mauricio pidió uno solo); un JSON único reescrito en cada evento (riesgo de corrupción con tres escritores); registrar cada vuelta de X1 (cientos de miles de líneas por día sin información nueva).

**Consecuencia abierta:** el archivo crece solo (unas pocas miles de líneas por día); `resources/` está fuera de git, así que Mauricio se lo pasa a Claude a mano. Con `TIPO_EJECUCION = "est"` X1 no registra `x1_z` (no hay tope de OA).

## 2026-11-21 — X5_alt_v2 (Q5-5c): resultado de la compuerta y diagnóstico del aprendizaje (rumbo pendiente de decidir)

**Hallazgo:** (1) La compuerta se evaluó el 2026-11-20 en todos los `t*` reservados: BTCUSD (`candidato_096`, 26 `t*`) supera a ambas por la mediana (+14,2 USD contra estática, +42,7 contra Q4) pero con media −34,1 contra la estática y suma 4.868 contra 5.755; TSLA (`candidato_075`, 24 `t*`) no pasa (mediana −44,7 contra estática, suma 205 contra 1.527; R² fuera de pliegue −0,02). La candidata de BTCUSD quedó en `config/candidatas/`. (2) Diagnóstico con ~112 ventanas de aprendizaje por valor (promedio de 20 particiones de validación cruzada): el R² con solo los controles de mercado (`ret_medio`, `ret_vol`) es +0,096 en TSLA y +0,159 en BTCUSD, el del modelo con los 26 C2 + controles +0,004 y +0,090, y al barajar las filas de C2 el p-valor es 0,93 y 0,66: los C2 no explican `Y` por sobre el mercado de la semana (que explica más del 90 % de su varianza: `Y` de la candidata y de Q4 se correlacionan 0,97 y 0,94 en el mismo `t*`). El mismo resultado con 7 C1 en vez de 26 C2, con `Y` recortado y con `Y` en rangos. (3) Q4 pierde contra la estática en los 5 años en ambos valores (BTCUSD 44 `t*`: 6.167 contra 2.340; TSLA 47 `t*`: 2.448 contra 29; Q4 gana en 11 semanas de cada uno); en las ventanas de aprendizaje `Y` sube con el número de trades y la estática opera ~3 veces más (`A` = 3 contra ~8 de Q4). (4) El diseño consume su propio presupuesto: con 46 `t*` reservados en TSLA el 35 % de la línea de tiempo queda vedada al aprendizaje (solape de `VENTANA_DIAS` = 7), el 26 % de las ventanas corridas se descartó y el 38 % de las corridas son controles; el conteo de ventanas válidas dejó de crecer.

**Decisión:** ninguna todavía (Mauricio concluyó que la metodología no va por buen camino y Claude propuso dos rumbos). No se corre `--evaluar_candidato` en TSLA (R² media 5 ≈ 0,01 contra el umbral de 0,1 acordado). La candidata de BTCUSD sirve para validar la mecánica en Windows (publicador, `params_din`, tope de OA, registro), no como evidencia de mejora de rendimiento.

**Opciones presentadas:** (1) activación incremental desde la estática: un C1 dinámico a la vez (empezando por `A`), comparación pareada contra la estática en los `t*` reservados y se mantiene dinámico solo el que gane (recomendada); (2) aprender con la diferencia pareada `Y − Y_Q4` en el mismo `t*` (reduce la varianza del ruido ~8 a 16 veces pero sigue anclada en Q4 y revierte los controles aditivos del 2026-11-19).

**Consecuencia abierta:** elegir el rumbo; cualquiera cambia `plan_x5_alt_v2.md` §9.14 y se presenta antes de construir. Los otros 5 valores no tienen aprendizaje.

## 2026-11-21 — X5 anterior fuera de git (`X5_otros/`) y X0/X1 revertidos a antes de `Q5-5b`

**Contexto:** Mauricio decidió rehacer X5 limpio y desde 0 (`X5_v3`) y dejar GitHub sin el X5 anterior (macrobrain, X5_alt, X5_alt_v2). X0 y X1 importaban `params_din` y `registro_din` al arrancar (integración de `Q5-5b`, sin validar en Windows), y `params_din` importa `config_smart`.

**Decisión:** (1) todo el código, notebooks, planes y documentos del X5 anterior (57 rutas) se movieron a `X5_otros/` en la raíz, con la misma estructura de carpetas, y la carpeta quedó en `.gitignore`; se sacaron del índice con `git rm --cached`. (2) "GitHub limpio" significa solo el árbol desde este commit: no se reescribe el historial. (3) X0, X1 y `config.py` se revirtieron a antes de `Q5-5b` (`TIPO_EJECUCION = "est"`); `LOTAJES_M` se mantiene en 1 (la prueba de `Q5-5b` lo bajó de 2 y no era parte de la lógica dinámica). Con eso `params_din`, `registro_din`, `publicador_c1` y `config_smart` salieron también. (4) Se limpiaron `CLAUDE.md`, `README.md`, `todos.md` y `done.md`; sus secciones X5 quedaron en `X5_otros/docs/tracking/`. `records.md`, `decisiones.md` y `prompts.md` se dejan como bitácora con X5 dentro.

**Opciones descartadas:** reescribir el historial (`filter-repo` + force push: irreversible, cambia todos los hashes y obliga a Windows a hacer `reset --hard`); dejar `params_din`/`registro_din`/`config_smart` en git (X0/X1 intactos, pero queda integración de X5 en GitHub).

**Consecuencias:** `X5_otros/` existe solo en el Mac, sin copia en GitHub. `X4_backtester.py --x5` ya no funciona desde un clon limpio (importa `X5_macro_brain` y `config_x5_default.py`). Quedan menciones de X5 en `config.py` (constantes de rutas), `X4_backtester.py`, `docs/plans/documentacion.html` y `algoritmos.tex`; se resuelven en `X5v3-1`. Los procesos de `X4_bckt_ventanas.py` de BTCUSD y TSLA que ya corrían no se ven afectados; para relanzarlos: `PYTHONPATH=scripts python X5_otros/scripts/X4_bckt_ventanas.py --activo {VALOR}`.


## 2026-11-22 — X5: objetivo híbrido, dinamismo obligatorio, plan en `X5/x5_informe.pdf` y X4 coordinado con X5

**Contexto:** revisión completa de `X5_otros/` y `X5/` (`[X5-1]`). Entregables: `X5/x5_informe.pdf` (17 páginas, fuente `.tex`) y `X5/contexto_x5.md` (todo lo rescatable, para no volver a abrir `X5_otros/`). Hallazgo nuevo: `X4_backtester.py` no se puede importar (`import x5_demo` en la línea 36; el archivo se movió a `X5_otros/`), y la instrucción de relanzamiento del 2026-11-21 omitía esa ruta (`PYTHONPATH=scripts:X5_otros/scripts:X5_otros/Otros/scripts`).

**Decisión:** (Mauricio) (1) criterio de éxito **híbrido**: la ganancia semanal pareada es el filtro rápido y el retorno total de la cuenta continua (con riesgo acotado) la vara final; (2) **X5 solo vale si hay dinamismo**: la mejor configuración estática es el rival a vencer, no una meta; (3) Mac casi dedicado (30 o más horas de cómputo por semana); (4) el backtester **no se repara por separado**: se diseña junto con el motor de repetición de X5 (`[X5-4]`, `[X5-5]`) para que X5 llame a X4 sin duplicar su lógica. (Claude, propuesta en el informe) embudo de tres niveles, escalera de dinamismo D0 a D6, 7 fases con 4 bifurcaciones y replanteos preparados si la escalera se agota.

**Razón:** el instrumento anterior (ventanas con búsqueda cortada por tiempo y cuenta nueva por semana) no detectaba el efecto de ningún parámetro; sin instrumento no tiene sentido enseñar a los parámetros a moverse.

**Descartado:** cerrar X5 en "mejor estática + tope de OA" aunque no haya dinamismo (Mauricio); reparar X4 aislado del diseño del motor.

**Consecuencia abierta:** pendiente que Mauricio revise el informe y responda las 9 decisiones de su §8; umbrales de riesgo, bloque intocable (propuesta: desde 2026-04-01), spread y pérdida máxima se fijan en `[X5-3]`. X4 queda sin usar hasta `[X5-5]`.

## 2026-11-24 — X5: piloto exploratorio de operación sobre soportes guardados (fuera del orden de la lista)

**Contexto:** mientras revisaba el informe (`[X5-1]`), Mauricio propuso probar `A`, `factor_B`, pérdida máxima y tope de Órdenes Abiertas (OA) en ventanas de un mes, aprovechando que operar sobre soportes ya calculados es rápido (2 a 4 s por semana contra 10 min de la búsqueda).

**Decisión:** (Mauricio) piloto exploratorio con la opción A: los soportes se calculan una vez por semana (más 2 semanas de calentamiento para que la primera semana no parta en frío) y X4 los lee en vez de buscarlos. Solo BTCUSD, `N`=180, `K`/`N_EXP`/`LAMBDA` en su valor actual. Cuatro meses, todos antes del bloque intocable propuesto (2026-04-01): 2022-06 (estrés, −37 %), 2023-10 (alcista, +28,5 %), 2025-02 (bajista, −17,6 %) y 2025-06 (lateral, +2,5 %). Grilla de 3 × 3 × 3 × 3 = 81 configuraciones. Cambios en X4: sin `x5_demo` (para que se pueda importar), respeta `fecha_fin` y flag `SOPORTES_PRECALCULADOS`.
Pre-registro: (1) cada configuración se compara contra la actual (`A`=3, `factor_B`=0,5, pérdida máxima 200, sin tope) en los mismos meses; (2) se mira el resultado en USD y la caída máxima de la cuenta; (3) una configuración "se ve mejor" solo si le gana a la actual en todos los meses y su caída máxima no es peor; (4) se repite la actual con 2 semillas para medir el ruido y las diferencias menores no cuentan; (5) no se elige ganador: se anota qué parámetro mueve más el resultado y eso pasa a la Fase 3.

**Descartado:** opción B (X4 completo por configuración: recalcula soportes cada día simulado y no tiene tiempo medido); iterar `N` en esta vuelta (la máscara de 200 soportes es una decisión de diseño aparte y triplicaría la grilla); usar un solo mes (una sola tirada).

**Consecuencia abierta:** el piloto no elige ganador. Aproximación que acepta: soportes fijos por semana y las OA no entran a la función objetivo. Se salta el orden de `[X5-2]` a `[X5-5]`; `[X5-4]` y `[X5-5]` deben absorber lo que X4 cambie aquí.

## 2026-11-25 — X5-P: conclusión del piloto; no se contrasta con X4 real

**Contexto:** grilla de 81 configuraciones × 4 meses de BTCUSD (324 corridas) más 8 de ruido, sobre soportes guardados por semana. Resultados en `resources/x5/piloto/resultados.csv` (fuera de git; `python scripts/X5_piloto.py analizar`).

**Decisión:** (Mauricio) no hacer el contraste de 2 o 3 configuraciones con X4 real; `[X5-P]` se cierra.

**Conclusión (punto 5 del pre-registro; exploratoria, sin ganador):** por rango del promedio de los 4 meses, `A` (637 USD) mueve más el resultado, luego `factor_B` (294), y tope de OA (163) y pérdida máxima (162) casi iguales. En los 3 meses sin estrés, `A`=1,5 y `factor_B`=0,3 rinden en promedio más que los valores actuales (3 y 0,5). Ninguna configuración cumple la regla 3. En 2022-06 las 27 configuraciones sin tope llegan a stop-out y ninguna con tope. La actual se quema el 14 de junio con 44 OA. La pérdida máxima de 200 USD no se activa ni una vez en ese mes (con 0,01 BTC exige una caída de 20.000 USD) y, cuando hay tope, actúa sobre todo por `cupo = floor(r · cuenta / pérdida_max)`. Con tope 0,5 la cuenta sobrevive, pero no cierra operaciones desde el 8 de junio y termina en −656 USD. Ruido por semilla de la simulación dentro de la hora: hasta unos 480 USD (2025-02).

**Limitaciones:** sin spread ni comisión; soportes casi parejos (cv de distancias 0,03 a 0,09 contra 0,14 a 0,31 en producción); soportes fijos por semana y OA fuera de la función objetivo; 2022-06 es un solo evento.

**Descartado:** el contraste con X4 real (unas 3 h estimadas por configuración y mes).

**Consecuencia abierta:** la aproximación de soportes fijos queda sin medir contra X0 real hasta el examen de `[X5-10]`. Para la Fase 3: expresar la pérdida máxima en porcentaje o en volatilidad. X1 en producción corre sin tope de OA.

## 2026-11-28 — X5 v4: una sola receta de órdenes para X1 y X4

**Contexto:** X4 tiene su propia copia de las reglas de X1 (deuda aceptada el 2026-07-20). La copia quedó atrasada (X1 dejó de reponer la orden con la posición abierta en `3abe812`, 2026-09-22) y además difiere en el reemplazo de soportes y en el escalado de la pérdida máxima por lote. Informe: `X5/X5V4_v2.pdf`.

**Decisión (Mauricio):** extraer las reglas a un módulo que usen X1 y X4; **X1 manda** cuando difieran. No se cambia cómo X4 imita al bróker (sin spread, precio de salto ni precio de cierre por pérdida máxima). Las velas de minuto entran solo cuando son necesarias. Primero se valida con X4 (puede ser `X4_v4.py`) y recién después la cuenta demo.

**Descartado:** parchar solo X4 (la copia podía volver a atrasarse); activar los minutos en todas las velas.

**Consecuencia abierta:** con el atajo de los minutos, el resultado de un conjunto no es exactamente la suma de sus soportes (805 contra 611 USD en febrero de 2025); se evalúa en `[X5V4-3]`. Plan: sección X5_V4 de `docs/tracking/todos.md`.

## 2026-11-28 — X5 v4: el objetivo es el cambio del valor de la cuenta

**Contexto:** la propuesta v4 maximizaba ΔP&L + Δcerrado. Como ΔP&L (valor de la cuenta) ya incluye lo cerrado, la suma equivale a 2 × cerrado + abierto: una estrategia que cierra +100 y deja −150 abierto (cuenta −50) puntúa +50 y le gana a una que sube la cuenta en +40.

**Decisión (Mauricio):** maximizar solo ΔP&L; lo cerrado se muestra como información.

**Descartado:** la suma ΔP&L + Δcerrado.

**Consecuencia abierta:** falta decidir cómo castigar los peores casos y la caída tolerada (`[X5V4-7]`).

## 2026-11-29 — X5 v4: ciclo de recolección, `P_max` = max(High) y spread 0

**Contexto:** Mauricio definió el ciclo que quería bajo "Como inicializar una iteración" (muestreo de `t`, `t2`, `N`, soportes aleatorios y parámetros rápidos). Detalle en `[X5V4-3b]` de `todos.md`.

**Decisiones (Mauricio):** (1) `P_max` = `max(High)` en X0 y por herencia en X4 (antes `max(Low)`; cambia las anclas de la función objetivo, el relleno aleatorio y los saltos; en BTCUSD y TSLA sube cerca de 1 %); (2) spread = 0 por ahora; (3) `N` de 40 a 180 en todos los activos; (4) piso de `A` en 1 USD (hoy producción usa 3); (5) velas trasladadas multiplicando por `C_t / O_t2`; (6) `T` = 1 mes.

**Descartado:** restar `Δ` a las velas (deforma los porcentajes y puede dar precios negativos).

**Consecuencia abierta:** el tope de posiciones abiertas del ciclo está sin definir. El cambio de X0 llega a Windows recién con commit, push y `git pull`. Con spread 0, los valores bajos de `A` y `factor_B` se verán mejores de lo que son.

## 2026-11-29 — X5 v4: tope de posiciones como fracción y plan por fases

**Decisiones (Mauricio):** (1) el tope de posiciones del ciclo se sortea como fracción de la cuenta entre 0,5 y 1, más el caso sin tope (la que ya tiene X4); (2) el simulador nuevo es `X4_v4_recolector`, se comporta como X1 y guarda todo lo necesario; (3) `t2` hasta `tF − T`; (4) el peso a futuros parecidos queda para revisar (`[X5V4-B5]`).

**Descartado:** sortear el tope como número entero entre 5 y 50.

**Plan:** sección X5_V4 de `todos.md`, fases A a F. Los IDs anteriores (`[X5V4-1]` a `[X5V4-12]` y `[X5V4-3b]`) quedan reemplazados por los de las fases.

## 2026-11-29 — X5V4-A1: criterios de la receta de órdenes

**Decisiones (Mauricio):** (1) con OE salientes, la receta copia lo que hace el código de X1 (si ningún soporte nuevo queda bajo el umbral, o hay pausa por trailing stop, ningún O0 pasa a OE); X1 no se toca; (2) ante el límite de órdenes de la cuenta salen siempre las OE más lejanas, las más bajas; (3) tope de posiciones con la definición de X4.

**Descartado:** cambiar X1 para que siga pasando O0 a OE durante la pausa.

**Consecuencia abierta:** X1 hoy no cumple (2) del todo: cancela la OE más lejana y pone la nueva aunque esté más abajo. La receta (`scripts/reglas_ordenes.py`) sigue (2) y X1 se corrigió aparte (`[X5V4-F5]`, 2026-12-04; probado en Windows el 2026-12-07, donde además apareció que el comentario del borrado de `liberar_orden_lejana` tenía 32 caracteres y MT5 acepta 31, así que la liberación nunca había funcionado): `liberar_orden_lejana` compara con la distancia de la OE nueva usando `oe_a_liberar`, y si la nueva es la más lejana no cancela nada y queda en O0. Se comprueba contra X1 corriendo su loop real sobre un MetaTrader5 simulado (`tests/`). Detalle: `docs/plans/x5v4_reglas_ordenes.md`.

## 2026-11-29 — X5V4-A2: núcleo del simulador

**Decisión (Mauricio):** en un salto que cruza varias OE se compran todas, como OA separadas, al precio más bajo de ellas (el precio que ya usaba X4). Descartado: cada una a su soporte (lo medido el 28-11). Consecuencia: la suma por soporte deja de ser exacta en esos saltos; en los 4 meses del piloto fueron 2 compras y 1,22 USD en junio de 2022.

**Criterios de implementación (Claude):**
- Con X4 se ajusta el cierre del último minuto al de la hora, a veces fuera del rango de ese minuto. El simulador incluye el cierre en el rango y no deja ninguna OE sobre el precio (si el cierre queda bajo ella, pasa a OA a su precio). Sin esto, con la OE puesta mirando el máximo, aparecían saltos falsos: 57 compras en 4 meses con saltos reales entre horas de a lo más 42 USD, y +266 USD en febrero de 2025.
- Al atajo de los minutos se agregó un caso que el ítem no tenía: OA con trailing stop que cierra y el precio llega además al soporte en la misma hora. Con tope de posiciones, usa minutos si el tope puede actuar en la hora.
- Pérdida máxima solo para OA sin trailing stop (con stop, el bróker cierra antes).
- OE iniciales al precio de apertura; el tope valora la cuenta con el cierre de la vela o del minuto (X4 usa el cierre de la hora también dentro de los minutos); "se habría quemado" = criterio de stop-out de X4 al cierre de cada hora.
- En X4 solo se separó `_bloque_m1`; los 4 meses del piloto dan idéntico antes y después.

**Consecuencia abierta (decidir en `[X5V4-A3]`, antes de recolectar):** dentro de un minuto el simulador (como X4) compra con el mínimo y luego sube el trailing stop con el máximo, aunque el máximo haya sido antes. En febrero de 2025, las compras y cierres en un mismo minuto **que baja** suman 1.125 USD, contra un resultado del mes de 1.065 (junio 2022: 20; octubre 2023: 65; junio 2025: 216). Un minuto real de BTCUSD supera 300 USD de rango el 0,2 % de las veces: el ajuste de los tramos a la hora los agranda. Opción propuesta, sin implementar: recorrer cada minuto según su dirección (baja: apertura, máximo, mínimo, cierre; sube: apertura, mínimo, máximo, cierre).

**Investigación web del precio en un salto (2026-11-30). Decisión (Mauricio):** se mantiene la regla actual (precio más bajo de las OE cruzadas) por ahora, aunque sea conservadora; descartado por ahora comprar a la apertura. Lo encontrado: las fuentes dicen que las OE cruzadas se compran todas al primer precio disponible después del salto (la apertura), no al precio más bajo de ellas: [AMarkets, cláusula 6.28](https://www.amarkets.com/about-amarkets/documents/regulations-on-trading-operations-for-mt5-accounts/), [XTB](https://www.xtb.com/int/help-center/orders-execution/market-opening-gap-buy-orders) (según liquidez, puede ser en partes), [MetaQuotes](https://www.metatrader5.com/en/terminal/help/trading/performing_deals) (precio pedido o mejor; no menciona saltos) y la [apertura de Nasdaq](https://nasdaqtrader.com/content/productsservices/trading/crosses/openclose_faqs.pdf) (precio único). Sin verificar con el bróker propio. Comprar a la apertura cambiaría menos de 1 USD por mes en los 4 meses de BTCUSD y haría exacta la suma por soporte.


## 2026-11-30 — X5V4-A3: comprobación del simulador y minutos por hora parecida

**Contexto:** las órdenes de X4_v4 son las de X1, pero los 60 minutos al azar daban un resultado 5 veces mayor que con minutos reales cuando A es 1 o 3 (julio a octubre de 2026, BTCUSD). Detalle: X5/verificaciones_v4/A3_resultados.md.

**Decisión (Mauricio):** X4_v4 usa los minutos reales de la hora cuando existen y, si no, los de una hora real parecida en forma y tamaño. Implementado en `Minutos` (X4_v4_recolector). **Descartado:** 60 minutos al azar (en X4_v4).

**Criterios de implementación (Claude):** hora real utilizable con al menos 55 minutos (las incompletas casi nunca calzan con su H1); 30 vecinas; semilla por (semilla, activo, ts); las velas multiplicadas conservan su fecha original. X4 no se tocó (sigue al azar), así el piloto se sigue reproduciendo.

**Pendiente (Mauricio):** (e) cómo recorrer cada minuto; revisar si MT5 entrega minutos de todo el horizonte (el simulador los usa solos al estar en `Data_minuto`; X4, que sortea de todo ese archivo, cambiaría sus resultados). No se recolecta antes de decidir (e).

## 2026-11-30 — Datos de precios en Parquet (H1 y M1)

**Decisión (Mauricio):** X0 guarda y lee `Data/` y `Data_minuto/` en Parquet (zstd 9), migra los CSV/PKL existentes sin borrarlos y trae los minutos desde 2022-01-01 con `copy_rates_range`. X4 (y X4_v4 a través de él) lee Parquet, sin respaldo a CSV. **Descartado:** CSV.

**Al integrar (Claude):** el X0 entregado partía de una copia anterior; se volvieron a aplicar `P_max = max(High)` y la duración con `time.monotonic()`.

**Datos de BTCUSD revisados:** H1 43.039 velas (2022-01-01 03:00 a 2026-12-01 00:00); M1 2.580.758 (2022-01-01 00:00 a 2026-11-30 20:14). El OHLC calza salvo la hora incompleta del final de los minutos; 65 velas H1 tienen menos de 55 minutos (4 sin ninguno).

## 2026-11-30 — X5V4-A3: siempre minutos reales

**Decisión (Mauricio):** el simulador usa siempre los minutos reales de la hora. **Descartado:** la hora real parecida, decidida el mismo día cuando había 5 meses de minutos.

**Criterios de implementación (Claude):** una hora incompleta usa los minutos que tiene (61 de 43.039 con menos de 55); una hora sin ninguno se procesa como vela H1 y queda en `velas_sin_m1` (hoy 4, posteriores al último minuto descargado). Sin hora parecida no hay azar: se quitó `semilla` del simulador, y de `[A4]` y `[A6]` la semilla de los minutos. En otros activos sin minutos de todo el horizonte (`[X5V4-F4]`) esas horas irían como vela H1: revisar `velas_sin_m1` antes de usarlos.

## 2026-11-30 — X5V4-A3 (e): recorrido por dirección y ticks en X0

**Decisión (Mauricio):** por ahora el simulador recorre cada vela según su dirección (baja: apertura, máximo, mínimo, cierre; si no: apertura, mínimo, máximo, cierre) y X0 descarga ticks a `Data_ticks/` para compararlo con datos reales. **Descartado por ahora:** aplicar compras, stop y cierres sin considerar el orden. Es un supuesto: con 4 precios no se sabe el orden, y la regla anterior también es posible en un minuto que baja.

**Implementación (Claude):** `Simulador._tramo` es la mecánica de antes; `_paso` la usa de una vez si ningún orden cambia el resultado (`necesita_minutos`) y, si no, recorre los precios. X4 no se tocó. Ticks: `descargar_datos_ticks`, como la de minutos, un Parquet por activo (DateTime, Bid, Ask), `COPY_TICKS_INFO`, solo `VALORES_TICKS` desde `FECHA_INICIAL_TICKS` (BTCUSD, 2026-09-01: cerca de 12 millones de ticks, 95 MB). Distinto de minutos: pide solo lo que falta, por semanas y sin quitar repetidos por hora. **Descartado:** un archivo por día. Sin probar contra MetaTrader5 real.

## 2026-12-01 — X5V4-A3 (e): el recorrido por dirección medido con ticks

**Resultado (Claude):** con 35 millones de ticks de BTCUSD (2026-01-01 a 2026-11-30), el recorrido por dirección es la regla más cercana a operar sobre los ticks (acierta qué extremo fue primero en 88,6 % de los minutos; error medio por caso: 825 USD con `A` = 1, 107 con 3, 13 con 10, 2,4 con 20). Se mantiene la decisión del 2026-11-30. Con `A` = 1 y 3 ningún recorrido de 4 precios alcanza (recorrer cada minuto en su orden real mejora 4 USD de 825) y el simulador con minutos ordena mal los valores de `A`. Detalle: `X5/verificaciones_v4/A3_resultados.md`, sección "Contra ticks".

**Decisión (Mauricio, 2026-12-02):** opción 1: subir el mínimo de `A` en el sampleo, después de medir `A` = 2, 5 y 7 contra ticks (`[X5V4-A3b]`, con su criterio de corte). Descartado: simular con ticks cuando `A` sea chico (30 a 70 s por mes contra 0,1 a 1 s; con `A` entre 1 y 5, cerca de 20 % de las iteraciones, no cabe en las 30 horas). Aprobó también la recolección: `[X5V4-A3]` queda cerrado y `[X5V4-A4]` espera el mínimo de `A`.

## 2026-12-02 — X5V4-A3b: el mínimo de `A` es 1

**Resultado (Claude):** `A` = 2, 5 y 7 contra ticks (33 casos cada uno, recorrido por dirección): error medio por caso 242, 31 y 32 USD (sesgo +242, +3 y +22); con `A` = 1, 3, 10 y 20 de la medición anterior: 825, 107, 13 y 2,4. El orden de los valores de `A` coincide con el de los ticks de `A` = 5 en adelante; con `A` ≤ 3 se invierte (el simulador pone `A` = 1 primero y los ticks lo ponen quinto de siete). Con el criterio de corte propuesto (error < 25 USD y orden preservado) el mínimo habría sido 10. Detalle: `X5/verificaciones_v4/A3_resultados.md`, sección (f).

**Decisión (Mauricio):** mínimo de `A` = 1 (rango de `A` en `[X5V4-A4]`: 1 a 20), con la regla simple de recorrido por dirección (vela que baja: apertura, máximo, mínimo, cierre; vela que sube: apertura, mínimo, máximo, cierre), que es la ya vigente. Descartado: mínimo 10 (lo que daba el criterio) y 5. Esto reemplaza la opción 1 del 2026-12-02 ("subir el mínimo después de medir").

**Advertencia (Claude, aceptada):** la regla propuesta es la que se midió, y con `A` bajo sigue ganando de más (con `A` = 1, +825 USD por caso y 6 % menos operaciones cerradas que los ticks). Las iteraciones con `A` bajo llevan ese sesgo y un modelo entrenado con ellas tenderá a preferir `A` bajo. **Abierto:** al elegir finalistas con `A` bajo en `[X5V4-C6]`, verificarlos contra ticks (solo existen desde 2026-01-01).

## 2026-12-02 — X5V4-A4: sampleo de una iteración

**Decisiones (Mauricio):** (1) sin tope de posiciones en 1 de cada 3 configuraciones (el resto, fracción uniforme en [0,5; 1]); (2) el código va en un módulo aparte, `scripts/X5V4_sampleo.py`; (3) cada iteración tiene su propio generador, derivado de (semilla base, índice), para que reanudar o correr en paralelo no cambie los sorteos; (4) 5 configuraciones rápidas por cada (`t`, `t2`, `N`, `η_t`), que `[X5V4-A6]` puede revisar al medir el costo.

**Criterios de implementación (Claude):** `t` es la última vela cerrada y usa solo datos con índice <= `t`; `C_t` es su cierre, así la primera vela trasladada abre en el cierre de `t`. `[X5V4-B1]` dice "datos hasta `t−1`": es otra forma de nombrar lo mismo, usar la misma convención al definir `s_t`. `T` = 30 días fijos (720 velas en BTCUSD) y no un mes de calendario, para que el resultado de cada iteración se mida sobre el mismo largo; la ventana es [`t2`, `t2 + T`). Solo se trasladan los precios: el simulador no usa el volumen. Rangos: `N` 40 a 180, `A` 1 a 20, `factor_B` 0,2 a 0,7, `PERDIDA_MAX` 100 a 300 (constantes del módulo).

## 2026-12-02 — X5V4-A4: `T` = 90 días y parámetros del sampleo en un archivo de configuración

**Decisión (Mauricio):** como una iteración de 5 configuraciones con 30 días tardaba 0,2 a 1,7 s, `T` sube de 30 a 90 días y pasa a ser configurable. Todo lo configurable del sampleo (`T_DIAS`, `MESES_PREVIOS`, `K_CONFIGS`, `CAPITAL`, `P_SIN_TOPE` y los rangos de los 8 parámetros de primera categoría) vive en `scripts/X5_sampleo_config.py`. Reemplaza el "`T` = 1 mes" del 2026-11-29 y el "30 días fijos" de la entrada anterior.

**Resultado (Claude):** con `T` = 90, 10 iteraciones de BTCUSD tardan en promedio 2,2 s (0,5 a 4,6 s) por 5 configuraciones; `[X5V4-A6]` mide el costo real. Cada iteración guarda su `T` (`Iteracion.T`) porque cambiarlo entre corridas mezcla horizontes distintos.

**Provisorio (Claude):** los rangos de `K` (0,5 a 2), `N_EXP` (0,5 a 3) y `LAMBDA` (1/1000 a 1/2) no se usan en el sampleo (los soportes son al azar); quedan declarados para `[X5V4-D4]`. Los dos primeros vienen del `X5_PARAM_RANGES` del X5 anterior; el de `LAMBDA` se ensanchó porque el anterior (1/1000 a 1/50) no cubría el valor de producción (1/5). Sin evidencia todavía: se fijan con argumento en D4.

## 2026-12-02 — X5V4-A4: `T` = 365 días

**Decisión (Mauricio):** `T_DIAS` sube de 90 a 365 en `scripts/X5_sampleo_config.py`. Reemplaza el 90 de la entrada anterior.

**Resultado (Claude):** 10 iteraciones de BTCUSD real con 5 configuraciones cada una tardan en promedio 5 s (1,3 a 10,7 s), contra 2,2 s con 90 días. Las pruebas del sampleo pasan.

**Advertencia (Claude):** con `T` = 365 los inicios posibles de `t2` van de 2022-03 a 2025-12 (unos 3,7 años), así que casi todas las iteraciones ven futuros que se superponen en gran parte: de hecho hay unos 3 o 4 años independientes de historia. Los datos serán menos independientes entre sí de lo que sugiere el número de iteraciones, y la validación por tiempo de `[X5V4-B4]` tendrá pocos tramos (con la caída y el hueco de `T`). También cambia lo que mide la cuenta: un año seguido con 3.000 USD y `PERDIDA_MAX` de 100 a 300 llega más a menudo al estado quemado. Abierto: revisar en `[X5V4-A6]` la proporción de iteraciones quemadas y el costo total.

## 2026-12-02 — X5V4-A5: guardado de las iteraciones en Parquet por lotes

**Decisión (Mauricio):** formato Parquet por lote (descartado: SQLite único, porque varios procesos escribiendo a la vez se bloquean entre sí y el análisis con pandas igual exige exportar).

**Criterios de implementación (Claude):** `scripts/X5V4_recolectar.py`, en `resources/x5/v4/{ACTIVO}_s{SEMILLA}/`, tres tablas (`iteraciones`, `configs`, `soportes`) con un archivo `lote_{i0}_{i1}.parquet` por lote de 20 iteraciones. Escritura vía temporal oculto y `os.replace`; `configs` se escribe al final y confirma el lote, lo huérfano de las otras tablas se borra al arrancar. Cada iteración es función de (semilla, id), así que repetir un lote da lo mismo y reanudar es repetir el comando (con un `--n` mayor agrega iteraciones). `manifiesto.json` guarda activo, semilla y `X5_sampleo_config`: si cambian entre corridas se corta (no se mezclan reglas); la versión del código (commit, con `+sin_commit` si `scripts/` tiene cambios) va por iteración. La curva diaria es una lista de `T_dias` valores por configuración (día k desde `t2`), no una fila por día.

**Medición (Claude):** 10 iteraciones de BTCUSD real (`T` = 365, 5 configuraciones): 372 KB, unos 37 KB por iteración (50.000 iteraciones: cerca de 2 GB). Con 4 procesos, los resultados son idénticos a los de 1 proceso y a los de una corrida reanudada en dos partes.

**Límite (Claude):** `valor_min_usd` y `caida_max_usd` se miden en los cierres horarios de la cuenta, no dentro de la hora (el simulador no anota el peor valor de la cuenta intra-vela). Para la cola de pérdidas de `[X5V4-C1]` puede subestimar; decidir antes de usarlo si importa.

## 2026-12-02 — X5V4-A6: tamaño de la recolección y lo que mostró la corrida corta

**Decisión (Mauricio):** recolectar **25.000 iteraciones** de BTCUSD (semilla 0) en una primera etapa y, si la revisión de `[X5V4-A7]` sale limpia, extender a 50.000 repitiendo el comando con `--n 50000` (corre solo los ids 25.000 a 49.999; exige misma semilla y sin cambios en `X5_sampleo_config.py`). Descartado: 50.000 directo, porque con `T` = 365 hay solo 3 o 4 años de historia independiente y más iteraciones no agregan tanto como parece.

**Medición (Claude):** 500 iteraciones, 6 procesos, resumidas con `scripts/X5V4_resumen.py`: 1,8 a 2,3 s por iteración en tiempo real (10,5 s de CPU por proceso); 50.000 iteraciones toman 25 a 32 h y pesan cerca de 1 GB (unos 20 KB por iteración). Un parcial medido mientras corrían otros procesos dio 3,6 s: la velocidad depende de qué más use el Mac.

**Hallazgos para decisiones posteriores (Claude):** (1) el tope se activa en 78 a 89 % de las configuraciones que lo tienen; con tope no hay cuentas quemadas y la caída máxima media baja de unos 2.700 a entre 1.330 y 1.710 USD, a cambio de un resultado medio menor (unos 870 contra 1.285 USD): insumo de `[X5V4-C1]`. (2) Sin tope se quema el 18,4 % de las configuraciones (17 % de las iteraciones tiene al menos una), normalmente hacia el día 90. (3) Solo el 42,5 % de las configuraciones no activa el tope ni cruza 2 o más OE en un salto: la opción 2 de `[X5V4-B3]` (una fila por soporte) es exacta solo para ellas.

## 2026-12-03 — X5V4-B1: variables base del estado `s_t`

**Decisión (Mauricio):** `s_t` parte con 5 variables, todas causales, en días y en proporción al precio: `vol_7d` y `vol_56d` (volatilidad diaria realizada de 7 y 56 días), `rango_30d` ((máx High − mín Low) / Close del último mes), `vol_rel` (ln del volumen medio de 7 días sobre el de 56) y `dd_30d` (Close / máx High de 30 días − 1). Fórmulas en `scripts/X5V4_estado.py`; el catálogo completo (23 candidatas) queda para ampliar si aportan.

**Descartado:** (a) solo las 4 con evidencia, sin `dd_30d`: se mantiene la caída desde el máximo que pidió Mauricio, por el mecanismo de riesgo (en estados adversos la caída máxima de 7 días pasa de −5,7 % a −8,6 %), no por evidencia en BTC; se prueba su aporte antes de entrenar y se saca si no suma. (b) `ret_30d` (tendencia explícita): Spearman 0,84 con `dd_30d` y la misma evidencia débil. (c) Ventanas de 90 días o más: el sampleo parte 2 meses (59 días) después del primer dato, y no estarían completas en los primeros `t`.

**Evidencia (Claude, BTCUSD, `X5/verificaciones_v4/10_b1_estado.py`):** solo la volatilidad se relaciona de forma estable con el futuro (`vol_7d` contra la volatilidad de los 365 días siguientes: Spearman +0,28, mismo signo en 3 de 4 años); rango y volumen relativo con el resultado medio de las configuraciones (+0,16 y +0,10, 3 de 4 años). Tendencia, distancia a la media y caída desde el máximo no muestran relación estable (Spearman entre 0,00 y +0,08 con el retorno futuro, varios con el signo contrario en los 4 años). Con `T` = 365 los futuros de `t2` cercanos se solapan y hay 4 años calendario: la evidencia sirve para descartar y ordenar, no para demostrar.

**Convención:** `t` es la última vela cerrada (la del sampleo); `s_t` usa velas con fecha <= `t`, la "información hasta t−1" de la propuesta. En la recolección `t` y `t2` son independientes: `s_t` se relaciona con el futuro solo a través de `s_t2` (insumo de `[X5V4-B5]`).

## 2026-12-04 — X5V4-C1a: la cuenta quemada se cierra al quemarse

**Decisión (Mauricio):** en el objetivo (ΔP&L a 365 días), una cuenta que se quema (`ts_quemado`: stop-out o valor ≤ 0) se cierra ahí y queda penalizada con lo que perdió: su ΔP&L es el valor de la cuenta al cierre del día en que se quemó (mínimo 0) menos el capital. El "peor mes" de esas cuentas se mide con la curva congelada desde ese día.

**Descartado:** (a) dejar que el simulador siga operando con saldo negativo (no es real: el bróker liquida; hasta −24.598 con 3.000 de capital); (b) −capital fijo (da casi lo mismo, −3.000 contra −2.747 de promedio, pero tira información). El valor exacto en el instante de la quema no se guarda (solo cierres diarios): es una aproximación.

**Evidencia (Claude, BTCUSD, 50.000 iteraciones):** `X5/verificaciones_v4/12_c1_riesgo.py` y `X5/verificaciones_v4/C1_resultados.md`. Sin tope se quema el 17,7 % de las cuentas; con tope, 0 %.


## 2026-12-04 — X5V4-B2: variables base del escenario `h_t`

**Decisión (Mauricio):** `h_t` parte con 4 variables, todas medidas sobre [`t2`, `t2 + T`) y en proporción al precio inicial: `ret_T` (retorno log de todo el futuro), `vol_T` (volatilidad diaria realizada), `dd_max_T` (peor caída desde un máximo, en cualquier momento) y `eficiencia_T` (|retorno| sobre la suma de |retornos| por vela: tendencia limpia contra vaivén). Constante `ESCENARIO_BASE` en `scripts/X5V4_escenario.py`; las 9 candidatas siguen calculándose como catálogo.

**Descartado:** `mayor_caida_T`, `mayor_subida_T`, `rango_T`, `frac_bajo_T` y `dia_min_T`: |ρ| entre 0,81 y 0,96 con `ret_T`, así que no agregan una dimensión nueva. Si en `[X5V4-C3]` el techo muestra que falta describir la cola, se prueba `mayor_caida_T` antes que el resto.

**Evidencia (Claude, BTCUSD, `X5/verificaciones_v4/11_b2_escenario.py`, `B2_resultados.md`):** seis de las nueve candidatas forman un solo grupo de redundancia; `vol_T` (|ρ| <= 0,22 con todas), `dd_max_T` (<= 0,79) y `eficiencia_T` (<= 0,81) quedan fuera de él. `dd_max_T` y `ret_T` son las que más se relacionan con el nivel del resultado (+0,66 y +0,64, mismo signo en los 4 años) y con si gana una configuración con tope (`dd_max_T` −0,23, 4 de 4 años). Con `T` = 365 los futuros de `t2` cercanos se solapan y hay 4 años calendario: la evidencia sirve para descartar y ordenar, no para demostrar.

## 2026-12-04 — X5V4-B3: tablas de entrenamiento (dos formas de entregar `η_t`)

**Decisión (Mauricio aprobó el plan; Claude fijó los detalles):** `scripts/X5V4_tablas.py` arma en `resources/x5/v4/{ACTIVO}_s{SEMILLA}/entrenamiento/` dos tablas que se unen por (`id`, `config`). `contexto.parquet` (250.000 filas) trae `s_t`, `s_t2`, `h_t`, `y_t` rápido, las salidas (`resultado_usd`, `caida_max_usd`, `quemada`), la marca `exacta` y, como **versión 1**, 10 conteos de soportes por tramo de distancia al precio (`TRAMOS`: −60, −40, −25, −10, 0, +10, +25, +50 y +100 %). `soportes_ml/` (27,5 millones de filas) es la **versión 2**: una fila por soporte con `j`, `pos`, `distancia_t`, distancia a los dos vecinos y lo que rindió cada uno; no repite `s_t`/`h_t`/`y_t`.

**Criterios de implementación (Claude):** `s_t2` se toma en la última vela cerrada antes de `t2` (el futuro parte con la apertura de `t2`; la vela `t2` ya es futuro). Los conteos por tramo son conteos y no fracciones, para que `N` quede implícito. `tope` queda NaN con `sin_tope` = True. Vecino ausente = distancia 0. El 42 % de los soportes está sobre el precio de `t` (O0), por eso los tramos cubren hasta +100 % y más.

**Evidencia (Claude, BTCUSD, 50.000 iteraciones):** los conteos suman `N` en las 250.000 filas; la suma de los soportes reproduce `resultado_usd` en todas (error 1e-10); 0 NaN en las entradas. `exacta` (tope no activado y sin saltos múltiples) = 42,9 % de las configuraciones: solo ahí el rendimiento por soporte es independiente de los demás. El 0,17 % de las configuraciones tiene soportes juntados por el simulador (mismo centavo): tienen menos filas que `n`.

**Pendiente:** la comparación de rendimiento entre las dos versiones queda en `[X5V4-D1]` (necesita la separación por tiempo de `[X5V4-B4]`).

## 2026-12-04 — X5V4-P1: ruta "política tabulada" y decisiones de riesgo C1b a C1e

**Decisión (Mauricio eligió la ruta A y delegó lo técnico en Claude):** en vez de redes, la política dinámica es una tabla "tramo del estado → configuración rápida", probada fuera de muestra y publicada a X1 en demo desde el principio (adelanta lo que era `[X5V4-F3]`). Las redes (`[C4]` a `[C6]`, `[D1]` a `[D4]`) quedan en pausa.

**Resultado (Claude, `X5/verificaciones_v4/13_politica_tabulada.py`, `P1_resultados.md`):** la mejor celda (pérdida máxima × tope) es la misma en los 30 casos (5 variables de `s2` × 3 terciles × H = 90 y 365 días): pérdida máxima 233–300 con tope 0,50–0,67. Fuera de muestra la política pierde contra la fija (Δ medio de J −262 a 0) y el placebo da Δ ≈ 0. El estado no cambia la mejor configuración en BTCUSD con estos datos; por ahora la "tabla" tiene una sola fila. La mejor celda está en el borde del rango sorteado (tope 0,50 y pérdida máxima 300).

**Decisiones de riesgo (Claude, con la evidencia de `C1_resultados.md`):** (C1b) X1 no queda sin tope: tope 0,60 de la cuenta (dentro de 0,50–0,67); (C1c) criterio J = 0,5·media + 0,5·CVaR 10 %, con el % de cuentas quemadas como dato aparte; (C1d) la caída mensual se mide como dato y no se fija como límite; (C1e) pérdida máxima 250 con tope (X1 hoy usa 200). `A` y `factor_B` quedan como están en X1: no mueven el resultado.

**Descartado:** seguir con redes ahora (no hay señal de estado que aprender con 4 años de BTCUSD); elegir el tope fuera del rango explorado sin recolectar (el óptimo puede estar más allá del borde: `[X5V4-P3]`).

**Alcance:** solo BTCUSD tiene evidencia. La demo parte con BTCUSD; los otros activos se agregan al repetir el proceso (`[X5V4-F4]`).

## 2026-12-04 — X5V4-P4: función biobjetivo (no quemar + ganar)

**Decisión (Mauricio):** el objetivo es biobjetivo: asegurar que no se queme la cuenta (maximizar esa probabilidad) y ganar lo más posible. **Reemplaza** el criterio J = 0,5·media + 0,5·CVaR 10 % de `[X5V4-C1c]`.

**Implementación (Claude):** `scripts/X5V4_objetivo.py`. Los dos objetivos no se mezclan: seguridad (`p_quemar` y, como colchón, `p_casi` = el valor de la cuenta bajó de la mitad del capital) y ganancia (ΔP&L medio). `frontera` entrega lo no dominado; `elegir` toma la mayor ganancia con un riesgo máximo. El colchón aceptado lo fija Mauricio; la ganancia se maximiza dentro de él.

**Evidencia (`P4_resultados.md`):** tope entre 0,5 y 1,0 deja la quema en 0 % (1 de 167.000); sin tope, 13 a 21 %. Dentro de 0,5–1,0 la ganancia sube de +708 a +992 y el colchón de 9 % a 28 %. La frontera real está entre tope 1,0 y sin tope, y no se exploró. El riesgo de casi quemar no sigue a la volatilidad: no hay dinamismo por estado.

**Arranque en demo (Claude):** tope 0,60 y pérdida máxima 250 (punto conservador, colchón 9–14 %, quema 0 %); se sube el tope por pasos cuando `[X5V4-P3]` ubique dónde empieza la quema. **Descartado:** fijar el tope en 1,0 ya (colchón de 25 a 28 % y el punto de quema sin ubicar).

## 2026-12-04 — X5V4-P3: dónde empieza la quema y `NIVEL_RIESGO`

**Evidencia (Claude, `P3_resultados.md`, BTCUSD, 50.000 simulaciones a 365 días con tope 0,5 a 3,0):** la quema es 0 % hasta tope 1,0, empieza en 1,0–1,25 (1,9 %), llega a 8,5 % en 1,25–1,5 y se estabiliza en ~19 % desde 2,5 (equivale a no tener tope). La pérdida máxima no mueve ese punto; sí mueve el colchón.

**Decisión (Mauricio):** el tope de Órdenes Abiertas se elige con un solo número, `NIVEL_RIESGO` (0 a 100) en `config.py`, mapeado lineal a la fracción: 0 → 0,5 y 100 → 4,0 (`TOPE_OA_FRACCION` sale de él). Zonas comentadas en el código: verde 0–14 (tope hasta 0,99, quema 0 %), amarilla 15–28 (1,03 a 1,48, quema 2 a 9 %), roja 29–100 (desde 1,52, quema 12 a 19 %). Mauricio elige siempre ese parámetro. Valor por defecto: 10 (tope 0,85, verde). En demo piensa subir por pasos hasta ~1,4 (nivel 26).

**Propuesta de Claude, sin confirmar:** techo 1,4 en demo (el costo real de la quema no existe ahí, pero 4 semanas por paso no detectan una quema de 2 a 9 % anual) y techo 1,0 (nivel 14) para cuenta real, que es lo que la simulación mostró sin quema.

**Alcance:** solo BTCUSD. Con spread 0 la ganancia simulada es mayor que la real. Sobre tope 3,0 (nivel 71) no se simuló.

## 2026-12-04 — X5V4-P2: X1 con tope de Órdenes Abiertas

**Decisión (Claude, rama `x5v4-p2-tope-oa`; Mauricio aprobó la unión y se unió a `master` el 2026-12-07, merge `fd6a833`):** X1 aplica `cupo_oa` por activo con el `equity` de la cuenta, antes del reemplazo y de la promoción de O0 a OE (también en pausa), igual que el simulador. `TOPE_OA_FRACCION = None` lo apaga. `PERDIDA_MAX` de BTCUSD pasa de 200 a 250 (`[X5V4-C1e]`); `NIVEL_RIESGO` queda en 10 (tope 0,85).

**Diferencia conocida con el simulador:** X1 decide O0 → OE antes de cerrar por pérdida máxima, así que el cupo que libera ese cierre se usa un ciclo después (segundos en vivo). No se cambió el orden de X1 (aprobado en `[X5V4-A1]`); la prueba de paridad con tope usa pérdida máxima enorme para no cruzarla.

**Descartado:** un cupo compartido entre activos (la demo parte solo con BTCUSD y la evidencia es de un activo; con varios, cada uno usa toda la cuenta y el riesgo total es la suma de sus cupos, anotado en `x5v4_reglas_ordenes.md`).

## 2026-12-06 — X5V4-B4: separación por `t`, sin hueco, examen final desde 2026-04-01

**Decisión (Mauricio):** la separación entre entrenamiento y examen final es por `t` (el "hoy" de cada iteración), no por `t2`. Examen final = iteraciones con `t` desde 2026-04-01 (8 meses, 7.061 de 50.000); entrenan las otras 42.939, partidas en 3 bloques de tiempo de 14.313 para la validación cruzada. Que los futuros `[t2, t2 + T)` se traslapen entre las partes no importa, y no se descarta ningún hueco. Se exige siempre `t2 <= último día de datos − T` (ya lo cumple el sampleo). La fecha no se mueve al actualizar la historia (`X5V4_FECHA_INTOCABLE` en `config.py`). Reemplaza la redacción del ítem ("`t2` dentro del tramo de entrenamiento", "hueco de `T`").

**Criterio (Claude):** `scripts/X5V4_separacion.py` asigna por `id` (todas las configuraciones de una iteración juntas), escribe `entrenamiento/separacion.parquet` y entrega el examen final solo con `examen_final=True`. Los parámetros van en `config.py` y no en `X5_sampleo_config.py`, porque el manifiesto de la recolección guarda ese archivo y cortaría la reanudación si cambia.

**Consecuencia conocida:** como `t2` sale de toda la historia, los futuros del examen pueden haber aparecido en el entrenamiento; el examen mide decisiones con un "hoy" que el modelo no vio, no futuros nunca vistos. Si más adelante se quiere ese examen más estricto, la alternativa es separar por `t2` con un hueco de `T` (con `T` = 365 y 2026-04-01 el examen queda vacío; con inicio del examen en 2025-04-01, entrenarían ~18.000 y examinarían ~8.900).

**Descartado:** la fecha 2026-04-01 como cifra con motivo propio: venía de la propuesta del informe de X5 (2026-11-22), equivale a "reservar los últimos 8 meses"; 6 meses (5.295) y 12 meses (10.578) quedaron como alternativas.

## 2026-12-06 — X5V4-C2: rivales de las redes

**Resultado (Claude):** con el estado de hoy (`s_t`) un modelo simple no predice el ΔP&L (R² −0,06 fuera de muestra) ni distingue casi quemar (AUC 0,51); con el escenario `h_t` sí (R² 0,37, AUC 0,83) y con los soportes más (R² 0,67). Como decisor, regresión y árboles sumados mirando solo `s_t` no le ganan a la mejor configuración fija (Δ de −20 a +17 USD, intervalos del 90 % con 0, y hasta 8 % de cuentas quemadas contra 0 %). Detalle en `X5/verificaciones_v4/C2_resultados.md`.

**Criterio (Claude):** los rivales son (1) la fija: celda de mayor ganancia con P(casi quemar) <= colchón (0,15 y 0,25), que da +571 y +623 USD fuera de muestra; (2) para la red evaluadora, árboles sumados con `s_t` + `h_t` + `y` (R² 0,374 en ΔP&L, 0,266 en mayor caída, AUC 0,832). La red decisora debe superar a la fija con intervalo sobre 0 y sin cuentas quemadas.

**Límite:** `s2_*` no entra como entrada (los futuros de validación aparecen en el entrenamiento con otro `t` y lo identificarían). El examen final (`t` desde 2026-04-01) ya fue usado por `[X5V4-P1]`, `[X5V4-P3]` y `[X5V4-P4]` antes de definirse en `[X5V4-B4]`: la configuración de la demo (tope 0,85, pérdida máxima 250) se eligió viéndolo.

## 2026-12-06 — X5V4-C3: criterio de corte (anotado antes de calcular)

**Decisión (Mauricio, a propuesta de Claude):** la sección de redes y soportes sigue solo si conocer el escenario del futuro (`h_t`) permitiría ganar bastante más que la mejor configuración fija. Medida: Δ de ΔP&L medio de la política que elige celda conociendo `h_t` (techo con `h_t`), contra la mejor fija, fuera de muestra, para los colchones 0,15 y 0,25, **sin más cuentas quemadas ni más P(casi quemar) que la fija**. **Se sigue** si Δ >= +150 USD (unos 5 puntos del capital de 3.000, un cuarto de la ganancia de la fija) en los dos colchones y el percentil 5 del intervalo del 90 % es mayor que 0. **Se detiene y se replantea** en cualquier otro caso. Razón: el estado de hoy es, como mucho, una señal imperfecta de `h_t`; si ni conociendo `h_t` se supera a la fija, ninguna red que vea solo el estado lo hará.

**Cómo se mide (Claude):** con los datos ya recolectados, que traen un solo futuro por `t` (no `m` ≥ 50 escenarios por `t`, que exigiría otra recolección). (a) Techo con visión perfecta: la mejor `y` de las 5 de cada iteración, con y sin la condición de no casi quemar (referencia, no alcanzable). (b) Techo con `h_t`: política del modelo simple con `s_t` + `h_t` + `y`, medida igual que la Tabla B de `[X5V4-C2]`. Si (b) pasa el criterio, el siguiente paso es medir si `s_t` predice `h_t` (`[X5V4-B5]`) antes de gastar en una recolección con `m` escenarios por `t`.

**Resultado de `[X5V4-C3]` (Claude):** conociendo `h_t`, la política de árboles gana +1.008 y +1.076 USD sobre la fija (colchones 0,15 y 0,25), con menos casi quemar pero 1,0 y 1,6 % de cuentas quemadas contra 0 %: por el criterio escrito, **se detiene** (falla la condición de quema). Ese resultado no es la evidencia: el criterio no distinguía techo alto de techo alcanzable. Cada parte de `h_t` por separado da +600 a +1.060 (con 4 años de mercado identifica el año del futuro), y con el estado al partir el futuro la dirección y la caída no se anticipan (ρ de −0,10 a 0,15; solo la volatilidad, ρ ≈ 0,3). Detalle en `X5/verificaciones_v4/C3_resultados.md`.

**Pendiente (Mauricio):** si la sección de redes y soportes se detiene (recomendación de Claude: sí, junto con `[X5V4-P1]` y `[X5V4-C2]`, y seguir con `[X5V4-P5]` y `[X5V4-F4]`) o si antes se prueba `[X5V4-B5]`, que mide cuánto de `h_t` se anticipa pesando los futuros por parecido a hoy.

## 2026-12-07 — X5V4-B5: no pesar los futuros por parecido; la sección de redes sigue con C4

**Decisión (Mauricio, a propuesta de Claude):** no usar pesos por parecido al estado de hoy. Con `vol_56d` o las 5 variables, pesos suaves o el 20 % más cercano, ningún caso le gana a la mejor fija (Δ de J de −34 a −318) y la mejor celda es la misma en mercado calmo y volátil. `[X5V4-C5]` promedia los escenarios por igual. Detalle en `X5/verificaciones_v4/B5_resultados.md`.

**Descartado:** los pesos por parecido (suaves o solo los más cercanos) como forma de dar dinamismo sin red. Razón: "parecido a hoy" resultó ser casi el mismo año, no una señal del estado.

**Sección de redes (pendiente de `[X5V4-C3]`):** Mauricio la sigue en vez de detenerla: se parte con `[X5V4-C4]` (red evaluadora), con la regla de `[X5V4-C2]` como piso (árboles sumados con `s_t` + `h_t` + `y`: R² 0,374 en ΔP&L, 0,266 en mayor caída, AUC 0,832). Si la evaluadora no supera ese piso fuera de muestra, no se sigue con `[X5V4-C5]`.

## 2026-12-07 — X5V4-C4: la red evaluadora no le gana a los árboles

**Resultado (Claude):** con las mismas entradas y pliegues que `[X5V4-C2]` (`s_t` + `h_t` + `y`, validación cruzada por 3 bloques de `t`), una red de propagación hacia adelante empata en ΔP&L (R² 0,377 contra 0,374, gana 1 de 3 bloques) y pierde en mayor caída (0,212 contra 0,266) y en casi quemar (AUC 0,783 contra 0,832). Por el criterio escrito antes de calcular (superar en las tres medidas y en al menos 2 de 3 bloques cada una): **no gana**. Detalle en `X5/verificaciones_v4/C4_resultados.md`.

**Cómo se llegó:** dos rondas (36 ajustes). La ronda 1 separaba el tramo interno de corte al azar por `id` y la red perdía por mucho (R² 0,22); el tramo interno era filtrado por las iteraciones vecinas en `t` y no detectaba el sobreajuste. La ronda 2 lo separa por tiempo, con hueco, y prueba tres intensidades de regularización; el criterio no se cambió. Ajuste elegido por error interno: capas 32×32, `alpha` 1 (con `alpha` 10 la red queda mejor afuera, 0,40 en ΔP&L, pero igual pierde en AUC y no se eligió con el bloque de validación).

**Diagnóstico para `[X5V4-C5]`:** dentro de una misma iteración (mismo estado, futuro y soportes; cambia solo `y`) la red y los árboles ordenan casi igual las 5 configuraciones (R² 0,08 a 0,11 en ΔP&L; gana +396 y +406 USD al elegir con el modelo contra +777 del techo), y eso conociendo el futuro. Lo que una red decisora aprovecharía de `y` es poco.

**Pendiente (Mauricio):** si la sección de redes se detiene aquí o sigue. Recomendación de Claude: detenerla (junto con `[X5V4-P1]`, `[X5V4-C2]` y `[X5V4-C3]`, que ya apuntaban a que el estado de hoy no anticipa el futuro) y seguir con `[X5V4-P5]` y `[X5V4-F4]`. Alternativa: una ronda 3 de `[X5V4-C4]` (red aparte con pérdida de clasificación para "casi quemar" y criterio de elección de `alpha` anotado antes), que no cambiaría `[X5V4-C3]`: aun con la red perfecta, el techo conociendo el futuro no es alcanzable.

## 2026-12-07 — X5V4-Q: dinamismo según cómo viene la cuenta (se prueba en el simulador antes de X1)

**Decisión (Mauricio, a propuesta de Claude):** el dinamismo que sigue no viene del estado del mercado (sin señal en `[X5V4-P1]`, `[X5V4-C2]` y `[X5V4-C3]`) sino de cómo viene la cuenta: si cae desde su mejor punto, bajar el tope de Órdenes Abiertas; si viene ganando, subirlo con techo 1,0. Hoy el cupo ya depende del valor de la cuenta (`cupo_oa` con el `equity` en X1 y con `valor_cuenta` en el simulador), pero no de la caída desde el máximo. Se prueba primero en el simulador de `[X5V4-A3]` contra la fija de la demo (`[X5V4-Q1]` a `[X5V4-Q3]`), sin tocar X1; solo si gana pasa a demo (`[X5V4-Q4]`).

**Descartado por ahora:** redes y soportes aprendidos (`X5_V4_pausa`); se retoman solo si la demo o otros activos muestran señal del estado del mercado.

## 2026-12-07 — X5V4-Q1: regla según la cuenta y criterio (anotados antes de calcular)

**Decisión (Mauricio aprobó el criterio, a propuesta de Claude):** la fracción del tope de Órdenes Abiertas depende de cómo viene la cuenta. `caída` = cuánto bajó el valor de la cuenta desde su máximo (el máximo parte en el capital); `ganancia` = valor sobre el capital inicial. `fracción = 0,85 + 0,15 × min(1, ganancia / 20 %) − 0,35 × min(1, caída / 30 %)`, acotada entre 0,5 y 1,0 (techo 1,0: sobre eso empieza la quema, `P3_resultados.md`). El cupo se calcula como hoy, `cupo_oa(fracción, valor, pérdida_max, ...)`, con pérdida máxima 250. La referencia es la fija de la demo (tope 0,85, pérdida máxima 250).

**Variantes:** **A** solo protege (sin el término de ganancia; piso 0,5 con 30 % de caída); **B** protege y sube (la fórmula completa); **C** protege más rápido (como A, pero piso con 15 % de caída). Cupo con capital 3.000, pérdida máxima 250 y lotaje mínimo (fija / A / B / C): cuenta 3.000 en su máximo 10 / 10 / 10 / 10; cuenta 2.700 con máximo 3.000 9 / 7 / 7 / 6; cuenta 2.100 con máximo 3.000 7 / 4 / 4 / 4; cuenta 3.600 en su máximo 12 / 12 / 14 / 12.

**Criterio (BTCUSD, `[X5V4-Q3]`):** cada variante contra la fija sobre las mismas iteraciones (solo cambia el tope), diferencia pareada por simulación, intervalo del 90 % por bootstrap en bloques de mes de `t`. Una variante gana solo si cumple las cuatro: (1) ganancia media mayor, con el límite inferior del intervalo sobre 0; (2) 0 cuentas quemadas; (3) límite superior de la diferencia en `p_casi` (`scripts/X5V4_objetivo.py`) de a lo más +1 punto; (4) ganancia mayor en al menos 3 de los 4 años. El peor 10 % (`cvar10`) se reporta sin ser condición. La ganadora (mayor ganancia entre las que cumplen) se repite una vez con una semilla nueva (`BTCUSD_s2`) y debe volver a cumplir las cuatro. Si ninguna gana, la regla se descarta y se anota aquí.

**Riesgos anotados:** (a) recortar el cupo cuando el precio está bajo puede costar ganancia, porque ahí las OE compran más barato; lo mide `[X5V4-Q3]`; (b) en X1 el máximo de la cuenta tendría que guardarse en disco para sobrevivir a un reinicio; se ve en la fase F si la regla gana.

## 2026-12-07 — X5V4-Q2: la regla según la cuenta en el simulador (rama `x5v4-q2-tope-cuenta`)

**Hecho:** `ReglaCuenta`, `REGLAS_CUENTA` (A, B, C de `[X5V4-Q1]`) y `fraccion_tope` en `scripts/reglas_ordenes.py`; `Params.regla_cuenta` (None = tope fijo) y `Simulador.maximo_cuenta` en `scripts/X4_v4_recolector.py`. Con regla, `Params.tope` es la base (0,85). X1 no la usa.

**Aclaraciones a la fórmula de Q1 (Claude, sin cambiar el criterio):** (a) la ganancia solo sube: bajo el capital inicial vale 0, porque la pérdida ya la castiga la caída; con ganancia negativa B castigaría dos veces y dejaría de ser "A más subida". Los cuatro ejemplos de cupo de Q1 dan igual con ambas lecturas. (b) El máximo de la cuenta se actualiza solo al cierre de cada hora (`_anotar_cuenta`), no dentro de ella: así el cupo sube con el valor de la cuenta durante la hora y `_tope_puede_actuar` sigue acotándolo con el valor en el mínimo y en el máximo de la vela (el atajo de minutos da lo mismo que usar minutos siempre, probado con A, B y C). El máximo se mide al cierre horario, no tick a tick; X1 en vivo lo vería con más resolución.

**Verificación:** regla apagada = diferencia 0 contra el simulador anterior en 9 corridas con datos reales de BTCUSD (3 ventanas × tope None, 0,85 y 0,5; curva, operaciones y soportes idénticos); una regla neutra (sin subida ni bajada) da lo mismo que la fija; los cupos de Q1 (fija / A / B / C: 10/10/10/10, 9/7/7/6, 7/4/4/4, 12/12/14/12) están como prueba.

## 2026-12-08 — X5V4-Q3: la regla según la cuenta no le gana a la fija (se descarta)

**Resultado (BTCUSD, 10.000 iteraciones de `BTCUSD_s0` × fija/A/B/C; detalle en `X5/verificaciones_v4/Q_resultados.md`):** ninguna variante cumple las cuatro condiciones de `[X5V4-Q1]`. Contra la fija de la demo (tope 0,85, pérdida máxima 250), la ganancia media baja en las tres: A −90 USD (intervalo del 90 %: −133 a −47), B −24 (−49 a −2), C −131 (−191 a −71); la casi quema baja 4,5, 2,1 y 6,7 puntos y el peor 10 % mejora 285, 171 y 381 USD; 0 cuentas quemadas; ganan en solo 1, 2 y 1 de los 4 años. Por criterio, la regla se descarta; no se confirma con `BTCUSD_s2` ni se extiende a las 50.000 iteraciones (no hay ganadora y el signo no cambiaría).

**Descartado:** `[X5V4-Q4]` (la regla en X1, en demo), que dependía de que Q3 ganara. El código de `[X5V4-Q2]` (`ReglaCuenta`, `REGLAS_CUENTA`, `fraccion_tope`) queda en la rama `x5v4-q2-tope-cuenta`, sin unirse a `master`.

**Elección de tamaño (Claude):** 10.000 de 50.000 iteraciones, porque el intervalo remuestrea ~46 meses de `t2` y eso, no el número de iteraciones, limita la precisión; la corrida completa eran ~16 h. Regla de parada anotada antes de correr: extender solo si el resultado quedaba en el límite; no quedó.

**Abierto (no probado):** si B (la que menos cede, ~12 USD por punto de casi quema) le gana a simplemente bajar el tope fijo no se midió; en `P4_resultados.md` la fija cede ~16 USD por punto con parámetros sorteados. Se medirían fijas con tope menor sobre las mismas iteraciones (~2 h por tope) si Mauricio lo pide.

## 2026-12-10 — X5V4-C4, ronda 3: criterio anotado antes de calcular

**Decisión (Mauricio, a propuesta de Claude):** hacer una ronda 3 de la red evaluadora en vez de detener la sección. Cambia solo la regularización y la forma de elegir; entradas, pliegues, rival (árboles de `[X5V4-C2]`) y criterio de victoria no cambian.

**Qué cambia:** `alpha` pasa a 10, 30 y 100 (10 era el borde de la grilla de la ronda 2 y el mejor afuera), con los mismos 3 tamaños de capas y 3 semillas. El ajuste ya no se elige con el tramo final de `t` (eligió `alpha` 1, que afuera rindió peor) sino con validación cruzada por bloques de tiempo anidada: dentro del entrenamiento de cada pliegue externo (2 bloques) se entrena con un bloque y se valida con el otro, en los dos sentidos; error = error cuadrático medio de las tres salidas estandarizadas, promediado entre pliegues internos y semillas; gana el de menor error. El bloque de validación externo no entra en la elección. Cada pliegue externo puede elegir un ajuste distinto, y las medidas se calculan con esas predicciones.

**Criterio de victoria (el de la ronda 2):** la red gana si supera a los árboles en R² del ΔP&L, R² de la mayor caída y AUC de casi quemar con todas las filas juntas y, en cada medida, en al menos 2 de los 3 bloques.

**Límite anotado antes de calcular:** los 3 bloques ya mostraron en la ronda 2 que `alpha` 10 rinde mejor afuera; esta ronda no es un examen virgen aunque la elección sea anidada. Ajustes de red probados en total: 9 (ronda 1) + 27 (ronda 2) + 27 (ronda 3, 9 de ellos repiten `alpha` 10).

**Si pierde:** se detiene la sección de redes y no hay ronda 4 en BTCUSD; se vuelve a probar `[X5V4-C4]` cuando haya datos recolectados de un activo nuevo, una acción (por ejemplo TSLA). **Si gana:** no pasa sola a `[X5V4-C5]`; Mauricio decide, con el diagnóstico dentro de la iteración (ronda 2: la red ordena las 5 configuraciones igual que los árboles).

## 2026-12-10 — X5V4-C4, ronda 3: la red tampoco gana; la sección de redes se detiene

**Resultado (Claude):** con `alpha` de 10, 30 y 100 y ajuste elegido por validación cruzada anidada por bloques de tiempo, la red empata en ΔP&L (R² 0,3739 contra 0,3741, gana 1 de 3 bloques) y pierde en mayor caída (0,1555 contra 0,2662, 0 bloques) y en casi quemar (AUC 0,7887 contra 0,8323, 1 bloque). Por el criterio anotado antes: **no gana**. Detalle en `X5/verificaciones_v4/C4_resultados.md`.

**Por qué no es un problema de la elección:** ningún ajuste de la grilla cumple el criterio ni mirando afuera; el mejor fijo (128×64×32, `alpha` 10) da 0,407 / 0,254 / AUC 0,797, bajo los árboles en mayor caída y en AUC. La elección anidada es ruidosa (eligió `alpha` 10, 100 y 30 según el pliegue) y la red ordena peor que los árboles las 5 configuraciones de una iteración (R² 0,034 contra 0,108 en ΔP&L).

**Decisión (según lo anotado antes, Mauricio):** la sección de redes (`[X5V4-C5]`, `[X5V4-C6]`, `[X5V4-D1]` a `[X5V4-D4]`) se detiene; no hay ronda 4 en BTCUSD. Se retoma repitiendo `[X5V4-C4]` con un activo nuevo, una acción (por ejemplo TSLA), cuando `[X5V4-F4]` tenga sus datos recolectados. Ajustes de red probados en total en `[X5V4-C4]`: 63.

## 2026-12-10 — X5V4-P7: criterio de las zonas de riesgo con 160 a 180 soportes (anotado antes de calcular)

**Decisión (Mauricio aprobó la propuesta de Claude):** rehacer las zonas de `NIVEL_RIESGO` solo con N de 160 a 180 (el robot usa 180; las zonas de `[X5V4-P3]` promedian N de 40 a 180).

**Datos:** `BTCUSD_s1` y `BTCUSD_s2` juntas (misma pérdida máxima 150 a 400; topes hasta 3,0 y 4,0), solo iteraciones con N de 160 a 180. `s2` pasó el control de calidad (48 OK, 3 avisos, 0 fallas). `BTCUSD_s0` (pérdida máxima 100 a 300) no se mezcla: segunda mirada hasta tope 1,0 con pérdida máxima 150 a 300.

**Zonas** (quema por tramo de tope, todas las pérdidas máximas juntas; tramos de 0,25 y de 0,125 para ubicar bordes; mínimo 300 simulaciones por tramo): verde = quema ≤ 0,5 % (`QUEMA_OK` de `[X5V4-P3]`); amarilla = de 0,5 % a 10 %; roja = más de 10 %. Casi quema y ganancia media se informan, no definen zonas.

**Robustez:** (1) quema por año de `t2`; un tramo es frágil si más del 70 % de sus cuentas quemadas sale de un solo año. (2) Repetir con N 160 a 170 y N 171 a 180; si la zona cambia entre mitades, es inestable. (3) Contra `s0`: el borde verde debe coincidir dentro de un tramo.

**Qué decide cada resultado:** (a) el nivel 10 (tope 0,85) sigue en verde si su tramo cumple quema ≤ 0,5 %; si no, se propone como partida el nivel más alto que cumpla y decide Mauricio. (b) El plan de subir a ~26 (tope 1,41) cambia si algún tramo hasta ese tope pasa de 10 % de quema; se propone un techo más bajo. (c) Techo para cuenta real = tope más alto que sigue verde (hoy 1,0, nivel 14). (d) Se entrega la tabla nueva junto a la actual y los cambios propuestos al comentario de `config.py` y a los umbrales de `docs/plans/x5v4_p5_demo.md`; `NIVEL_RIESGO` no se toca.

## 2026-12-10 — X5V4-P7: zonas con 160 a 180 soportes y techo de demo en 21

**Resultado (Claude):** con N de 160 a 180 (`s1` + `s2`, 60.385 simulaciones) las zonas quedan verde nivel 0 a 14 (quema 0 %), amarilla 15 a 21 (1 a 7 %) y roja 22 a 100 (12 a 30 %); antes la amarilla llegaba al nivel 28. El nivel 10 sigue en verde; la casi quema del verde sube a 13 a 31 % (antes 13 a 24 %). Todas las quemadas salen de los futuros de 2022 y 2025. Detalle en `X5/verificaciones_v4/P7_resultados.md`.

**Decisión (Mauricio):** el techo de demo baja de 26 a 21 (tope 1,235, cupo 14 con equity 3.000 y pérdida máxima 250); el techo para cuenta real sigue en 14. Aplicado en `PASOS_NIVEL` (`X1_demo.py`), el comentario de zonas de `config.py`, `docs/plans/x5v4_p5_demo.md` y README. `NIVEL_RIESGO` sigue en 10; en Windows los cambios entran cuando se haga `git pull` y se reinicie X1 con `correr`.

## 2026-12-11 — X5-1: X5 cambia de meta y se cierra su sección del TO DO

**Contexto:** `x5_informe.pdf` (2026-12-09, sección 6). En BTCUSD no apareció dinamismo: ni el estado del mercado, ni los futuros parecidos a hoy, ni la regla según la cuenta, ni las redes le ganaron a la configuración fija con tope.

**Decisión:** (Mauricio, aceptando las recomendaciones de Claude) (1) se reemplaza "X5 solo vale si hay dinamismo" (2026-11-22): primero el control de riesgo, ya en demo; dinamismo solo si aparece señal en otro activo o en la demo; (2) techo para plata real: nivel 14 (tope 1,0), confirma lo del 2026-12-10; (3) siguiente activo ETHUSD y después las acciones; (4) respaldar `X5_otros/` fuera del Mac. (Claude, técnico) no se archiva nada en `X5/archivo/` por ahora; pérdida máxima 250; no se prueban más peldaños en BTCUSD; el bloque intocable sigue desde 2026-04-01, pero BTCUSD ya lo vio y el examen limpio es la demo hacia adelante; el spread se mide en la demo antes de plata real; el modo `--x5` de X4 y los residuos se borran sin apuro (`[X5-6]`).

**Razón:** el tope es lo único firme; la casi quema (23 % en promedio en la zona verde, 31 % cerca del nivel 14, `P7_resultados.md`) depende del año de mercado y nada del estado de hoy lo anticipa.

**Descartado:** cerrar X5 por completo; mantener la meta "dinamismo o nada".

## 2026-12-11 — X5-6: se borra del código compartido todo lo del X5 anterior

**Decisión (Claude, por lo ya acordado en `[X5-1]`):** (1) `X4_backtester.py` pierde el modo `--x5` (store, explore/exploit, `x5_ctx` en los pasos B a F, marcadores `[MES_BT]`, `_cargar_config_x5`, `ejecutar_x5_ciclo`) y queda con una sola forma de correr: `--version`. Se conservan `R_TOPE_OA`, `SEMILLA_INTRAVELA`, `SEMILLA_BUSQUEDA`, `TIEMPO_MAX_BUSQUEDA_MIN` y el modo piloto (`SOPORTES_PRECALCULADOS`). (2) `config.py` pierde el bloque del macrobrain (`X5_*`, `CARPETA_X5`) y el de X5_alt (`CARPETA_X5_ALT`, `CARPETA_Q5`, `RUTA_ESTRUCTURA_C1`). (3) `documentacion.html` y `algoritmos.tex` se recortan a X4 (el PDF se recompiló con `tectonic`: de 39 a 19 páginas). (4) `X0_data_supports.py` solo cambia comentarios; `params_soporte` y `ruta_plot` quedan como parámetros opcionales que hoy nadie pasa.

**Razón:** el X5 anterior vive en `X5_otros/` y su resumen en `X5/contexto_x5.md`; dejar el modo `--x5` en X4 confundía a quien leyera el código (los pasos B a F tenían ramas que ya no se podían ejecutar).

**Descartado:** archivar los dos documentos largos en vez de recortarlos (se perdía la parte vigente de X4); borrar `params_soporte`/`ruta_plot` de X0 (cambio de interfaz sin ganancia hoy); reescribir de cero los planes de X2, X3 y X4 (solo llevan una nota arriba que dice que X5/X6 se refieren al X5 anterior).

**Para relanzar algo de `X5_otros/`:** restaurar el bloque de `config.py` desde el commit anterior a este.


## 2026-12-12 — ETHUSD y TSLA: orden para repetir X5V4-C4, y qué pasa con X2 y X3

**Decisión (Mauricio, a propuesta de Claude):** repetir `[X5V4-C4]` con ETHUSD y TSLA en paralelo, en la secuencia `[X5V4-P6]` → `[X5V4-F4a]` a `[X5V4-F4g]` de `docs/tracking/todos.md`. `s_t` parte con las 5 variables de siempre (`ESTADO_BASE`) para comparar con BTCUSD; las variables de X3 se prueban recién en `[X5V4-F4g]`, solo si C4 no gana en TSLA.

**Por qué X2 no entra a C4:** `x2_history.json` parte el 2026-06-25 y el examen final parte el 2026-04-01; la recolección cubre desde 2022. X2 usa yfinance con el dato de hoy, así que reconstruirlo hacia atrás sería mirar el futuro. La idea para TSLA sigue en `[X5V4-F6]`, con análisis estadístico antes de entrenar.

**Por qué X3 no se lee del CSV:** en el Mac solo está `resources/x3/ETHUSD.csv`, y tres columnas (`dist_nearest_support`, `dist_floor_support`, `density_2pct`) dependen de soportes que en v4 se sortean. Si se prueba alguna, se agrega al catálogo de `calcular_estado` calculada desde las velas H1.

**Hallazgo:** `scripts/X5_sampleo_config.py` está calibrado para BTCUSD. La pérdida máxima (150 a 400 USD por lote mínimo) es 30 a 85 % de 0,01 BTC, pero más del 100 % de 0,1 ETH y 43 a 114 % de 1 TSLA (precios del 2026-12-11), así que casi nunca cortaría. Por eso `[X5V4-F4a]` va antes de recolectar. Además `14_biobjetivo.py`, `16_c2_rivales.py` y `17_c3_techo.py` tienen `BTCUSD_s0` fijo (`[X5V4-F4d]`).

**Descartado:** meter X3 desde el inicio. Cambiaría el activo y las variables a la vez, y no se sabría cuál movió el resultado.

## 2026-12-12 — `[X5V4-P6]` se pospone y ETHUSD/TSLA pasan primero

**Decisión (Mauricio):** `[X5V4-P6]` (demo contra simulador) queda abierto y baja al final de la sección X5_V4, a la espera de más semanas de demo y de los ticks de esos días. `[X5V4-F4a]` pierde su `[dep: X5V4-P6]` y la secuencia de ETHUSD y TSLA parte de ahí.

**Razón:** la primera corrida (3,7 días, `X5/verificaciones_v4/P6_resultados.md`) mostró que el simulador opera como la demo (ventas por día dentro de 1; OA 7 contra 6), así que no frena las pruebas en otros activos. La diferencia de ganancia (12 a 14 %, por el spread de compra y, sin probar, el atraso del trailing stop de X1) se entiende mejor con ticks, que Mauricio entregará más adelante.

**Descartado:** cerrar P6 con 3,7 días de demo.

## 2026-12-12 — X5V4-F4a: rangos, capital, margen y horario de ETHUSD y TSLA en el simulador

**Decisión (Mauricio, aprobó la propuesta de Claude):** (1) `A` y pérdida máxima propios por activo; BTCUSD queda igual (`A` 1 a 20, pérdida máxima 150 a 400): ETHUSD `A` 0,45 a 9 y pérdida máxima 70 a 190; TSLA `A` 0,7 a 14,5 y pérdida máxima 75 a 200. `factor_B`, tope (0,5 a 4,0), `P_SIN_TOPE`, `N` y `K_CONFIGS` se heredan. (2) Capital 3.000 USD en los tres activos. (3) Horario en días corridos, sin cambios.

**Cómo salen los números (Claude):** escala respecto de BTCUSD con la mediana del valor del lote mínimo en los `t` sorteables (BTCUSD 630 USD, ETHUSD 227, TSLA 272; ETHUSD 0,36 y TSLA 0,43 veces). Pérdida máxima = rango de BTCUSD × valor del lote × volatilidad anual relativa (ETHUSD 0,36 × 1,33 = 0,48; TSLA 0,43 × 1,16 = 0,50): la misma caída medida en volatilidades. `A` = rango de BTCUSD × valor del lote × rango mediano por minuto relativo (ETHUSD 0,36 × 1,22 = 0,44; TSLA 0,43 × 1,68 = 0,72), porque el piso de 1 USD de `[X5V4-A3b]` se fijó por el error del simulador contra ticks, que depende de `A` frente al rango del minuto. Sin esto, la pérdida máxima de BTCUSD (150 a 400) era más del 100 % del lote de ETHUSD (146 USD el 2026-12-11) y casi nunca cortaba.

**Capital 3.000 y no escalado (ETHUSD ~1.100, TSLA ~1.300):** `cupo_oa` en X1 calcula el tope de cada activo contra el valor completo de la cuenta, así el simulador calza con lo que hará X1. Escalarlo habría dejado el simulador equivalente a BTCUSD en miniatura, pero distinto de X1.

**Margen de TSLA (apalancamiento 5, capital 3.000):** cada OA inmoviliza lote ÷ 5 = 36 a 84 USD (mediana 55); sin pérdidas caben 72 a 168 OA antes del stop-out de 50 % (mediana 109). Con todas las OA en su pérdida máxima el stop-out llega con tope 0,66 a 0,92 (mediana 0,74 a 0,88 según la pérdida máxima) en vez de 1,0 de BTCUSD y ETHUSD (apalancamiento 400, margen despreciable). Se deja el rango de tope 0,5 a 4,0: sobre ~1 es zona de quema en los tres activos, así que la parte alta sin efecto útil es la misma que ya tiene BTCUSD. El simulador anota `quemada` y no corta la cuenta, como antes.

**Horario:** `T` = 365 días corridos son unos 252 días de mercado en TSLA (~2.500 velas contra 8.760) y debería correr más rápido (prueba con datos reales: 1 a 7 s por iteración de TSLA y 20 a 30 s de ETHUSD, 5 configuraciones). Las ventanas de `s_t` ya eran días corridos en el código (`rolling('30D')`, `vol_D` sobre `D` días corridos): se quedan, comparables dentro del activo. `t` y `t2` se sortean entre posiciones de velas existentes: TSLA solo tiene lunes a viernes y ~10 velas por día, así que `t` cae siempre con mercado abierto. Hay 55 velas de TSLA fuera de horario desde el 2026-12-07 (0,4 % de las velas, 0,3 % de las iteraciones las tocaría): se dejan. Minutos: ninguna hora H1 sin minutos en los tres activos (`velas_sin_m1` = 0); el 10 % de las horas de TSLA tiene menos de 55 minutos porque es la media hora de apertura.

**Diferencia con la realidad que no se corrige:** en el simulador una OE tocada en el salto de apertura se compra al precio más bajo de las cruzadas; en la demo real el bróker elimina las OE tocadas con la sesión cerrada (`[session closed]`, 2026-11-05). Tenerlo presente al leer TSLA en la demo.

**Implementación (Claude):** `POR_ACTIVO` y `de_activo(activo)` en `scripts/X5_sampleo_config.py` (BTCUSD, o un activo sin entrada, devuelve las constantes del archivo: igual al manifiesto de `BTCUSD_s2`); `muestrear` y el manifiesto de `X5V4_recolectar.py` leen `de_activo`, y `X5V4_control.py` ya leía los rangos del manifiesto. Pruebas en `tests/test_x5v4_sampleo.py` y `tests/test_x5v4_recolectar.py`. **Descartado:** escalar solo por precio (ignora que ETHUSD y TSLA se mueven más que BTCUSD) y mover `T` o las ventanas de `s_t` a días de mercado (rompería la comparación con BTCUSD sin una razón que el simulador pida). El piloto de `[X5V4-F4b]` dice si los rangos sirven: si en un activo no se quema nunca o casi todo, se vuelve a esta entrada.

## 2026-12-13 — X5V4-F4d: tramos de tope y pérdida máxima por corrida

`14` y `16` tenían fijos los tramos de `BTCUSD_s0` (tope 0,5 a 1,0; pérdida máxima 100 a 300). ETHUSD y TSLA sortean tope hasta 4,0, así que salen del `manifiesto.json` de cada corrida.

**Implementación (Claude):** pérdida máxima, 3 tramos parejos del rango sorteado. Tope hasta 1,0: 5 tramos de 0,1 (igual que antes). Tope más ancho: 0,5-0,75-1,0-1,25-1,5-2,5-4,0, fino donde empieza la quema (`P3_resultados.md`), más "sin tope". Descartado: 5 tramos parejos de 0,7 (mezclan la zona sin quema con la que quema) y tramos de 0,25 hasta 4,0 (demasiadas celdas). Si ninguna celda cumple el colchón, se usa la más segura y se avisa (antes se caía).

**Ojo para F4f:** los colchones 0,15 y 0,25 se fijaron con BTCUSD. En las 500 iteraciones del piloto, en TSLA ninguna celda baja de 0,20 de P(casi quemar). Muestra chica: revisar con las 25.000 antes de anotar el criterio.

## 2026-12-14 — X5V4-F4: el biobjetivo de un activo nuevo se mira sin el examen final

**Implementación (Claude):** `14_biobjetivo.py` acepta `--solo-entrena` (deja fuera `t` desde `X5V4_FECHA_INTOCABLE` y escribe `p4_*_entrena.csv`); sin la opción hace lo mismo que antes. Con TSLA se usa la opción, porque su examen final se abre una sola vez y la propuesta de nivel para la demo es una decisión. El de BTCUSD (`[X5V4-P4]`) se calculó antes de que existiera la separación y se deja como está. Resultados de TSLA en `X5/verificaciones_v4/F4_resultados.md`.

## 2026-12-14 — X5V4-F4f: criterio para ETHUSD y TSLA (anotado antes de calcular)

**Decisión (Mauricio, a propuesta de Claude; aprobado al pedir que se corriera TSLA):**
- **Victoria, igual que la ronda 3:** la red gana si, fuera de muestra, supera a los árboles de `[X5V4-C2]` en R² del ΔP&L, R² de la mayor caída y AUC de casi quemar, con todas las filas juntas y, en cada medida, en al menos 2 de los 3 bloques. Cada activo se juzga por separado.
- **Ajustes:** una sola ronda por activo con `21_c4_ronda3.py` (3 tamaños × `alpha` 10, 30 y 100 × 3 semillas, elección anidada por bloques de tiempo). Si pierde, no hay otra ronda en ese activo.
- **Datos:** `s_t` de 5 variables y solo el entrenamiento de `[X5V4-B4]`; el examen final no se abre.
- **Rival fijo:** colchones 0,15 y 0,25, como en BTCUSD. Se informa y no decide la victoria. En TSLA los dos se pueden cumplir con las 25.000 iteraciones (la celda más segura tiene 11 % de casi quemar); en ETHUSD falta verlo.
- **Si gana:** no pasa sola a `[X5V4-C5]`.

**Límite anotado antes de calcular:** la grilla se eligió mirando BTCUSD. De TSLA solo se ha visto la tabla biobjetivo, que no usa la red ni los árboles.

## 2026-12-14 — X5V4-F4f: en TSLA la red tampoco gana

**Resultado (Claude):** R² del ΔP&L 0,302 contra 0,316 de los árboles, mayor caída 0,179 contra 0,221 y AUC de casi quemar 0,804 contra 0,836. Por el criterio anotado antes, **no gana**, y no hay otra ronda en TSLA. El estado de hoy tampoco aporta en TSLA. Detalle en `X5/verificaciones_v4/C4_resultados.md`. Falta ETHUSD; si pierde también, la sección de redes se cierra.

## 2026-12-16 — X5V4-F4f: en ETHUSD la red tampoco gana

**Resultado (Claude):** R² del ΔP&L 0,484 contra 0,542 de los árboles, mayor caída 0,290 contra 0,355 y AUC de casi quemar 0,852 contra 0,881, en 0 de 3 bloques en cada medida. Por el criterio anotado antes (2026-12-14), **no gana**, y ningún ajuste de la grilla supera a los árboles. Con TSLA y ETHUSD perdiendo, la sección de redes sigue detenida y `[X5V4-F4f]` y `[X5V4-C4]` pasan a `done.md`. Detalle en `X5/verificaciones_v4/C4_resultados.md`. Lo único a favor en ETHUSD es que la regresión con solo el estado de hoy sube la ganancia media (+55 y +70 USD), pero con 1,0 y 2,3 % de cuentas quemadas contra 0 % de la fija; no se persigue.

## 2026-12-17 — X5V4-P5 y F4: ETHUSD y TSLA ya están en la demo de Windows

**Qué pasó (según el zip `demo_p2_20261217_1237.zip`):** Mauricio sumó ETHUSD y TSLA a `VALORES` de la demo el 2026-12-15 a las 11:50, junto con BTCUSD (que corre desde el 2026-12-07 con `NIVEL_RIESGO` 10). Es antes de lo propuesto el 2026-12-11 (hacia el 2027-01-04, al cerrar el primer paso de `[X5V4-P5]`). No quedó anotado el motivo; si lo hay, agregarlo aquí.

**Qué cambia:**
- **El tope es por activo:** X1 calcula el cupo de cada activo con su pérdida máxima contra el equity de toda la cuenta: 10 (BTCUSD, 250), 13 (ETHUSD, 200) y 13 (TSLA, 200), hasta 36 OA en total. La simulación que respaldó el nivel 10 se hizo con un cupo de 10 en BTCUSD. El reparto del tope entre activos sigue sin decidirse (`[X5V4-F4]`).
- **Los tres corren con `NIVEL_RIESGO` 10** (tope 0,85). Para TSLA la propuesta de `14_biobjetivo.py` era nivel 0 (tope 0,50); ETHUSD no tiene su `14_biobjetivo.py` todavía.
- **Conteo de `[X5V4-P5]`:** se reinicia el 2026-12-15 (el primer paso cierra hacia el 2027-01-12), porque lo que se mide desde esa fecha es otro sistema. Propuesta de Claude, **confirmada por Mauricio y aplicada en Windows el 2026-12-17**: `desde` de `resources/x1/logs/p5_estado.json` en `2026-12-15T11:50:43` (capital de referencia sin cambio, 3.180,18) y `X1_demo.py correr` reiniciado; `empaquetar` mostró `desde 2026-12-15`. Se descarta seguir contando desde el 2026-12-07 como si fuera solo BTCUSD.
- **Resumen de `X1_demo.py`:** suma las OA y los cupos de los tres activos, así que "cupo lleno y liberado" no puede dar "sí" y los cierres y aperturas salen iguales por activo. Corregido el 2026-12-17: `equity_demo.csv` suma la columna `por_activo` (OA y cupo de cada activo; el archivo anterior se migra solo al primer minuto, sus filas quedan sin detalle), `evaluar_paso` mira cada activo con su cupo y `chequear` cuenta cierres y aperturas por activo; la prueba 3 pide el cierre en el mismo activo que llegó al tope. **Decisión de Claude:** para subir de paso basta que **un** activo haya llenado y liberado su cupo (lo que se prueba es el mecanismo del tope, que es el mismo código en los tres); el resumen muestra el resultado de cada activo y el criterio se endurece a "todos" cambiando un `any` por `all` en `evaluar_paso`. Las filas de antes de la columna no cuentan como activo.

**Primeros 2 días con tres activos:** máximo 18 OA en total, equity mínimo 2.777 (87 % de 3.180) el 16-dic, deals cerrados con ganancia en ETHUSD (+44,9 USD, 4 cierres) y TSLA (+26,3 USD, 9 cierres). Un solo error nuevo: `PermissionError` al reemplazar `cambios_BTCUSD.jsonl` (probablemente OneDrive).

## 2026-12-17 — X5V4-F4: ETHUSD y TSLA parten con tope 0,50 (`NIVEL_RIESGO` 0), cada activo con su nivel

**Decisión (Mauricio, "partamos con 0,5"):** ETHUSD y TSLA pasan a tope 0,50 en la demo; BTCUSD sigue en `NIVEL_RIESGO` 10 (tope 0,85). Se elige la opción 1 de `F4_resultados.md` (un nivel por activo) y no un cupo compartido entre activos.

**Por qué:** con pérdida máxima 170 a 190, ETHUSD tiene casi quema de 5,3 % con tope 0,50 a 0,60 y de 27,3 % con 0,85 a 1,00, a cambio de unos 185 USD al año más (`14_biobjetivo.py --activo ETHUSD --solo-entrena`, `F4_resultados.md`). TSLA daba lo mismo (5 % contra 28 %, 135 USD). Los tres corrían con 0,85 y en el peor caso sumaban 2,55 veces la cuenta.

**Cómo quedó:** `config.py` tiene `NIVEL_RIESGO_ACTIVO = {'ETHUSD': 0, 'TSLA': 0}` y `tope_oa_fraccion(valor)`; el activo que no está ahí usa `NIVEL_RIESGO`. X1 (`cupo_de_valor`, `imprimir_estado_tope`) y `X1_demo.py` (`_muestra_cuenta`) la usan; `reglas_ordenes.cupo_oa` no cambia. La prueba de X1 contra el simulador deja el diccionario vacío.

**Descartado:** el cupo compartido entre activos (hay que cambiar X1 y el simulador y simular los activos juntos, que no está hecho). No está simulado ningún reparto con dos activos a la vez: la suma de topes (0,85 + 0,50 + 0,50 = 1,85) es el peor caso, con los tres cayendo al mismo tiempo.

**Conteo de `[X5V4-P5]`:** Mauricio lo deja desde el 2026-12-15, sin reiniciar. ETHUSD y TSLA pasaron a tope 0,50 el 2026-12-17 (~13:30; en Windows se vio `BTCUSD 9/10 (0.85) | ETHUSD 1/7 (0.50) | TSLA 1/7 (0.50)`), así que sus primeros 2 días del conteo fueron con cupo 13. Mantener el conteo no es riesgoso: esos días tuvieron más exposición que la actual.

## 2026-12-17 — X5_V5: loop autónomo de hipótesis por activo

**Decisión (Mauricio):** el foco pasa a X5_V5, un loop que formula y prueba hipótesis por activo, solo en simulación y partiendo por BTCUSD. Encargo y diseño en `docs/plans/x5v5_plan.md`. El TO DO queda con dos secciones, `X5_V5` (main) y `Otros`; X5_V4 y su pausa pasan a Otros, y la demo de X1 (`[X5V4-P5]`) sigue igual.

- **Panel:** página privada en claude.ai. Descartado un servidor en el Mac: obliga a tenerlo prendido y a instalar una red privada en el celular.
- **Validación:** se reserva el último 10 % (desde el 2026-06-19, 181 de 1.811 días), fecha fija aunque lleguen datos nuevos. Descartado reservar desde el 2026-04-01 como en X5_V4 y usar toda la historia.
- **Criterio de mejora:** provisorio, valor final y peor caída a la vista; el definitivo se elige con las primeras 20 hipótesis (`[X5V5-D5]`).
- **Datos:** cada corrida usa los datos hasta la última vela que haya; si Mauricio los actualiza, la siguiente toma los nuevos y las anteriores no se repiten (la mejor se mide al 2026-06-18, que no cambia). Descartado fijar el corte en el 2026-12-16 y esperar datos de Windows.

**Decisión (Claude):**
- El motor extiende `X4_v4_recolector.Simulador`; no se escribe otro.
- `NIVEL_RIESGO` queda fijo en 10 en la exploración: `MAX_OA` sale de `cupo_oa` y el encargo pide no optimizarlo por separado.
- Antes de explorar se fija un `A` mínimo (`[X5V5-A3]`): con `A` = 1 el motor gana de más unos 825 USD por caso de un mes contra ticks y con `A` = 3 unos 97 (`A3_resultados.md`), así que buscar más valor final llevaría al loop a un error del simulador.
- El loop lanza sus propios backtests (excepción a la regla de las corridas largas: cada una dura minutos).

## 2026-12-17 — X5V5-A1: ficha por activo y huella de los datos

**Decisión (Claude):** `scripts/X5V5_activos.py` tiene la ficha de BTCUSD (inicio, reserva desde el 2026-06-19, 24/7, spread de compra 4,48 USD, umbral de aviso) y no repite lo del bróker, que se sigue leyendo de `config.py`. El corte no se guarda: es la última vela H1 que haya en `Data/`.

**Huella de los datos:** dos hashes por tabla (H1 y M1). `aprendizaje` cubre solo las velas anteriores al 2026-06-19 y `total` todas. Si llegan datos nuevos, `total` cambia y `aprendizaje` no: las hipótesis siguen siendo comparables. Se calcula sobre el contenido (no sobre los bytes del archivo) y con las filas ordenadas, así que exportar dos veces lo mismo da la misma huella.

**Umbral de aviso provisorio:** 300 USD de mejora del valor final (10 % de los 3.000 iniciales). Se ajusta cuando haya corridas (`[X5V5-D3]`).

**Lo que mostró `revisar BTCUSD` (2026-12-12 02:00):** sin duplicados y sin velas H1 sin minutos; 39 horas sin vela H1 en 5 tramos, el mayor de 35 horas (2026-11-26 21:00 a 2026-11-28 07:00), que también falta en M1; 289 horas con minutos incompletos (el simulador usa los que tiene). Un aviso no detiene nada: lo lee quien corre.

**Descartado:** un corte fijo en la ficha (contradice "cada corrida usa los datos que haya") y la huella sobre el archivo (cualquier reescritura la cambia aunque los datos sean iguales).

## 2026-12-17 — X5V5-A2: la hipótesis entra al motor como política

**Decisión (Mauricio):** `A`, `factor_B`, `PERDIDA_MAX` y los niveles son funciones del tiempo y del estado, y la hipótesis define cuál. Pueden depender del valor de la cuenta, el drawdown, X2(t−1) y X3(t−1). El motor recibe la hipótesis como una política y la llama en cada hora de decisión, con datos hasta `t−1`.

**Por qué:** una constante, un cambio en una fecha y una regla sobre el drawdown son la misma cosa vista como función. Con una política el loop puede formular cualquiera de las tres sin tocar el motor.

**Descartado:** que el motor reciba una tabla de cambios `(instante, valores)` calculada antes de correr: no sirve cuando el parámetro depende de cómo va la cuenta. La tabla queda como caso particular de la política.

**Pendiente:** en `[X5V5-B1]` queda definir cómo se escribe una hipótesis para que el revisor pueda comprobar que es completa y no mira el futuro.

## 2026-12-17 — X5V5-A2: cómo quedó el motor

**Decisión (Claude):** `scripts/X5V5_motor.py` llama a la política al abrir cada hora (antes de la vela) con un `Estado` que solo trae datos hasta la vela anterior. Un `Ajuste` con un campo en `None` deja ese campo como estaba, y un cambio mínimo (`isclose`) no cuenta como cambio. Al cambiar algo, el bróker primero hace lo suyo a la apertura (cierra los stops y llena las OE que quedaron sobre ella) y recién después se reemplazan las OE.

**La pausa de X1 entra al motor.** Con niveles fijos no cambia nada (solo frena reemplazos y podas), pero al cambiar niveles sí: X1 no reemplaza OE mientras una OA con stop tenga el precio a más de B/2 sobre él. Se agregó el gancho `_pausa` al simulador de X4 (devuelve `False`, igual que antes) y el motor lo implementa. Sin esto el motor reemplazaba niveles que X1 dejaba quietos.

**Reemplazar toma dos rondas.** `decidir_ordenes` reemplaza en una ronda y pone el resto de los niveles a distancia A en la siguiente. X1 lo hace en ciclos de segundos; el motor repite `_decidir` hasta que no quede ninguna OE fuera de la lista (tope 3). Sin esto, si el reemplazo quedaba frenado por la pausa, el resto de los niveles se ponía una hora más tarde que en X1.

**Cuenta quemada.** El simulador solo anotaba `ts_quemado`; el motor cierra las OA al cierre de esa vela, cancela las OE y termina (la curva queda hasta esa hora), como pide el plan.

**Cómo se comparó con X1.** Cada hora del motor son 3 ciclos de X1 con el mismo precio y niveles; los stops repetidos dentro de una hora cuentan una vez (X1 reenvía el mismo stop porque el guardado va redondeado a 2 decimales). Solo escenarios de un activo: la pausa de X1 pasa de un activo al siguiente dentro del ciclo y el motor opera uno.

**Descartado:** que el motor decida una sola vez por hora (X1 corre muchos ciclos dentro de una hora y por eso se repite la ronda) y una tabla de cambios en vez de política (ver la entrada anterior).

**Queda para otros ítems:** el reloj `Δ` (cada cuánto se regeneran los niveles) es de `[X5V5-A6]`; el motor solo recibe lo que la política devuelva. `tope` (`NIVEL_RIESGO`) no es parte de la política: lo declara cada hipótesis y queda fijo en `Params`.

## 2026-12-18 — X5V5-A3: cómo se mide el `A` mínimo (criterio fijado antes de ver los datos)

**Decisión (Claude, técnica):** el motor de minutos se compara con un motor sobre ticks (`scripts/X5V5_ticks.py`, `MotorSobreTicks`) que corre la misma hipótesis: la política cambia los niveles, rige el tope de la demo (`NIVEL_RIESGO` 10, 0,85) y la pérdida máxima de `config.py`. Casos de un mes con 3.000 USD, de 2026-01 a 2026-06-18 (el tramo reservado, desde el 2026-06-19, no se toca). Las hipótesis de prueba son 8 valores de `A` (1, 2, 3, 4, 5, 7, 10, 15) con 5 hipótesis cada uno: la de la demo (grilla de 180 niveles cada 24 horas, `factor_B` 0,5) y 4 al azar en tipo de niveles, cantidad, reloj, `factor_B` y pérdida máxima.

**Criterio del `A` mínimo:** el menor `A0` de la grilla tal que, con las hipótesis de `A >= A0` (y con todo `A0` mayor): (1) la correlación de orden de Spearman entre el resultado total en minutos y en ticks es al menos 0,95; (2) ningún par con una diferencia en ticks de 50 USD por mes o más queda al revés en minutos; (3) elegir la mejor en minutos no cuesta más de 50 USD por mes contra la mejor en ticks. Es el criterio de `[X5V5-A3]` ("el orden entre hipótesis es el mismo con minutos que con ticks") hecho número; se fija antes de correr para no ajustarlo al resultado. El error medio por `A` se reporta aparte, no decide.

**Por qué:** lo que le importa al loop es el orden entre hipótesis, no el valor exacto: un sesgo parejo no lo engaña, uno que depende de `A` sí (el de `A` = 1 lo llevaría a bajar `A`). Distinto del criterio de `[X5V4-A3b]` (error absoluto bajo 25 USD): ese pedía exactitud y dio 10.

**Cómo se validó el motor sobre ticks:** con y sin el atajo que salta los ticks que no cambian nada sale lo mismo exacto (16 casos con niveles que cambian, tope que manda y pérdida máxima que corta; `tests/test_x5v5_ticks.py`), y con niveles fijos da lo mismo que la referencia de X5_V4 (`9_a3_ticks.py`, `SobreTicks`) en 4 días de BTCUSD con `A` = 1, 3 y 10 (mismo resultado al centavo, mismas compras y cierres). Para eso el atajo ganó dos umbrales que el de X5_V4 no tenía: el precio donde el tope de OA se activa o se suelta, y el reemplazo de niveles que la pausa de X1 deja pendiente.

**Descartado:** medir en un solo recorrido continuo de 6 meses (una sola trayectoria: un caso en vez de seis y la diferencia se acumula); usar solo la hipótesis de la demo (no dice nada del orden entre hipótesis que cambian niveles).

**Resultado (2026-12-18, 240 casos: 40 hipótesis por 6 meses; `X5/verificaciones_v5/A3/A3_resultados.md`):** `A` mínimo = 3. Con `A0` de 3 para arriba: Spearman 0,998 o más, 0 pares invertidos con brecha de 50 USD por mes y elegir la mejor en minutos no cuesta nada contra ticks. Con `A0` = 1 y 2 hay 2 pares al revés (los dos con una hipótesis de `A` = 2), así que no cumple. El sesgo por caso va de 53 USD con `A` = 1 y 45 con `A` = 2 a 11 con `A` = 3 y menos de 8 desde 4. El mínimo queda en la ficha (`a_minimo`, `X5V5_activos.py`); es el `A` de la demo, así que H_0 de `[X5V5-B4]` no necesita una versión con otro `A`. El revisor de hipótesis de `[X5V5-B1]` rechaza las de `A` menor.

**Abierto:** el motor con minutos solo donde hace falta difiere del de minutos siempre en 1 de 240 casos (`cerca_A15_4`, marzo: 13 USD). No cambia el `A` mínimo; hay que ver si es un umbral que el atajo no ve cuando los niveles cambian.

## 2026-12-20 — X5V5-A3: donde faltan ticks se usa el nivel de arriba (hora > minutos > ticks)

**Decisión (Mauricio):** el orden de niveles es hora > minuto > ticks, y se baja solo si hace falta. Si el nivel que se necesita no existe, se asume el camino de la vela: cierre mayor o igual que apertura, O-L-H-C; cierre menor, O-H-L-C.

**Qué cambió:** `MotorSobreTicks` saltaba una hora sin ticks (no compraba ni tocaba stops en esa hora). Ahora esa hora la procesa el motor de minutos (`Simulador.vela`): minutos solo si el orden cambia el resultado y los hay; si no, la vela H1 con su dirección. Al volver los ticks, el primer tramo parte del último precio visto y no del último tick anterior. La misma regla vale de minutos a ticks: un minuto sin ticks pero con vela M1 se recorre como esa vela (`_recorrer_hora`; `Minutos.fechas` es nuevo en `X4_v4_recolector.py`, solo un atributo). Un minuto sin ticks y sin vela M1 no tiene nada que recorrer: el primer tick que sigue lo une con un salto. El resultado trae `horas_sin_ticks` y `minutos_sin_ticks`; `comparar` avisa si son mayores que 0. Con niveles fijos y en BTCUSD 2026-01 a 2026-06-18 no cambia nada: las 4.056 velas tienen ticks y las velas M1 coinciden con los ticks al centavo (243.288 minutos; ningún minuto con vela M1 y sin ticks; 72 minutos sin ninguno de los dos, en 7 horas, que se unen con un salto). Marzo repetido: ticks 195,2 igual que antes. Pruebas en `tests/test_x5v5_ticks.py` (fallan con el comportamiento anterior).

## 2026-12-18 — X5V5-A4: la fila `t` de `S_t` trae lo de `t`, el motor lee la anterior

**Decisión (Mauricio):** en la tabla `S_t`, lo del instante `t` es lo del instante `t` (OHLC de la vela `t` e indicadores con su cierre). El atraso de una vela va en el proceso: el motor, al abrir `ts`, toma la última fila anterior a `ts` (`Motor._fila_mercado`), o sea la vela ya cerrada. Antes la tabla traía la fila ya desplazada.

**Por qué:** la tabla queda como una descripción simple del activo, sin desfase escondido, y la regla de no mirar el futuro vive en un solo lugar (la lectura del motor), con su prueba. Con la fila anterior y no con `ts − 1 hora`, un hueco de velas (BTCUSD tiene 39 horas sin H1) no deja a la política sin estado: toma la última fila que haya.

**X2:** el historial guarda fechas y no la hora de publicación (X2 corre a las 21:00, `config.X2_HORA_EJECUCION`), así que el score de un día entra en las filas del día siguiente. Cuesta como mucho un día de atraso y no deja pasar nada del futuro. `x2_antiguedad_dias` = días desde el último día que cubrió ese score (1 = publicado ayer).

**Sin interpolar X2 (Mauricio preguntó, 2026-12-18):** X2 es un dato diario (en BTCUSD, 141 de 148 días entre el 2026-06-25 y el 2026-11-19); interpolar entre el día D y el D+1 pondría el score de D+1 en las horas de D. Se agregó `x2_score_media_7d`, el promedio de los días con dato entre los 7 que terminan en el último día cubierto (calendario, sin contar los días sin dato): suaviza con solo el pasado.

**Descartado:** interpolar X2 entre publicaciones; guardar en la tabla la fila ya desplazada (el desfase queda dentro de los datos y cada lector debería saberlo); dejar X2 visible el mismo día (podría traer una hora posterior a la decisión).

## 2026-12-18 — X5V5-A5: la hipótesis reparte los N niveles; la grilla y el azar parejo son dos casos

**Decisión (Mauricio, al empezar A5):** el ejemplo del encargo (100 a 200 con N = 101) es una grilla equidistante, pero la hipótesis debe encontrar cómo distribuir los N, siempre entre el mínimo y el máximo históricos conocidos hasta `t`. El generador no es "grilla o azar": recibe del que lo llama una `forma` (función del precio con pesos ≥ 0, donde conviene tener más niveles) y un `modo` (`regular`: los N en cuantiles parejos de la forma; `azar`: N cuantiles sorteados con semilla). `uniforme` + `regular` es la grilla; `uniforme` + `azar`, el azar parejo. Hay `tramo`, `normal` y `mezcla`, y sirve cualquier función propia; una forma que depende del precio de hoy o de la cuenta la arma la política con el `Estado`.

**Cómo (implementación):** la forma se integra en 20.001 puntos y se invierte la acumulada; con `uniforme` hay una fórmula exacta (0,2 ms contra 3 ms). Los extremos del reparto quedan donde empieza y termina la forma, no en el borde del rango (con `tramo(150, 200)` los niveles van de 150 a 200). El rango se achica a los múltiplos del tick (0,01, como `normalizar_soportes`) y los niveles se redondean dentro de él, así que el ajuste no saca ninguno del rango. Si dos niveles caen en el mismo tick se guarda uno y se informa (`repetidos`).

**OA dentro de N:** cada OA ocupa el lugar del nivel generado que le queda más cerca, y ese nivel no se genera (el resultado son los N, con las OA incluidas). Se prefirió a "generar N − OA niveles" porque eso deja un nivel casi pegado a cada OA y se compraría casi lo mismo en cada regeneración, que es lo que el encargo quiere evitar.

**Recuento de O0 y OE:** `contar` usa `reglas_ordenes` (no repite reglas) y el motor lo guarda en `Motor.registro_niveles` cada vez que cambian los niveles, aparte de `cambios`. Los motivos de un O0: tope de OA, pausa de X1, sobre el precio y a menos de A.

**Descartado:** guardar solo grilla y azar y agregar las otras formas cuando hagan falta (obligaba a cambiar el generador en cada hipótesis nueva); una forma definida en posición normalizada [0, 1] (una hipótesis como "debajo del precio de hoy" se escribe más natural en precio); sortear con estratificación (no se pidió).

## 2026-12-20 — X5V5-A6: el reloj `Δ` es del motor, y un `Δ` menor a una hora se rechaza

**Cómo (implementación):** `Reloj` vive en `X5V5_motor.py` y es opcional (`Motor(reloj=...)`); sin él todo sigue como en A2 a A5 y `X5V5_ticks.Hipotesis` (A3) no cambia. El reloj marca `Estado.actualiza` y el motor solo acepta los `niveles` de esa hora: así una política que regenera cada hora por descuido no rompe el `Δ`, y la que lo respeta no calcula niveles de más (0,2 a 3 ms cada vez, unas 43.000 horas por corrida). La hora prevista es la anterior más `Δ` (no la efectiva más `Δ`), para que un atraso no se arrastre; si faltan velas, la actualización cae en la primera que exista y las previstas del hueco se saltan.

**`Δ` menor a una hora:** se rechaza con error, no se redondea. La política decide al abrir la vela con datos hasta la anterior, así que regenerar niveles dentro de una hora exigiría decidir con precios que todavía no ve. Redondear hacia arriba haría iguales dos hipótesis con `Δ` distinto (15 minutos y 1 hora) sin avisar. El mínimo es 1 hora; un `Δ` que no es múltiplo de una hora vale (90 minutos actualiza en la primera vela desde la prevista).

**Descartado:** guardar el reloj en el simulador de X4 (no lo necesita); una política que decide `Δ` en cada hora (el `Δ` nuevo solo se lee cuando la política entrega niveles, así el "cuándo se evalúa la regla" queda fijo: en cada actualización); un contador de niveles descartados fuera del reloj (nadie lo pidió).


## 2026-12-20 — X5V5-B1: una hipótesis es un `.py` con su declaración, y un sello con huella la congela

**Cómo (implementación):** `X5V5_hipotesis.py`. El archivo trae `HIPOTESIS` (un diccionario de literales) y `politica`. La política tiene que ser código porque `N`, `A`, `factor_B`, `PERDIDA_MAX`, `D` y `Δ` son funciones del tiempo y del estado; la declaración es lo que el revisor puede leer sin correr nada: texto de cada regla, valor inicial (con él se arma la cuenta y el `Reloj`) y rango que promete no salir. Con una constante el rango es (x, x). Los límites del activo no se repiten: `A` desde `a_minimo` de la ficha (así el loop no llega al `A` donde el motor promete plata que no existe) y el resto de `X5_sampleo_config` (los de X5_V4); `Δ` desde una hora, la resolución del motor.

**Nivel de riesgo:** nuevo campo `nivel_riesgo` en la ficha (10 en BTCUSD). `MAX_OA` sale de ahí con `cupo_oa` y la hipótesis lo declara pero no lo cambia. No se lee de `config.NIVEL_RIESGO` porque Mauricio lo sube por pasos en la demo y eso movería las hipótesis ya corridas.

**Huella y sello:** el sello (`sellos.json` junto a las hipótesis, en git) se escribe antes de la primera corrida y el revisor avisa si el archivo cambió. La huella se calcula sobre los mismos bytes que se ejecutan (se compila el texto, no se importa el archivo), así un cambio del mismo largo en el mismo segundo no pasa por un `__pycache__` viejo. Una idea nueva va en otra hipótesis; el id no se reusa.

**Guardia:** el rango declarado solo sirve si se cumple, así que `vigilar` corta la corrida (`FueraDeLimites`) si la política devuelve `A`, `factor_B`, `PERDIDA_MAX` o `Δ` fuera de él, o niveles en otra cantidad que `N` o fuera del mínimo y máximo vistos hasta esa hora. Corta en vez de recortar el valor: si se corrigiera en silencio, el resultado no sería el de la hipótesis escrita.

**Descartado:** un archivo de datos (JSON o YAML) con la política descrita por campos (no alcanza para "una regla sobre la caída de la cuenta o X3"); correr la política con estados de prueba dentro del revisor (falla por razones del estado inventado y no cubre las ramas que importan; para eso está la guardia en la corrida); límites de `Δ` por arriba (el encargo no los pide).

## 2026-12-20 — X5V5-B2: una corrida se arma aparte y se renombra al final; el reservado va en su carpeta

**Cómo (implementación):** `X5V5_correr.py`. Escribe todo en `{ACTIVO}/.{H}.corriendo/` y recién cuando está completa la renombra a `{ACTIVO}/{H}/`; si el proceso muere antes (hasta un kill), no hay carpeta `{H}` y la siguiente corrida limpia lo que quedó. La existencia de `corrida.json` en `{H}/` es la confirmación. Una corrida que ya existe no se repite: los datos pueden haber cambiado y la hipótesis siguiente toma los nuevos.

**Reservado:** la cuenta corre de corrido por todo el periodo (D6 la compara "con la cuenta que venía"; la de 3.000 nueva es otra corrida). Las tres tablas se parten por hora en `reservado_desde`: `curva` y `eventos` por `ts`, `actualizaciones` por `ts_efectiva`. Para poder partir los eventos sin que un cierre posterior al corte quede en el aprendizaje, hay una fila por compra y otra por cierre (con `operacion` para unirlas) en vez de una fila por operación. El resultado final de toda la cuenta y la fecha de quema, si cae en el reservado, van solo en `reservado/estado.json`; `corrida.json` y la salida por consola no los traen.

**Determinismo:** `ejecucion.json` (hora, duración, versiones) es lo único que cambia entre dos corridas iguales; todo lo demás sale idéntico byte a byte (probado con BTCUSD real). Las semillas se guardan en `corrida.json`, pero que haya azar reproducible depende de que la política use la semilla que declaró.

**Errores:** un error técnico (excepción de la política, `FueraDeLimites`) deja `{ACTIVO}/errores/{H}_{fecha}.json` con la traza y la hora simulada, y ninguna carpeta de corrida. Ctrl-C limpia y no cuenta como error. Una cuenta quemada o con pérdidas es una corrida completa: es un mal resultado, no un error.

**Descartado:** guardar por lotes como `X5V4_recolectar.py` (una corrida dura 33 s y el renombre de carpeta da la misma garantía con menos piezas); sumar columnas a `Motor` para registrar exposición y niveles (un `Grabador` en `X5V5_correr.py` los toma sin tocar el motor de `[X5V5-A2]`); calcular el tope con `config.TOPE_OA_FRACCION` (lo sube Mauricio en la demo y movería las hipótesis ya corridas, como el nivel de riesgo en `[X5V5-B1]`). No quedan los eventos de poner y sacar OE: el simulador no los anota; los cambios de niveles y el motivo de cada O0 están en `actualizaciones`.

## 2026-12-20 — X5V5-B3: las métricas se leen de lo guardado, el criterio lleva versión y el máximo de OA sale de la curva

**Cómo (implementación):** `X5V5_metricas.py`. `calcular` recibe las tablas y no lee nada; `de_corrida` las toma de `curva.parquet`, `eventos.parquet` y `corrida.json` de una corrida, solo del aprendizaje (la carpeta `reservado/` no se abre, hay una prueba que lo vigila). Como `calcular` es puro, la validación (`[X5V5-D6]`) puede pasarle las tablas del reservado a propósito. Nada se guarda aparte: son 43.000 filas por corrida y se recalcula en el momento, así que cambiar de criterio no necesita repetir corridas ni migrar archivos.

**Criterio:** `CRITERIOS = {0: criterio_v0}`. v0 = mayor `valor_final` entre las no quemadas (a igual valor, menos caída) y la `frontera` de `X5V4_objetivo` sobre valor final y peor caída. Las quemadas no compiten ni entran a la frontera. El 2026-12-20 Mauricio pidió que, aunque la cuenta no se queme, una caída muy mala se penalice y que por ahora el criterio sea biobjetivo entre peor caída y valor final: quedó `criterio_v1` (`CRITERIOS = {0: criterio_v0, 1: criterio_v1}`, `VERSION_CRITERIO = 1`). v1 no tiene una sola mejor (`Evaluacion.mejor` es None): las mejores son la `frontera` de valor final y peor caída entre las no quemadas. Una hipótesis nueva mejora si entra a la frontera; una peor que alguna no la cambia (eso es lo que pide PA4 a la memoria). v0 queda para comparar. `[X5V5-D5]` agrega la versión 2 (la definitiva) sin tocar las anteriores.

**Componentes por separado y gráficos (2026-12-20, Mauricio):** cada componente del criterio se mide por hipótesis y se mira por separado, sin ponderar, porque los ponderadores los va a opinar mirando los gráficos. `COMPONENTES` en `X5V5_metricas.py` (hoy `valor_final`, más es mejor, y `peor_caida`, menos es mejor; cada uno con su serie en el tiempo) y `frontera_n`, que sirve para cualquier cantidad de componentes: sumar uno es una entrada nueva y su clave en `calcular`. `scripts/X5V5_graficos.py` deja en `resources/x5/v5/{ACTIVO}/graficos/` un gráfico por componente (una línea por hipótesis, más abajo es peor), un plano por cada par de componentes con la frontera marcada y `componentes.csv` con los datos; `--hipotesis H000 H003` deja solo esas. Descartado por ahora: un puntaje único con pesos (se decide después de mirar), un eje doble de valor y caída (dos escalas en un gráfico engañan; van separados) y el panel interactivo, que sigue en `[X5V5-C1]` con los mismos datos.

**Peor caída:** fracción desde el máximo corrido con los 3.000 iniciales como primer máximo (la misma de la columna `caida` de B2, y una prueba lo comprueba). Se elige la racha de mayor porcentaje, no la de mayor USD. Una racha dura desde la última vez que estuvo en el máximo hasta que lo recupera; si no lo recupera, hasta el corte.

**Máximo de OA:** sale de la curva, al cierre de cada hora. Se probó con los eventos (compra suma, cierre resta) y da 14 contra 10 del simulador, porque los eventos traen la hora y no el minuto: una compra y un cierre de la misma hora no se pueden ordenar. La curva nunca pasa al del simulador (se prueba) y puede quedar una OA abajo si el pico fue dentro de la hora.

**Descartado:** guardar `metricas.json` en cada corrida (el manifiesto lista la huella de cada archivo y un archivo derivado que se desactualiza con cada criterio no aporta); agregar a la curva el máximo de OA por hora (cambia el formato de B2 por una diferencia de una OA); mezclar valor final y caída en un solo número (queda para `[X5V5-D5]`, con las 20 primeras hipótesis a la vista).

## 2026-12-20 — X5V5-B4: H_0 de BTCUSD, la referencia del loop

**Qué se eligió:** H_0 = grilla equidistante de 180 niveles entre el mínimo y el máximo vistos hasta ese momento, regenerada cada 24 horas, con `A` 3, `factor_B` 0,5, `PERDIDA_MAX` 250 y `NIVEL_RIESGO` 10 fijos (los de la demo). Archivo `X5/v5/hipotesis/BTCUSD/H000.py`, sellado antes de correr. Las OA cuentan dentro de los 180 (`X5V5_niveles.generar`).

**Resultado (hasta el 2026-06-18):** 1.090,95 USD con 3.000 de partida, peor caída 88,9 % sin recuperar (7.944 el 2025-10-08 a 880 el 2026-06-05). Por año: 2022 −2.459, 2023 +565, 2024 +2.145, 2025 +373, 2026 −2.533. Los 4.514 cierres por trailing stop suman +14.455 USD y los 61 por `PERDIDA_MAX` suman −15.319: gana poco muchas veces y pierde mucho pocas veces, y las pérdidas se juntan cuando el precio baja seguido (la caída de la cuenta fue 1,3 a 2,2 veces la del precio en cada año).

**Cómo se verificó:** saldo, flotante, valor y peor caída de la curva calzan con la cuenta armada a mano desde las compras y los cierres (`tests/test_x5v5_h000.py`). No se abrió `reservado/`.

**Qué deja para el loop:** con `A` 3 y los parámetros de la demo la receta tal cual no se sostiene en los años de baja. Las hipótesis siguientes cambian una sola familia a la vez (C1, `N`, distribución de `N`, `Δ`) y se juzgan con valor final y peor caída juntos. La caída del precio del activo no depende de la hipótesis: sirve de contexto para leer la de la cuenta.

**Descartado:** una versión de H_0 con el mínimo y el máximo de toda la historia (daba 2.574 USD y 87 %, pero usa datos que en ese momento no se conocen).

## 2026-12-20 — X5V5: un puntaje por hipótesis (criterio v2) y hipótesis con variantes

**Puntaje (Mauricio):** cada combinación activo-hipótesis termina con un solo número, `puntaje = w1 · ln(valor final / capital) − w2 · peor caída de la cuenta`, con `w1` = `w2` = 1 provisorios (ficha del activo). Mauricio dejó la normalización a criterio de Claude.

**Por qué el logaritmo del valor final:** la cuenta crece por multiplicación (el tope de OA depende de su valor), así que duplicar y partir a la mitad deben pesar lo mismo (+0,69 y −0,69). Con el valor final en lineal no tiene techo: una hipótesis con suerte que termina en 10 veces el capital haría que la caída no importara y los pesos perderían sentido. La peor caída ya es una fracción entre 0 y 1 y queda tal cual. Un ejemplo: terminar en 3.000 sin caída da 0; duplicar con 50 % de caída da 0,19; H_0 de BTCUSD da −1,90.

**Quemadas:** puntúan como si hubieran terminado con el 1 % del capital (`PISO_VALOR`, así el logaritmo existe), quedan al fondo y no compiten como mejor.

**Descartado:** valor final en lineal sobre el capital (`w1 · valor / 3.000`, propuesto primero): sin techo, deja a la caída sin peso cuando una hipótesis tiene suerte. Transformar también la caída (`−ln(1 − caída)`, penaliza más las caídas profundas): no lo pidió y se puede probar como otra versión si el definitivo (`[X5V5-D5]`) lo necesita.

**Abierto:** `umbral_aviso_usd` de la ficha está en USD de valor final; con un puntaje el aviso por nueva mejor o salto importante (`[X5V5-D3]`) tendría que pasar a unidades de puntaje.

**Hipótesis con variantes (Mauricio):** como un backtesting demora ~33 s, una hipótesis puede declarar varias opciones por decisión (`A`, `factor_B`, `PERDIDA_MAX`, `N`, distribución de `N`, `Δ`, ...), correr todas las combinaciones (un backtesting cada una) y quedarse con la de mayor puntaje. Tope de 5.000 combinaciones por hipótesis (Mauricio lo subió desde 500 el mismo día; es por hipótesis). A 33 s cada una son unas 46 horas en un núcleo y unas 6 en los 8 del Mac, y guardar completas las 5.000 serían unos 13 GB: de cada combinación se guarda una fila y la corrida completa solo de la ganadora. Pendiente de implementar en `[X5V5-B5]`.

## 2026-12-20 — X5V5-B5: el azar de los niveles se promedia con varias semillas por combinación

**Mauricio (reemplaza el tope de 5.000 combinaciones de arriba):** máximo 500 combinaciones por hipótesis y máximo 5.000 corridas en total. Con niveles al azar cada combinación se corre con `ent(5.000 / total_combinaciones)` semillas: 500 combinaciones dan 10 semillas, 12 dan 416 y 1 da 5.000. El revisor rechaza las hipótesis con más de 500 combinaciones.

**Por qué:** si la semilla fuera una opción más, ganaría la combinación con más suerte y el puntaje de la hipótesis quedaría inflado. Con la semilla fija había una sola suerte para todas, pero no se sabía cuánto pesa. Promediar varias semillas por combinación deja comparar combinaciones de forma justa y, de paso, mide cuánto se mueve el puntaje solo por el azar.

**Criterios de Claude (confirmados por Mauricio el 2026-12-20):**
- El puntaje de una combinación es el promedio del de sus semillas; la hipótesis queda con la de mayor promedio. Una semilla con la cuenta quemada puntúa con el piso (`PISO_VALOR`), así que castiga.
- Si los niveles no son al azar (grilla regular), el resultado no depende de la semilla y esa combinación corre una sola vez. H_0 queda igual.
- Se guarda una fila por corrida (combinación y semilla) y la corrida completa de una sola: la de la combinación ganadora cuyo puntaje queda más cerca del promedio de sus semillas, no la mejor, para no mostrar solo la suerte.
- Además del efecto de cada decisión (puntaje promedio por opción) se guarda cuánto se mueve el puntaje por semilla dentro de cada combinación. Con eso la memoria (`[X5V5-D1]`) y el loop (`[X5V5-D3]`) formulan la hipótesis siguiente; B5 no la formula.

**Costo máximo (medido el 2026-12-20, corrige la estimación de 6 horas):** 5.000 corridas son unas 46 horas en un núcleo y unas 14 en los 8 núcleos del Mac. El Mac es un M1 con 4 núcleos de rendimiento y 4 de eficiencia, así que 8 procesos rinden unas 3,2 veces una sola corrida, no 8: una tanda de 8 corridas demora ~82 s (una sola, 33 s) y cada corrida sale en ~10 s efectivos. 500 corridas son ~1,4 horas y 100 corridas ~17 minutos, más ~27 s fijos de carga de datos y de rehacer la ganadora entera. Una hipótesis grande la corre Mauricio en otro terminal. El máximo de iteraciones por día de `[X5V5-D3]` depende de cuántas corridas pide cada hipótesis.

## 2026-12-20 — X5V5-D1: la memoria del activo se reconcilia con el disco y se escribe entera

**Qué se eligió (Claude, decisión de implementación):**
- Un `memoria.json` por activo en `resources/x5/v5/{ACTIVO}/`, fuera de git como lo demás de `resources/`. Se escribe siempre entero, a un archivo temporal y con `os.replace`: un corte (probado con un `SIGKILL` real) deja la versión anterior completa. Si el archivo no se puede leer, no se reemplaza solo (`MemoriaCorrupta`): se perdería lo anotado.
- Los pasos de una iteración no son un contador que el loop avanza a mano. Cada paso queda confirmado por lo que existe en disco: el archivo `H00k.py` que pasa la revisión (`formulada`), la carpeta con `corrida.json` que `X5V5_correr` renombra recién al terminar (`corrida`) y el análisis anotado (`analizada`). `reanudar` mira la memoria y el disco y anota lo que falte. Así, si el proceso muere entre dos pasos el disco manda, y si muere a mitad de uno ese paso se repite; no hay un estado intermedio que pueda quedar desfasado.
- Una sola hipótesis abierta (sin analizar) por activo. Formular otra antes de analizar la abierta da `IteracionAbierta`; un archivo de hipótesis sin anotar con otra abierta solo se avisa.
- La mejor no se guarda como un dato suelto que se actualiza: cada vez se vuelve a evaluar todo el historial con el criterio vigente (`mt.evaluar`). Por eso una corrida peor no la mueve, un empate lo gana la más antigua y una quemada no compite. Se anota cada cambio de mejor (`mejores`) y la memoria guarda con qué versión del criterio decide; `recalcular` lo cambia sin repetir corridas.
- Los errores técnicos van en `errores`, aparte de las hipótesis, y solo suman a `fallas` de la hipótesis que falló; no tienen puntaje.
- De cada corrida con variantes se guarda además el efecto por decisión y cuánto pesa la semilla (`analisis.json`), que es lo que `[X5V5-D2]` y `[X5V5-D3]` necesitan para formular la siguiente.
- La memoria nunca abre `reservado/`: solo usa `X5V5_metricas.de_corrida`, que lee el tramo de aprendizaje.

**Qué se descartó:** guardar el "paso actual" como campo aparte (se desfasa si el proceso muere entre escribir el archivo y anotar el paso) y un archivo de memoria compartido entre activos (un fallo en uno no debe tocar a los otros).

**Lecciones con las que parte** (de X5_V4): el estado del mercado no ayudó (`P1`), bajar el tope cuando la cuenta cae protege pero cuesta 24 a 131 USD de ganancia media (`Q3`) y la quema empieza sobre tope 1,0 (`P3`). H_0 de BTCUSD quedó analizada con lo que ya estaba en el plan (1.091 USD, peor caída 88,9 %, gana en 2023 a 2025 y pierde en 2022 y 2026).

## 2026-12-20 — X5V5-C1: el panel es una página de archivos con los datos aparte, y el tramo reservado va sombreado sin curva

**Qué se eligió (Claude, decisión de implementación):**
- Página común publicada desde archivos (`X5/v5/panel/index.html`, `panel.css`, `panel.js`), no el tipo "Data" de claude.ai. Así la página vive en git como el resto del proyecto, y una corrida nueva solo cambia `datos/*.json` (`publish_files` en modo `patch`), que es lo que pide `[X5V5-C2]`. El tipo guarda la página en su propia base y obliga a reescribirla ahí cada vez.
- Los datos los arma `scripts/X5V5_panel.py` en `resources/x5/v5/panel/datos/`: `meta.json` (por activo: capital, fechas, criterio con sus pesos, mejor, frontera y quemadas; y la lista de `COMPONENTES`), `hipotesis.json` (métricas de `X5V5_metricas` más lo que dice la memoria) y `curvas.json` (cada componente por día, sin huecos). Todo sale de lo guardado y de `COMPONENTES`: un componente nuevo agrega su gráfico y sus planos sin tocar la página.
- Una sola página para todos los activos, con el activo como filtro: todos los registros traen `activo`. Hoy hay uno; con más activos los archivos crecen y habrá que revisarlo en `[X5V5-F1]`.
- Al abrir se ven H000, la mejor y las tres últimas; el resto queda a un toque. La tabla muestra todas. Los colores siguen a la hipótesis por su número (las ocho primeras con color, el resto en gris), no a su posición, para que un filtro no las repinte.
- Cada gráfico tiene mira y tooltip (también con flechas del teclado), y la tabla hace de vista en cifras. Probado en escritorio y en 400 px de ancho, con seis hipótesis sintéticas solo en una copia local para ver chips, frontera, cuenta quemada y varias líneas.

**Qué se descartó:** graficar el tramo reservado ahora. El plan (apartado 12) lo muestra sombreado, pero publicar su curva obliga a leer `reservado/` en la sesión que publica, y esa sesión es la que formula hipótesis. Queda sombreado y con la nota "sin curva ni cifras". Quién lo publica (otra sesión, o Mauricio con un comando aparte) se decide en `[X5V5-C2]`; la página ya no necesita cambios para eso salvo leer un archivo más.

**Abierto:** `validada` (D6) no está en la tabla todavía; se agrega cuando exista el dato.

## 2026-12-20 — X5V5-C2: el tramo reservado se ve en el panel como línea punteada, publicada aparte y a pedido

**Qué se eligió (Mauricio eligió la opción B; el resto, Claude, decisión de implementación):**
- Opción B: la curva del tramo reservado se ve en el panel, punteada y con el color de su hipótesis (el color sigue a la hipótesis, no al tramo). Está en `datos/reservado.json`, aparte del aprendizaje.
- Quién lo publica: otra sesión de Claude, solo cuando Mauricio lo pida ("actualiza el reservado"). La sesión del loop publica únicamente el aprendizaje y no corre `X5V5_panel_reservado.py`. Cada una usa `publish_files` en modo `patch` con sus archivos y deja intacto lo de la otra. Si hay conflicto de versión, `get_artifact` y un reintento.
- Publicar no se puede hacer desde Python (solo hay herramientas dentro de una sesión de Claude), así que el paso de panel es parte de la iteración que hace la sesión: armar, `publish_files` y anotar. Cuesta una llamada por corrida.
- Cada script lleva su cuenta de lo publicado por huella de archivo, no por fecha: lo que no cambió no se reescribe ni se vuelve a mostrar como pendiente, y una publicación que falló reaparece sola. La cuenta del aprendizaje incluye la página.
- Una corrida ilegible no deja sin panel a las demás: queda en `avisos` y se vuelve a intentar en la vuelta siguiente.
- La curva reservada se calcula sobre la cuenta completa (aprendizaje más reservado) y parte del último día del aprendizaje, para que la línea se una y la caída desde el máximo cuente el máximo ya alcanzado.

**Qué se descartó:** una sola sesión que publique todo (obligaría a la sesión que formula hipótesis a leer `reservado/`); publicar el reservado automático con cada corrida (gasta una llamada por corrida y le quita a Mauricio la decisión de cuándo mirarlo); y un color propio para todo lo reservado, porque se pierde a qué hipótesis pertenece cada línea.

**Riesgo que queda, anotado en la página:** mirar la curva reservada para decidir qué hipótesis probar le quita su valor como validación. Si pasa, hay que anotarlo en la memoria del activo.

## 2026-12-20 — X5V5-D2: la hipótesis elige cuántas semillas corre (profundidad o amplitud)

**Mauricio:** el modelo del loop tiene que estar "vivo". Si una hipótesis genera demasiadas corridas, el ciclo se demora; si solo necesita validar algo rápido, conviene que corra pocas. No hace falta llegar a 5.000 si no se justifica. Hay hipótesis que querrán validar en profundidad (pocas configuraciones, muchas semillas) y otras en amplitud (muchas configuraciones distintas, pocas semillas).

**Qué cambia (reemplaza `ent(5.000 / combinaciones)` de `[X5V5-B5]`):** con `d.azar` True la hipótesis declara `d.semillas` (entero desde 1) y cada combinación corre esa cantidad de semillas (`d.semilla`, `d.semilla + 1`, ...). El revisor rechaza si no la declara, si no es un entero desde 1, si la trae sin `azar` (con una grilla la semilla no cambia nada) o si combinaciones por semillas pasan de 5.000. Siguen los 500 combinaciones como máximo. H000 y H001 no cambian (sin azar, sus huellas son las mismas).

**Por qué:** con la fórmula anterior una hipótesis con una sola combinación y azar corría 5.000 semillas (unas 14 h en el Mac) aunque con 20 bastara para ver cuánto pesa la suerte, y el loop quedaba bloqueado horas por una pregunta que se responde en minutos.

**Qué se descartó:** dejar la fórmula como valor por defecto cuando falta `semillas` (la hipótesis no estaría decidiendo y volvería a 14 h sin querer); y un tope más bajo que 5.000 (el tope sigue siendo la protección y la hipótesis elige hacia abajo).

## 2026-12-20 — X5V5-C3: confiabilidad estadística de la ganadora, solo para leer

**Mauricio (a propuesta de Claude):** después de una hipótesis en amplitud, otra puede profundizar algunas de sus combinaciones, y hace falta un KPI de confiabilidad estadística, de 0 a 100 %, que diga si se corrieron suficientes iteraciones como para concluir que el comportamiento de la combinación está relativamente bien medido. Se ve en el panel para la ganadora de cada hipótesis, con su promedio y su desviación, y con las fórmulas de lo que se muestre (promedio, desviación, error, confiabilidad) escritas en el panel.

**Qué se decidió:** el KPI se lee y no decide. Promedio, desviación y error estándar (desviación / raíz de las semillas) del puntaje de las semillas de la combinación ganadora, y confiabilidad = probabilidad de que el promedio real esté a menos de `tol` del medido (Student con n − 1 grados de libertad; `tol` en la ficha, propuesta 0,10 de puntaje, unos 10 % del valor final). Con H002: 20 semillas, promedio -1,151, desviación 0,62, error 0,14, confiabilidad 52 %; el 95 % pide unas 150 semillas. La mejor sigue saliendo del puntaje v2. Cada hipótesis tiene su propio promedio y no se juntan semillas entre hipótesis (cada una tiene su código y su sello). Una hipótesis sin azar corre una vez y dice que no hay desviación.

**Confirmado por Mauricio** (2026-12-20): la definición de confiabilidad y `tol` = 0,10 de puntaje.

**Qué se descartó por ahora:** elegir la mejor por el promedio menos 2 errores (versión 3 del criterio): empujaría a profundizar solo, pero es un cambio de criterio y las hipótesis sin azar (H000, H001) no tienen error. Se evalúa en `[X5V5-D5]` con las primeras 20 hipótesis. También se descartó medir la confiabilidad como error relativo al promedio (1,96 · EE / promedio): con el puntaje, que cruza el cero, no es estable.

**Cómo quedó hecho (2026-12-20, `[X5V5-C3]`):** `tol` vive en la ficha del activo (`tol_confiabilidad`). La confiabilidad sale de scipy (`t.cdf`); es la primera vez que el proyecto usa scipy, que está en el entorno `revenAI`. "Misma combinación" entre hipótesis (para poner el KPI de una junto al promedio que esa combinación tenía antes) es: mismos valores en las seis decisiones, mismo modo de niveles (azar o no) y misma regla escrita de `d`. Con solo los valores no alcanza: H001 (grilla) y H002 (azar) tienen los mismos seis y no son la misma combinación, porque `d` sin opciones es `None` y lo que cambia está en la política; si una hipótesis nueva cambia el texto de la regla de `d`, el vínculo no aparece (se prefiere perderlo a unir dos cosas distintas). Solo se compara con la ganadora de cada hipótesis anterior. Una corrida con variantes anterior al KPI se arregla con `--reanalizar`, que rehace `analisis.json` y su huella en `corrida.json` sin correr nada; se usó para H002.

## 2026-12-20 — X5V5-D3: el loop solo gasta tokens al formular la hipótesis

**Mauricio:** durante el ciclo, lo único que debería consumir tokens es la etapa en que el LLM define la nueva hipótesis (eventualmente abierta en distintas combinaciones); lo demás debería consumir solo capacidad computacional. Resumen cada 5 iteraciones y sin tope de iteraciones por día: ocupa la capacidad que tenga el plan, y si se agota retoma desde la memoria.

**Qué se decidió:** cerrar la iteración (correr, anotar el análisis con los números, armar el panel, reescribir `resumen.md` y decidir los avisos) es un script, `scripts/X5V5_iteracion.py`, sin Claude. El análisis que anota es automático (contra H000, la hipótesis base y la mejor de antes, por año, efecto por decisión y confiabilidad); la lectura de por qué pasó va en el `mecanismo` de la hipótesis siguiente y, si sirve fuera de ella, como lección. Los avisos y el resumen salen de `scripts/X5V5_resumen.py` con dos perillas en la ficha: `umbral_aviso_usd` (una mejor nueva que sube el valor final al menos eso es un `salto`) y `resumen_cada` (5). La skill `.claude/skills/x5v5-loop/` solo trae el procedimiento.

**Qué queda en la sesión aunque no sea pensar:** `publish_files` al panel y el aviso al celular son herramientas de Claude y no se pueden hacer desde Python. Son una llamada cada una, con lo que el script imprimió, sin análisis.

**Qué se descartó:** que Claude escriba cada análisis (gasta tokens en lo que el script ya sabe y el texto se repite); un tope diario de iteraciones (Mauricio prefiere usar toda la capacidad); commits automáticos de cada hipótesis (la trazabilidad la dan `sellos.json` y `corrida.json`).

**Commit en cada aviso (2026-12-20, Mauricio):** cuando hay un aviso para el celular (nueva mejor, salto o resumen cada 5), `X5V5_iteracion.py` guarda con un commit local las hipótesis del activo (`H*.py` y `sellos.json`, por nombre, sin tocar el resto del índice y sin push). Lo demás que cambie en el repo y los push siguen siendo de `/guardar`. La notificación (`PushNotification`) acepta menos de 200 caracteres en una línea: los textos de aviso se recortan a eso y el resumen completo queda en `resumen.md`.


## 2026-12-21 — X5V5-D7: los modelos viven dentro de la política, se reentrenan cada Δ y los scripts de entrada fijan un hilo para la Accelerate

**Contexto:** el apartado 15 del plan pedía probar random forests, regresión lineal múltiple (RLM), logística y redes dentro de las hipótesis, sin ver el futuro.

**Qué se decidió:** no cambiar el formato de hipótesis ni el motor. El modelo se entrena dentro de `politica` con lo que ya vio (`Estado` hasta `t − 1`) y un ejemplo solo entra cuando su resultado ya se conocía (`j + horizonte ≤ t − 1`, la purga de la validación walk-forward). Lo guardado se borra cuando `e.ts` no avanza, porque el mismo módulo corre varias combinaciones y semillas seguidas. La opción sin modelo no ve ni entrena nada. Se reentrena cada Δ por defecto: la RLM cada 24 h alarga la corrida 2,6 veces y cada 120 h, 1,5 veces. `X5V5_correr.py` y `X5V5_iteracion.py` fijan `VECLIB_MAXIMUM_THREADS=1` antes de cargar numpy (`os.environ.setdefault`): sin eso, ajustar la RLM con 43.000 filas en un hijo de `fork` cae con segmentation fault en la Accelerate de Apple (3 de 3 sin la variable).

**Qué se descartó:** pasar el pool a `spawn` o `forkserver` (hay que pasar a cada hijo la hipótesis ya cargada, que no se puede serializar, y el cambio es mayor que el problema); escribir la RLM con ecuaciones normales a mano para esquivar LAPACK (arregla la RLM pero no otros modelos); un reloj de reentrenamiento propio del motor (la política ya sabe cuándo `actualiza`).

**Riesgo abierto:** modelos con hilos propios (random forest con `n_jobs`, boosting con OpenMP, redes con PyTorch) no se probaron en el pool. La skill pide probarlos antes con 2 corridas.


## 2026-12-21 — X5V5-D5: criterio v3 (tres objetivos con pesos 1/promedio), sin tope de caída

**Contexto:** con las 20 hipótesis de BTCUSD (105 candidatas), v2, v3, Calmar y v0 eligen la misma ganadora (H019 `piso50_95`, 7.600 USD, 55,5 % de caída). Ninguna candidata baja de 52,7 %. El informe está en `X5/verificaciones_v5/D5/D5_informe.md`.

**Qué se decidió (Mauricio):** criterio v3 = `w1 · F1 − w2 · F2 − w3 · F3`, con `F1` = valor final / 3.000 (sin logaritmo), `F2` = peor caída, `F3` = error estándar del puntaje por semilla de los dos primeros, y `w_i = 1 / promedio(F_i)`, sin tope de caída; acepta el riesgo de H019. El criterio es siempre un puntaje ponderado de varios objetivos (hoy valor final y peor caída, más la confiabilidad entre semillas como descuento) y debe premiar a las hipótesis que bajen la caída; más adelante se puede sumar otro objetivo (confiabilidad como objetivo propio o cantidad de iteraciones). v3 es técnico y lo eligió Claude (mismo orden que v2 hoy; protege de promedios altos por suerte con pocas semillas).

**Qué se descartó:** v2 solo (no frena una combinación con pocas semillas y un promedio alto por suerte); tope de caída de 55 % (H013 gana con 1.200 USD menos por 0,7 puntos menos de caída); tope de 50 % o menos (ninguna cumple); un peso de importancia aparte de `w_i` (Mauricio fijó que `w_i = 1 / promedio(F_i)`); con eso, 10 puntos menos de caída suman 0,15 y 10 % más de valor final 0,17.

**Implementación (Claude, 2026-12-21):** (1) `F3` de una sola corrida es 0; el promedio de `F3` que fija `w3` se toma sobre las 103 candidatas con semillas (con H000 y H001 daría `w3` 20,6). (2) La combinación que gana dentro de una hipótesis también cambia con v3 (13 de 18), así que se rehizo solo su corrida completa (`X5V5_correr.py --realinear`), comprobando que da lo mismo que en la tanda; `corrida.json` queda con `realineada`. Copia previa en `resources/x5/v5_respaldo_D5/`. Se descartó dejar las curvas anteriores: el panel habría mostrado la curva de una combinación y el puntaje de otra. (3) Los análisis escritos de H000 a H019 siguen citando puntajes v2: son el registro de lo que se vio entonces. (4) La tolerancia de la confiabilidad queda en 0,10 de puntaje, que con v3 sigue siendo cerca de 10 % del valor final. (5) Abierto: con niveles al azar y una sola semilla `F3` sale 0 y el puntaje queda inflado; la skill pide 10 o más, pero el revisor de hipótesis no lo exige.

**Profundizar una hipótesis anterior (Mauricio, 2026-12-21):** correr más semillas de una hipótesis o versión previa es una hipótesis válida del loop. Con v3 sube su puntaje porque baja el error estándar (`desvío / √n`). Con el error estándar de H019 en 0,020 (30 semillas), con 100 semillas y el mismo desvío bajaría a unos 0,011 y el puntaje de la ganadora subiría unos 0,19. Las semillas nuevas deben ser distintas de las ya usadas. Con v2 esto no se reflejaba en el puntaje.

**Normalización (Mauricio, 2026-12-21):** `w_i = 1 / promedio(F_i)`, para que los tres objetivos queden al mismo nivel; no hay otro peso de importancia. El promedio se toma sobre las 105 candidatas de H000 a H019 (`F1` 1,538, `F2` 0,667, `F3` 0,0496, o sea `w1` 0,65, `w2` 1,50 y `w3` 20,2) y los `w_i` quedan fijos en la ficha hasta una versión nueva del criterio: si se recalcularan con cada hipótesis, el puntaje de todas cambiaría sin que hubiera nada nuevo. `F3` se calcula sobre el puntaje por semilla de los dos primeros objetivos (`w1 · F1 − w2 · F2`), para que no dependa de sí mismo. Con esta definición el logaritmo en `F1` no sirve: su promedio es 0,159 (mezcla ganancias y pérdidas), `w1` sale 6,3 y el valor final pesaría siete veces más que la caída; sin logaritmo `F1` es siempre positivo, su promedio es estable y 10 % más de valor final (0,17) pesa parecido a 10 puntos menos de caída (0,15). Cambia la ganadora: gana H015 `comb 0` (la misma regla está en H016 y H017; 6.858 USD, caída 55,4 %, puntaje 0,244) y H019 `piso50_95` (7.600 USD) queda 7.ª (0,167), porque sus semillas varían más en dólares y `F3` le resta 0,65. Con el logaritmo y escalas por valor absoluto ganaba H019; es una diferencia de forma del criterio, no un error. Mauricio aceptó que la ganadora sea H015 `comb 0`.

**Riesgo abierto:** bajar la caída de verdad pide ideas distintas, no otro criterio; los cuatro parámetros con más efecto siguen en el borde de su rango (D4). La implementación (`X5V5_metricas.py`, ficha, historial recalculado) queda en `[X5V5-D5]`.


## 2026-12-21 — X5V5-D6: cómo se valida la mejor en el tramo reservado (reglas congeladas antes de abrir, una sola apertura)

**Contexto:** la mejor de BTCUSD según el criterio v3 es H015 combinación 0 (Δ de 5 días, 30 desfases). El tramo reservado parte el 2026-06-19 y sirve una sola vez por candidata: mirarlo para decidir qué probar le quita su valor. Mauricio autorizó (2026-12-21) abrirlo una vez con esa candidata, con las reglas congeladas y anotadas antes y el conteo en 1.

**Qué se decidió:** `scripts/X5V5_validar.py` con tres pasos (`congelar`, `ensayo`, `abrir`). El protocolo se sella con sha256 y trae la huella del código, de los archivos de las hipótesis, de los pesos de la ficha y de los datos del aprendizaje; `abrir` se niega si algo de eso cambió. Se compara contra H_0 en dos cuentas: la que venía (F1 = valor final / valor al corte, caída del tramo con el máximo partiendo en el valor al corte) y una nueva de 3.000 USD que parte el 2026-06-19 con el mínimo y el máximo vistos hasta la víspera. Cada semilla de la candidata corre las dos; H_0, una sola vez. Validada si en las dos cuentas el puntaje de la candidata supera al de H_0 y ninguna semilla quema la cuenta; un empate no valida. Antes de mostrar nada, la parte de aprendizaje de cada corrida rehecha tiene que dar el mismo valor final y la misma peor caída que lo guardado. La apertura se anota con su conteo y una segunda exige `--otra-vez`. El resultado va al panel por `datos/validacion.json`; la sesión del loop no lo lee.

**Qué se descartó:** medir la cuenta que venía con el máximo histórico de la cuenta (una caída de antes del corte contaría en el tramo, y la candidata y H_0 llegan al corte con valores muy distintos); una regla de validada con un puntaje absoluto mínimo (el puntaje de una cuenta que no se mueve ya es positivo, no dice nada); ganar en una sola cuenta (con una sola ya dependería de cómo llegó cada cuenta al corte); abrir el tramo con el ensayo (el ensayo corre sobre un tramo del aprendizaje y nunca recibe velas desde el 2026-06-19).

**Riesgos abiertos:** (1) es un solo camino de precios: las 30 semillas son 30 maneras de partir sobre el mismo tramo, no 30 tramos; (2) H_0 es una sola corrida, así que su `F3` vale 0 y la candidata parte con el descuento de su error estándar (con peso 20,2); (3) no es un tramo 100 % nuevo: X5_V4 ya miró datos posteriores al 2026-06-19; (4) el `review` de egm del protocolo lo corre Mauricio y queda pendiente si se abre antes.


## 2026-12-21 — X5V5-D6 (seguimiento): reservado abierto para todas las hipótesis y "Periodo validación" en la tabla

**Contexto:** con H015 validada, Mauricio pidió "actualiza el reservado" (curvas punteadas del tramo para las 20 hipótesis de BTCUSD) y una columna "Periodo validación" en la tabla que se abra en ganancia y drawdown máximo.

**Qué se decidió:** se armó `datos/reservado.json` (`X5V5_panel_reservado.py`) y se publicó. En la tabla, el grupo "Periodo validación" va junto al puntaje y se abre con su título (cerrado: ganancia; abierto: ganancia y drawdown máximo). Ganancia = valor al final del tramo contra el valor al partir el 2026-06-19, en % y USD. Drawdown máximo = peor caída del tramo contra el máximo de toda la cuenta (el de antes del corte cuenta), con la misma definición del componente `peor_caida`. Sale de la corrida guardada de cada hipótesis.

**Qué se vio (corrida guardada):** ninguna de las 20 ganó en el tramo. H015, H016 y H017 pierden menos (-12,1 %, drawdown 41,7 %); H000 -46,1 % con 95,0 %; el resto entre -16 % y -56 %.

**Qué cambia:** el tramo reservado ya no es limpio para validar otra candidata de H000 a H019: sus curvas se vieron. H015 sigue validada, porque su protocolo estaba congelado y se abrió antes. Una hipótesis nueva, formulada sin haber visto esas curvas, todavía puede validarse, pero lo que ya se miró del tramo queda anotado aquí.

**Riesgo abierto:** la columna usa una sola semilla por hipótesis (la corrida guardada, la más cercana al promedio del aprendizaje, no del tramo), así que puede diferir del promedio de semillas de la validación (H015: -12,1 % contra -17,7 %).



## 2026-12-22 — X5V5-C5: el panel muestra las 8 mejores en color y el resto en gris

**Contexto:** con 20 hipótesis de BTCUSD el panel repartía tonos y trazos extra entre las marcadas (`[X5V5-C4]`) y partía mostrando solo H000, la mejor y las tres últimas. Mauricio pidió ver siempre las 8 mejores, cada una con un color, y el resto agrupado en un desplegable "Otros" con sus líneas en gris.

**Qué se decidió:** `X5V5_panel.py` marca en `hipotesis.json` el `puesto` de cada hipótesis (`X5V5_metricas.ordenar`, con la clave del criterio vigente: la primera es `evaluar(...).mejor`, y las quemadas van al final) y su `color` de 1 a 8 (`null` para el resto). El color se conserva mientras la hipótesis siga entre las 8: lo que se repartió la última vez queda en `resources/x5/v5/panel/colores.json` y la que entra toma el color de la que sale. La página no calcula nada: lee `color` y pinta (`panel.js`, bloque COLORES). Al abrir se ven todas (las grises finas y debajo); lo que se oculta se guarda por activo en el navegador, como lista de ocultas para que una hipótesis nueva aparezca sola. El tooltip lleva las 8 primero y las grises debajo en dos columnas.

**Qué se descartó:** repartir los colores en la página con `localStorage` (el color dependería del navegador y cambiaría entre el Mac y el celular); dar el color por puesto (se movería cada vez que una hipótesis nueva entra por arriba); dejar el reparto de más de 8 tonos de `[X5V5-C4]` (con "Otros" en gris ya no hace falta).

**Riesgo abierto:** si se borra `colores.json`, el reparto parte de cero y los colores cambian una vez. Con las grises debajo el gráfico de líneas se ve más cargado; Mauricio lo miró en el celular (2026-12-22) y se lee bien.

## 2026-12-22 — X5V5-F1: ETHUSD entra al loop con `alta` y una ficha en JSON

**Contexto:** `[X5V5-F1]` pide sumar ETHUSD sin cambiar código aparte de su ficha (PA5). La ficha de BTCUSD vive en el código (`FICHAS`), así que cada activo nuevo habría sido una edición de `X5V5_activos.py`. Mauricio aceptó (2026-12-21) los rangos que propusiera el comando, escalados desde BTCUSD, y que se corrieran H000 a H002 sin su confirmación previa; la ficha se revisa después.

**Qué se decidió:**
- `python scripts/X5V5_activos.py alta ETHUSD` escribe la ficha en `X5/v5/fichas/ETHUSD.json` (en git; `ficha_de` la lee si el activo no está en `FICHAS`), crea `H000.py` con la receta de la demo de `config.py` y abre la memoria. No corre nada y, si algo falla antes de abrir la memoria, no deja ni ficha ni H000 (la memoria se abre al final y queda fuera de ese deshacer; el deshacer es de mejor esfuerzo: si un borrado falla se deja y el error que sale es el original). No pisa una ficha existente. La ficha lleva `propuesta: true` y en `notas` de dónde sale cada número.
- Corte y tramo reservado son los de BTCUSD (mismos meses de validación en todos los activos, útil para la cuenta común de la etapa 2). Los rangos de `A` y pérdida máxima salen de `X5_sampleo_config.POR_ACTIVO` (`[X5V4-F4a]`) si el activo ya está ahí; si no, se escalan desde BTCUSD con el valor del lote y la volatilidad o el rango por minuto medidos en el aprendizaje (con ETHUSD, sin `POR_ACTIVO`, cae a menos de 15 % de lo de F4a: `tests/test_x5v5_activos.py`). Los rangos de la ficha pisan a los de `X5_sampleo_config` en `limites_de`.
- Si el valor de la demo cae fuera del rango propuesto, el rango lo incluye: la pérdida máxima de ETHUSD en la demo es 200 y el rango de F4a llegaba a 190. H000 tiene que ser la receta de la demo, no una variante.
- Pesos del criterio provisorios: los de BTCUSD. `a_minimo` (3 × la escala de `A` = 1,35) y el spread de compra (4,48 × 0,45 = 2,02 USD) son estimaciones sin ticks de ETHUSD.
- `X5V5_panel.armar` arma cada activo por separado: si uno falla (memoria o corridas ilegibles, sin ficha), ese queda con lo anterior y los demás se actualizan. "Queda con lo anterior" vale solo si el activo ya tenía datos escritos; si no, queda fuera del panel. Un activo sin ninguna corrida se descarta aunque tuviera datos previos (`[X5V5-F1b]`). El activo conservado queda marcado en sus `avisos` con una entrada fija (`MARCA_CONSERVADO`, que la página ya muestra) y el cierre de la iteración lo dice en vez de "al día": sin la marca los tres JSON quedaban idénticos y nada visible delataba que el activo estaba congelado. Antes un activo roto dejaba sin panel a todos (PA5).
- El sello de la validación cubre la ficha en JSON (`[X5V5-F1b]`, tercera ronda): la ficha de BTCUSD vive en `X5V5_activos.py`, que ya se hashea con el código, pero la de ETHUSD es un archivo y un cambio de `inicio` entre `congelar` y `abrir` no se detectaba. `congelar` guarda `ficha_json` (sha256 del archivo completo, notas y `propuesta` incluidas) solo para los activos fuera de `FICHAS`, y `verificar` la compara si el protocolo la trae. Consecuencia: la ficha de un activo se congela después de revisarla, y `congelar` se niega mientras la ficha sea `propuesta: true` (el tramo reservado se abre una sola vez por candidata). Cualquier edición de los scripts de `CODIGO` rompe los sellos anteriores: el protocolo real de H015 (BTCUSD) ya no verifica y ya se abrió una vez.
- La nota de `a_minimo` pide poner la fecha del primer tick solo si la ficha nació sin ticks; las notas de `ETHUSD.json` se corrigieron a mano (nació sin ticks y hoy `Data_ticks/ETHUSD.parquet` existe, pero `ticks_desde` sigue vacío hasta la revisión de la ficha).
- Criterio de cierre de una revisión de egm (`[X5V5-F1b]`, 2026-12-22): el contrato de `egm-lite` pide LGTM sin ningún hallazgo, y un revisor adversarial sin contexto casi siempre encuentra algo; las tres rondas de F1b lo mostraron (7, 7 y 8 hallazgos P2/P3, sin P0 ni P1 desde la segunda). Se cierra cuando el último `review` no deja P0 ni P1; los P2 y P3 que quedan se anotan en `done.md` y no abren otra ronda. Quedaron anotados sin arreglar: `armar(lista=[...])` del panel borra a los activos que no nombra (va a `[X5V5-G1]`), la memoria del alta queda fuera del deshacer y `b = gc.B / gc.A` puede dar un float largo en otro activo.
- H002 de ETHUSD completa los niveles que faltan sorteando entre los ticks libres. En las primeras horas de 2022 el rango de ETHUSD tiene unos 1.500 ticks y 180 sorteos casi nunca caen en ticks distintos (la de BTCUSD no lo necesita). El primer intento dio un error técnico antes de cualquier resultado; se corrigió el archivo y se quitó su sello, como indica la skill del loop.

**Qué se descartó:** agregar cada activo a `FICHAS` a mano (editar código por activo); guardar los rangos propuestos en `X5_sampleo_config.py` (mezcla lo del loop con lo de X5_V4); dejar H000 con la pérdida máxima en 190 para que cupiera en el rango de F4a (ya no sería la demo); recalcular los pesos del criterio con tres hipótesis (promedios sin base; se hace con unas 20, como en `[X5V5-D5]`).

**Riesgo abierto:** la ficha de ETHUSD es propuesta hasta que Mauricio la revise. Si cambian los pesos del criterio de ETHUSD, es otra versión del criterio y hay que recalcular su memoria (`X5V5_memoria.py recalcular`).

## 2026-12-22 — X5V5-F2: acciones por sesión, reloj de apertura y velas de fuera sin órdenes

**Contexto:** `[X5V5-F2]` pide sumar TSLA y las otras acciones al loop. Las velas H1 de `Data/` están en UTC (en TSLA el volumen salta a las 13:00 en verano y a las 14:00 en invierno, la vela que contiene las 9:30 de Nueva York). Lo que parte a las 10:00 u 11:00 es pre-market (6:00 NY): 10 a 20 veces menos volumen y casi el doble de spread; desde el 2026-12-07 hay además velas de noche. Las 9 compras de TSLA de la demo fueron todas dentro de la sesión regular y X1 solo puede cerrar fuera de ella (`market_status.py`). Documento: `docs/plans/x5v5_f2_reloj_sesion.md`.

**Decisión (Mauricio eligió "A" y después "opción 2"):**
- **Reloj por sesión** (`Reloj(delta_h, aperturas)` de `X5V5_motor.py`, `X5V5_sesion.py`): en un activo por sesión solo se regenera en la vela de apertura de cada día. `Δ` sigue en horas en la hipótesis y se cuenta en días calendario, redondeado hacia arriba y con mínimo de un día. Se compara por día y no por hora porque la apertura corre una hora con el cambio de hora. Antes, TSLA tenía 155 de 1.118 días con dos actualizaciones (138 lunes) y casi todas en pre-market.
- **Velas de fuera sin órdenes** (`Simulador.fuera_de_sesion`, `X4_v4_recolector.py`): en una vela sin sesión regular no se llena OE, no se coloca ni se cancela ninguna y no se compra "al cierre"; los stops, la pérdida máxima y el trailing siguen. Al abrir la sesión se colocan las OE que faltaban. Con el conjunto vacío el simulador es el de siempre. En TSLA son 3.876 velas, todas las de pre-market y noche.
- **Horario en la ficha** (`Ficha.sesion`: zona, apertura y cierre; `SESION_USA` en `X5V5_sesion.py`): `alta` lo propone para los activos por sesión. No se importa `market_status.py` porque necesita MetaTrader5. El sello de `X5V5_validar.py` cubre `X5V5_sesion.py`.
- **Spread de TSLA en la ficha:** 0,07 USD, de las 9 compras de la demo (+0,05 a +0,07 sobre el soporte); escalar desde BTCUSD daba 3,25 USD.

**Qué se descartó:** detectar la apertura con la primera vela del día desde una hora fija (era pre-market); un hueco de 3 horas entre velas (el pre-market y la noche no dejan hueco); dejar el simulador operando el pre-market con un aviso (opción 1: H000 habría tenido fills que el bróker no hace); `Δ` en horas seguidas para las acciones.

**No es exacto:** la vela de las 13:00 UTC en verano (14:00 en invierno) mezcla media hora de pre-market con media hora de sesión y cuenta como sesión. El salto en la apertura llena las OE sobre la apertura todas al precio de la más baja; el bróker llena un buy limit a la apertura (mejor), y la demo no tiene compras en salto para confirmarlo. Los ticks (`X5V5_ticks.py`) no conocen la sesión; hoy solo se usan con BTCUSD.

**TSLA, primeras hipótesis (cada activo formula las suyas, 2026-12-22; cifras con su corte propio, reserva desde el 2026-06-24):** H000 1.365 USD y peor caída 79,2 % (13 cierres por pérdida máxima suman -2.603 USD; 375 trailing stops suman +1.402); H001 (pérdida máxima de 75 a 200) no mejora en ningún valor; H002 (A y factor_B) mejora a 1.848 USD y 59,0 % con A 12 y factor_B 0,7, en el borde de lo probado. Los textos de `mecanismo` y `comprobacion` de H001 y H002 citan las cifras de la primera corrida (corte de BTCUSD, H000 en 1.433 USD); no se tocaron porque el archivo está sellado. Detalle en `resources/x5/v5/TSLA/resumen.md` y su memoria.

**Riesgo abierto:** la ficha de TSLA es propuesta hasta que Mauricio la revise (`a_minimo`, pesos del criterio, `ticks_desde`).

## 2026-12-22 — X5V5-F3: cada activo aprende el 90 % de sus datos

**Contexto:** `alta` copiaba a todos los activos el inicio y el corte de BTCUSD (aprende hasta el 2026-06-18). ANT tiene velas desde el 2026-11-17: con ese corte quedaba sin aprendizaje. Mauricio (2026-12-22): "el loop siempre aprende hasta el 90 % de sus datos, deja el 10 % restante" y, después de una primera versión que dejaba a los activos con historia completa en el corte de BTCUSD: "cada valor/activo es independiente".

**Decisión:** `X5V5_activos.periodo(activo)` da el inicio y el corte de cada activo solo con sus velas: el inicio es su primera vela y se reserva el 10 % de los días entre su primera y su última vela, redondeado y con mínimo de un día. La fecha se mide al dar de alta y queda fija. Con los datos del 2026-12-22 salen: ETHUSD desde el 2022-01-01, las acciones desde el 2022-01-03, todas con reserva desde el 2026-06-24, y ANT aprende del 2026-11-17 al 2026-12-18 (32 días) y reserva del 2026-12-19 al 2026-12-22 (4 días de calendario y 36 velas: el 19 y el 20 son fin de semana, así que trae una sola sesión completa). BTCUSD conserva el suyo (reserva desde el 2026-06-19, medido con datos hasta el 2026-12-16). `proponer` mide `A`, la pérdida máxima y la volatilidad con el aprendizaje propio del activo, y la ficha lo dice en `notas['periodo']`.

**Qué se descartó:** que los activos con historia completa usen el corte de BTCUSD para validar sobre los mismos meses (ataba un activo al otro; la cuenta común de la etapa 2 puede usar la intersección de los tramos reservados); un corte móvil que mantenga el 10 % a medida que llegan datos (rompe la comparación entre hipótesis, ver el apartado 9 del plan).

**Hecho (2026-12-22):** ETHUSD y TSLA se habían dado de alta con el corte de BTCUSD (reserva desde el 2026-06-19). Se pusieron en sus fichas el suyo (reserva desde el 2026-06-24; TSLA además parte el 2022-01-03) y se rehicieron sus corridas: TSLA con las mismas H000 a H002 (1.365 USD y 79,2 % en H000; 1.848 USD y 59,0 % en H002, la conclusión no cambia); ETHUSD con H000 (1.005 USD, peor caída 69,5 %) y una H001 nueva, formulada desde sus números: sus H001 y H002 anteriores eran el ciclo de BTCUSD con otros números y se retiraron. H001 mueve solo A (1,5 a 9 USD) porque en H000 hay 65 ganancias de 3,07 USD por cada pérdida máxima de 200,8: el puntaje casi no cambia (de -0,81 a -0,83, y -1,01 con A 9), a diferencia de TSLA, así que A no es la palanca de ETHUSD. ETHUSD sigue con H002. Los resultados anteriores quedaron en `resources/x5/v5_respaldo_corte_btcusd/` (fuera de git), con sus hipótesis, fichas y los datos del panel de antes.

**Riesgo abierto:** ANT con 32 días de aprendizaje y 4 de reserva es poco para validar. Falta definir su horario (no es el de Nueva York) y decidir si entra ahora o cuando tenga más datos (`[X5V5-F3]`).


## 2026-12-22 — X5V5-F3: GOOGL, NVDA, AMZN y MSFT entran al loop

**Contexto:** `[X5V5-F3]` suma las otras acciones. Cada una se dio de alta con `alta` (ficha propuesta, `H000.py` con la receta de la demo y memoria) y corrió su H000 con su propio corte (aprende desde el 2022-01-03 hasta el 2026-06-23 y reserva desde el 2026-06-24).

**Decisión (Claude, técnico):**
- **Spread de compra de las fichas:** mediana de Ask − Bid de los ticks dentro de la sesión regular, del 2026-06-01 al 2026-12-22: GOOGL 0,22, NVDA 0,11, AMZN 0,11 y MSFT 0,22 USD. En TSLA la misma medida da 0,08 y la demo dio 0,07. Escalar desde BTCUSD daba 0,90 a 2,35 USD (en TSLA 3,25).
- **Guardia de niveles** (`_faltan_por_tick`, `X5V5_hipotesis.py`): si el rango visto no tiene `n` precios distintos con tick de 0,01 y la hipótesis entregó todos los que hay, la guardia lo acepta. Antes NVDA (28 precios) y AMZN (98) cortaban en su primera actualización, el 2022-01-03, cuando solo había pre-market. Se arregla en la guardia y no en cada hipótesis porque cualquier hipótesis de una acción habría fallado igual. Prueba en `tests/test_x5v5_hipotesis.py`.

**Qué se descartó:** esperar en `politica` a que el rango tenga `n` precios (obligaba a repetirlo en cada hipótesis, y H000 de NVDA y AMZN ya estaban selladas); subir el rango declarado de `n` (dejaba pasar cualquier cantidad menor).

**Salto en la apertura (medido con H000, solo aprendizaje, `X5/verificaciones_v5/F3/F3_salto_apertura.py`):** compras llenadas con el soporte en o sobre la apertura de la vela: GOOGL 28,7 % (70 días), NVDA 14,3 % (49), AMZN 17,4 % (39), MSFT 18,6 % (50). Sobre la apertura el simulador paga en promedio 0,48, 0,45, 0,53 y 1,57 USD más que el bróker, 99, 55, 55 y 226 USD en todo el aprendizaje (1 acción por OA) frente a ganancias de 2.370, 2.336, 1.555 y -653 USD. El simulador es conservador: en las cuatro resta ganancia, y en MSFT es una tercera parte del resultado. No se corrige por ahora (el orden entre hipótesis casi no cambia si todas ven el mismo salto); se revisa si una mejora de una hipótesis es del orden de estos montos. La vela que contiene la apertura mezcla pre-market y sesión, así que la apertura medida es la de esa vela.

**Hecho:** las actualizaciones de niveles caen 100 % dentro de la sesión en las cuatro (1.120 a 1.121 días de mercado, una por día).

**Riesgo abierto:** las fichas son propuestas hasta que Mauricio las revise (`a_minimo` sin medir contra ticks, pesos del criterio de BTCUSD, rangos de `A` y pérdida máxima escalados). `nivel_riesgo` es 10 (tope 0,85) porque la demo usa `NIVEL_RIESGO` en estas cuatro; TSLA y ETHUSD están en 0 por `[X5V4-F4]` (casi quema 22 a 27 % con 0,85). La peor caída de MSFT con H000 es 63,9 % sin recuperar. El sello de validación de BTCUSD cubre `X5V5_hipotesis.py`, que cambió. Faltan H001 en adelante de cada acción y la decisión sobre ANT.

## 2026-12-22 — X5V5-F3: ANT entra al loop con 32 días de aprendizaje

**Contexto:** ANT es Anthropic. Debutó en Nasdaq el 2026-11-19, pero el bróker tiene velas desde el 2026-11-17 15:00 UTC, dos días antes (precio entre 96 y 100, contra un precio de salida de 83 USD). Con la regla del 90 % (`periodo` de `X5V5_activos.py`) aprende del 2026-11-17 al 2026-12-18 (403 velas) y reserva del 2026-12-19 al 2026-12-22 (36 velas). El 19 y el 20 son fin de semana: la reserva trae el lunes 21 completo y el 22 hasta las 14:00 UTC (9:00 en Nueva York, aún pre-market). El aprendizaje son 22 días con sesión (20 desde el debut): hay 23 fechas UTC con vela, pero el 2026-11-26 (Thanksgiving) solo trae la de las 00:00 UTC. Los 32 días son de calendario. Estas cifras son al 2026-12-22: el corte es la última vela, así que la reserva crece con las velas nuevas, pero hoy no valida nada.

**Decisión (Mauricio, 2026-12-22):** entra ahora, con lo que hay, sin esperar más datos. Lo pidió para cerrar `[X5V5-F3]` de una vez.

**Decisión (Claude, técnico):**
- **Horario:** el de las otras acciones, sesión regular de Nueva York (9:30 a 16:00) con las velas H1 en UTC (`alta` lo propone solo porque ANT no tiene velas en fin de semana). Antes del 2026-12-07 ANT traía velas de 9:00 a 23:00 UTC (pre-market y post-market) y TSLA solo de 11:00 a 20:00; desde esa fecha las dos tienen las mismas horas, casi 24 horas de lunes a viernes. No es un horario distinto: lo que se dijo en el TO DO ("el horario de Nueva York no le sirve") no se sostiene. Las 21 actualizaciones de niveles de H000 y de H001 caen dentro de la sesión.
- **Spread de compra:** 0,04 USD, mediana de Ask − Bid de los ticks dentro de la sesión regular del 2026-11-17 al 2026-12-22 (2,58 millones de ticks, 0,04 casi todos los días). Escalar desde BTCUSD daba 2,24 USD, 56 veces más; se corrigió la ficha.
- **Los dos días antes del debut se dejan en el aprendizaje.** Son 2 de 32 días, sin compras (la primera compra es del 2026-11-19), y la regla del corte no mira el origen de las velas. Se descartó empezar el aprendizaje el 2026-11-19: movía el corte fijado por `alta` a mano y deja solo 30 días.

**Resultados (solo aprendizaje):** H000 3.680 USD, peor caída 11,9 % (13 OA abiertas con un flotante de -378 USD el 2026-11-25, recuperada en 11 días), 194 cierres, todos por trailing stop y ninguno por pérdida máxima. H001 (A en 1,5, 2, 3, 4,5, 6 y 9): gana A en 1,5 con 3.696 USD y 11,7 %; el puntaje va de 0,549 (A 9) a 0,626 (A 1,5), una diferencia pequeña para un solo camino de precios (precio de 98 a 155, +58 %). No se probó la pérdida máxima. El corte de 95 a 250 USD no se alcanza (con 1 acción por OA y el precio entre 77 y 155, ninguna OA llega a perder 95 USD, el piso de la ficha), pero la pérdida máxima también entra en `cupo_oa` (`reglas_ordenes.py:91`) y el simulador cancela todas las OE vigentes y no coloca ninguna cuando ya hay `cupo` OA o más (`reglas_ordenes.py:39-40`, llamada desde `X4_v4_recolector.py:151-155`). Ese cupo es blando: depende del valor de la cuenta y no cierra las OA ya abiertas (en H000, `n_oa` superó el cupo de ese momento en 171 de 403 velas y llegó a 16). En ANT la pérdida máxima actúa solo por ese canal y H001 no la movió, así que no se sabe cuánto pesa. En TSLA el corte y el cupo actúan juntos (el precio ronda los 300), por eso su H001 no los separa. Corregido en `[X5V5-F8]`: este párrafo decía que la pérdida máxima no actúa.

**Salto en la apertura** (`F3_salto_apertura.py`): 40,7 % de las 194 compras caen en un salto (79, en 7 días; 35 compras el día del debut); el simulador paga 1,27 USD más por acción que el bróker, 100 USD en todo el aprendizaje, contra 680 USD de ganancia. Es más que en las otras acciones (14 a 29 %), pero sigue siendo conservador. No se corrige.

**Riesgo abierto:** (1) 32 días y un solo régimen (un valle de 77 y una suba): es poco para separar una hipótesis buena de una afortunada y la reserva son 4 días de calendario (36 velas, una sola sesión completa). (2) La ficha sigue como propuesta: `a_minimo` 1,5 sin medir contra ticks (hay ticks de ANT, pero `X5V5_ticks.py` aún no pasa `fuera_de_sesion` ni `aperturas` al motor y no mide una acción por sesión: es `[X5V5-F6]`, opcional; el piso efectivo de A es 1,5, `X5V5_hipotesis.py:158`, y no se puede probar uno menor), pesos del criterio de BTCUSD y rangos escalados (pérdida máxima 95 a 250). (3) `market_status.py` no tiene a ANT en `ACCIONES_USA` y `config.py` ya lo trae en `VALORES`: si X1 lo opera en Windows, trata a ANT como un activo sin sesión. No afecta al loop (solo simula); sí a la demo.

## 2026-12-22 — X5V5-G1: el panel se arma con un candado y sin pisar a los otros activos

El loop corre una sesión por activo y cada cierre (`X5V5_iteracion.py`) arma el panel de todos. Con dos activos a la vez, dos `armar` podían leer lo mismo, escribir el mismo temporal (`.meta.json.tmp`) y perder el cambio del otro. Con el test del hilo doble sin el arreglo salió `FileNotFoundError` al reemplazar el temporal.

- **Un `flock` por carpeta de salida** (`resources/x5/v5/panel/.panel.lock`), alrededor de todo `armar`: leer lo previo y escribir van juntos. Se suelta solo si el proceso muere. Se descartó un lock por archivo: lo que había que proteger es leer-y-escribir los tres archivos como un conjunto.
- **Temporal propio de cada escritura** (`tempfile.mkstemp` en la misma carpeta, se borra si el reemplazo falla). Solo `X5V5_panel.py` y `X5V5_panel_reservado.py` escriben ahí.
- **`armar(lista=[...])` y `--activo X` rearman solo lo pedido.** Los activos con corridas que `lista` no nombra quedan como estaban en el panel (meta, hipótesis, curvas y colores). Se descartó rechazar el flag: sirve para rearmar un activo y no tiene por qué borrar a los otros. Un activo con corridas que nunca estuvo en el panel y no se pide no entra.
- **Lo que queda sin candado:** `marcar_publicado` (lo llama solo la sesión que publica) y `armar_reservado`/`armar_validacion` (los corre otra sesión, solo cuando Mauricio lo pide).

## 2026-12-22 — X5V5-G1: cómo se junta la evidencia de la prueba de extremo a extremo

Lo que la prueba pide (dos loops a la vez un día, un reinicio, un reporte sin leer, el panel al día) se ve en el disco salvo dos cosas, que se declaran en la lista final en vez de medirse: que no hubo intervención y que el reporte quedó sin leer.

- **Un script de solo lectura** (`scripts/X5V5_g1_evidencia.py`) con tres órdenes: `inicio` y `corte` guardan una foto (memoria, huella de cada corrida, marcas de lo que el loop no debe tocar) y `informe` compara. No llama a `reanudar` porque esa función escribe la memoria. Se descartó juntar la evidencia a mano al final: el reinicio necesita la foto de antes, que después no se puede reconstruir.
- **"A la vez" se mide por actividad, no por cómputo.** Cada corrida dura de segundos a minutos y el resto de la iteración es formular, así que dos corridas casi nunca se solapan aunque los dos loops estén activos. Se pide que las ventanas de actividad de los dos activos coincidan el 80 % del tiempo de la prueba; el solape del cálculo se informa pero no decide.
- **El reinicio se prueba con la foto del corte**: lo analizado no cambia, el historial de mejores conserva lo que había, la mejor no pierde puntaje, lo que estaba abierto (o escrito y sin anotar) se cierra y el loop sigue cerrando iteraciones después.
- **Los avisos sin leer se ven en el `git log`**: el loop solo hace commit cuando hay un aviso, así que cada commit es un aviso y se cuenta cuántas iteraciones cerró cada activo después del primero.
- **PA1 a PA4 también se respaldan con `pytest`** (`--pruebas`) y PA2 con `--repetir`, que rehace una corrida sin variantes en una carpeta temporal; si los datos cambiaron desde que corrió, queda `no probado`. PA5 sigue en `[X5V5-E2]`: lo que sale aquí (lo anterior no cambia, los loops siguen tras un aviso) es evidencia para ella, no la cierra.

## 2026-12-22 — X5V5-G1: el día completo corre sin `N` y los cortes del plan son el reinicio

El ensayo mostró que una iteración dura unos 3 minutos y gasta entre 48.000 y 60.000 tokens, así que dos loops sin `N` agotan el tope del plan mucho antes de las 24 horas.

- **Se eligió** correr el día sin `N` y tomar los cortes del plan como el reinicio de la prueba (Mauricio, 2026-12-22). Si en unas 12 horas no hubo ninguno, se corta una sesión a mano con `pkill`. Se descartó una jornada corta con `N`: prueba lo mismo pero deja `no probado` lo de "durante un día", que es lo que muestra cómo crecen el disco, la memoria y el panel.
- **`corte` se saca después de cortar y antes de relanzar**, no antes de cortar (el tope del plan no avisa). Dice cuál sesión se cortó (`--cortado`) y deja un archivo por corte (`corte_1.json`, `corte_2.json`, ...). El informe revisa que la memoria y las mejores de los dos activos no cambien tras cada corte, y que el activo cortado cierre lo que tenía abierto y alguna iteración más.
- **Relanzar cuenta como parte de la prueba**, no como intervención; queda declarado en la lista final.

## 2026-12-22 — X5V5-G2: un cambio de criterio o de pesos no es una "mejor nueva"

En el ensayo de G1a, tras pasar a v3, el aviso de H020 de BTCUSD dijo "H015 es la nueva mejor" siendo H015 la mejor desde el cambio. El TO DO sospechaba que la regla miraba el puntaje; no era eso: `_aviso_mejor` compara el id de la hipótesis con la última avisada, y con v2 la mejor era H019 y con v3 H015, así que la primera iteración después del cambio avisó un cambio que hizo `recalcular`, no una hipótesis.

- **Se avisa `mejor` o `salto` solo si la nueva mejor es una hipótesis analizada desde la última vez que corrió el resumen.** `resumen_estado.json` guarda `vistas` (las hipótesis analizadas hasta entonces); si la mejor ya estaba entre ellas, el cambio vino de un criterio o de unos pesos nuevos y no se avisa.
- **La mejor igual queda anotada en el estado** (antes solo se anotaba al avisar), para que la siguiente comparación parta de la mejor de hoy.
- **Se descartó guardar la versión del criterio en el estado y rebasar al cambiar:** no cubre un cambio de pesos de la ficha, que también mueve la mejor sin hipótesis nueva.
- **Estados de antes de `vistas`** valen con la regla vieja una sola vez (avisan si cambió la mejor) y quedan con `vistas` desde la primera corrida.
- Pruebas: `tests/test_x5v5_resumen.py` (cambio de criterio, cambio de pesos, mejor de verdad después del cambio y mejor nueva que llega junto con el cambio).

## 2026-12-22 — X5V5-F4: las siete fichas quedan revisadas, con pesos y `a_minimo` provisorios

Mauricio revisó la tabla de `docs/plans/x5v5_f4_fichas.md` y aceptó las recomendaciones ("siempre sigue tu recomendación"). Las siete fichas pasaron a `propuesta: false`.

- **ETHUSD, spread de compra 2,02 a 0,70 USD.** Los 13,2 millones de ticks desde el 2026-06-01 dan una mediana de Ask − Bid de 0,70, igual cada mes; el 2,02 era 4,48 de BTCUSD × 0,45, hecho cuando no había ticks. Solo entra en el costo de spread que se informa, no en el puntaje. `ticks_desde` pasa a 2026-06-01.
- **Pesos del criterio, opción B.** Se dejan los de BTCUSD hasta que cada activo junte cerca de 100 candidatas (BTCUSD tuvo 105); ahí se fijan los propios como versión nueva del criterio. Se descartó fijarlos ya con 6 a 22 corridas de una o dos hipótesis: los promedios dependen de lo que el loop alcanzó a probar y habría que moverlos otra vez. Mientras tanto las hipótesis de un mismo activo se comparan bien, porque todas usan los mismos pesos.
- **Rangos ampliados donde la mejor caía en el borde:** NVDA, tope de `A` de 4 a 6; MSFT, tope de pérdida máxima de 270 a 350. Ampliar un rango no invalida lo ya corrido.
- **Nivel de riesgo igual al de la demo** (0 en ETHUSD y TSLA, 10 en el resto), para que la línea base del loop siga siendo la demo. Con nivel 0 ETHUSD y TSLA igual caen 59 a 79 %, así que el tope de OA no es lo que explica esas caídas. La caída de 63,9 % de H000 en MSFT sale de tener 20 OA abiertas en un tramo en que el precio baja 34,6 %, con la pérdida máxima sin cortar (`X5/verificaciones_v5/F5/F5_resultados.md`).
- **Sigue sin medir `a_minimo`** (`[X5V5-F6]`): los ticks de ETHUSD y las acciones cubren solo 23 días del aprendizaje y `X5V5_ticks.py` no sabe de sesión.

## 2026-12-22 — X5V5: ya no hay máximos ni mínimos fijos, y el nivel de riesgo también se elige

Al revisar `[X5V5-F4]`, Mauricio dijo que los rangos de la ficha no pueden ser topes: si la mejor hipótesis de un parámetro cae justo en el mínimo o el máximo que se probó, hay que desafiarlo y buscar un borde nuevo. Lo mismo vale para el nivel de riesgo: lo que cada hipótesis tiene que intentar superar es la función Tri-Objetivo (el criterio v3: valor final, peor caída y error estándar entre semillas), en cada activo y como sea.

Esto no era un detalle: en BTCUSD la mejor corrida de H020 por puntaje quedó pegada a tres bordes a la vez (40 niveles, factor_B 0,2 y pérdida máxima 400), y NVDA y MSFT en el tope de `A` y de la pérdida máxima.

- **`X5V5_hipotesis.py`**: `limites_de` ya no lee los rangos de la ficha ni de `X5_sampleo_config`; devuelve solo pisos de validez: `N` desde 2, `A` desde `a_minimo`, `factor_B` desde 0,01, `PERDIDA_MAX` desde 1 USD y `Δ` desde una hora, todos sin máximo. El `nivel_riesgo` es un entero de 0 a 100 que elige la hipótesis (antes tenía que ser el de la ficha). Se descartó dejar un tope enorme "por si acaso": no protege de nada que el criterio no vea.
- **`a_minimo` se mantiene** porque no es un límite de búsqueda sino hasta dónde se le cree al motor (medido contra ticks en BTCUSD; en los demás sigue sin medir, `[X5V5-F6]`). Si la mejor queda pegada a él, se anota y no se baja.
- **Skill del loop**: la meta es superar el puntaje de la mejor vigente; si el ganador de un parámetro es un borde de lo probado, la hipótesis siguiente de esa familia pasa el borde (1,5 a 2 veces, o la mitad si es el mínimo); el nivel de riesgo es una familia más. El techo de 14 sigue siendo de la plata real: si la mejor lo pasa, el análisis lo dice.
- **Los rangos de las fichas** (`rangos`) quedan como dónde mirar primero. Las ampliaciones de NVDA y MSFT de `[X5V5-F4]` siguen escritas pero ya no limitan.
- Las hipótesis ya corridas siguen siendo válidas (sus rangos declarados caen sobre los pisos). El sello de BTCUSD de H015 ya estaba roto por otros cambios (`[X5V5-F7]`); `X5V5_hipotesis.py` ya figuraba entre los scripts cambiados.
- Pruebas: `tests/test_x5v5_hipotesis.py` (pisos, sin máximos, nivel de riesgo libre de 0 a 100) y `tests/test_x5v5_activos.py`.

**Ticks y métodos por defecto (misma conversación).** Mauricio puede traer los ticks o no, y el loop no puede depender de ellos. Sin ticks el motor ya baja de hora a minuto y de minuto a vela con la regla por defecto: si la vela sube (apertura menor que cierre) el camino es apertura, mínimo, máximo, cierre; si baja, apertura, máximo, mínimo, cierre (`X4_v4_recolector._paso`, `tests/test_x4_v4_recolector.py`). Los ticks solo sirven como control (`X5V5_ticks.py`) y `[X5V5-F6]` pasa a ser opcional.

**`a_minimo` se queda como pared, con un piso absoluto de 0,5 USD (Mauricio, 2026-12-22).** Se había propuesto dejarlo duro solo en BTCUSD (medido contra ticks) y en los demás activos solo avisar. Mauricio lo prefiere rígido: en la práctica MT5 ha dejado de funcionar por exceso de solicitudes, y un `A` chico las multiplica (más subidas de stop y más reemplazos de niveles). `limites_de` usa `max(a_minimo de la ficha, 0,5)`. Con los valores de hoy no cambia ningún piso (el más bajo es NVDA con 0,6); el 0,5 solo impide que una medición futura con ticks lo baje de ahí. Abierto: `factor_B` desde 0,01 permite una distancia de trailing `B = factor_B · A` de 0,005 USD, que genera el mismo problema de solicitudes; falta el número real de dónde se cae MT5.

**Lo de `B` y MT5 (2026-12-22).** Mauricio no recuerda con qué valor se cayó MT5. En el zip de la demo del 2026-12-17 hay 3.852 avisos de "MT5 sin responder" y rechazos con el código 10031 (sin conexión con el servidor de operaciones) en 4 de los 9 logs de consola, pero ninguno de "demasiadas solicitudes" (10024) ni un conteo de solicitudes por minuto: se ve el síntoma, no la causa, así que no hay un número que fijar. Se descartó poner un piso duro en `factor_B` o en `B` sin ese dato: queda como criterio en el skill del loop (`B = factor_B · A` no baje de unos 0,25 USD, la distancia que da la receta de la demo con el piso de `A` de 0,5) y, si vuelve a ocurrir, se mira en los logs de X1.


## 2026-12-22 — X5V5-F8: revisión del alta de ANT

Revisión de la ficha, H000, H001 y la sección de ANT de este archivo con `/egm lite` (crítica, checklist, revisión de la especificación por un lector sin contexto con 12 hallazgos, todos aceptados). Se corrigieron tres datos del registro de `[X5V5-F3]` (la pérdida máxima "no actúa", la reserva de "4 días", las sesiones del aprendizaje) y quedó escrito lo siguiente.

- **Lo que se revisó y calza.** Inicio y reserva de la ficha (regla del 10 % sobre 36 días de calendario), A 3, B 1,5, pérdida máxima 200 y nivel de riesgo 10 (`config.py`), y las cifras de H000 recalculadas desde lo guardado: 3.680,12 USD, 194 cierres todos por trailing stop, ganancia media de 3,51 USD, peor caída de 11,88 %, precio entre 77,25 y 155,10.
- **Lo que no se revisó y es de BTCUSD.** `umbral_aviso_usd` 300, `tol_confiabilidad` 0,1 y `resumen_cada` 5 son iguales en las siete fichas (`X5V5_activos.py:392` y `:397`). Toda hipótesis analizada que pasa a ser la mejor avisa como `mejor` (`X5V5_resumen.py:146-162`), así que H001 sí habría avisado; el umbral solo la sube a `salto`, y en ANT un `salto` pide 300 USD, el 44 % de los 680 USD que gana todo H000. Escalarlo es una decisión aparte, no se tomó.
- **H001 no distingue una mejor.** A 1,5 da 3.696 USD y 11,68 %; A 3, la receta de la demo, da 3.680 USD y 11,88 %: 16 USD y 0,2 puntos. La diferencia de puntaje es 0,0065 (0,0035 por el valor final y 0,0030 por la caída). A 2 da 0,609, menos que A 1,5 y que A 3, así que entre 1,5 y 3 no hay orden (de A 3 a A 9 el puntaje sí baja parejo: 0,619, 0,579, 0,558 y 0,549). La regla de "mejora" de H001 no tiene umbral, no hay semillas (`confiabilidad` en `null`) y es un solo camino de precios. El ganador además está en el piso de A.
- **El nivel de riesgo 10 es el valor por defecto** de `config.py`, calibrado en BTCUSD; ETHUSD y TSLA se bajaron a 0 por su casi quema. Es de dónde sale el número, no evidencia de que sirva en ANT.
- **Pesos del criterio.** Son los de BTCUSD. Con caídas de ~12 %, un punto de caída vale 0,015 de puntaje y 100 USD de ganancia valen 0,022.
- **Salto en la apertura.** Se midió solo en las compras de H000 (A 3). No se midió en las ventas por trailing stop con un gap hacia abajo ni para A 1,5, así que "conservador" vale solo para las compras.
- **Qué falta para confiar en una mejor con 32 días:** probar la pérdida máxima (actúa por el cupo blando, ver más arriba), un umbral de mejora, más reserva y, opcional, medir `a_minimo` con ticks (`[X5V5-F6]`). El ruido solo se puede medir con niveles al azar y semillas. Mientras tanto la mejor de ANT es provisoria y no se valida.
- **Dos cosas que no calzaban a primera vista.** El rango mediano de 3,3 USD por vela H1 en sesión que dice el `mecanismo` de `H001.py` sale con las velas de 14 a 20 UTC (3,26); con las de 15 a 20 da 2,84. Las 21 actualizaciones de niveles son los 22 días con sesión menos el primero, que no tiene historia: el 2026-11-26 (Thanksgiving) solo trae una vela de las 00:00 UTC y el 27 no trae ninguna en `Data/ANT.parquet`; la causa de que falte el 27 no está establecida.
- **Regla nueva (Mauricio, 2026-12-22).** Si una hipótesis tuvo un supuesto falso en cómo se formuló o se midió, su resultado no es concluyente: se retira del panel y las hipótesis siguientes se formulan solo desde las válidas, mirando todo su mapa; si la mejor venía de una rama de una retirada, se reformula. Hoy no hay forma de retirarla (`reanudar` copia el disco a la memoria, así que borrar la carpeta no basta): es `[X5V5-F10b]`. Hoy ninguna hipótesis de ANT se retira: H001 midió bien el efecto de A con la pérdida máxima fija.

## 2026-12-22 — Validación en el tramo final: unificarla con el backtest (decisión pendiente, `[X5V5-G4]`)

Mauricio planteó durante `[X5V5-G1b]` que la validación debería hacerse cuando se corre el backtest y que no ve mucha diferencia entre el periodo de aprendizaje y el de validación. Se conversó y quedó elegida la opción 1, **sin cambiar nada hasta cerrar `[X5V5-G1]`**: G1b comprueba que el tramo reservado quedó sin tocar y cambiar scripts a mitad de la prueba la invalida.

- **Qué se vio.** La política ya corre sin ver el futuro en todo el periodo, así que cada hora del aprendizaje ya es fuera de muestra para ella. Lo que el aprendizaje sí contamina es la elección de la hipótesis (hoy 25 en BTCUSD, escogidas por su puntaje). Eso es lo único que cubre el tramo final. Además es un tramo chico y de un solo régimen: en BTCUSD cayó la cuenta de todas y H015 quedó validada perdiendo menos (17,7 % contra 46,1 % de H_0), no ganando.
- **Opción elegida (1, unificar).** Cada backtest corre todo el periodo y deja calculados el aprendizaje y el tramo final lado a lado. El loop sigue formulando solo con el aprendizaje, ciego al final. Mauricio ve la brecha de cada hipótesis y no la de una sola, y se mide si el criterio v3 se infla. Desaparece el ritual de sello y de "una sola vez" (`[X5V5-F7]` deja de hacer falta).
- **Lo que se pierde.** La garantía de un tramo virgen: si Mauricio o la sesión lo miran y de ahí sale qué se formula, el tramo se contamina.
- **Descartada por ahora (opción 2, mantener).** Abrir el tramo una vez por candidata, fuera del loop (`X5V5_validar.py`, `[X5V5-D6]`): es lo más estricto y ya está construido, pero da un solo punto de comparación, es manual y cada candidata nueva (hoy H023 en BTCUSD) pide re-sellar.
- **Por revisar antes de diseñar.** No se sabe si hoy `X5V5_correr.py` ya calcula el tramo final al correr (el `CLAUDE.md` dice que lo guarda en `reservado/`). Se mira el código, sin abrir los datos, al partir `[X5V5-G4]`. Toca scripts `X5V5_*`: no lo hace el loop.

## 2026-12-23 — X5V5-G1b: el día de la prueba se cierra a las 10 h 16 min

Mauricio dio por cerrado el día de la prueba a las 09:41, a 10 h 16 min de la partida (23:25 del 2026-12-22), en vez de las 24 horas planeadas. Los dos agentes se detuvieron a pedido suyo ("detente") y el watcher de anuncios también. El detalle de lo que pasó está en `done.md` (`[X5V5-G1b]`).

- **Qué cuenta y qué no.** Con 10 horas no se cumple la fila de "dura 24 horas" de G1: va en el informe como no cumplida, con esta razón. Sí cuentan las hipótesis corridas (BTCUSD H022 a H060, ETHUSD H004 a H038), el corte técnico de ETHUSD en H018 con su relanzamiento (`corte_1.json`), el panel y los demás conflictos y errores. El tope del plan no cortó ninguna sesión, así que el reinicio por tope no se vio.
- **Autorización de Mauricio durante el día.** Si un loop se para por un error técnico de una hipótesis, la sesión principal diagnostica, corrige el `H*.py` y relanza sin preguntar (guardado en memoria). No cubre scripts `X5V5_*`, `config.py`, X0, X1, `reservado/` ni la validación.
- **Lo que mejoró y lo que no.** Es el puntaje de aprendizaje (criterio v3): BTCUSD de 0,244 (H015) a 3,017 (H055), con valor final de 6.858 a 19.850 USD y peor caída de 55 % a 79 %; ETHUSD operando de -0,760 (H003) a 1,511 (H037), 1.089 a 8.766 USD y caída de 66 % a 17 %. Son números del aprendizaje, sin validar en el tramo reservado, y escogidos entre muchas hipótesis, que es justo el sesgo del que habla `[X5V5-G4]`. En BTCUSD la caída empeoró aunque el puntaje subió.
- **Dos cosas para el loop.** La mejor de ETHUSD durante gran parte del día (H006) era un artefacto que no compra: es el caso de `[X5V5-F10b]` (hipótesis mal formulada). Y los errores técnicos del día salieron todos de la primera hora de datos, con rango angosto: vale la pena que `X5V5_hipotesis.py revisar` pruebe la política con un estado de esa hora, y eso toca scripts `X5V5_*`, así que queda como propuesta para después de G1, no hecho.

## 2026-12-23 — X5V5-G1: el informe del día y la fila del panel

Se corrió `X5V5_g1_evidencia.py informe --pruebas --repetir ETHUSD H000` con `--horas` y `--minimo` por defecto: 14 cumplidas, 3 falladas (24 horas, hipótesis nuevas sin errores y nada a medias). La lista con su evidencia quedó en `docs/plans/x5v5_g1_prueba.md`.

- **Comprobación corregida.** La fila "el panel está al día" comparaba `meta.generado` con la hora del último análisis. `X5V5_panel.py` (línea 367) conserva `generado` cuando el contenido de `meta.json` no cambia, y después de H058 de BTCUSD la mejor no cambió, así que la fila fallaba con el panel completo (traía H059, H060 y H038, y todo estaba publicado). Se sacó esa comparación y quedan las tres que ya había (mismas hipótesis que el disco, misma mejor que la memoria, todo publicado). Se descartó cambiar `X5V5_panel.py` para que mueva `generado`: es un script del loop y la hora sin cambio es a propósito, para no republicar sin necesidad.
- **No se maquilló la duración ni las corridas abiertas.** Quedan como `falla` con su razón. Las dos corridas abiertas (BTCUSD H061 y ETHUSD H039) se dejan como están: se retoman al relanzar los loops.
- **Atraso de actualizaciones de 14.767 h (PA3).** Viene de H035 a H037 de BTCUSD, que no regeneran por tiempo si el precio bajó más de 5 %. No es el reloj, pero la fila no separa atraso por regla de atraso por falla.

## 2026-12-23 — X5V5-G4: la brecha entre aprendizaje y tramo final (opción A, confirmada por Mauricio)

Se cerró lo que quedaba por revisar de la decisión del 2026-12-22. El código ya corría todo el periodo y guardaba el tramo final de cada hipótesis en `reservado/`, de una sola semilla; no hacía falta calcular de nuevo, solo guardar por semilla y medir.

- **Qué se hizo.** `X5V5_correr.py` guarda, por cada corrida con variantes, el valor al partir el tramo final, el valor final y la peor caída ahí en `reservado/corridas_reservado.parquet` (una fila por semilla; `X5V5_metricas.tramo_final`, la misma cuenta `venia` de `X5V5_validar.py`). `X5V5_brecha.py` lee solo `reservado/` y deja `resources/x5/v5/{ACTIVO}/brecha/brecha.json`: por hipótesis, puntaje del aprendizaje, puntaje del tramo final con el mismo criterio y pesos, la brecha, y un resumen (Spearman entre los dos puntajes y el puesto de la mejor del aprendizaje en el final). La corren otra sesión y solo cuando Mauricio lo pide.
- **Opción descartada (B).** Poner la brecha en la memoria, el panel de aprendizaje y `resumen.md`: el formulador vería qué hipótesis generalizan y el tramo final se contamina. Por eso el tramo final por semilla va dentro de `reservado/` y no a `corridas.parquet`, que lee el análisis y todo lo que ve el loop; la skill del loop tiene prohibido correr `X5V5_brecha.py` y leer `brecha/`.
- **Lo que se pierde.** El tramo virgen de cada candidata: quien mire la brecha y formule desde ahí lo contamina. La brecha sirve para medir cuánto se infla el criterio v3 (que escoge entre muchas hipótesis), no para elegir qué probar. Es un tramo corto y de un solo régimen: con pocas hipótesis el orden no se mide (el resumen pide 3).
- **Escalas.** El puntaje del aprendizaje parte de 3.000 USD y dura años; el del final parte del valor que la cuenta ya tenía en el corte. La brecha sola dice poco; lo que informa es si el orden se sostiene.
- **Qué queda de `X5V5_validar.py`.** Sigue como apertura estricta opcional y es el único que calcula la cuenta nueva de 3.000 USD desde el corte. `[X5V5-F7]` (sellar la mejor vigente) se retira, como decía su texto. El "abrir una sola vez por candidata" ya no es la única forma de mirar el tramo final, pero quien quiera la garantía estricta tiene el ritual intacto.
- **Corridas anteriores.** No traen `corridas_reservado.parquet`: la brecha las calcula con su sola corrida guardada (`fuente` = `guardada`, sin `F3`). Las nuevas con semillas usan todas las de la combinación ganadora.
- **Pendiente.** Revisión egm (`draft`) del diseño: la invoca Mauricio.

## 2026-12-23 — X5V5-F11: horarios de mercado por activo, foto en cada ciclo de X0 (opción A, confirmada por Mauricio)

Mauricio pidió entender los horarios de cada activo que se agregue, apoyándose en `market_status.py` dentro de X0 y guardando JSONs, porque eso corre en Windows. Cerrando F9 apareció la duda: ANT estaba fuera de `ACCIONES_USA`, y la línea base de velas muestra que GOOGL y ANT no tienen el horario de TSLA.

- **Qué se hizo.** `scripts/horarios_mercado.py`: `registrar(valor)` agrega una línea a `resources/x0/horarios/{VALOR}.jsonl` y X0 la llama en cada ciclo (60 min), bajo `mt5_lock`, con su propio `try` (si falla, X0 sigue). `base` saca de las velas H1 de `Data/` la fracción de días con vela por día de la semana y hora de Nueva York, los días de semana sin velas y los de menos horas. Ruta en `config.py` (`CARPETA_HORARIOS`).
- **Opción descartada (B).** Un hilo que mire cada minuto y guarde solo las transiciones: da la hora exacta pero agrega un hilo con MT5 a X0 sin haber visto antes qué sirve registrar. Si la foto por hora se queda corta, se afina con las velas M1 antes de pensar en el hilo.
- **El import de `market_status` es perezoso** (dentro de `registrar`): trae `X1_trading` y `MetaTrader5`, y X0 reimporta su módulo en cada proceso worker. `X1_trading` no tiene efectos al cargarse (solo el guard `__main__`).
- **Lo que no se hizo.** No se cambió `market_status.py`: primero se mira qué observa Windows. Que haya vela no prueba que se pueda operar (`trade_mode` y la edad del último tick lo dicen).

## 2026-12-23 — Conflicto de versión del panel (G3) y retiro de hipótesis repetidas (F12)

**G3.** Se provocó el conflicto con una `base_version` vieja contra el panel privado: `publish_files` responde 409 sin publicar nada y entrega la versión viva en `live`. El procedimiento queda: rearmar `datos/` con `X5V5_panel.py` y reintentar una vez con `base_version` = `live`, sin `get_artifact`. Rearmar antes del reintento evita publicar una copia de `datos/` más vieja que la del disco.

**F12 (planificado, no hecho).** Mauricio pidió que, cuando dos hipótesis tengan puntos uno encima del otro en el panel, se retire una, en el ciclo y en las que existen hoy. Decisiones: (1) queda la de mayor puntaje y, si empatan, la primera; H000 y la mejor no se retiran. Se descartó "dejar siempre la última" porque la repetida no aporta una idea nueva. (2) Se retira marcando, sin borrar la carpeta, con el mecanismo de `[X5V5-F10b]`; por eso F12 depende de F10b. (3) Criterio de partida en el plano valor final y peor caída (1 % y 0,5 puntos), a afinar mirando el panel; con él, 26 de 118 hipótesis (20 si se exigen valores exactamente iguales).

## 2026-12-23 — X5V5-R1: se acaba el tramo reservado, backtesting de principio a fin (Mauricio)

Mauricio decidió que el tramo reservado ya no aplica: no habrá periodo de validación y todas las hipótesis se miden con todas las velas, de la primera a la última. Sustituye la regla del 90 / 10 del 2026-12-17 y deja sin uso a D6 (`X5V5_validar.py`), G4 (`X5V5_brecha.py`) y `X5V5_panel_reservado.py`.

- **Qué se recalcula.** Los KPIs de las 118 hipótesis de hoy sobre el periodo completo. Las de una sola corrida salen del disco (curva del aprendizaje más `reservado/curva.parquet`, que es la misma cuenta). Las que corrieron variantes no guardaron la peor caída del periodo completo por semilla, así que se vuelven a correr, en la terminal de Mauricio.
- **Pesos del criterio v3.** Se recalculan con la misma regla (`w_i = 1 / promedio(F_i)`) sobre el periodo completo: es la regla vigente con datos nuevos, no un criterio nuevo.
- **F12 espera a R1.** Dos hipótesis que hoy se superponen en el plano pueden separarse con el periodo completo, así que el retiro de repetidas se mide después.
- **Lo que queda sin cubrir.** Sin un tramo apartado, contra el sobreajuste quedan el error estándar entre semillas (F3) y la confiabilidad del promedio.

## 2026-12-23 — X5V5-F10b: retirar una hipótesis mal formulada

Regla de Mauricio (2026-12-22): si una hipótesis tuvo un supuesto falso en cómo se formuló o se midió, su resultado no es concluyente y sale del mapa; las siguientes se formulan desde las vigentes.

- **Dónde vive la marca.** En la entrada de la hipótesis en `memoria.json` (`retirada`: razón, fecha, si era la mejor, lecciones marcadas). Se descartó guardarla en la carpeta de la corrida porque `--realinear` y las corridas de `[X5V5-R1]` la rehacen, y un archivo aparte por activo porque la memoria ya es lo que el loop recuerda y `reanudar` ya la respeta (solo copia lo que falta, no pisa lo anotado). Costo: si se pierde `memoria.json`, se pierden las retiradas junto con lo demás.
- **Un solo filtro.** `mt.corridas` deja fuera a las retiradas por defecto, así el panel, los gráficos, la brecha y la memoria no tienen que acordarse. Solo numerar hipótesis nuevas y la revisión de integridad piden verlas todas.
- **Lecciones.** Se marcan solas las que nombran solo a la retirada. Las que nombran a otra además se avisan y las decide Mauricio, porque marcar de más borraría algo válido.
- **Reformular.** Se sigue `compara_con` (la hipótesis base): una hipótesis formulada sobre una retirada hereda su supuesto falso. Si la mejor está en ese caso, el estado lo dice y el loop formula desde las vigentes. Con la memoria real de BTCUSD, retirar H055 marca a seis hipótesis, porque cada una se formuló sobre la anterior.
- **Quién retira.** Solo Mauricio (o F12 para las repetidas). El loop no retira nada por su cuenta.
- **Lo que no se hizo.** No se retiró ninguna hipótesis real. No hay tipo `repetida` todavía: lo suma F12.

## 2026-12-23 — X5V5-R1: pesos del criterio propios de cada activo, sobre el periodo completo

Mauricio aclaró que el promedio de cada `F` es de cada activo, independiente, y que si `w3` no aplica (sin semillas) simplemente no pesa: `w3 · F3 = w3 · 0 = 0`. Con eso se cierra el "opción B" del 2026-12-22 (las acciones con los pesos de BTCUSD hasta juntar unas 100 candidatas).

- **Regla.** `w_i = 1 / promedio(F_i)` con las combinaciones candidatas de cada activo en el periodo completo; `F3` se promedia solo sobre las que tienen más de una semilla (una corrida sola da `F3` = 0, `scripts/X5V5_metricas.py:94`). Los `F3` usan `w1` y `w2` ya fijados.
- **Valores.** BTCUSD (105 candidatas de H000 a H019): `F` 1,0544, 0,7210 y 0,0534, o sea `w` 0,948, 1,387 y 18,72 (con el 90 % eran 0,65, 1,50 y 20,2). ETHUSD (298 combinaciones de sus 39 hipótesis, `F3` sobre las 78 con semillas): 0,891, 4,333 y 30,47. Acciones, solo `w1` y `w2`: AMZN 0,494 y 2,296; ANT 0,835 y 5,511; GOOGL 0,639 y 1,901; MSFT 0,706 y 1,766; NVDA 0,605 y 2,720; TSLA 2,172 y 1,283.
- **`w3` de las acciones.** Queda sin calcular y `peso_error` en 1,0 (su valor por defecto): ninguna combinación tiene semillas, así que no cambia ningún puntaje. Se calcula en `[X5V5-R2]` cuando el loop les corra hipótesis con semillas.
- **Costo conocido.** Una hipótesis sin semillas no recibe castigo por ruido (`F3` = 0) y una con semillas sí; dentro de un activo eso favorece un poco a las primeras. Mauricio lo aceptó: es un método más determinístico. Ya pasaba con las primeras hipótesis de ETHUSD.
- **Descartado.** Seguir con los pesos de BTCUSD en las acciones (otra escala de caída: el `w2` de ETHUSD es 4,3 contra 1,4 en BTCUSD, así que las caídas de ETHUSD pesarían unas tres veces menos de lo que corresponde). Las acciones se fijan con pocas combinaciones (12 a 23): `w1` y `w2` se vuelven a fijar en `[X5V5-R2]` cuando haya más.
- **Efecto.** La corrida guardada cambia de combinación ganadora en 30 hipótesis con variantes (BTCUSD 21, ETHUSD 8, AMZN 1); la mejor de ETHUSD pasa de H037 a H035. No hay aviso falso: un cambio de pesos que mueve la mejor no avisa (`[X5V5-G2]`).

## 2026-12-24 — X5V5-F12 y F13: de las repetidas queda la de ID más reciente, y las 8 mejores se eligen después

Mauricio fijó el orden y el desempate: si dos o más hipótesis de un activo son iguales o extremadamente parecidas, se deja una sola, y recién después se eligen las 8 mejores entre las que quedan. Vale para las que existen y para las futuras.

- **Cuál queda.** La de ID más reciente (número más alto), "para así saber que se ejecutó". Sin mirar el puntaje.
- **Descartado.** La propuesta anterior de F12: quedaba la de mayor puntaje y, si empataban, la primera, con H000 y la mejor exentas. Con la regla nueva nadie está exento: si una hipótesis más nueva repite a H000 o a la mejor, se retira la vieja.
- **Por qué no rompe nada.** Retirar (`X5V5_memoria.py retirar`) no borra la carpeta, así que `--rehacer` y `tests/test_x5v5_h000.py` siguen funcionando; el borrado de tablas pesadas es de F13 y espera a que esto esté aplicado.

## 2026-12-24 — X5V5-F12: cómo se decide que dos hipótesis se repiten y cuál queda (código hecho, sin aplicar a las que existen)

Con el orden ya fijado (primero se retiran las repetidas y después se eligen las 8 mejores), faltaba cuándo dos hipótesis son la misma y cuál queda.

- **Cuál queda (Mauricio, 2026-12-24, cambia lo anterior del mismo día).** Si son parecidas, dentro de los umbrales, queda la de mejor puntaje. Si son idénticas, la de ID más reciente. Antes la regla era siempre la de ID más reciente, sin mirar el puntaje. En el código, el desempate es el puntaje redondeado a 6 decimales y, si empatan, el ID más alto (`_orden` en `scripts/X5V5_memoria.py`). Una hipótesis nueva que es parecida y peor que una anterior es la que se retira; su análisis queda anotado y la siguiente se formula igual.
- **Criterio de cercanía.** Valor final dentro de 1 %, peor caída dentro de 0,5 puntos y puntaje dentro de 0,02, y las dos quemadas o las dos no. Constantes `TOL_VALOR`, `TOL_CAIDA` y `TOL_PUNTAJE`.
- **Por qué el puntaje cuenta.** El ítem pedía revisar si el error estándar entre semillas (`F3`) debía contar. Con el criterio solo en el plano había pares en el mismo punto con 0,26, 0,33 y 0,42 de diferencia de puntaje (BTCUSD H014 y H015, H020 y H021; ETHUSD H024 y H028): no son la misma hipótesis para el criterio. Con los otros dos iguales, lo único que mueve el puntaje es `F3`, así que 0,02 de puntaje es una forma de pedir que `F3` también calce, en la escala de cada activo (los pesos de la ficha dejan cada término en torno a 1).
- **Cómo se agrupa.** De la de mejor puntaje a la peor, cada hipótesis se compara solo con las que quedan; si repite a una, se retira. Se descartó agrupar por cadenas de parecidos: A cerca de B y B cerca de C retiraría a C aunque C se vea distinta de A.
- **Quién retira.** `X5V5_iteracion.py`, al cerrar cada iteración y antes de cualquier otra cosa: retira lo que involucra a la hipótesis recién analizada (`retirar_repetidas(..., solo=id)`: ella misma si es parecida y peor que otra, o las que se le parecen y rinden menos). Las repetidas que ya existían entre otras no se tocan solas: las aplica Mauricio con `X5V5_memoria.py --activo A repetidas` tras ver la lista de `--simular`.
- **Marca.** La misma `retirada` de `[X5V5-F10b]` más `repetida_de`. No marca lecciones y no cuenta como supuesto falso: `sobre_retirada` la salta y el estado la lista aparte (`Repetidas (...)`). Si la mejor se retira por idéntica a la nueva, el resumen no avisa una mejor nueva (`_sigue_en` en `X5V5_resumen.py`).
- **Panel con solo las 8 (`[X5V5-F13]`, parte sin borrado).** `armar_activo` construye solo las 8 primeras del orden del criterio; las otras siguen contando como `previas` para la confiabilidad (comprobado con datos reales en BTCUSD y ETHUSD: confiabilidad y puntaje de las 8 iguales con y sin filtro). La frontera y `mejor` son entre las 8. No se tocó el JS: con 8 hipótesis «Otros» queda oculto solo; la nota de `index.html` se reescribió. La prueba de la corrida real usaba H000, que ya no sale si no está entre las 8: usa la mejor.
- **Borrado de lo que queda fuera de las 8 (`[X5V5-F13]`, aplicado el 2026-12-24 con tu visto bueno).** Se marca `descartada` en la línea de la hipótesis (puesto, fecha, razón) y se borra su carpeta de corrida; queda el `H###.py` (en git) y la línea de `memoria.json` con idea, mecanismo, números finales y análisis. Primero se escribe la marca y después se borra: un corte entre las dos cosas deja la carpeta fuera de todo (`mt.corridas` la excluye) y la próxima pasada la borra. Una descartada no cuenta para `mejor`, la frontera, las repetidas ni la tabla del loop (que la lista aparte, "Fuera de las 8 mejores"), pero sí para contar iteraciones. Las repetidas se retiran siempre antes de elegir las 8. Dentro del ciclo corre en `X5V5_iteracion.py` justo después de anotar el análisis, así la que sale queda registrada antes de borrarse. La evidencia de G1 no toma como alteración una carpeta de una hipótesis marcada `descartada`.
- **Lo que se aplicó.** BTCUSD 47 y ETHUSD 23 corridas (169 MiB; `resources/x5/v5` pasó de 274 a 87 MiB); las seis acciones no perdieron nada. H000 salió en BTCUSD y ETHUSD (no tiene excepción): `tests/test_x5v5_h000.py` salta las dos pruebas que leen su carpeta y el análisis sigue comparando contra H000 con los números de su línea. Las mejores no cambiaron (BTCUSD H055, ETHUSD H035) y las 8 que quedan en disco son las mismas que muestra el panel. Respaldo temporal de las 70 carpetas y de las memorias en el scratchpad de la sesión (se pierde al limpiar).
- **Repetidas retiradas (Mauricio, 2026-12-24, "si, dale nomás").** También pierden la carpeta de corrida: las 19 que habían quedado en disco (34 MiB: BTCUSD 6, ETHUSD 8, AMZN 2, ANT 1, GOOGL 1, TSLA 1) se borraron, y de ahora en adelante `retirar_repetidas` la borra al retirar (marca `carpeta_borrada` en la retirada; un corte entre la marca y el borrado se arregla en la pasada siguiente). Por eso `reponer` no repone una repetida sin carpeta. Con eso cada activo guarda en disco solo las carpetas de las que siguen en el mapa (BTCUSD 8, ETHUSD 8), y `resources/x5/v5` quedó en 49 MiB (de 274). Respaldo temporal en el scratchpad de la sesión.
- **Queda abierto.** Rehacer con `--rehacer` una descartada no la devuelve al mapa: no hay un comando para eso todavía.
- **Con los números de hoy** (118 vigentes): 19 retiradas (AMZN 2, ANT 1, BTCUSD 6, ETHUSD 8, GOOGL 1, TSLA 1; MSFT y NVDA ninguna). Sin la condición del puntaje serían 23. Con la regla de "mejor puntaje" quedan H055 en vez de H057 (BTCUSD), H009 en vez de H014 (ETHUSD) y H001 en ANT; en los demás casos son idénticas y queda la última.

## 2026-12-24 — X5V5-F14: factor_B queda entre 0 y 1, rígido (Mauricio)

- **Decisión (Mauricio).** `factor_B` es una proporción de `A` (`B = factor_B · A`) y tiene que estar entre 0 y 1. Toda hipótesis que lo pase se elimina del sistema.
- **Qué pasó.** La regla del loop decía "sin máximos" y mandaba pasar el borde si el ganador quedaba en el extremo de lo probado. En TSLA H002 y NVDA H003 ganó `factor_B` 0,7 (lo más alto probado) y las siguientes lo subieron a 1,4 y 2. ETHUSD H017 ya había llegado a 4. No se revisó qué significa `B` mayor que `A`.
- **Qué hace `B` mayor que `A`.** El primer stop se pone al llegar a `A` de ganancia, en precio menos `B`: con `A` 3 y `B` 6, comprando en 100 queda en 97, bajo el precio de compra. Hay trailing stops que cierran en pérdida (NVDA H004, ganadora con `A` 6 y `factor_B` 2: 200 de 665 en pérdida, -656 USD) y la pausa de X1 dura más, así que se compra menos. El resultado (9.924 USD) era un pico aislado de un solo camino de precios: la vecina con `A` 8 daba 6.022 USD.
- **Qué se hizo.** TSLA H003 y H004, NVDA H004 y ETHUSD H017 se retiraron con la razón y se borraron del disco (corrida, `.py` y sello); queda la línea de retiro en la memoria del activo, para no repetirlas. TSLA vuelve a H002 como mejor y NVDA a H003. La regla quedó en la skill `x5v5-loop` y en el apartado de decisiones del plan.
- **Hecho el mismo día (`[X5V5-F14]`, con tu aprobación).** El revisor tiene el tope en 1 (`Limites.factor_b`); `revisar` rechaza cualquier rango, opción o inicial sobre 1 y `vigilar` corta la corrida si la política lo pasa. El 1 se acepta (`B` = `A`).

## 2026-12-24 — X5V5-F16 y X5V5-F17: criterio v4 (una cuenta quieta no es mejor, y la caída pesa la mitad)

- **Qué pasó.** El loop empezó a subir el puntaje dejando de operar: AMZN H005 con pérdida máxima de 2.700 USD (tope de OA en 0, no compra nada, 3.000 USD, caída 0 %, puntaje 0,494, más que las que operaban), MSFT con 2 niveles (unas 40 compras en 4,5 años, 0,70) y TSLA H007 con pérdida máxima de 700 USD (compras de 142 a 8, puntaje de 1,26 a 1,94). El peor caso era que mandaba avisos de "mejor" que no lo eran.
- **Decisión de Mauricio, parte 1 (`[X5V5-F16]`, opción (a)).** Una condición de validez: una hipótesis que opera menos de `MIN_COMPRAS_ANIO` = 12 compras al año (una al mes) no cuenta como mejor ni entra a la frontera. Sigue en la tabla y en el panel, marcada "sin operar", detrás de las que operan. Se mide con las compras de la corrida sobre los días del periodo (`compras_por_anio` y `opera`, en `X5V5_metricas.py`).
- **En una hipótesis con variantes la condición es por combinación.** `analizar` (`X5V5_correr.py`) elige la ganadora entre las combinaciones que operan; si ninguna opera, la de mayor puntaje y el análisis lo dice (`ninguna_opera`). Con eso AMZN H005 deja de elegir la de 2.700 USD y TSLA H007 vuelve a la de 200 USD. `de_corrida` hace la misma elección.
- **Descartado.** (b) un cuarto componente que premie ganancia o actividad (cambia el puntaje de todo y pide un peso nuevo por activo) y (c) dejarlo y juzgar en el panel (los avisos seguían mintiendo).
- **Decisión de Mauricio, parte 2 (`[X5V5-F17]`).** Cada peso es `w_i = α_i / promedio(F_i)`. Antes `α1 = α2 = α3 = 1`; ahora `α1 = α3 = 1` y `α2 = ½` (la peor caída pesa la mitad). `ALPHAS` en `X5V5_activos.py`, campo `alphas` en cada ficha (los 7 JSON y BTCUSD en código), con `peso_caida` ya a la mitad. Los promedios de `F` no se tocan: los `α` solo cambian cuánto pesa cada término.
- **Versión.** Es el criterio v4 (`VERSION_CRITERIO` = 4). El v3 queda disponible con `--criterio 3` (con los pesos de ahora). Sin la columna `opera` en las métricas el v4 se comporta como el v3.
- **Panel.** La tabla del criterio tiene una columna `α` (`α1 = 1`, `α2 = 0,5`, `α3 = 1`), la regla `w_i = α_i / el promedio de su F`, la regla de validez, la insignia "sin operar" y `sin_operar` en `meta.json`.
- **Qué se actualizó.** Las ocho memorias pasaron a v4 con `recalcular`; `--realinear` revisó todas las hipótesis con variantes (rehizo la corrida guardada donde cambió la ganadora: AMZN H002, H003 y H005; ANT H003 a H005; MSFT H001 a H004; TSLA H007; ETHUSD H006, H022 y H032). Mejor de cada activo ahora: AMZN H002 (0,631), ANT H004 (0,806), BTCUSD H055 (3,164), ETHUSD H035 (1,509), GOOGL H005 (0,859), MSFT H002 (0,736), NVDA H006 (1,301), TSLA H006 (1,608). MSFT H006 queda "sin operar".
- **Un cambio de criterio no avisa** (`[X5V5-G2]`): la mejor que cambió por este recalculo no mandó aviso.

## 2026-12-24 — X5V5-C12: filtro «Top N» en el panel (Mauricio)

- **Decisión (Mauricio).** El botón «Solo las 8» pasa a una lista «Top 1» a «Top 8», como filtro de todo el panel (gráficos, plano de cada par, tabla y chips), y la frontera de cada plano se recalcula entre las N visibles.
- **Qué se hizo.** `panel.js`: `hipsDe`, `cursDe` y `parsDe` ya devuelven solo las N primeras por `puesto`; `fronteraDe` recalcula la frontera (misma regla que `frontera_n`: sin quemadas ni sin operar, y de dos iguales queda la primera). La elección queda en `pref.top`. «Mostrar todas» salió; `X5V5_panel.py` no cambió.
- **Descartado.** Dejar el filtro como botones (con 8 opciones no caben bien en el celular) y usar `en_frontera` del script (con un top menor mostraría una frontera que ya no es la del plano).

## 2026-12-24 — X5V5-R2: pesos propios de las acciones con las combinaciones de hoy (Mauricio)

- **Decisión (Mauricio).** No se espera a que el loop corra semillas en las acciones: sin semillas `F3` = 0 (una sola corrida, 100 % confiable y 0 % de error) y `w3` no pesa. Se implementa ahora.
- **Qué se hizo.** `w1` y `w2` de las seis acciones se recalcularon con la regla de `[X5V5-R1]` sobre las combinaciones de sus hipótesis vigentes (sin retiradas ni descartadas): AMZN 37, ANT 27, GOOGL 22, MSFT 27, NVDA 51 y TSLA 34. Con eso 5 hipótesis cambiaron de combinación ganadora (se realinearon) y la mejor de MSFT pasó de H007 a H004. BTCUSD y ETHUSD no se tocan.
- **`w3` de ANT.** Solo ANT H005 tiene semillas (20, una combinación). Con una combinación `w3 = α3 / promedio(F3)` es el inverso de su propio error y esa hipótesis pierde justo 1,0 de puntaje sea cual sea su error (pasaba de 0,77 a −0,23 con un error de 0,004). `w3` queda en 1 hasta que haya al menos 5 combinaciones con semillas. Esto lo decidió Claude como detalle de implementación; cambiar el piso es una constante.
- **Se mantuvo la regla de R1.** El promedio incluye todas las combinaciones, también las que no operan (AMZN 11 de 37, MSFT 9 de 27, TSLA 5 de 34). Sin ellas `w2` de MSFT sería 1,109 en vez de 1,434, y el `w1` de AMZN 0,615 en vez de 0,706. No se cambió para no sumar otra regla a la de BTCUSD y ETHUSD.
- **Cómo repetirlo.** `python X5/verificaciones_v5/R2/R2_pesos.py [--aplicar]`, y después `X5V5_correr.py --realinear` y `X5V5_memoria.py recalcular`.

## 2026-12-24 — X5V5-R4: mínimo de 500 backtestings por hipótesis y tope de 2 horas (Mauricio)

- **Decisión (Mauricio).** El mínimo es sobre el total de backtestings, no sobre las combinaciones: 500 por hipótesis (10 % del tope de 5.000), en amplitud, en profundidad o en las dos, a elección de quien formula. Una tanda no debe pasar de 1,5 a 2 horas; si 500 no caben en ese tiempo, el mínimo baja a los que caben.
- **Por qué NVDA no es lenta.** Se había anotado que una corrida de NVDA con 720 niveles tomaba 3 a 4 minutos (la tanda de 5 con 932 s). No es cierto: medida sola, una corrida de NVDA H009 toma 31 s con el perfilador y unos 19 s con 8 procesos en paralelo; los 932 s fueron el Mac dormido (MSFT H007, con 26 OA, tardó 911 s). Lo que alarga un backtesting es cuántas OA hay abiertas a la vez por las velas que recorre (`_tramo`, `necesita_minutos` y `_nuevo_stop` de `X4_v4_recolector.py`, bucles de Python por orden): por eso ETHUSD y BTCUSD (unos 85 a 90 s) son las lentas.
- **Qué se hizo.** `SEG_BACKTESTING` (`X5V5_activos.py`): el peor tiempo medido por activo, con 8 procesos (ANT 1 s, MSFT 10, GOOGL 7, AMZN 9, TSLA 10, NVDA 20, BTCUSD 90, ETHUSD 90; un activo sin medir usa el mayor). `X5V5_hipotesis.py`: `MIN_CORRIDAS` = 500, `HORAS_MAX` = 2, `rango_corridas(activo)` = (mínimo, máximo) que caben, `horas_estimadas`; el revisor rechaza una hipótesis sin sello bajo el mínimo o sobre lo que cabe (con 8 procesos: 632 en ETHUSD y BTCUSD, 2.872 en NVDA, 5.000 en ANT). Las hipótesis selladas no se revisan contra el rango. Hoy el mínimo no baja en ningún activo (500 en ETHUSD son unas 1,6 horas).
- **El tope de 500 combinaciones se quitó.** Sin azar una hipótesis no tiene semillas y no podía llegar a 500 corridas con menos de 500 combinaciones, justo el tope. Queda el de 5.000 corridas.
- **Pruebas.** `tests/conftest.py` apaga el rango para el resto (sus hipótesis son de pocas corridas); `tests/test_x5v5_hipotesis.py` lo enciende y prueba mínimo, profundidad, tope de 2 horas, mínimo que baja y hipótesis sellada.
- **Descartado.** Aplicar el 40 % a combinaciones (mide amplitud pero no la suerte), un mínimo por activo escrito a mano en la ficha (se desactualiza; sale mejor del tiempo medido) y medir el tiempo en cada hipótesis con una corrida de prueba antes de aceptarla (gasta una corrida por hipótesis y deja al revisor sin un número fijo).
- **Pendiente, separado.** El tiempo por backtesting es el más alto que se midió, no el de esa hipótesis: una hipótesis más pesada que las medidas puede pasar de 2 horas. Mauricio propuso cortar en 2 horas y dejarle a la siguiente hipótesis un mensaje con lo que faltó correr (`[X5V5-R5]`); acelerar el motor, que subiría lo que cabe, es `[X5V5-R6]`.

## 2026-12-24 — X5V5-F18 y F19: N máximo 250 por activo y el simulador debe obedecer el límite de órdenes (Mauricio)

- **Qué se midió (`[X5V5-F18]`).** El simulador no aplica ningún límite de órdenes de la cuenta y opera con spread 0. La mejor de NVDA (H011, 720 niveles) llegaba a 516 OA, 712 OE y 1.037 entre las dos, sobre el límite de 1.024 de la demo (`[X5V4-F5]`), y sumando las mejores de los 8 activos como una cuenta el máximo era 1.659.
- **Decisión (Mauricio).** (1) El simulador debe obedecer el límite (opción 2, "sí o sí", no un filtro sobre la mejor), con 250 por activo: pasa a `[X5V5-F20]`. (2) "Máximo máximo N = 250 en cada activo (la cantidad de OEs debería ser menor a este número)": `TOPE_N` = 250 en `X5V5_hipotesis.py`, rígido como `factor_B`. Es la segunda excepción al "sin máximos" del 2026-12-22. (3) Lo que pasa de 250 se retira y se borra (corrida, `.py` y sello).
- **Qué se hizo (F19).** `Limites.n` pasó de `(2, inf)` a `(2, 250)`: `revisar` rechaza un rango, una opción o un inicial de `n` sobre 250 ("pasa el tope de validez") y `vigilar` ya cortaba la corrida contra el rango declarado. Se retiraron y borraron NVDA H009 y H011 (720 niveles) y ETHUSD H037 (20 de sus 80 combinaciones con 300 niveles). ETHUSD H039, formulada sobre H037 con rango hasta 300 y sin correr, se retiró sin borrarle el `.py`. Las lecciones L009 (NVDA) y L040 (ETHUSD) quedaron marcadas como retiradas porque solo nombraban a esas hipótesis. NVDA vuelve a H007 como mejor (19.443 USD, 180 niveles, puntaje 1,748; antes 42.025 USD y 3,826); ETHUSD sigue en H035.
- **Qué quedó igual.** Las otras 7 hipótesis con un `n` declarado sobre 250 (ANT H009, ETHUSD H013, H027 y H038, NVDA H008 y H010, además de H039) ya estaban retiradas o descartadas y sin corrida: solo conservan su `.py`. Con N hasta 250 y las OA dentro de N, la corrida vigente que más órdenes juntaba (OA + N) llega a unas 350 por activo, así que el límite de 1.024 no se toca en un activo solo.
- **Descartado.** Dejar el límite como condición de validez de la mejor (la opción 1): Mauricio quiere que el simulador lo aplique. Borrar solo las 20 combinaciones de H037 sobre 250 y conservar las otras 60: se retiró entera, como las de `factor_B` sobre 1.
- **Abierto.** El spread sigue como estimación fuera del puntaje (NVDA 2,3 % del resultado, GOOGL 9,5 %). El panel de claude.ai todavía tiene la versión anterior de NVDA y ETHUSD: `X5V5_panel.py construir` ya dejó los datos nuevos listos para publicar.
- **F20 (mismo día).** Hecho: `LIMITE_OE_ACTIVO` = 250 en `config.py`, `reglas_ordenes.limitar_oe` y `Params.limite_oe` en el simulador (solo X5 v5; X5 v4 queda sin límite). Cuenta solo las OE, como lo dijo Mauricio; las OA siguen topadas por `cupo_oa`. Se verificó que no cambia lo guardado (ANT H007 y TSLA H012 rehechas dan lo mismo). El 250 es por activo: el reparto del límite de la cuenta entre varios activos queda para `[X5V5-M2]`. Descartado: ponerlo en la ficha de cada activo (hoy es el mismo número para todos).

## 2026-12-24 — X5V5-R5: tope de 2 horas por hipótesis y mensaje de lo que faltó correr (Mauricio, trabajado sin él)

- **Qué pasaba.** El tiempo por backtesting de `SEG_BACKTESTING` es el más alto que se midió, no el de cada hipótesis. Una hipótesis más pesada que las medidas pasaba de las 2 horas sin que nada la cortara.
- **Decisión.** (1) Una tanda no lanza corridas nuevas pasado `HORAS_MAX` menos dos rondas (`hip.segundos_para_lanzar`: una para que terminen las que ya van, otra para rehacer la corrida final). Es lo mismo que supone `corridas_que_caben`, así que una hipótesis que cabe en el rango lanza todo antes del plazo y solo una más lenta de lo medido se corta. (2) Las combinaciones se lanzan en un orden barajado que sale de la huella de la hipótesis (`_orden`: siempre el mismo para la misma hipótesis), con las semillas de cada combinación seguidas. Así lo que alcanza a correr cubre toda la grilla y no solo sus primeras filas, y casi ninguna combinación queda con semillas a medias. (3) La tabla `corridas.parquet` y el análisis usan solo las combinaciones que terminaron todas sus semillas: una a medias no tiene puntaje. (4) Lo que faltó queda en `pendientes.json` de la carpeta de la corrida (cuántas faltaron, combinaciones completas, a medias y sin correr, cuánto muestreo tuvo cada opción de cada decisión, y por combinación sus valores y semillas faltantes) y resumido en `corrida.json` (`variantes.pendientes`), de donde lo toma la memoria sin cambiar nada más. (5) `texto_estado` de la memoria lo muestra bajo "Cortadas por el tope de tiempo" para las hipótesis que siguen en juego, y el análisis automático lo anota. Sale solo: nadie lo pide.
- **Detalles.** El reloj es `time.monotonic()`: no cuenta el Mac dormido, porque el tope es de trabajo y no de calendario. Cada corrida que termina deja los segundos gastados en `tiempo.json`, así que una tanda que se corta y retoma sigue con el tiempo que ya había usado y no parte con las 2 horas de nuevo. La pool lanza solo tantas corridas como procesos (si se mandaran todas de una, las que quedan en la cola interna no se pueden cancelar). Si ninguna combinación alcanza a terminar sus semillas es un error técnico (queda en `errores/`), no una corrida vacía. Se anotan `corridas_hechas` y `cortada_por_tiempo` en `ejecucion.json`.
- **Qué no se hace.** La hipótesis siguiente no corre sola lo que faltó: puede correrlo, achicar lo que tenía de más o sumar lo que salga de lo corrido, y eso lo decide quien la formula con el detalle a la vista. Una combinación a medias no se cuenta en el análisis, aunque sus semillas ya corridas se perdieron: son a lo más las que iban en vuelo (hasta 8). Descartado: seguir lanzando hasta terminar la combinación en curso (pasaría del tope por las semillas que falten) y dejar las corridas hechas en disco para que la siguiente las reutilice (la siguiente es otra hipótesis con otro sello).
- **Pruebas.** `tests/test_x5v5_variantes.py` (corte con reloj falso en serie y en paralelo, semillas a medias, ninguna combinación terminada, retomar con el tiempo ya gastado, mensaje en el análisis y en la memoria) y `tests/test_x5v5_hipotesis.py` (el plazo coincide con lo que caben).
- **Revisión egm pendiente** (`review` del corte): no estaba Mauricio para invocarla.

## 2026-12-24 — X5V5-R6: acelerar el simulador de backtestings sin cambiar lo que decide (Mauricio, trabajado sin él)

- **Qué pasaba.** Un backtesting de BTCUSD o ETHUSD tardaba 18 a 50 s (hasta 90 s en el peor caso medido), y eso fija cuántas corridas caben en las 2 horas de `[X5V5-R4]`. El perfil dijo dónde estaba el tiempo: en BTCUSD, el ajuste de los minutos con pandas (24 %) y los recorridos por cada OA; en ETHUSD con Δ de 1 hora, el generador de niveles (67 %), que regenera la grilla cada hora.
- **Decisión.** Solo se cambia cómo se calcula, no qué se decide. Cada cambio guarda la misma aritmética y el mismo orden de sumas y de cierres, porque una diferencia de un bit en la curva es una hipótesis distinta. (1) `reglas_ordenes` expone las constantes que no dependen de la OA (`constantes_stop`, `umbral_perdida_max`, `umbral_pausa`) y `nuevo_stop`, `perdida_max_alcanzada` y `pausa_por_stop` las usan; el simulador las calcula una vez por cambio de parámetros. (2) `_tramo` recorre las OA una vez en vez de tres y deja los cierres para el final, en el mismo orden. (3) `necesita_minutos`, `_llenar_oe` y `_tope_puede_actuar` miran primero la OE más alta: el predicado de pérdida solo crece con el nivel, así que si la más alta no lo cumple, ninguna lo cumple. (4) `decidir_ordenes` con la lista de niveles ya armada y ordenada usa búsqueda binaria en vez de recorrerla; `limitar_oe` sale antes si no hay exceso. (5) Los minutos de cada hora se ajustan con numpy (`X4_backtester._escalar_valores_m1`, las mismas operaciones; `_escalar_bloque_m1` delega ahí, así X4 y X5 usan una sola cuenta). (6) El generador de niveles recuerda la rejilla de integración y el reparto uniforme (las grillas que se regeneran con el mismo rango salen iguales), y arma el rango con una máscara en vez de `np.unique`. (7) El motor normaliza los niveles una vez por grilla distinta.
- **Medido.** 19 corridas reales de 9 activos (antes y después, con 8 procesos, comparadas por huella de curva, eventos, actualizaciones de niveles, soportes y operaciones): 0 distintas. Lote completo de 51,7 a 22,0 s. BTCUSD de 18 a 41 s a 7 a 15 s, ETHUSD de 50 a 21 s, NVDA de 9,5 a 3,3 s, TSLA, GOOGL y AMZN entre 2,4 y 3,5 veces más rápido.
- **Qué no se hizo.** No se tocó ninguna regla de X1 ni de `reglas_ordenes` (X1 manda). No se vectorizó el redondeo de los niveles con `np.round` porque redondea distinto que `round` de Python en los empates y cambiaría los niveles. No se recuerdan los minutos de cada hora entre corridas (memoria por proceso, poca ganancia contra pandas ya quitado). `SEG_BACKTESTING` y los topes de `rango_corridas` quedan como estaban hasta medir de nuevo: eso es `[X5V5-R7]`, separado para que R6 no espere a una medición de varios minutos por activo. Sigue siendo lento en ETHUSD con Δ de 1 hora: lo que queda es el redondeo y el conjunto de niveles de cada regeneración.
- **Pruebas.** `tests/test_x5v5_velocidad.py` compara cada atajo con la forma de antes (copiada en la prueba) con estados al azar: decisión con y sin lista armada, límite de OE, constantes de stop, pérdida y pausa, un tramo completo, `necesita_minutos` (con y sin tope), valor de la cuenta, minutos ajustados con numpy contra pandas, rejilla y reparto recordados. Se comprobó que un cambio dañino en el código (un `>=` por un `>`, un umbral movido) las hace fallar. La suite completa del proyecto pasa (874).
- **Revisión egm pendiente** (`lite` del cambio): no estaba Mauricio para invocarla.

## 2026-12-28 — X5V5-R7: `SEG_BACKTESTING` medido de nuevo con el simulador de R6 (Mauricio pidió que Claude corriera la medición)

- **Qué pasaba.** R6 aceleró el simulador, pero `SEG_BACKTESTING` y el rango de corridas de una hipótesis nueva (`[X5V5-R4]`) seguían con los tiempos de antes (BTCUSD y ETHUSD 90 s), así que cabían 632 corridas aunque cupieran bastantes más.
- **Cómo se midió.** `X5/verificaciones_v5/R7/R7_medir.py`: por activo, de las hipótesis con variantes ya corridas toma las 8 corridas con más OA a la vez, las 8 de Δ más corto y las 8 con más niveles (sin repetir), las vuelve a correr con el código de hoy en una pool de 8 procesos (misma forma que `X5V5_correr`, con sus métricas) tras una ronda de calentamiento que no cuenta, y anota el tiempo de cada una con todos los procesos ocupados. No toca la memoria ni `resources/x5/v5/`. Sin loops corriendo (el Mac estaba con carga de unos 3). `SEG_BACKTESTING` = el promedio de lo medido, redondeado hacia arriba a medio segundo.
- **Resultado.** ANT 0,5 s, MSFT 4, GOOGL 3, AMZN 4, TSLA 2, NVDA 3, BTCUSD 41, ETHUSD 46,5. Con 8 procesos caben 1.392 corridas en BTCUSD, 1.224 en ETHUSD y las 5.000 del tope en los demás. El mínimo de 500 no baja en ningún activo (500 en ETHUSD son unas 0,8 horas). BTCUSD y ETHUSD siguen siendo las lentas por las OA abiertas a la vez y, en ETHUSD, por regenerar los niveles cada hora.
- **Es el peor caso medido, no un promedio de las hipótesis.** En BTCUSD y ETHUSD los tres criterios eligieron la misma configuración (H056 con n 160, A 3 y Δ de 120 h; H032 con n 180, A 12 y Δ de 1 h), así que la muestra es de un solo tipo de corrida pesada. Una hipótesis más liviana corre más rápido que lo que supone el revisor; una más pesada la corta el tope de R5.
- **Modelo de D7.** Las 3 corridas `rlm` de H900 (n 40, Δ de 120 h) tardaron 38 a 39 s con 8 procesos, dentro del máximo de BTCUSD sin modelo (41 s); no se compara su razón con otra de n distinto. Una hipótesis con modelo y Δ más corto (D7 midió 2,6 veces con 24 h) no está medida: si pasa de las 2 horas, la corta el tope de R5.
- **Corrección de R4.** `corridas_que_caben` hacía `int((7200 / seg - 1) * 8)`: con tiempos que no dividen las 2 horas en rondas enteras (46,5 s) contaba una ronda a medias, que el plazo de `segundos_para_lanzar` (`HORAS_MAX` menos dos rondas) no alcanza a lanzar. Ahora es `(int(7200 / seg) - 1) * 8`. Con los tiempos de antes (enteros que dividían 7.200) da lo mismo.
- **Pruebas.** `tests/test_x5v5_hipotesis.py`: rango de cada activo, horas estimadas (ETHUSD 500 corridas = 0,83 h), plazo para lanzar y el rechazo sobre lo que cabe (1.394 corridas contra el máximo de 1.392 en BTCUSD). La prueba de que el plazo deja lanzar todo lo que cabe fue la que mostró el desajuste. Suite completa: 874 pruebas pasan.
- **Cómo repetirlo.** `caffeinate -i conda run -n revenAI python X5/verificaciones_v5/R7/R7_medir.py` (con los loops detenidos; `--activos BTCUSD ETHUSD` mide solo esos). Si algún día el simulador cambia de nuevo, se repite y se pasan los números a `SEG_BACKTESTING`.

## 2026-12-28 — X5V5-O1: historia de X2 de BTCUSD, las 7 métricas (Mauricio aprobó incluir las 7)

- **Qué se hizo.** `scripts/X5V5_x2_historia.py` guarda desde fines de 2021 `fear_greed` (alternative.me), `mcap`, `supply_ratio` y `hash` (CoinMetrics community) y `vol_mcap` (volumen de Yahoo / `mcap`) en `resources/x2/historia_BTCUSD.parquet`; los dos momentum salen de las velas H1. `X5V5_estado.py` agrega 14 columnas (`x2_{métrica}` y `x2_{métrica}_dias`); el día `d` entra desde `d + 1`.
- **Descartado.** Volumen de CoinMetrics (error mediano 74 % contra X2) y blockchain.com (503 en 3 de 4 consultas).
- **Límites.** `x2_hash` no se puede contrastar: el `hash` de X2 tiene un solo valor en todo el historial (campo de Yahoo sin actualizar). `vol_mcap` calza solo en tendencia (correlación 0,87). Las fuentes no entregan fecha de publicación.
- **Uso.** La historia no se actualiza sola: tras actualizar los datos, `python scripts/X5V5_x2_historia.py BTCUSD`; `x2_{métrica}_dias` muestra el atraso. Solo agrega, no reescribe.
- **Pendiente.** Revisión `/egm lite` de la propuesta.

## 2026-12-29 — X5V5-R8: mínimo de 2.000 backtestings por hipótesis (Mauricio)

- **Decisión.** El mínimo de `[X5V5-R4]` sube de 500 (10 % del tope de 5.000) a 2.000 (40 %). El tope de 2 horas no cambia.
- **Consecuencia.** En BTCUSD caben 1.392 corridas y en ETHUSD 1.224: ahí el mínimo baja a lo que cabe y coincide con el máximo, así que las combinaciones por semillas tienen que dar ese número exacto (ej. 58 x 24 = 1.392; 51 x 24 = 1.224).
- **Sin efecto** sobre las hipótesis ya selladas.

## 2026-12-29 — X5V5-C13: monitor visual de los loops, variante A con insignias (Mauricio)

- **Decisión.** El monitor es el cilindro metálico con perspectiva (variante A) y una insignia con el ticker por activo. Parte solo con `/ejecutar_loops` y se baja al terminar. Diseño en `docs/plans/x5v5_monitor.md`; prototipo y capturas en `X5/verificaciones_v5/C13/`.
- **Descartado.** Variante B (plano, sin perspectiva, nombres afuera con línea guía): se lee más fácil pero parece menos un cilindro. Logos reales de los activos: 8 imágenes que bajar y mantener, y la insignia se cambia por una imagen sin tocar el resto. Publicarla en claude.ai: ahí la página solo cambia cuando se vuelve a publicar y esto lee archivos del Mac en vivo.
- **Sin tocar scripts.** El avance sale de `resources/x5/v5/progreso.log` (ya existe, `Progreso._anotar`) y la fase y el próximo de `loop_vivo.json`, que escribe la skill con `X5V5_monitor.py anotar`.
- **`PRÓXIMO` (cambió tras la revisión).** Mauricio decidió que la regla del paso 0 va en código, como ítem aparte (`[X5V5-C15]`). Hasta entonces la página dice "por definir". Razón: el empate de al menos 4 activos en el mínimo de hipótesis es el estado normal, y el desempate lo decide el modelo en cada ciclo, sin que esté escrito en ningún código.
- **Solo Mac y una sola sesión (Mauricio).** El servidor escucha en `127.0.0.1`. Que no haya otra sesión de loops corriendo se valida en un ítem aparte (`[X5V5-C14]`, con su candado en otro archivo que `loop_vivo.json`).
- **Ámbar tras 5 minutos (Mauricio).** "sin avance desde las HH:MM", en `corriendo`. `formulando` y el cierre tienen umbral propio, más largo, que se fija midiendo cuánto duran en un activo real.
- **Revisión con 7 lectores sin contexto (egm brainstorm, 2026-12-29), resultado en `concepts_brief.md`.** Corrigió varias cifras del primer diseño: la línea de tqdm usa punto decimal y cambia a `s/corrida` con menos de 1 corrida por segundo; el ETA de tqdm salta (tqdm dijo 08:16 donde faltaban 4:10); el paso 3 es un solo comando, así que `cerrando` no se puede anotar y se infiere.
- **Decisiones técnicas que tomó Claude con la recomendación de la revisión.** Fuente del estado híbrida (el log manda para el avance, `anotar` solo en los pasos 0, 2 y 3, encadenado a comandos que ya existen); el servidor calcula todo lo derivado con una función pura y la página solo pinta; restante = promedio acumulado desde `n0`, con la estimación previa antes del 5 % o de 2 minutos; `parar` baja el del `monitor.pid` tras verificar su identidad; `loop_vivo.json` plano, con versión y escritura atómica; las rutas dentro del módulo con `destino`, como `X5V5_panel.py` y `X5V5_memoria.py`, y no en `config.py`; construir primero la tubería y al final el cilindro. Detalle y tabla en `docs/plans/x5v5_monitor.md`.
- **Descartado.** Derivar todo del disco y de procesos con una sola llamada de `anotar` por ciclo: acopla el monitor a nombres internos de `X5V5_correr` (`.H###.corriendo/`, `plan.json`, `runs/`). Se usa solo como respaldo posible; el log es la interfaz declarada (`[X5V5-R10]`).
- **Spike del ciclo de vida (2026-12-29).** `Popen` desacoplado desde una llamada de Bash real: vuelve en 0,17 s, el proceso sigue vivo en la llamada siguiente, el puerto abre sin pedir permiso y `ps -p PID -o command=` basta para verificar la identidad antes de bajarlo. Se elige `Popen` y se descarta la tarea en segundo plano de la sesión. Sin probar: sesión cortada (cubierta por el autoapagado) y otros modos de permisos.
- **Umbrales de "sin señal" (2026-12-29).** 60 minutos en `formulando` y entre ciclos, 10 en el cierre; `corriendo` queda en 5 (Mauricio). Medidos de forma indirecta con las tandas guardadas: entre el fin de una tanda y el inicio de la siguiente hay una mediana de 13 minutos y un p90 de 65 en 60 tandas (con pausas), y hasta el commit del ciclo pasan unos 5 s en 19 ciclos, más 41 a 46 s del rehacer en BTCUSD y ETHUSD. Cuando el monitor lleve días corriendo, `inicio_fase` da la medida directa y los umbrales se vuelven a mirar.
- **Construido (etapas 0 a 8).** `scripts/X5V5_monitor.py`, `tests/test_x5v5_monitor.py` (25 pruebas, con el log real de TSLA H045 como fixture), la página `X5/v5/monitor/` con una captura por estado y el cilindro con geometría desde la lista de activos (n = 8 y 9). `ejecutar_loops/SKILL.md` editada (etapa 9): `iniciar` al partir, `anotar` pegado al primer comando del paso 1, al `date` del paso 2 y al comando del paso 3 (con `rc=$?; ...; exit $rc` para no perder el código de salida), y `parar` al cerrar; una falla del monitor no frena el ciclo. Falta la prueba real.

## 2026-12-29 — X5V5-C13: logos reales de los activos en el monitor (Mauricio)

- **Decisión.** Después de ver el monitor andando con `/ejecutar_loops TSLA 2`, Mauricio pidió logos reales en vez de las insignias con el ticker. Cada franja muestra el logo del activo (Bitcoin, Ethereum, Tesla, Microsoft, Google, NVIDIA, Amazon y Anthropic, que es ANT) sobre una baldosa clara. Esto reemplaza lo que dice la entrada anterior de este ítem ("insignias con el ticker; descartado: logos reales").
- **Cómo.** Los SVG están en `X5/v5/monitor/logos/{ACTIVO}.svg` y la página los carga de ahí, sin internet. Seis salen de Simple Icons (CC0) con el color de su marca, Microsoft son sus cuatro cuadrados pintados con los colores de la marca y Google es la G a color de svgl. Si falta un logo la franja muestra el ticker. `tests/test_x5v5_monitor.py` revisa que `ANILLO` y `VALORES` de `config.py` sean el mismo conjunto y que cada activo tenga su SVG válido.
- **Descartado.** Bajar los logos de internet en cada apertura (la página debe andar sin conexión) y mantener los colores de la insignia anterior (el logo ya trae el de su marca).
- **Nota.** Las marcas son de sus dueños; se usan solo en esta página local, que no se publica.

## 2026-12-29 — Ejecución en Windows con la mejor hipótesis de X5 v5 (`[X5V5-W1]` a `[X5V5-W3]`)

- X0 tendrá un modo sin búsqueda de soportes, con 1 hora de pausa entre vueltas.
- X1 tendrá un modo que opera con la mejor hipótesis por activo, para los 8, partiendo las pruebas en BTCUSD. La hipótesis viaja por git (`resources/` está fuera).
- El modo nuevo reemplaza la demo actual (`[X5V4-P5]`) cuando esté probado. Se descartó probar primero sin órdenes y usar otra cuenta demo.
- Cada activo calcula sus reglas con el saldo real completo. Se descartó una cuenta virtual de 3.000 USD por activo y repartir el saldo.

## 2026-12-29 — `[X5V5-W1]` a `W3`: cómo opera X1 la mejor hipótesis

- La última vela H1 se pide a MT5; la historia sale de `Data/`. Se descartó usar solo los archivos de X0 (hasta una hora de atraso).
- Si la mejor cambia tras un `git pull`, X1 la toma sola, sin reiniciar. Se descartó esperar al reinicio.
- Pausa por stop por activo (como el backtesting) y no global como la demo.
- Al partir o reiniciar se recorre la historia con el motor. Se descartó guardar y restaurar el estado: varias mejores tienen memoria interna y se perdía.
- Activos fuera de `--activos`: cancelan sus OE y se cuidan sus OA con `config.py`. Se descartó dejarlos con soportes de X0, que en `--solo-datos` no se actualizan.
- La prueba en Windows parte con los 8 activos (Mauricio, 2026-12-29). Se descartó partir solo con BTCUSD; `--activos` queda para acotar.

## 2026-12-29 — `[X5V5-C14]`: cómo se sabe que hay otra sesión de loops

- El candado es del proceso `claude` de la sesión (pid y hora de inicio): si la sesión se cortó, el proceso no existe y no frena. Se descartó un latido: formular puede pasar más de una hora sin dar señal.
- Además frena un `X5V5_iteracion.py` o `X5V5_correr.py` corriendo fuera de la sesión (cubre sesiones que partieron sin candado y corridas a mano).

## 2026-12-29 — `[X5V5-O6]`: el `hash` de X2 sale de CoinMetrics

- BTCUSD toma `HashRate` (TH/s) del último día cerrado de CoinMetrics, la misma fuente de `X5V5_x2_historia.py`; el `netHashesPerSecond` de Yahoo quedó pegado. La clave cruda pasa a `hashrate` para que la tendencia no compare contra el valor viejo, en otra unidad.
- ETHUSD queda sin `hash` (ya no se mina) y sin `supply_ratio` (no tiene emisión máxima).
- Efecto: sin contraparte, el componente `hash` de BTCUSD y ETHUSD queda neutro (0,5); antes era fijo 1 y 0. El score de BTCUSD baja y el de ETHUSD sube cerca de 0,1 desde que Windows actualice.

## 2026-12-30 — `[X5V5-W5]`: las OE no pasan de (cupo − OA)

- Antes X1 cancelaba las OE recién al llegar las OA al cupo, y las ya puestas podían entrar juntas (ANT, 24 OA con cupo 15). El backtesting no lo mostraba porque cancela justo al llegar.
- Regla: `reglas_ordenes.decidir_ordenes` (con tope) y X1 dejan a lo más (cupo − OA) OE, las más cercanas al precio. Aprobada por Mauricio.
- Se descartaron holguras de 2 y 3 veces el cupo libre: casi no recuperaban resultado en ANT y ETHUSD y dejan de ser un límite duro.
- Costo medido (datos hasta el 2026-12-29, `X5/verificaciones_v5/W5/`): ANT 5.374 → 3.541 USD, TSLA 63.713 → 56.788, MSFT 98.493 → 96.651; BTCUSD, AMZN, GOOGL y NVDA casi igual. ETHUSD con H048: 11.809 → 3.443; con H051, que quedó de mejor durante la sesión: 12.719 → 10.668.
- Las corridas guardadas antes del cambio son de la regla vieja (`[X5V5-W7]`).

## 2027-01-01 — `[X5V5-F21]`: tope a la concentración de niveles

- Coeficiente de variación de los huecos (con mínimo y máximo vistos) de a lo más 0,5; la hipótesis que no cumple no es válida. Se descartó reajustarla mezclando con la grilla pareja.
- Hueco mínimo de un cuarto del promedio como regla del reparto, no como eliminación.
- Un activo cuya hipótesis no cumple se reinicia (cierra todas sus OA) cuando haya una válida; autorizado en demo. Detalle en el apartado 17 de `x5v5_plan.md`.

