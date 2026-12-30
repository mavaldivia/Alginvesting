# Alginvesting — Contexto para Claude

## Qué es este proyecto

Sistema de trading algorítmico personal. Identifica soportes y resistencias óptimos en activos financieros (crypto + acciones US) y ejecuta órdenes de compra de forma semi-automática en MetaTrader5 (MT5).

**No es un SaaS ni un producto para terceros.** Es una herramienta personal de inversión.

---

## Flujo de trabajo Mac ↔ Windows

```
Mac (Claude Code)           GitHub              Windows (ejecución)
─────────────────     ───────────────     ──────────────────────────
Desarrollo + refactor  →  git push   →    git pull
CLAUDE.md, docs        ←─────────────     (no tiene Claude)
                                          Ejecutar X0 (datos + soportes)
                                          Ejecutar X1 (trading live)
```

- El código se desarrolla en Mac y se ejecuta en Windows donde está MT5.
- `Otros/Alginvesting_base/` es el repo clonado de la versión Windows (solo lectura, referencia histórica).
- `Data/`, `Data_minuto/`, `Data_ticks/` y `resources/` están fuera de git (`.gitignore`). Se generan y mantienen íntegramente desde Windows al ejecutar X0/X1. Nunca se commiten desde Mac.

---

## Arquitectura

### Scripts principales (en `scripts/`)

| Archivo | Propósito |
|---|---|
| `X0_data_supports.py` | **Etapa 1**: Descarga/actualiza los Parquet de precios (H1, M1 y, para `VALORES_TICKS`, ticks; `--ticks` baja solo estos) vía MT5 + llama X2 (score fundamental) y X3 (features técnicas). **Etapa 2**: Encuentra los N soportes/resistencias óptimos y los guarda en `resources/conjuntos_N/` como JSON. `--opcion 0/1/2` |
| `X1_trading.py` | Loop semi-automático (`while True`): lee soportes, gestiona buy limits en MT5, elimina las OE de activos que no están en `VALORES` (OE > O0), trailing stop, y cierra posiciones si pérdida > `PERDIDA_MAX`. Usa los parámetros estáticos de `config.py` (`TIPO_EJECUCION = "est"`). |
| `X5V5_exportar.py`, `X1_hipotesis.py` | Ejecución con la mejor hipótesis (`[X5V5-W1..W3]`, `docs/plans/x5v5_ejecucion_windows.md`): `X0 --solo-datos` deja los datos, el loop exporta la mejor de cada activo a `X5/v5/mejores/` (en git) y `X1 --hipotesis [--activos ...]` opera con su política, la misma del backtesting. Sin probar contra MT5 real (`[X5V5-W4]`, `docs/plans/windows_w1_w3.md`). |
| `reglas_ordenes.py` | Receta única de órdenes: las decisiones de X1 como funciones sin bróker, para el simulador X5 v4. X1 manda y solo importa de aquí `cupo_oa`, para el tope de OA (`[X5V4-P2]`, rama `x5v4-p2-tope-oa`), y `limitar_oe`: con tope, las OE no pasan de (cupo − OA) (`[X5V5-W5]`); el resto todavía no (`[X5V4-F1]`; `oe_a_liberar`/`distancia_usd`, para el límite de órdenes de la cuenta, ya están en X1, probados en Windows el 2026-12-07, `[X5V4-F5]`): si cambia una regla en X1, cambiarla aquí; `tests/` corre el loop real de X1 sobre un MetaTrader5 simulado y detecta la diferencia. Reglas: `docs/plans/x5v4_reglas_ordenes.md`. `fraccion_tope`/`REGLAS_CUENTA` (tope según cómo viene la cuenta, solo en el simulador; rama `x5v4-q2-tope-cuenta`, `[X5V4-Q2]`) no están en X1 y no van a estar: la regla no le ganó a la fija de la demo (`[X5V4-Q3]`, `X5/verificaciones_v4/Q_resultados.md`). |
| `X4_v4_recolector.py` | Simulador de un periodo para X5 v4 (un activo, soportes fijos, sin stop-out, spread 0): decide con `reglas_ordenes`, toma de X4 la carga de datos y el ajuste de los minutos (`_escalar_bloque_m1`) recorre cada vela (hora o minuto) según su dirección (baja: máximo antes que mínimo; provisorio hasta compararlo con ticks) y usa minutos solo si el orden dentro de la hora cambia el resultado, siempre los reales de esa hora (clase `Minutos`; X4 sigue con 60 minutos al azar). Cada compra es una OA aparte. Pruebas: `tests/test_x4_v4_recolector.py`. El sorteo de cada iteración (`t`, `t2`, `N`, soportes, 5 configuraciones rápidas, velas trasladadas) está en `scripts/X5V4_sampleo.py` (`tests/test_x5v4_sampleo.py`); su horizonte `T` (365 días), cantidades y rangos de los 8 parámetros C1 se configuran en `scripts/X5_sampleo_config.py` (ETHUSD y TSLA tienen `A` y pérdida máxima propios, `POR_ACTIVO`/`de_activo`, `[X5V4-F4a]`; BTCUSD usa las constantes del archivo). `Params.limite_oe` (opcional; X5 v5 lo fija en `LIMITE_OE_ACTIVO` = 250 de `config.py`, `reglas_ordenes.limitar_oe`, `[X5V5-F20]`) deja a lo más ese número de OE a la vez, las más cercanas al precio; X5 v4 no lo usa. `scripts/X5V4_recolectar.py` corre las iteraciones y las guarda en `resources/x5/v4/{ACTIVO}_s{SEMILLA}/` (tres tablas Parquet por lotes, escritura atómica, reanudable y en paralelo; `tests/test_x5v4_recolectar.py`; `[X5V4-A5]`)). `scripts/X5V4_resumen.py` resume una corrida (velocidad, tamaño, peso del tope, cuentas quemadas; `[X5V4-A6]`). `scripts/X5V4_control.py` revisa su calidad (lotes, filas rotas, repetidos, rangos cubiertos; sale con código 1 si hay fallas; `tests/test_x5v4_control.py`; `[X5V4-A7]`). `scripts/X5V4_tablas.py` arma con lo recolectado las tablas de entrenamiento (`contexto` con `s_t`, `s_t2`, `h_t` y los soportes por tramo de distancia; `soportes_ml` con una fila por soporte; `tests/test_x5v4_tablas.py`; `[X5V4-B3]`). `scripts/X5V4_separacion.py` separa esas tablas por `t`: examen final con `t` desde `X5V4_FECHA_INTOCABLE` (config.py, 2026-04-01; se usa una sola vez) y el resto en bloques de tiempo para validar, sin hueco entre partes (`tests/test_x5v4_separacion.py`; `[X5V4-B4]`). |
| `X2_fundamentals.py` | Score fundamental por activo `[0,1]` (yfinance + CoinGecko + Fear & Greed). Llamado desde X0 vía subprocess; guard de día para no ejecutar más de una vez. Alimentaba al X5 anterior. Output: `resources/x2/`. |
| `X3_technical_features.py` | Features técnicas incrementales por activo (SMA, EMA, RSI, MACD, ATR, Bollinger, momentum, volatilidad, drawdown, tendencia, distancia a soportes). Importado y llamado desde X0 tras cada descarga H1. Output: `resources/x3/{VALOR}.csv`. Alimentaba al X5 anterior. Features de contexto operativo (órdenes, PnL, exposición) son responsabilidad de X1/X4. Plan: `docs/plans/x3_plan.md`. |
| `X4_backtester.py` | Backtester histórico vela a vela con simulación intra-vela M1 (`Data_minuto/`). Importa de X0 (`_procesar_valor_N`/`_bt_warm_start`) y reproduce la lógica de órdenes de X1, sin reimplementarlas. Plan: `docs/plans/x4_plan.md`. Desde el 2026-12-11 ya no tiene el modo `--x5` ni nada del X5 anterior. |
| `horarios_mercado.py` | Horarios de mercado por activo (`[X5V5-F11]`): `registrar(valor)`, que X0 llama en cada ciclo bajo `mt5_lock`, agrega una foto del estado del mercado (hora UTC y de Nueva York, offset del servidor, estado de `market_status.py`, `trade_mode`, edad del último tick) a `resources/x0/horarios/{VALOR}.jsonl`; `python scripts/horarios_mercado.py base` saca el horario real de cada activo desde las velas H1 (`linea_base.json`). Al dar de alta un activo hay que mirarlo: el horario no se asume por analogía con otro. `tests/test_horarios_mercado.py`. |
| `cobertura_datos.py` | Hasta qué fecha llegan las velas H1/M1, X2 y su historia por activo, y contraste de los 26 indicadores de X3 (`[X5V5-O2]`, `tests/test_cobertura_datos.py`). |
| `windows/` | Un script por tarea que necesite Windows; deja `windows_{tema}.zip` para revisar en el Mac (skill `.claude/skills/mac-to-windows/`; `windows/o2_f11.py`). |
| `config.py` | Parámetros centralizados: rutas, `VALORES`, `n_sizes`, `n_sizes_ejecucion`, configuración de X0 (algoritmo) y X1 (trading). `TIPO_EJECUCION` (hoy `"est"`) es el interruptor entre parámetros estáticos de este archivo y parámetros dinámicos; X0/X1 solo implementan el estático. |

> **X5**: todo el X5 anterior (macrobrain, X5_alt y X5_alt_v2, con sus scripts, notebooks Q1 a Q4, publicador de C1, planes y documentos) vive en `X5_otros/`: carpeta local, ignorada por git, que **no está en GitHub** (respaldarla antes de moverla o borrarla). Ya no es parte del proyecto en git; X0 y X1 quedaron sin la integración de parámetros dinámicos (revertida a antes de `Q5-5b`). **`X4_backtester.py` se puede importar de nuevo** (desde el 2026-11-24 sin `x5_demo`, por el piloto `[X5-P]`: `scripts/X5_piloto.py`, que opera sobre soportes guardados con `cfg.SOPORTES_PRECALCULADOS`; X4 además respeta `fecha_fin` y, tras el cold start, opera desde la vela siguiente a t*). Su modo `--x5` y los bloques X5 de `config.py` (`X5_*`, `CARPETA_X5`, `CARPETA_X5_ALT`, `CARPETA_Q5`, `RUTA_ESTRUCTURA_C1`) se borraron el 2026-12-11 (`[X5-6]`): para relanzar algo de `X5_otros/` hay que restaurar ese bloque desde git (commit anterior al de `[X5-6]`). El X5 nuevo vive en `X5/` (informe vigente `X5/x5_informe.pdf`, contexto del anterior en `X5/contexto_x5.md`). Decisión del 2026-12-11 (`[X5-1]`): la meta es **primero el control de riesgo** (tope de Órdenes Abiertas, hoy en demo) y parámetros que se muevan solos **solo si aparece señal** en otro activo o en la demo; techo de plata real `NIVEL_RIESGO` 14. La sección X5 del TO DO se cerró y el trabajo siguió en X5_V4.

> **X5_V5 (foco desde el 2026-12-17)**: loop autónomo que formula y prueba hipótesis por activo (niveles, parámetros rápidos y cada cuánto se regeneran los niveles), solo en simulación y partiendo por BTCUSD, con un panel privado en claude.ai. Encargo, decisiones y arquitectura: `docs/plans/x5v5_plan.md`. Planificado; ya están `scripts/X5V5_activos.py` (ficha por activo, huella de los datos y `revisar`, `[X5V5-A1]`; `alta ACTIVO` deja listo un activo nuevo: ficha propuesta en `X5/v5/fichas/{ACTIVO}.json`, con los rangos escalados desde BTCUSD y el origen de cada número, su `H000.py` con la receta de la demo y su memoria; ETHUSD ya está dado de alta y corrió H000 y H001 con su propio corte, `[X5V5-F1]`, `decisiones.md` 2026-12-22; TSLA también, con el reloj por sesión de `scripts/X5V5_sesion.py` y las velas fuera de la sesión regular sin órdenes nuevas ni fills en el simulador, `Ficha.sesion`, `[X5V5-F2]`; GOOGL, NVDA, AMZN, MSFT y ANT también, `[X5V5-F3]` (ANT aprende solo 32 días, del 2026-11-17 al 2026-12-18, con spread de compra de 0,04 USD medido con ticks); las velas H1 están en UTC y cada activo formula sus propias hipótesis) y `scripts/X5V5_motor.py` (el `Simulador` con la hipótesis como política: niveles, `A`, `factor_B` y `PERDIDA_MAX` son funciones del tiempo y del estado; modela la pausa de X1, gancho `_pausa` de `X4_v4_recolector.py`; `[X5V5-A2]`, `tests/test_x5v5_motor.py`; con `Motor(reloj=Reloj(delta_h))` los niveles solo se regeneran cada `Δ` horas del bróker, mínimo 1 hora, y `Motor.actualizaciones` guarda la hora prevista y la efectiva; `[X5V5-A6]`, `tests/test_x5v5_reloj.py`) y `scripts/X5V5_estado.py` (tabla `S_t`: una fila por vela H1 con precios, X3 sin los indicadores de soportes y X2; la fila `t` trae lo de `t` y el motor lee la anterior; `[X5V5-A4]`, `tests/test_x5v5_estado.py`; desde el 2026-12-28 suma la historia de X2 métrica por métrica (`x2_{métrica}` y `x2_{métrica}_dias`, solo BTCUSD), que arma `scripts/X5V5_x2_historia.py` y se vuelve a correr al actualizar los datos, `[X5V5-O1]`) y `scripts/X5V5_ticks.py` (el mismo motor sobre ticks, con el reloj `Δ` de la hipótesis (`[X5V5-D4b]`), solo de control: con `A` >= 3 el orden entre hipótesis es el mismo que en minutos, por eso `a_minimo` = 3 en la ficha de BTCUSD; `comparar` corre cualquier hipótesis contra ticks; `[X5V5-A3]`, `tests/test_x5v5_ticks.py`) y `scripts/X5V5_niveles.py` (generador de niveles: la hipótesis reparte los N entre el mínimo y el máximo vistos con una forma y un modo regular o al azar, las OA cuentan dentro de N y `contar` explica cada O0; `[X5V5-A5]`, `tests/test_x5v5_niveles.py`), y `scripts/X5V5_hipotesis.py` (formato de una hipótesis: archivo `X5/v5/hipotesis/{ACTIVO}/H000.py` con `HIPOTESIS` y `politica`; `revisar` rechaza lo incompleto o bajo los pisos de validez del activo (no hay máximos ni topes de búsqueda salvo `factor_B` hasta 1 y `N` hasta 250 niveles por activo (`TOPE_N`, `[X5V5-F19]`, 2026-12-24), y el `nivel_riesgo` lo elige la hipótesis, desde el 2026-12-22), `sellar` anota su huella antes de correr y `vigilar` corta la corrida si la política sale de su rango; `[X5V5-B1]`, `tests/test_x5v5_hipotesis.py`), y `scripts/X5V5_correr.py` (corre una hipótesis sobre todo el periodo con 3.000 USD y guarda curva, actualizaciones de niveles y eventos en `resources/x5/v5/{ACTIVO}/{H}/`, de principio a fin, sin tramo apartado (`[X5V5-R1]`); la carpeta se arma aparte y se renombra al final, y los errores técnicos van en `errores/`; `--rehacer H` y `--rehacer-todas` rehacen con el mismo `.py`, los mismos datos y el mismo código las hipótesis que siguen en formato anterior (traen carpeta `reservado/`), dejando la vieja en `{ACTIVO}/.previas/`; `[X5V5-B2]`, `tests/test_x5v5_correr.py`), y `scripts/X5V5_metricas.py` (métricas de cada corrida desde lo guardado: valor final, peor caída y cuánto duró, resultado por año, máximo de OA, compras, costo de spread y nivel de riesgo; criterio con versión: v4 (el de hoy, `[X5V5-F16]` y `[X5V5-F17]`) = el v3 con pesos `w_i = α_i / promedio(F_i)`, `α` = (1, ½, 1) (la peor caída pesa la mitad, los `α` se ven en el panel y en la ficha), y solo cuenta como mejor la que opera al menos 12 compras al año (`MIN_COMPRAS_ANIO`; en una hipótesis con variantes la regla es por combinación; las que operan menos quedan en el panel como "sin operar", detrás de las que operan); v3 (`[X5V5-D5]`) = `w1 · F1 − w2 · F2 − w3 · F3`, con `F1` = valor final / capital, `F2` = peor caída y `F3` = error estándar entre semillas, pesos `w_i = α_i / promedio(F_i)` con las combinaciones de cada activo, sobre todo el periodo y fijos en su ficha (las acciones con `w1` y `w2` propios fijados de nuevo el 2026-12-24 con sus combinaciones de hoy, `[X5V5-R2]`: sin semillas `F3` vale 0 y `w3` no pesa, y ANT, con una sola combinación con semillas, también queda con `w3` en 1; `peso_valor`, `peso_caida`, `peso_error`, `promedios_criterio` y `origen_pesos`; ver `[X5V5-R1]` en `docs/context/decisiones.md`), la mejor es la de mayor puntaje; tras un cambio de criterio, `X5V5_correr.py --realinear` rehace la corrida guardada si cambia la combinación ganadora; v2 era `ln(valor final / capital) − peor caída`; v1 biobjetivo, sin una sola mejor, las mejores son la frontera de valor final y peor caída; v0 = mayor valor final sin quemar la cuenta; `python scripts/X5V5_metricas.py --activo BTCUSD`; `[X5V5-B3]`, `tests/test_x5v5_metricas.py`; los componentes del criterio, hoy valor final y peor caída, están en `COMPONENTES` y se miran por separado en `scripts/X5V5_graficos.py`: un gráfico por componente y un plano por par con la frontera, `--hipotesis` para elegir, `tests/test_x5v5_graficos.py`); la hipótesis de referencia de BTCUSD (`X5/v5/hipotesis/BTCUSD/H000.py`) ya se corrió y terminó el aprendizaje en 1.091 USD con peor caída de 88,9 % (`[X5V5-B4]`, `tests/test_x5v5_h000.py`); H001 (Δ de 7 días, 4.135 USD y 78,9 %) y H002 (niveles al azar con 20 semillas: promedio 2.473 USD, desvío 994) cerraron el primer ciclo guiado (`[X5V5-D2]`): Δ de 7 días parece mejor que 24 horas pero falta medir la suerte de la grilla; `X5V5_hipotesis.py` y `X5V5_correr.py` aceptan variantes (`[X5V5-B5]`: `opciones` por decisión y hasta 5.000 corridas; desde el 2026-12-24, `[X5V5-R4]`, una hipótesis nueva lleva al menos 2.000 corridas (500 hasta `[X5V5-R8]`, 2026-12-29) y no pasa de 2 horas, según lo que tarda un backtesting en su activo, `SEG_BACKTESTING` en `X5V5_activos.py`; desde el mismo día, `[X5V5-R5]`, pasado ese tope la tanda no lanza corridas nuevas (se lanzan barajadas), analiza las combinaciones que terminaron y deja lo que faltó en `pendientes.json` y en la memoria, que lo muestra sola a la hipótesis siguiente; el simulador de X5 v4 y v5 es entre 1,3 y 3,5 veces más rápido con las mismas decisiones y los mismos números (`[X5V5-R6]`, `tests/test_x5v5_velocidad.py`; `SEG_BACKTESTING` se midió de nuevo en `[X5V5-R7]`, `X5/verificaciones_v5/R7/R7_medir.py`: BTCUSD 41 s, ETHUSD 46,5 s y las demás entre 0,5 y 4 s por corrida con 8 procesos); con niveles al azar cada combinación corre las semillas que elige la hipótesis (`d.semillas`, combinaciones por semillas hasta 5.000) y su puntaje es el del criterio sobre sus semillas; guardan `corridas.parquet`, `analisis.json` y la corrida completa de una sola; `--procesos`; `tests/test_x5v5_variantes.py`); y `scripts/X5V5_memoria.py` (memoria por activo en `resources/x5/v5/{ACTIVO}/memoria.json`: historial con todas las hipótesis y sus errores técnicos, mejor según el criterio vigente, lecciones —parten con las de X5_V4— y punto de reanudación; `reanudar` deja la memoria al día con el disco y dice si toca formular, correr o analizar, y un corte en cualquier paso retoma desde el último confirmado; `[X5V5-D1]`, `tests/test_x5v5_memoria.py`; `retirar` y `reponer` sacan del mapa una hipótesis mal formulada sin borrar su carpeta, y `mt.corridas` ya no la lista, `[X5V5-F10b]`; `repetidas` retira las repetidas (y les borra la carpeta), entre parecidas queda la de mejor puntaje y entre idénticas la de ID más reciente, `[X5V5-F12]`; `descartar` borra la corrida de las que quedan fuera de las 8 mejores de cada activo y deja su `H###.py` y su línea de la memoria, `[X5V5-F13]`; ambos corren solos al cerrar cada iteración, las repetidas primero), y `scripts/X5V5_panel.py` con la página `X5/v5/panel/` (`index.html`, `panel.css`, `panel.js`; `[X5V5-C1]`, `tests/test_x5v5_panel.py`): el script arma, activo por activo (uno roto queda con lo anterior y no frena a los demás), `meta.json`, `hipotesis.json`, `curvas.json` y `parametros.json` (evolución de A, factor_B, PERDIDA_MAX, tope, N y OA_max, `[X5V5-C8]`) en `resources/x5/v5/panel/datos/` desde lo guardado (todo el periodo) y la página los lee con `fetch` y dibuja una línea por hipótesis por cada componente de `COMPONENTES` (solo las 8 mejores según el criterio, cada una con su color (`[X5V5-F13]`); `puesto` y `color` los fija `X5V5_panel.py`, `[X5V5-C5]`), un plano por par, la tabla (con la confiabilidad del promedio de las semillas de cada hipótesis, `[X5V5-C3]`: `confiabilidad` en `X5V5_metricas.py`, `tol` en la ficha del activo) y la ficha (con la fórmula y la cuenta de cada número); se publica como página privada de claude.ai con `publish_files` (cada corrida nueva solo cambia `datos/`), `X5V5_panel.py` también dice qué falta publicar (huella por archivo en `publicacion.json`, `publicado --version V` tras `publish_files`; `[X5V5-C2]`, el paso de panel de la iteración lo hace la sesión del loop); el loop mismo (`[X5V5-D3]`): skill `.claude/skills/x5v5-loop/` con `scripts/X5V5_iteracion.py` (cierra una iteración sin tokens: corre, anota el análisis con los números, arma el panel y el resumen; solo formular la hipótesis gasta tokens, y publicar en claude.ai y avisar al celular son llamadas de la sesión) y `scripts/X5V5_resumen.py` (`resumen.md` por activo y regla de avisos con `resumen_cada` y `umbral_aviso_usd` de la ficha; un cambio de criterio o de pesos que mueve la mejor no avisa, solo una hipótesis analizada después, `[X5V5-G2]`; `tests/test_x5v5_iteracion.py`, `tests/test_x5v5_resumen.py`); modelos dentro de una hipótesis (`[X5V5-D7]`: una regresión lineal múltiple que decide `A`, molde en `X5/verificaciones_v5/D7/hipotesis/BTCUSD/H900.py`, `tests/test_x5v5_modelos.py`; solo entrenan con lo ya visto, reentrenan cada Δ y alargan la corrida 1,5 a 2,6 veces; `X5V5_correr.py` y `X5V5_iteracion.py` fijan `VECLIB_MAXIMUM_THREADS=1` porque con `fork` ajustar un modelo grande se caía con segmentation fault); `scripts/archivo_x5v5/` (`X5V5_validar.py`, `X5V5_brecha.py` y `X5V5_panel_reservado.py` con sus pruebas, archivados desde el 2026-12-23 por `[X5V5-R1]`: ya no hay tramo reservado que validar; no se usan, `README.md` de esa carpeta); `scripts/X5V5_g1_evidencia.py` (`[X5V5-G1]`, procedimiento en `docs/plans/x5v5_g1_prueba.md`: `inicio` y `corte` sacan una foto, `informe` junta desde el disco la evidencia de PA1 a PA4 y de dos loops a la vez, sin escribir en la memoria ni en el panel; `tests/test_x5v5_g1_evidencia.py`); el panel se arma con un candado (`X5V5_panel.armar`, `resources/x5/v5/panel/.panel.lock`) y `--activo X` rearma solo ese activo sin borrar a los otros; `scripts/X5V5_monitor.py` (monitor visual de los loops, `[X5V5-C13]`: página local en `X5/v5/monitor/` que sigue a `/ejecutar_loops` leyendo `resources/x5/v5/progreso.log` y `loop_vivo.json`; solo biblioteca estándar; comandos `iniciar`, `anotar`, `parar` y `estado`; no modifica ningún otro `X5V5_*`; diseño en `docs/plans/x5v5_monitor.md`, `tests/test_x5v5_monitor.py`); `scripts/X5V5_candado.py` (una sola sesión de loops a la vez, `[X5V5-C14]`: `tomar`, `soltar` y `estado`; `tests/test_x5v5_candado.py`); `scripts/X5V5_proximo.py` (qué activo sigue: menos hipótesis, después el que está subiendo, después el más antiguo, `[X5V5-C15]`; lo usan el paso 0 de `ejecutar_loops` y el `PRÓXIMO` del monitor; `tests/test_x5v5_proximo.py`); el resto sin código todavía. Desde el 2026-12-23 (`[X5V5-R1]`) el backtesting corre de principio a fin, sin tramo reservado: cada hipótesis se simula con todas las velas del activo y el loop ve todo el periodo (cada activo es independiente). Cada corrida usa los datos que haya hasta la última vela; si se actualizan, la siguiente toma los nuevos. En el TO DO solo hay dos secciones: `X5_V5` y `Otros` (ahí quedó X5_V4, con la demo de X1 que sigue corriendo).

### Principio: X4 y el X5 nuevo dependen de X0/X1, nunca duplican su lógica

X4 (backtesting) y el X5 nuevo nunca reimplementan el algoritmo de búsqueda de soportes de X0 ni la lógica de órdenes de X1 — siempre importan y llaman directamente sus funciones. Ejemplo: `X4_backtester.py` importa `_procesar_valor_N`/`_bt_warm_start` desde `X0_data_supports.py` y los usa tal cual. Un cambio algorítmico en X0/X1 se propaga automáticamente a X4/X5 por ese import — nunca hay que actualizarlo en dos lugares.

### Directorios de datos

| Carpeta | Contenido |
|---|---|
| `Data/` | Parquet OHLCV H1 por activo (`{VALOR}.parquet`) (BTCUSD, ETHUSD, TSLA, GOOGL, NVDA, AMZN, MSFT) — actualizados por X0, fuera de git |
| `Data_minuto/` | Parquet OHLCV M1 por activo, desde 2022 — usados por X4 para simulación intra-vela; se alimentan incrementalmente igual que `Data/`. Fuera de git (regenerables). |
| `Data_ticks/` | `{VALOR}.parquet` (DateTime, Bid, Ask), solo `VALORES_TICKS` y desde `FECHA_INICIAL_TICKS`; X0 agrega lo que falta desde el último tick. Fuera de git. |
| `resources/conjuntos_N/` | JSONs por activo — `{VALOR}_{N}.json` (soportes producción, leído por X1, flusheado cada `T_UPDATE_O0` min), `{VALOR}_{N}_bt.json` (cache bt: `{datetime: [soportes], ...}`) — generados, fuera de git |
| `resources/x0/` | `logs/` (JSONs de convergencia por combo) y `plots/` (FO, Soportes) — generados en Windows, fuera de git |
| `resources/x2/` | Scores fundamentales (`scores.json`), historial (`x2_history.json`), guard de día (`x2_last_run.json`) — generados en Windows, fuera de git |
| `resources/x3/` | Features técnicas por activo (`{VALOR}.csv`) — generados, fuera de git |
| `resources/x0/horarios/` | `{VALOR}.jsonl` (una foto por ciclo de X0, desde Windows) y `linea_base.json` (de las velas H1, desde el Mac) — fuera de git |
| `resources/x1/logs/` | `errores.log` (tracebacks) + `cambios_{VALOR}.jsonl` (últimos 1000 reemplazos O0/OE por activo, foto ANTES/DESPUÉS) + `eliminadas_broker_{VALOR}.jsonl` (OE que el bróker eliminó por su cuenta, ej. `[session closed]`, con ticket, soporte, motivo y horas) — generados en Windows, fuera de git |

---

## Conceptos clave del dominio

- **N (n_sizes)**: Cantidad de soportes a mantener activos por activo. Actualmente 180 para todos los activos (`n_sizes_ejecucion` en `config.py`).
- **M**: Número de precios candidatos evaluados por soporte en cada paso del optimizador (linspace equidistante entre soportes vecinos). Controla la granularidad de la búsqueda local — mayor M, barrido más fino pero más evaluaciones de FO por iteración.
- **Conjunto N**: Los N soportes óptimos elegidos por el algoritmo de optimización.
- **O0\* / OE / OA / OC** (progresión: `O0* > OE > OA > OC`): O0 = orden sobre un soporte que aún está por encima de precio − margen (`distancia_ok` de `crear_ordenes_espera` no se cumple todavía), a la espera de convertirse en OE / OE = Orden en Espera (buy limit colocada en un soporte, esperando que el precio baje hasta ella) / OA = Orden Abierta (posición activa; la OE fue ejecutada) / OC = Orden Cerrada (posición que ya cerró por trailing stop, PERDIDA_MAX o stop loss). El asterisco en O0\* indica que es un estado opcional: una orden puede pasar directo a OE sin haber estado nunca en O0 (ej. si su soporte ya nace fuera del margen). Con el modelo de ciclos temporales de X0 (ver Paso 4 más abajo), el conjunto de soportes visible para X1 se actualiza cada `T_UPDATE_O0` minutos, no en tiempo real — un soporte que el optimizador acepta en memoria recién inicia su progresión O0→OE en el siguiente flush a `resources/conjuntos_N/`.
- **Trailing Stop**: SL que sigue el precio hacia arriba para proteger ganancias.
- **Beta**: Riesgo por operación como % de cuenta.
- **T**: Ventana de días históricos usada para calcular soportes (default: 60).
- **lambda_ponderador**: Ponderador en la función objetivo que balancea calidad de soportes vs. dispersión entre ellos.

---

## Algoritmo de búsqueda de soportes (X0)

### Paso 1 — `calcular_distancias`
Para cada vela `i`, busca la vela más cercana a la izquierda y derecha cuyo rango `[Low, High]` *contenga* el `Low` (o `High`) de la vela `i`. La distancia temporal entre ambas velas queda en `Low_left / Low_right / High_left / High_right`. Velas con distancias grandes en ambas direcciones son extremos aislados, candidatos naturales a soporte/resistencia.

### Paso 2 — Scoring por vela (`obtener_df_extremos`)
- `y` (aislamiento): `Low_left + High_left + K * (Low_right + High_right)`
- `w` (recencia): `t^N_EXP`, donde `t ∈ [0,1]` normalizado; velas recientes pesan más.
- `v` (volumen): `Tick_Volume / Tick_Volume.max()`, normalizado a `[0,1]`; proxy de actividad/participación en ese nivel de precio (`Real_Volume` viene vacío en los CSV de MT5, así que se usa `Tick_Volume`).
- `f` (fuerza del rechazo): `1 - |Close - Open| / (High - Low)`, en `[0,1]`; proporción del rango de la vela que fue "mecha" en vez de cuerpo — una vela con cuerpo chico y rango grande indica que el precio visitó el extremo y fue rechazado con fuerza, señal de un nivel más respetado. Direccional-agnóstico (no distingue rechazo al alza/baja), consistente con cómo `y` ya combina aislamiento de `Low` y `High` en una sola señal.

### Paso 3 — Función objetivo (`calcular_FO`)
Se asigna cada vela al soporte más cercano del conjunto N. Luego:
- `h_dist = 1 - dist²/dist_max` (proximidad normalizada al soporte asignado)
- `z = producto de los factores activos en `parametros_soportes` (config.py)`: por defecto `y * w * h_dist * v * f`. El diccionario permite activar/desactivar cada uno para experimentar con el scoring sin tocar el código.
- `FO = mean(z) - LAMBDA * cv(H_n)`
  - `mean(z)`: calidad promedio de asignación (combinación de los factores activos: aislamiento, recencia, proximidad, volumen, fuerza del rechazo)
  - `cv(H_n)`: coeficiente de variación de las distancias entre soportes consecutivos, agregando P_mínimo = `min(Low)` y P_máximo = `max(High)` del período completo (desde `FECHA_INICIAL`) como anclas de borde — penaliza tanto que los N soportes se concentren en una zona del rango como que dejen un hueco grande entre el soporte extremo y el precio máximo/mínimo histórico (ej. una ruptura reciente que deja todos los soportes muy por debajo del nuevo precio)

### Paso 4 — Optimizador de búsqueda local (`nuevo_optimizador_2`)
En cada iteración, para cada soporte `i` del conjunto N:
1. Genera M precios candidatos equidistantes (linspace) entre los soportes vecinos `i-1` e `i+1`.
2. Evalúa la FO para cada candidato.
3. Si la curva FO(candidato) tiene forma de U invertida → ajuste cuadrático para hallar el máximo analítico exacto.
4. Si no → toma el candidato con mayor FO.
5. Salto: además evalúa `M_SALTO` candidatos repartidos en todo `[p_min, p_max]`, sin respetar a los vecinos, y se queda con el mejor entre el local y el salto. Así un soporte libre puede pasar a una zona que el conjunto no cubre (ej. bajo las OA tras una caída del precio); sin esto, los soportes quedaban encerrados entre sus vecinos y nunca cubrían precios nuevos.
6. Acepta el cambio si mejora la FO (sin umbral mínimo).

Las órdenes activas (OA) son soportes fijos del conjunto N: entran a la FO pero no se mueven ni limitan a los libres. No hay orden entre soportes que respetar; `dic_N` se reordena tras cada cambio aceptado solo para indexar.

Si ningún soporte mejora en la vuelta actual → expande a todos los soportes y reintenta. Si aún no hay mejora → convergencia.

En **backtesting (X4)**, corre hasta convergencia natural, los topes de seguridad `MAX_ITERS`/`MAX_CAMBIOS` o el tope de tiempo `X4_TIEMPO_MAX_BUSQUEDA_SOPORTES_MIN` (6 min por búsqueda, cold start incluido; la fase gruesa `M_COARSE` tiene su propio tope `X4_TIEMPO_MAX_FASE_GRUESA_MIN` = 3,6 min y la fina `M` usa lo que quede hasta los 6; al agotarse conserva la mejor solución hallada y no corre los barridos `M_AFINADO`). En **producción en vivo**, `nuevo_optimizador_2` recibe un presupuesto de tiempo (`tiempo_limite_s`) y corta al agotarse sin necesidad de converger — ver el modelo de ciclos temporales más abajo.

Versión activa: `nuevo_optimizador_2`.

### Producción en vivo: ciclos temporales (`T_UPDATE_O0` / `T_UPDATE_CICLO_X0`)

`_ciclo_activo` (un hilo por activo) corre en dos relojes anidados, sin relación con la convergencia del optimizador:

- **Ciclo `i`** — cada `T_UPDATE_CICLO_X0` minutos (60 por defecto): refresca data H1/M1 + X2 + X3, recalcula distancias (`_preparar_valor_N`) y arranca desde ahí con warm start (no reinicio aleatorio).
- **Bloque `j`** — cada `T_UPDATE_O0` minutos dentro de esa hora (15 por defecto): corre el optimizador con presupuesto de tiempo sobre la preparación vigente (`_bloque_valor_N`) y flushea el `conjunto_N` resultante a `resources/conjuntos_N/{VALOR}_{N}.json`, para que X1 lo lea.

El monitor en vivo muestra `[C {i} | A {j}] {valor}_{N}: ...` por combo — `C` (ciclo) y `A` (actualización). `j` se reinicia a 1 en cada ciclo nuevo.

`T_UPDATE_CICLO_X0` debe ser múltiplo exacto de `T_UPDATE_O0` — X0 valida esto al arrancar y corta con `sys.exit` si no se cumple. El paso de bloque a ciclo se dispara por conteo (`j` alcanza `y = T_UPDATE_CICLO_X0 / T_UPDATE_O0`), no por tiempo transcurrido, para que ningún bloque se corte a medio presupuesto por haber llegado a la hora.

### Warm start — solución inicial por combo (valor, N, t*)

Buscar los N soportes en `t` nunca parte de cero si el combo `(valor, N)` ya se resolvió en un `t* <= t`: esa solución es el punto de partida del optimizador. Aplica a X0 y X4:

| Modo | Fuente de la solución previa | `t*` |
|---|---|---|
| X0 producción | `resources/conjuntos_N/{VALOR}_{N}.json` | mtime del JSON |
| X0/X4 backtesting | `{VALOR}_{N}_bt.json` (cache indexado por datetime) | clave más reciente ≤ `t` |

`warm_start` (default `True`, parámetro de `_preparar_valor_N`/`_procesar_valor_N`): de dónde sale la solución inicial. `False` → puntos aleatorios.

---

## Parámetros del algoritmo — efecto de cada uno

Definidos en `scripts/config.py`, secciones "Calidad del algoritmo de búsqueda de soportes" (K/N_EXP/LAMBDA/M/M_COARSE) y "X0 producción en vivo: cadencia de ciclos" (T_UPDATE_O0/T_UPDATE_CICLO_X0). Valores listados = los usados en producción (no los defaults de las funciones, que pueden diferir).

### N — cantidad de soportes (`config.py`: 180 para todos los activos)
- **↑ N**: más cobertura del rango de precios y entradas más finas, pero capital más fragmentado por posición y mayor costo computacional (`calcular_FO` se llama del orden de N×M veces por iteración del optimizador).
- **↓ N**: posiciones más concentradas (mayor peso por entrada), optimización más rápida, cobertura más gruesa del rango.

### K = 1 — peso del aislamiento futuro vs. pasado en `y = Low_left + High_left + K*(Low_right + High_right)`
- **K = 1** (actual): el aislamiento hacia atrás (pasado) y hacia adelante (futuro respecto a la vela, no al presente) pesan igual.
- **↑ K**: prioriza velas cuyo nivel permaneció "intacto" mucho tiempo después de formarse — favorece niveles ya validados por el tiempo transcurrido.
- **↓ K**: prioriza el aislamiento previo a la formación de la vela — favorece el contexto que la originó por sobre su validación posterior.

### N_EXP = 1.3 — exponente de recencia en `w = t^N_EXP`, con `t ∈ [0,1]`
- **N_EXP = 1.3** (actual, convexo): los pesos crecen más que proporcionalmente con `t` — las velas recientes dominan la FO, las antiguas casi no influyen.
- **↑ N_EXP**: acentúa esa concentración en lo reciente — más reactivo a cambios de régimen, menos memoria del historial.
- **↓ N_EXP** (hacia 1, o cóncavo si <1): reparte el peso de forma más pareja entre todo el historial — más estable, menos sensible a movimientos recientes.

### M = 30 — candidatos evaluados por soporte en cada paso del optimizador
Genera M precios equidistantes (`linspace`) entre los soportes vecinos y evalúa la FO en cada uno.
- **↑ M**: barrido más fino entre soportes vecinos → más probabilidad de hallar el óptimo local exacto (o una buena base para el ajuste cuadrático), pero cada paso cuesta M evaluaciones de `calcular_FO` adicionales.
- **↓ M**: pasos más rápidos, pero candidatos más espaciados → más riesgo de saltarse el máximo real entre dos soportes vecinos.
- **`M_SALTO = 60`**: candidatos de salto por soporte libre, repartidos en todo `[p_min, p_max]` (resolución ~500 USD en BTC; el paso local entre vecinos afina después). `0` desactiva los saltos. Cuesta `M_SALTO` evaluaciones extra de FO por soporte y pasada.
- **`M_AFINADO = (100, 300)`**: solo en vivo. Si el bloque de `T_UPDATE_O0` converge con M antes de agotarse, repite el optimizador con estos M crecientes hasta agotar el tiempo (bt no lo usa).

### LAMBDA = 1/5 — penalización por dispersión desigual: `FO = mean(z) - LAMBDA * cv(H_n)`
- **↑ LAMBDA**: castiga con más fuerza que los soportes se amontonen en una zona del rango — empuja el conjunto N hacia una distribución más pareja en precio, aunque sacrifique algo de `mean(z)` (calidad de asignación).
- **↓ LAMBDA**: la FO se guía casi solo por `mean(z)` — permite que los soportes se concentren donde hay más "evidencia" (velas aisladas y recientes), aunque dejen huecos grandes en otras zonas del rango.

### T_UPDATE_O0 = 15 (minutos) — cadencia de flush del conjunto_N a `resources/conjuntos_N/` en producción
- **↑ T_UPDATE_O0**: X1 tarda más en ver soportes nuevos (progresión O0→OE más lenta), pero cada bloque le da más presupuesto de tiempo al optimizador antes de guardar → potencialmente mejores soportes por flush.
- **↓ T_UPDATE_O0**: X1 ve cambios más rápido, pero cada bloque optimiza menos tiempo antes de guardar.

### T_UPDATE_CICLO_X0 = 60 (minutos) — cadencia de refresco de data/X2/X3/distancias en producción
- **↑ T_UPDATE_CICLO_X0**: menos overhead de descarga/recálculo de distancias, pero los soportes se optimizan más tiempo sobre datos desactualizados entre refrescos.
- **↓ T_UPDATE_CICLO_X0**: datos más frescos con más frecuencia, pero más overhead de descarga + recálculo de distancias (el paso caro de `obtener_df_extremos`) por hora.

---

## Activos operados

```python
valores = ['BTCUSD', 'ETHUSD', 'TSLA', 'GOOGL', 'NVDA', 'AMZN', 'MSFT']
```

---

## Entorno

- Conda: `revenAI` (Python 3.11)
- Librerías clave: `MetaTrader5`, `yfinance`, `pandas`, `pyarrow`, `numpy`, `matplotlib`, `mplfinance`
- En Windows: requiere MT5 instalado y cuenta de broker configurada
- En Mac: desarrollo solo (MT5 no disponible en macOS)

---

## Convenciones de este proyecto

- `snake_case` para variables y funciones. `PascalCase` para clases.
- Archivos `.py` en producción. `.ipynb` solo para exploración visual de nuevos módulos.
- Parámetros clave centralizados en `config.py`.
- Archivos en `resources/conjuntos_N/`: `{VALOR}_{N}.json` es el único archivo de soportes (X0 escribe, X1 lee).
- Sin hardcodear rutas fuera de `config.py`.
- `docs/context/decisiones.md` registra decisiones técnicas relevantes.
- **Notación de órdenes (obligatoria)**: al hablar con Mauricio y en los documentos, usar siempre O0 / OE / OA / OC (definidos en "Conceptos clave del dominio") y las transiciones (O0→OE, OE→OA, OA→OC), no "orden pendiente", "posición abierta" ni "reponer".
- **Siglas técnicas**: siempre escribir el concepto completo primero y la sigla entre paréntesis después. Ej: Aprendizaje por Refuerzo (RL), Gradient Boosting (GB), Red Neuronal (NN). Nunca usar solo la sigla sin haberla definido antes en el mismo documento.

---

## TO DO

Ver [`docs/tracking/todos.md`](docs/tracking/todos.md).

## Otros/

Todo lo que no es foco operativo hoy vive en `Otros/` (guías git supersedidas, docs históricos, `Alginvesting_base/`, `prompts`). El X5 anterior vive aparte, en `X5_otros/` (local, fuera de git).

## Referencia base

`Otros/Alginvesting_base/` contiene la versión anterior (Windows, notebooks). Solo lectura. No modificar.

---

## Cambios recientes

Ver [`docs/tracking/records.md`](docs/tracking/records.md). Si solo se necesita contexto de los últimos cambios, leer las 3 últimas secciones (están al final del archivo, usa `Read` con `offset` cercano al total de líneas).

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
