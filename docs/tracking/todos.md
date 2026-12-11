## TO DO

**Convención de priorización**: cada ítem pendiente lleva `(I:x C:y H:z → score)` — Impacto, Complejidad de desarrollo, Habilitación, escala 1–10. `score = √(I × H) / C`. Dentro de cada sección los ítems se ordenan de mayor a menor score.

**Convención de labores** (en todo el archivo): cada ítem lleva, cuando corresponde, sub-líneas `Claude:` (lo que hago yo, en Mac) y `Mauricico:` (lo que ejecuta/decide Mauricico, típicamente en Windows con MT5/datos reales, o decisiones que le competen). Si uno de los dos no tiene labor en ese ítem, no se escribe esa línea.

**Etiqueta `[NW]`** (No Windows, 2026-12-07): el ítem se puede avanzar en el Mac sin esperar ni depender de la demo de X1 en Windows (sus labores no piden ejecutar ni leer nada de Windows). Las `[dep: ...]` siguen mandando: un `[NW]` con dependencias sin cerrar sigue bloqueado.

**Sección main** (`/todos main`): X5_V4

### Prioridad_0

### X1 — Robustez y estabilidad

- [x] **Agrupar prints de órdenes ejecutadas/eliminadas**: en vez de un print por orden, mostrar resumen por activo: `{valor}: {h} órdenes ejecutadas (o eliminadas) desde {min_precio} hasta {max_precio}`.
  - Claude: implementar el agrupador de prints en `X1_trading.py`.
  - Mauricico: ejecutar X1 en Windows y confirmar el formato agrupado en vivo.

### X4 — X4_backtester.py

> Plan de implementación: [`docs/plans/x4_plan.md`](../plans/x4_plan.md)

- [ ] **X4: usar los minutos reales cuando se requiera**: hoy `_bloque_m1` toma 60 minutos al azar; usar los de esa hora (pasar la clase `Minutos` de `X4_v4_recolector` a X4 y que X4_v4 la importe). Revisar también `_necesita_intravela`: solo mira OE y OA, no los soportes en O0 que en la misma hora pueden pasar a OE y a OA. Efecto del azar (simulador, febrero 2025): +884 USD contra -1.449 con minutos reales. Los resultados del piloto cambian. (I:8 C:2 H:7 → 3.74)
  - Claude: implementar y verificar que la copia de X4 sobre el simulador dé diferencia 0.
  - Mauricio: decidir si cambia también el criterio de cuándo usar minutos.
- [ ] **X4.py**: implementar según `docs/plans/x4_plan.md`. Config, estructura de carpetas, lógica de trading y secuencia de fases ya documentadas. (I:9 C:8 H:9 → 1.13)
  - Claude: implementar `X4_backtester.py` completo según el plan (config, estructura de carpetas, lógica de trading, fases).
  - Mauricico: ejecutar el backtester en Windows con datos reales y validar resultados.

### X5 — versión nueva, limpia y desde 0

> El X5 anterior (macrobrain, X5_alt y X5_alt_v2, con todos sus códigos y documentos) vive en `X5_otros/`: carpeta local, ignorada por git, que **no está en GitHub**. Sus TO DOs quedaron en `X5_otros/docs/tracking/todos_x5.md` y sus ítems cerrados en `X5_otros/docs/tracking/done_x5.md`. Nada de eso se retoma sin decidirlo en esta sección.
> Carpeta de trabajo de X5, en git: `X5/`. **Plan vigente: [`X5/x5_informe.pdf`](../../X5/x5_informe.pdf)** (fuente `x5_informe.tex`, 17 págs: diagnóstico, embudo de tres niveles, escalera del dinamismo, 7 fases y 4 bifurcaciones). **Contexto consolidado de `X5_otros/`: [`X5/contexto_x5.md`](../../X5/contexto_x5.md)** (para no volver a abrirla). `X5/X5_v3.md` y `x5_v3_informe.pdf` quedan como respaldo de números y métodos.
> **Decisiones de Mauricio (2026-11-22)**: (1) objetivo híbrido: ganancia semanal pareada como filtro rápido y retorno total de la cuenta continua como vara final; (2) X5 solo vale si hay dinamismo (la mejor estática es el rival a vencer, no una meta); (3) Mac casi dedicado, 30 o más horas de cómputo por semana.
> **En esta sección el orden de abajo ES el orden de ejecución** (no se prioriza por score). Cada ítem lleva `[dep: ...]`; si al empezar uno falta alguna dependencia sin marcar `[x]` en `done.md`, advertirlo y no avanzar con ese ítem. Las fases 2, 3, 4 y 5 terminan en una **bifurcación** (rama A/B/C): el criterio se anota en `decisiones.md` *antes* de correr la fase.
> **Backtester (X4) y X5 se coordinan**: `scripts/X4_backtester.py` se puede importar desde el 2026-11-24 (el piloto `[X5-P]` le sacó `x5_demo`), pero su modo `--x5` sigue roto. El resto del cambio de X4 se diseña junto con el motor de repetición de X5 (`[X5-4]`) y se implementa con él (`[X5-5]`), para que X5 llame a X4 sin duplicar su lógica. Para relanzar el orquestador antiguo de ventanas: `PYTHONPATH=scripts:X5_otros/scripts:X5_otros/Otros/scripts`.

- [ ] [NW] **[X5-1] Revisar el informe y el contexto de X5 y decidir** (primer pendiente, de Mauricio): leer `X5/x5_informe.pdf` (rehecho el 2026-12-09 con lo de la v4, 8 páginas: la sección 6 trae la decisión de fondo y las 9 decisiones de noviembre con su estado y una recomendación) y repasar `X5/contexto_x5.md` (§6 es la tabla rescatar/adaptar/descartar; §9, los residuos en archivos compartidos). Decidir si X5 sigue siendo "dinamismo o nada", qué se archiva, qué se respalda y qué techo de riesgo se usa. (I:9 C:4 H:10 → 2.37) [dep: —]
  - Claude: **hecho el 2026-11-22**: revisión completa de `X5_otros/` y `X5/`, informe de 17 páginas y contexto consolidado. **Rehecho el 2026-12-09**: informe nuevo de 8 páginas (reemplaza al de noviembre, que sigue en git: `git show ee0f056:X5/x5_informe.tex`).
  - Mauricio: **leer el informe nuevo (pendiente)**; responder la decisión de fondo (¿X5 sigue siendo "dinamismo o nada"?) y las decisiones 1 a 9 de la sección 6 (qué se archiva, respaldo de `X5_otros/`, X4 coordinado con X5, tope de riesgo, bloque intocable, spread, pérdida máxima, orden de la escalera, prioridad de activos) y pedir los cambios que quiera.
- [ ] [NW] **[X5-2] Respaldo de `X5_otros/` y archivo de las piezas rescatadas**: respaldar `X5_otros/` fuera del Mac (lo irrecuperable: `resources/x5_alt/q5/`, 104 MB, y los PDF) y copiar a `X5/archivo/` las piezas que Mauricio apruebe en `[X5-1]` (§6 de `contexto_x5.md`). (I:7 C:2 H:8 → 3.74) [dep: X5-1]
  - Claude: copiar a `X5/archivo/` las piezas aprobadas y dejar un índice.
  - Mauricio: respaldar `X5_otros/` en un disco externo o la nube antes de moverlo o borrarlo.
- [ ] [NW] **[X5-3] Pre-registro: objetivo, umbrales y bloque intocable**: escribir en `decisiones.md` el objetivo híbrido con sus umbrales (pérdida en la cola y caída máxima de la cuenta continua), el bloque de confirmación intocable (propuesta: desde 2026-04-01), si se cobra spread, qué hacer con la pérdida máxima, la prueba del candidato nulo (debe pasar menos del 10 % de las veces) y la estructura de carpetas (`scripts/X5_*.py`, `X5/`, `resources/x5/`). (I:8 C:2 H:9 → 4.24) [dep: X5-1]
  - Claude: redactar el pre-registro con los criterios de cada fase y la plantilla del Anexo B del informe.
  - Mauricio: fijar los umbrales y la fecha del bloque intocable.
- [ ] [NW] **[X5-4] Diseño conjunto X4 ↔ motor de X5 (sin tocar código)**: especificar en un documento corto qué debe cambiar en `X4_backtester.py` y qué hace el motor nuevo de X5, para que se coordinen y X5 no duplique lógica de X0/X1/X4: quitar el modo `--x5` (el `import x5_demo` ya se sacó en `[X5-P]`); absorber `SOPORTES_PRECALCULADOS`, `fecha_fin` y `scripts/X5_piloto.py`; exponer como funciones importables la *búsqueda de soportes* y la *operación de una semana* por separado; conservar `R_TOPE_OA`, semillas (`SEMILLA_INTRAVELA`, `SEMILLA_BUSQUEDA`) y el tope de tiempo de la búsqueda; spread opcional al llenar; contrato de `construir_cfg`; banco de soportes indexado por `N`, `K`, `N_EXP` y `LAMBDA`; cuenta continua con soportes del banco. Incluye qué partes del modo `--x5` se borran y cómo se verifica que el modo por versión sigue funcionando. (I:9 C:3 H:10 → 3.16) [dep: X5-1, X5-3]
  - Claude: leer `X4_backtester.py` completo y entregar el diseño (interfaz, qué se quita, qué se agrega, pruebas) para aprobación.
  - Mauricio: aprobar o ajustar el diseño antes de que se escriba una línea.
- [ ] [NW] **[X5-5] Reparar X4 e implementar el motor de repetición (Fases 0b y 1)**: aplicar el diseño de `[X5-4]`: X4 funciona sin el modo `--x5`; motor `buscar_soportes` / `operar_semana(valor, t*, soportes, config, semilla)`; reproducir 20 ventanas con su configuración guardada (error menor a 0,01 USD); medir el ruido (dos semillas de la intra-vela en 20 `t*`, búsqueda repetida en 10 `t*`); spread opcional; registro CSV. Criterio: `import X4_backtester` funciona, una corrida corta reproduce un resultado conocido y cada semana-configuración cuesta de 2 a 4 s. (I:10 C:6 H:10 → 1.67) [dep: X5-4]
  - Claude: implementar X4 + motor y sus pruebas (causalidad y reproducción).
  - Mauricio: correr en Mac (`caffeinate -i`) la validación de reproducción y de ruido.
- [ ] [NW] **[X5-6] Residuos del X5 anterior en archivos compartidos**: borrar el bloque del macrobrain de `config.py` (líneas 336 a 441), reescribir comentarios de `X0_data_supports.py`, recortar `docs/plans/documentacion.html` y `algoritmos.tex` a X4, actualizar `vision.md`, `CLAUDE.md` y los planes de X2/X3/X4 (detalle en `contexto_x5.md` §9). (I:4 C:3 H:4 → 1.33) [dep: X5-5]
  - Claude: limpiar sin tocar las bitácoras (`records.md`, `decisiones.md`, `prompts.md`, `done.md`).
- [ ] [NW] **[X5-7] Fase 2 — ¿Cuánto vale X0 frente a una grilla pareja? (bifurcación I)**: en 20 a 40 `t*` de BTCUSD y TSLA, comparar soportes de calidad de producción (búsqueda encadenada) con la grilla de las ventanas: desigualdad de las distancias y resultado de la estática en pares. Ramas: I-A (X0 ≈ grilla: banco sintético), I-B (X0 > grilla: banco de producción, 24 a 40 h por valor), I-C (según el activo). (I:9 C:5 H:9 → 1.80) [dep: X5-5]
  - Claude: preparar y analizar el experimento y proponer la rama con su evidencia.
  - Mauricio: dejar corriendo el cómputo (10 a 20 h) y elegir la rama.
- [ ] [NW] **[X5-8] Fase 3 — Unidades de mercado y mejor estática (bifurcación II)**: pasar `A`, `B` y la pérdida máxima a unidades de ATR y las variables de estado a tiempo (días de mercado); barrido factorial de operación sobre el banco (unas 100 configuraciones × 240 semanas); cuenta continua (nivel 2) para los 10 a 20 finalistas y la etiqueta de cohorte. Entrega la mejor estática por activo (con su meseta) y deja probado D1. (I:10 C:7 H:9 → 1.36) [dep: X5-7]
  - Claude: adaptar `x5_alt_variables.py` (ventanas en tiempo, sin fundamentales) y correr el barrido.
  - Mauricio: elegir la rama II (mejora, paisaje plano o estática actual ya óptima).
- [ ] [NW] **[X5-9] Fase 4 — La escalera del dinamismo (bifurcación III)**: probar D1 a D6 con pre-registro, contraste pareado por semana, bloques con purga y control de comparaciones múltiples; orden propuesto D1, D4, D2, D3, D5. Ramas: III-A (hay heterogeneidad: política mínima), III-B (no: subir de peldaño y, si se agota, replanteo), III-C (solo en un tipo de activo). (I:10 C:8 H:8 → 1.12) [dep: X5-8]
  - Claude: ejecutar cada peldaño con su criterio y su criterio de abandono.
  - Mauricio: elegir la rama III; si la escalera se agota, decidir cuál de los replanteos del §6 del informe seguir.
- [ ] [NW] **[X5-10] Fase 5 — Examen y riesgo (bifurcación IV)**: los finalistas pasan al nivel 3 (X4 continuo con X0 real, spread y bloque intocable, una sola vez); media pareada contra la mejor estática con intervalo del 90 % sobre 0, cola no peor en más de 10 % y sin peor caída máxima; decidir la pérdida máxima y el tope de Órdenes Abiertas como política de riesgo. (I:10 C:5 H:8 → 1.79) [dep: X5-9]
  - Claude: correr el examen y registrar cuántas evaluaciones se hicieron.
  - Mauricio: decidir la promoción.
- [ ] **[X5-11] Fase 6 — Puente a demo**: solo para lo validado: publicar por valor con el patrón del publicador anterior (archivo atómico, respaldo a `config.py`, registro JSON Lines) y tope de Órdenes Abiertas en X1 sobre cuenta virtual; pruebas en Windows (`history_deals_get`); demo hacia adelante de al menos 4 semanas. (I:8 C:7 H:5 → 0.90) [dep: X5-10]
  - Claude: implementar la lectura en X0/X1 sin duplicar lógica.
  - Mauricio: probar en Windows y dejar correr la demo.
- [ ] **[X5-12] Extender a los otros 5 valores**: actualizar `Data/` y `Data_minuto/` desde Windows y repetir las fases 2 a 5 para ETHUSD, GOOGL, NVDA, AMZN y MSFT (acciones con 7 a 10 velas por día: ventanas en días de mercado). (I:6 C:4 H:4 → 1.22) [dep: X5-8]
  - Mauricio: actualizar los datos desde Windows.
  - Claude: correr las fases por valor.


### X5_V4 — plan de la propuesta v4

> **Documentos**: propuesta manuscrita [`X5/X5V4.pdf`](../../X5/X5V4.pdf) (transcripción `X5V4_transcripcion.pdf`) y respuesta [`X5/X5V4_v2.pdf`](../../X5/X5V4_v2.pdf). Pruebas: `X5/verificaciones_v4/`. El plan vigente es esta sección (el informe v2 quedó atrás en tope, minutos y spread).
> **Se resuelve en orden secuencial** (A1, A2, …); cada ítem lleva `[dep: ...]`. Se superpone con la sección X5 (`[X5-4]`, `[X5-5]`, `[X5-7]`), que no se modifica hasta que Mauricio decida si sigue vigente.
> **Decisiones tomadas (2026-11-28 y 29)**: una sola receta de órdenes para X1 y el simulador, y **X1 manda**; no se cambia cómo se imita al bróker (sin cambiar precio de compra en un salto ni de cierre por pérdida máxima; en un salto se compran todas las OE cruzadas, al precio más bajo de ellas); **spread = 0** por ahora; minutos solo cuando son necesarios, con un tramo al azar ajustado a la hora; objetivo = cambio del valor de la cuenta (ΔP&L), no ΔP&L + Δcerrado; `P_max` = `max(High)` (**hecho** en X0, sin commit); `N` de 40 a 180; `A` de 1 a 20 (mínimo 1, decidido por Mauricio el 2026-12-02 en `[A3b]`); tope de posiciones como **fracción 0,5 a 1, más el caso sin tope**; `t2` hasta `tF − T`; velas trasladadas multiplicando; `T` = 365 días (era 1 mes; configurable en `scripts/X5_sampleo_config.py`, que reúne también los rangos de los 8 parámetros C1); guardar todo lo necesario. Todo parte con BTCUSD.

> **Orden de trabajo (2026-12-04)**: el objetivo es biobjetivo, no quemar la cuenta y ganar lo más posible (`decisiones.md`, `P4_resultados.md`); el estado del mercado no ayuda a cambiar los parámetros (`P1_resultados.md`). Se parte en demo con `NIVEL_RIESGO` = 10 (tope 0,85) y pérdida máxima 250, y Mauricio lo sube por pasos (`P3_resultados.md`: la quema empieza sobre tope 1,0).
> 1. `[P3]` **hecho** (2026-12-04). 2. `[P2]`: X1 con tope (rama aparte). 3. `[F5]` **hecho** (2026-12-07, probado en Windows y unido a `master`). 4. `[P5]` demo (mientras corre, en el Mac: `[P7]` zonas con 180 soportes y `[P6]` demo contra simulador). 5. `[F4]` otros activos. 6. `[Q1]` a `[Q3]` **hechos** (2026-12-08): el dinamismo según la cuenta no le ganó a la fija y se descartó (`Q_resultados.md`); `[Q4]` descartado. Redes y soportes: `X5_V4_pausa`.

**Fase P — Llevar a demo lo que ya sabemos**

- [ ] **[X5V4-P5] Demo: observar y subir el tope por pasos**: con X1 en demo (BTCUSD), mirar cada semana: valor de la cuenta, cuántas Órdenes Abiertas hay contra el cupo, caída máxima y si se acercó a la mitad del capital. Mauricio sube `NIVEL_RIESGO` de config.py por pasos (parte en 10, tope 0,85; plan: hasta unos 26, tope 1,4) cuando pasen 4 semanas sin acercarse al colchón; zonas en `config.py` (verde 0–14, amarilla 15–28, roja 29+). Pasar a cuenta real solo si Mauricio lo decide (la simulación no mostró quema hasta nivel 14). (I:9 C:2 H:7 → 3.97) [dep: X5V4-P2, X5V4-P3]
  - Claude: dejar la lista de qué mirar y el criterio de cada paso; revisar los resultados que traiga Mauricio. Lista y criterios hechos el 2026-12-05 en [`docs/plans/x5v4_p5_demo.md`](../plans/x5v4_p5_demo.md) (umbrales propuestos, falta tu aprobación); falta revisar resultados. En cada zip, mirar también los errores sueltos de MT5 que el chequeo no cuenta (en P2w: 4 con retcode 10013 al eliminar OE y 2 con 10011 al mover el SL en 63 h; X1 siguió sin problema).
  - Mauricio: antes de partir, en Windows, con `master` ya con `[X5V4-P2]` y `[X5V4-F5]`: en `scripts/config.py` volver `TOPE_OA_FRACCION` a `0.5 + 3.5 * NIVEL_RIESGO / 100` (en P2w estaba en `0.2` para forzar cupo 2; deja `VALORES = ['BTCUSD']`, sin commitear, y no uses `git restore`), reiniciar `python scripts/X1_demo.py correr` y anotar la fecha de partida (F5 ya está probado y en `master`): desde ahí cuentan las 4 semanas. Luego dejar correr la demo y decidir el paso a real.
- [ ] [NW] **[X5V4-P7] Rehacer las zonas de riesgo con 160 a 180 soportes**: las zonas de `NIVEL_RIESGO` (`config.py`, `P3_resultados.md`) promedian N de 40 a 180 y el robot usa 180. Con 160 a 180 soportes, en la zona verde "baja de la mitad" pasa de 13 % a 27 % y la quema de la amarilla de 1,3 % a 10,7 % (`X5/verificaciones_v4/informe_historia_cifras.py`). Recalcular las zonas solo con N de 160 a 180 usando las tres tandas (`BTCUSD_s0`, `s1` y `s2`, esta última sin analizar), ver si el nivel 10 (tope 0,85) sigue en verde y si el plan de subir hasta unos 26 cambia. Escribir el criterio antes de calcular. (I:9 C:3 H:6 → 2.45)
  - Claude: calcular la tabla de zonas con N de 160 a 180, compararla con la actual y proponer los cambios en `config.py` y en los umbrales de [`docs/plans/x5v4_p5_demo.md`](../plans/x5v4_p5_demo.md).
  - Mauricio: aprobar el criterio y, si las zonas cambian, decidir si cambia el plan de la demo.
- [ ] **[X5V4-F4] Otros activos**: repetir el proceso (recolección, `14_biobjetivo.py` y demo) para los demás (requiere datos actualizados desde Windows). (I:7 C:3 H:3 → 1.53) [dep: X5V4-P2, X5V4-P3]
  - Claude: repetir el proceso.
  - Mauricio: actualizar `Data/` y `Data_minuto/`.
- [ ] **[X5V4-P6] Comparar la demo con el simulador en los mismos días**: en menos de 4 días de demo hubo 68 ventas (42 el primer día) y el simulador promedia unas 3 al día; no se sabe si fue el mercado o una diferencia entre simulador y robot. Correr `X4_v4_recolector` sobre los mismos días con los soportes y parámetros de la demo y comparar ventas, Órdenes Abiertas máximas y valor de la cuenta con `deals.csv`, `ordenes.csv` y `equity_demo.csv` de los zips (`resources/x1/entrega/`). Puede partir con los zips ya entregados y repetirse con más semanas. Mirar también spread y swap reales (el simulador los pone en 0; en esas 68 ventas el bróker no cobró swap ni comisión). (I:8 C:5 H:7 → 1.50)
  - Claude: ver si los soportes de esos días se pueden reconstruir con `cambios_BTCUSD.jsonl` (el archivo de soportes se pisa cada 15 minutos y los zips no lo traen); si no, agregar a `X1_demo.py` una copia horaria de los soportes. Luego correr el simulador y comparar.
  - Mauricio: si hace falta la copia horaria, llevarla a Windows sin romper el conteo de las 4 semanas de `[X5V4-P5]` (Claude da las instrucciones antes de reiniciar la demo), y actualizar `Data_minuto/` con esos días.
- [ ] **[X5V4-F6] Acciones: ¿los fundamentales explican cuánto invertir?**: idea de Mauricio (2026-12-07). En BTCUSD el estado del mercado no ayudó (`P1_resultados.md`), pero en acciones el score fundamental de X2 (`[0,1]`, `resources/x2/`) podría explicar si conviene invertir fuerte, débil o no invertir (tope de Órdenes Abiertas, `A`, pérdida máxima o apagar el activo por un tiempo). Entrenar solo para acciones (TSLA, GOOGL, NVDA, AMZN, MSFT) con los fundamentales como variable de entrada. Antes de entrenar, mostrar con un análisis estadístico que el fundamental se relaciona con el resultado (ganancia, caída máxima, casi quemar) y escribir el criterio antes de calcular, igual que en `[X5V4-Q1]`. Ojo: solo sirve si hay fundamentales con su fecha real (sin mirar el futuro) en todo el periodo recolectado. (I:8 C:6 H:5 → 1.05) [dep: X5V4-F4]
  - Claude: ver cuánta historia puntual de fundamentales hay (`x2_history.json`), proponer el análisis y el criterio, y si pasa, entrenar con el mismo esquema de las redes pausadas (`X5V4_tablas.py`) y comparar contra la fija por activo.
  - Mauricio: aprobar el criterio y traer desde Windows el historial de X2 si falta aquí.

### X5_V4_pausa — redes, estado y soportes (en pausa)

> **En pausa desde el 2026-12-04**: `[P1]` mostró que el estado del mercado no cambia la mejor configuración rápida en BTCUSD (4 años). Se retoma solo si `[P3]` u otros activos muestran señal de estado. Desde el 2026-12-10 la evaluadora también perdió en la ronda 3 de `[C4]`; se repite `[C4]` con un activo nuevo (acción, p. ej. TSLA). Las tablas de entrenamiento ya están hechas (`[B3]`, `scripts/X5V4_tablas.py`).

- [ ] [NW] **[X5V4-C4] Red evaluadora**: red neuronal de propagación hacia adelante (FFNN) `(s_t, h_t, y_t) → z_{t+T}` (ΔP&L y, como apoyo, mayor caída). Recibe también `s_t` y `h_t`, no solo `y_t`. Debe ganarle al modelo simple de `[C2]` fuera de muestra. (I:10 C:5 H:9 → 1.90) [dep: X5V4-C3]
  - Claude: **hecho el 2026-12-07** (`X5/verificaciones_v4/19_c4_evaluadora.py`, resultados en `C4_resultados.md`): la red empata en ΔP&L (R² 0,377 contra 0,374) y pierde en mayor caída (0,212 contra 0,266) y casi quemar (AUC 0,783 contra 0,832); por el criterio escrito antes, no gana. Dentro de una iteración ordena las 5 configuraciones casi igual que los árboles. Recomendación: detener la sección aquí.
  - Claude: **ronda 3 hecha el 2026-12-10** (`X5/verificaciones_v4/21_c4_ronda3.py`, criterio anotado antes en `decisiones.md`, resultados en `C4_resultados.md`): con `alpha` 10, 30 y 100 y elección anidada por tiempo la red empata en ΔP&L (R² 0,3739 contra 0,3741) y pierde en mayor caída (0,156 contra 0,266) y casi quemar (AUC 0,789 contra 0,832); no gana, y ningún ajuste de la grilla cumple el criterio ni mirando afuera. Por lo decidido, la sección de redes se detiene y este ítem se repite con un activo nuevo (acción, p. ej. TSLA) cuando `[X5V4-F4]` tenga sus datos.
- [ ] [NW] **[X5V4-C5] Red decisora (tu "backpropagation desde adelante al centro")**: `s_t → y_t` = (`A`, `factor_B`, `PERDIDA_MAX`, tope), con salida en forma de S para respetar mínimo y máximo y un límite de cuánto cambia por paso (tu función `f_p`). Se entrena a través de la evaluadora congelada, promediando los `m` escenarios por igual (`[B5]` descartado: los pesos por parecido no le ganaron a la fija) y castigando los peores. (I:10 C:6 H:8 → 1.49) [dep: X5V4-C4, X5V4-B5, X5V4-C1d, X5V4-C1e]
  - Claude: implementar y entrenar.
- [ ] [NW] **[X5V4-C6] Verificar con el simulador, no con la red**: correr en `X4_v4` lo que la decisora elige, fuera de muestra, contra la mejor fija y el modelo simple. Si no les gana, no hay dinamismo. (I:10 C:3 H:8 → 2.98) [dep: X5V4-C5]
  - Claude: correr y reportar.
  - Mauricio: decidir si se pasa a los soportes.
- [ ] [NW] **[X5V4-D1] Aprender qué soportes sirven**: desde `(s_t, h_t, y_t)` y `η_t` (o cada nivel, según `[B3]`) al resultado. (I:10 C:6 H:8 → 1.49) [dep: X5V4-C6]
  - Claude: entrenar y comparar las dos formas.
- [ ] [NW] **[X5V4-D2] Construir `η_t*`**: el conjunto óptimo y ordenado (`p^j < p^{j+1}`) según el modelo, con escenarios, castigo de la cola y tope de exposición (sin él, todo se amontona en el mejor nivel). (I:9 C:5 H:7 → 1.59) [dep: X5V4-D1]
  - Claude: implementar y verificar en `X4_v4`.
- [ ] [NW] **[X5V4-D3] ¿Mueren X0 y `G_slow`?**: `η_t*` contra X0, grilla pareja y soportes al azar, en meses fuera de muestra. (I:9 C:3 H:8 → 2.83) [dep: X5V4-D2]
  - Claude: comparar y recomendar.
  - Mauricio: decidir si X0 sigue, cambia o se retira.
- [ ] [NW] **[X5V4-D4] Solo si X0 sigue: parámetros lentos y eficiencia**: red `s_t → [N, K, λ, N_EXP]` y mejora de X0 ("mejor función objetivo (FO) en menos tiempo", tu posdata): primero arreglar la FO (hoy premia la grilla pareja), luego programación dinámica, y medir el impacto en dinero. (I:7 C:6 H:5 → 0.99) [dep: X5V4-D3]
  - Claude: proponer el rediseño y medirlo.
  - Mauricio: aprobar.
- [ ] [NW] **[X5V4-E1] Ritmos C0, C1 y C2**: fijar `paso_c0` y `paso_c1` (múltiplos); `t % paso_c0 == 0 → C0`, `elif t % paso_c1 == 0 → C1`, `else → C2`. C2: solo parámetros rápidos; C1: además soportes nuevos con los lentos vigentes; C0: además lentos nuevos. Revisar si lo rápido necesita un `T` más corto (3 a 7 días). Ojo: aquí C0–C2 son momentos, no las antiguas clases de parámetros. (I:8 C:2 H:8 → 4.00) [dep: X5V4-D3]
  - Claude: medir el efecto de distintos pasos.
  - Mauricio: decidir.
- [ ] [NW] **[X5V4-E2] Examen con cuenta continua**: toda la política operando seguida, contra la configuración actual y la mejor fija; tramo intocable una sola vez; ver sensibilidad al spread, hoy en 0. (I:10 C:5 H:7 → 1.67) [dep: X5V4-E1]
  - Claude: implementar y reportar.
  - Mauricio: decidir si pasa a producción.
- [ ] [NW] **[X5V4-F1] X1 usa la receta**: mismas órdenes que antes (pruebas de `[A1]`), en rama aparte. Actualizar `CLAUDE.md`, que hoy dice que X4 no reimplementa la lógica de X1. (I:8 C:4 H:7 → 1.87) [dep: X5V4-E2]
  - Claude: cambiar X1 y mostrar las pruebas.
  - Mauricio: aprobar antes de unir a `master`.
- [ ] **[X5V4-F3] Parámetros dinámicos a X1, demo y real**: publicar las decisiones para que X1 las lea (con respaldo a `config.py`), probar en cuenta demo y recién después en real. (I:9 C:4 H:6 → 1.84) [dep: X5V4-F1]
  - Claude: implementar la publicación y la lista de qué mirar.
  - Mauricio: correr en Windows en demo y confirmar el paso a real.

> **Dónde queda cada idea del documento**: p1: `s_t` → B1; límites y suavidad `f_p` → C5; `G_slow`/`G_fast` → C5 y D4. p2: ritmos → E1; `s_t → y_t` → C5; `y_t → z` → C4. p3: objetivo → C1; `h_t` → B2; `m` escenarios y riesgo → C3 y C5; distribución de `z*` y `y*` → C3. p4: C1 con X0 → E1; eficiencia de X0 y red de lo lento → D4; retropropagación → C4 y C5. p5: soportes al azar → A4; `η_t` óptimo → D1 y D2. p6: `t0`, `t1`, `tF`, `t2` → A4. p7: traslado y sampleo → A4; sobreajuste → B4; `T` → A4 y E1. p8: negativo → A2; 3.000 y cerrado 0 → A4; muerte de X0 → D3; inicializar una iteración → A4.

### Backlog

- [ ] Evaluar compatibilidad de librería MT5 en macOS — si se resuelve, simplifica mucho el flujo Mac↔Windows. (I:6 C:3 H:5 → 1.83)
  - Claude: investigar si existe soporte oficial o no oficial de `MetaTrader5` para macOS.
  - Mauricico: decidir si vale la pena migrar el flujo si se confirma compatibilidad.
- [ ] Revisar con Mauricio la lógica de scoring de `calcular_FO` — ya se agregaron `v` y `f` (lo de mayor impacto); queda pendiente discutir ajustes menores (ej. `h_dist` por volatilidad, conteo de retests) (I:2 C:3 H:2 → 0.67)
  - Claude: preparar el análisis de los ajustes menores propuestos (`h_dist` por volatilidad, conteo de retests).
  - Mauricico: discutir y decidir cuáles implementar.

### Definir si hacer

Ítems válidos técnicamente pero cuyo valor real no está claro. Antes de implementarlos hay que decidir si efectivamente tienen sentido.

- [ ] Separar descarga de datos en módulo independiente (hoy está en X0) (I:4 C:5 H:4 → 0.80)
  - Mauricico: decidir si vale la pena separar este módulo antes de implementarlo.
- [ ] **S7 — Criterio de parada por tasa de mejora**: agregar criterio adicional en `nuevo_optimizador_2` — si el promedio de las últimas `VENTANA_MEJORAS=10` mejoras aceptadas < `EPSILON_TASA=1e-6`, declarar convergencia aunque queden soportes sin evaluar. Complementa (no reemplaza) el criterio binario actual. Impacto principalmente cuando `delta_inicial` es muy pequeño. (I:1 C:2 H:1 → 0.50)
  - Mauricico: decidir si implementar este criterio adicional en `nuevo_optimizador_2`.

---
