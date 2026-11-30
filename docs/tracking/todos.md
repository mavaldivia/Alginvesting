## TO DO

**Convención de priorización**: cada ítem pendiente lleva `(I:x C:y H:z → score)` — Impacto, Complejidad de desarrollo, Habilitación, escala 1–10. `score = √(I × H) / C`. Dentro de cada sección los ítems se ordenan de mayor a menor score.

**Convención de labores** (en todo el archivo): cada ítem lleva, cuando corresponde, sub-líneas `Claude:` (lo que hago yo, en Mac) y `Mauricico:` (lo que ejecuta/decide Mauricico, típicamente en Windows con MT5/datos reales, o decisiones que le competen). Si uno de los dos no tiene labor en ese ítem, no se escribe esa línea.

### Prioridad_0

- [ ] **[P0-1] Incorporar los minutos de BTCUSD desde 2022 y la actualización de X0**: Mauricio ya consiguió los minutos desde 2022 (2026-11-30). Entra el archivo `Data_minuto/BTCUSD.csv` actualizado y el cambio de `X0_data_supports.py`. Revisar huecos y que calcen con las velas H1; medir cuánto tarda y cuánta memoria usa `Minutos` (X4_v4) con el archivo completo; repetir las comprobaciones de `[X5V4-A3]` (b a e) con minutos reales, que además permiten ver cuánto se alejaba la hora parecida. Ojo: X4 sortea sus minutos de todo el archivo, así que sus resultados y el piloto cambian. (I:10 C:3 H:10 → 3.33) [dep: —]
  - Claude: integrar el cambio de X0, revisar los datos, repetir las comprobaciones y reportar; con eso, retomar la decisión (e) de `[X5V4-A3]`.
  - Mauricio: entregar el archivo de minutos de BTCUSD y la actualización de X0.

### X1 — Robustez y estabilidad

- [x] **Agrupar prints de órdenes ejecutadas/eliminadas**: en vez de un print por orden, mostrar resumen por activo: `{valor}: {h} órdenes ejecutadas (o eliminadas) desde {min_precio} hasta {max_precio}`.
  - Claude: implementar el agrupador de prints en `X1_trading.py`.
  - Mauricico: ejecutar X1 en Windows y confirmar el formato agrupado en vivo.

### X4 — X4_backtester.py

> Plan de implementación: [`docs/plans/x4_plan.md`](../plans/x4_plan.md)

- [ ] **X4.py**: implementar según `docs/plans/x4_plan.md`. Config, estructura de carpetas, lógica de trading y secuencia de fases ya documentadas. (I:9 C:8 H:9 → 1.13)
  - Claude: implementar `X4_backtester.py` completo según el plan (config, estructura de carpetas, lógica de trading, fases).
  - Mauricico: ejecutar el backtester en Windows con datos reales y validar resultados.

### X5 — versión nueva, limpia y desde 0

> El X5 anterior (macrobrain, X5_alt y X5_alt_v2, con todos sus códigos y documentos) vive en `X5_otros/`: carpeta local, ignorada por git, que **no está en GitHub**. Sus TO DOs quedaron en `X5_otros/docs/tracking/todos_x5.md` y sus ítems cerrados en `X5_otros/docs/tracking/done_x5.md`. Nada de eso se retoma sin decidirlo en esta sección.
> Carpeta de trabajo de X5, en git: `X5/`. **Plan vigente: [`X5/x5_informe.pdf`](../../X5/x5_informe.pdf)** (fuente `x5_informe.tex`, 17 págs: diagnóstico, embudo de tres niveles, escalera del dinamismo, 7 fases y 4 bifurcaciones). **Contexto consolidado de `X5_otros/`: [`X5/contexto_x5.md`](../../X5/contexto_x5.md)** (para no volver a abrirla). `X5/X5_v3.md` y `x5_v3_informe.pdf` quedan como respaldo de números y métodos.
> **Decisiones de Mauricio (2026-11-22)**: (1) objetivo híbrido: ganancia semanal pareada como filtro rápido y retorno total de la cuenta continua como vara final; (2) X5 solo vale si hay dinamismo (la mejor estática es el rival a vencer, no una meta); (3) Mac casi dedicado, 30 o más horas de cómputo por semana.
> **En esta sección el orden de abajo ES el orden de ejecución** (no se prioriza por score). Cada ítem lleva `[dep: ...]`; si al empezar uno falta alguna dependencia sin marcar `[x]` en `done.md`, advertirlo y no avanzar con ese ítem. Las fases 2, 3, 4 y 5 terminan en una **bifurcación** (rama A/B/C): el criterio se anota en `decisiones.md` *antes* de correr la fase.
> **Backtester (X4) y X5 se coordinan**: `scripts/X4_backtester.py` se puede importar desde el 2026-11-24 (el piloto `[X5-P]` le sacó `x5_demo`), pero su modo `--x5` sigue roto. El resto del cambio de X4 se diseña junto con el motor de repetición de X5 (`[X5-4]`) y se implementa con él (`[X5-5]`), para que X5 llame a X4 sin duplicar su lógica. Para relanzar el orquestador antiguo de ventanas: `PYTHONPATH=scripts:X5_otros/scripts:X5_otros/Otros/scripts`.

- [ ] **[X5-1] Revisar el informe y el contexto de X5 y decidir** (primer pendiente, de Mauricio): leer `X5/x5_informe.pdf` (el §8 lista las 9 decisiones que necesita el arranque) y repasar `X5/contexto_x5.md` (§6 es la tabla rescatar/adaptar/descartar; §9, los residuos en archivos compartidos). Decidir qué se archiva, qué se respalda y qué umbrales de riesgo se usan. (I:9 C:4 H:10 → 2.37) [dep: —]
  - Claude: **hecho el 2026-11-22**: revisión completa de `X5_otros/` y `X5/`, informe de 17 páginas y contexto consolidado.
  - Mauricio: revisar el informe y el contexto; responder las decisiones 1 a 9 del §8 del informe (qué se archiva, respaldo de `X5_otros/`, reparar X4 coordinado con X5, tope de riesgo, bloque intocable, spread, pérdida máxima, orden de la escalera, prioridad de activos) y pedir los cambios que quiera.
- [ ] **[X5-2] Respaldo de `X5_otros/` y archivo de las piezas rescatadas**: respaldar `X5_otros/` fuera del Mac (lo irrecuperable: `resources/x5_alt/q5/`, 104 MB, y los PDF) y copiar a `X5/archivo/` las piezas que Mauricio apruebe en `[X5-1]` (§6 de `contexto_x5.md`). (I:7 C:2 H:8 → 3.74) [dep: X5-1]
  - Claude: copiar a `X5/archivo/` las piezas aprobadas y dejar un índice.
  - Mauricio: respaldar `X5_otros/` en un disco externo o la nube antes de moverlo o borrarlo.
- [ ] **[X5-3] Pre-registro: objetivo, umbrales y bloque intocable**: escribir en `decisiones.md` el objetivo híbrido con sus umbrales (pérdida en la cola y caída máxima de la cuenta continua), el bloque de confirmación intocable (propuesta: desde 2026-04-01), si se cobra spread, qué hacer con la pérdida máxima, la prueba del candidato nulo (debe pasar menos del 10 % de las veces) y la estructura de carpetas (`scripts/X5_*.py`, `X5/`, `resources/x5/`). (I:8 C:2 H:9 → 4.24) [dep: X5-1]
  - Claude: redactar el pre-registro con los criterios de cada fase y la plantilla del Anexo B del informe.
  - Mauricio: fijar los umbrales y la fecha del bloque intocable.
- [ ] **[X5-4] Diseño conjunto X4 ↔ motor de X5 (sin tocar código)**: especificar en un documento corto qué debe cambiar en `X4_backtester.py` y qué hace el motor nuevo de X5, para que se coordinen y X5 no duplique lógica de X0/X1/X4: quitar el modo `--x5` (el `import x5_demo` ya se sacó en `[X5-P]`); absorber `SOPORTES_PRECALCULADOS`, `fecha_fin` y `scripts/X5_piloto.py`; exponer como funciones importables la *búsqueda de soportes* y la *operación de una semana* por separado; conservar `R_TOPE_OA`, semillas (`SEMILLA_INTRAVELA`, `SEMILLA_BUSQUEDA`) y el tope de tiempo de la búsqueda; spread opcional al llenar; contrato de `construir_cfg`; banco de soportes indexado por `N`, `K`, `N_EXP` y `LAMBDA`; cuenta continua con soportes del banco. Incluye qué partes del modo `--x5` se borran y cómo se verifica que el modo por versión sigue funcionando. (I:9 C:3 H:10 → 3.16) [dep: X5-1, X5-3]
  - Claude: leer `X4_backtester.py` completo y entregar el diseño (interfaz, qué se quita, qué se agrega, pruebas) para aprobación.
  - Mauricio: aprobar o ajustar el diseño antes de que se escriba una línea.
- [ ] **[X5-5] Reparar X4 e implementar el motor de repetición (Fases 0b y 1)**: aplicar el diseño de `[X5-4]`: X4 funciona sin el modo `--x5`; motor `buscar_soportes` / `operar_semana(valor, t*, soportes, config, semilla)`; reproducir 20 ventanas con su configuración guardada (error menor a 0,01 USD); medir el ruido (dos semillas de la intra-vela en 20 `t*`, búsqueda repetida en 10 `t*`); spread opcional; registro CSV. Criterio: `import X4_backtester` funciona, una corrida corta reproduce un resultado conocido y cada semana-configuración cuesta de 2 a 4 s. (I:10 C:6 H:10 → 1.67) [dep: X5-4]
  - Claude: implementar X4 + motor y sus pruebas (causalidad y reproducción).
  - Mauricio: correr en Mac (`caffeinate -i`) la validación de reproducción y de ruido.
- [ ] **[X5-6] Residuos del X5 anterior en archivos compartidos**: borrar el bloque del macrobrain de `config.py` (líneas 336 a 441), reescribir comentarios de `X0_data_supports.py`, recortar `docs/plans/documentacion.html` y `algoritmos.tex` a X4, actualizar `vision.md`, `CLAUDE.md` y los planes de X2/X3/X4 (detalle en `contexto_x5.md` §9). (I:4 C:3 H:4 → 1.33) [dep: X5-5]
  - Claude: limpiar sin tocar las bitácoras (`records.md`, `decisiones.md`, `prompts.md`, `done.md`).
- [ ] **[X5-7] Fase 2 — ¿Cuánto vale X0 frente a una grilla pareja? (bifurcación I)**: en 20 a 40 `t*` de BTCUSD y TSLA, comparar soportes de calidad de producción (búsqueda encadenada) con la grilla de las ventanas: desigualdad de las distancias y resultado de la estática en pares. Ramas: I-A (X0 ≈ grilla: banco sintético), I-B (X0 > grilla: banco de producción, 24 a 40 h por valor), I-C (según el activo). (I:9 C:5 H:9 → 1.80) [dep: X5-5]
  - Claude: preparar y analizar el experimento y proponer la rama con su evidencia.
  - Mauricio: dejar corriendo el cómputo (10 a 20 h) y elegir la rama.
- [ ] **[X5-8] Fase 3 — Unidades de mercado y mejor estática (bifurcación II)**: pasar `A`, `B` y la pérdida máxima a unidades de ATR y las variables de estado a tiempo (días de mercado); barrido factorial de operación sobre el banco (unas 100 configuraciones × 240 semanas); cuenta continua (nivel 2) para los 10 a 20 finalistas y la etiqueta de cohorte. Entrega la mejor estática por activo (con su meseta) y deja probado D1. (I:10 C:7 H:9 → 1.36) [dep: X5-7]
  - Claude: adaptar `x5_alt_variables.py` (ventanas en tiempo, sin fundamentales) y correr el barrido.
  - Mauricio: elegir la rama II (mejora, paisaje plano o estática actual ya óptima).
- [ ] **[X5-9] Fase 4 — La escalera del dinamismo (bifurcación III)**: probar D1 a D6 con pre-registro, contraste pareado por semana, bloques con purga y control de comparaciones múltiples; orden propuesto D1, D4, D2, D3, D5. Ramas: III-A (hay heterogeneidad: política mínima), III-B (no: subir de peldaño y, si se agota, replanteo), III-C (solo en un tipo de activo). (I:10 C:8 H:8 → 1.12) [dep: X5-8]
  - Claude: ejecutar cada peldaño con su criterio y su criterio de abandono.
  - Mauricio: elegir la rama III; si la escalera se agota, decidir cuál de los replanteos del §6 del informe seguir.
- [ ] **[X5-10] Fase 5 — Examen y riesgo (bifurcación IV)**: los finalistas pasan al nivel 3 (X4 continuo con X0 real, spread y bloque intocable, una sola vez); media pareada contra la mejor estática con intervalo del 90 % sobre 0, cola no peor en más de 10 % y sin peor caída máxima; decidir la pérdida máxima y el tope de Órdenes Abiertas como política de riesgo. (I:10 C:5 H:8 → 1.79) [dep: X5-9]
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
> **Decisiones tomadas (2026-11-28 y 29)**: una sola receta de órdenes para X1 y el simulador, y **X1 manda**; no se cambia cómo se imita al bróker (sin cambiar precio de compra en un salto ni de cierre por pérdida máxima; en un salto se compran todas las OE cruzadas, al precio más bajo de ellas); **spread = 0** por ahora; minutos solo cuando son necesarios, con un tramo al azar ajustado a la hora; objetivo = cambio del valor de la cuenta (ΔP&L), no ΔP&L + Δcerrado; `P_max` = `max(High)` (**hecho** en X0, sin commit); `N` de 40 a 180; `A` de 1 a 20; tope de posiciones como **fracción 0,5 a 1, más el caso sin tope**; `t2` hasta `tF − T`; velas trasladadas multiplicando; `T` = 1 mes; guardar todo lo necesario. Todo parte con BTCUSD.

**Fase A — `X4_v4_recolector`: simular como X1 y juntar datos**

- [ ] **[X5V4-A3] Comprobar que el simulador es correcto**: (a) mismo escenario, mismas órdenes que X1; (b) vela por vela, atajo igual a minutos siempre, con valores al azar (con `A`=3 y `B`=1,5 ya coincide en los 4 meses del piloto); (c) con capital holgado y sin tope, N soportes = suma de cada uno, salvo en los saltos que cruzan 2 o más OE; (d) repetir los 4 meses del piloto y explicar cada diferencia; (e) decidir cómo recorrer cada minuto: hoy una compra puede cerrar con ganancia en el mismo minuto con un máximo anterior a la compra (`decisiones.md`, 2026-11-29). (I:9 C:3 H:10 → 3.16) [dep: X5V4-A2]
  - Claude: correr y entregar la tabla de resultados. **Hecho el 2026-11-30** (sin commit): [`A3_resultados.md`](../../X5/verificaciones_v4/A3_resultados.md). (a), (c) y (d) cierran; (b) deja 1 vela de 260.545 distinta. Los minutos al azar inflaban el resultado: reemplazados por reales o de hora parecida.
  - Mauricio: decidir (e) y aprobar antes de recolectar; revisar si MT5 entrega minutos de todo el horizonte.
- [ ] **[X5V4-A4] Sampleo de una iteración**: (1) `t` entero uniforme en [`t1`, `tF`], con `t1 = t0 + 2 meses`; (2) `t2` entero uniforme en [`t1`, `tF − T`]; (3) `N` uniforme en [40, 180]; (4) `η_t`: `N` precios iid uniformes en [`min(Low)`, `max(High)`] desde `FECHA_INICIAL` hasta `t`, ordenados; (5) `G_fast` uniforme: `A` [1, 20], `factor_B` [0,2; 0,7], `PERDIDA_MAX` [100, 300], tope: fracción [0,5; 1] o sin tope (**propuesta**: sin tope 1 de cada 3 veces); (6) las velas de [`t2`, `t2+T`] se multiplican por `C_t / O_t2` y se pegan en `t`; (7) parte con 3.000 USD, cerrado 0 y sin posiciones; soportes fijos durante `T`. Semilla de los minutos según (`t`, `t2`), para que dos configuraciones sobre el mismo escenario sean comparables. Las velas trasladadas conservan su fecha original en el índice: con ella el simulador busca los minutos reales. Opción de correr varias configuraciones sobre un mismo (`t`, `t2`). (I:10 C:3 H:9 → 3.16) [dep: X5V4-A3]
  - Claude: implementar el sampleo y probar que no usa datos posteriores a `t` (salvo las velas de `t2`).
  - Mauricio: confirmar la proporción de iteraciones sin tope.
- [ ] **[X5V4-A5] Guardar todo lo necesario**: en `resources/x5/v4/` (fuera de git). **Por iteración**: id, semilla, versión del código, `t`, `t2`, `T`, `N`, soportes, `G_fast`, valor final de la cuenta, cerrado, abierto, valor mínimo y mayor caída dentro del periodo, máximo de posiciones, si el tope se activó, si se habría quemado, número de operaciones (permite cobrar spread después), curva diaria de la cuenta. **Por soporte**: precio, distancia al precio en `t`, compras, ganancia cerrada, resultado abierto, mayor pérdida flotante. Reanudable, en paralelo, escritura atómica y avance con tiempo estimado. (I:9 C:3 H:10 → 3.16) [dep: X5V4-A4]
  - Claude: implementar el guardado y la reanudación.
- [ ] **[X5V4-A6] Corrida corta: velocidad, ruido y tamaño**: unas 500 iteraciones; medir segundos por iteración, cuánto cambia el resultado solo por la semilla de los minutos y cuánto pesa el tope. Con eso fijar cuántas iteraciones recolectar (referencia actual: cerca de 50.000 por 30 horas). (I:8 C:2 H:9 → 4.24) [dep: X5V4-A5]
  - Claude: preparar la corrida y el resumen.
  - Mauricio: correr en Mac con `caffeinate -i` y decidir el tamaño.
- [ ] **[X5V4-A7] Recolección completa**: correr las iteraciones decididas y revisar la calidad (rangos cubiertos, sin repetidos ni filas rotas). (I:9 C:2 H:10 → 4.74) [dep: X5V4-A6]
  - Claude: script de control de calidad.
  - Mauricio: dejar corriendo la recolección.

**Fase B — Preparar los datos para las redes**

- [ ] **[X5V4-B1] Definir el estado `s_t`**: solo datos hasta `t−1`: X3, caída desde el máximo, volatilidad, tendencia, rango, volumen y otros derivados, en porcentajes (no en dólares) y en tiempo (no en velas). X2 no tiene historia antes de junio de 2026: queda fuera del entrenamiento y se puede sumar a futuro. Partir con 5 a 10 variables y ampliar si aportan. Prueba: borrar el futuro no cambia ningún valor. (I:9 C:4 H:9 → 2.25) [dep: X5V4-A5]
  - Claude: proponer las variables con su fórmula y evidencia, e implementarlas.
  - Mauricio: aprobar la lista.
- [ ] **[X5V4-B2] Definir el escenario `h_t`**: vector que describe lo que pasa en [`t`, `t+T`] en las velas trasladadas: retorno, volatilidad, mayor caída, mayor subida, rango, tiempo bajo el precio inicial. (I:8 C:3 H:8 → 2.67) [dep: X5V4-A4]
  - Claude: proponer y calcular.
  - Mauricio: aprobar la lista.
- [ ] **[X5V4-B3] Tablas de entrenamiento y cómo entra `η_t` a una red**: unir cada iteración con `s_t`, `h_t` y `s_t2`. Una red necesita entradas de largo fijo y `η_t` cambia de largo con `N`: opción 1, resumirlo como "cuántos soportes hay en cada tramo de distancia al precio"; opción 2, una fila por soporte (muchos más datos; exacta solo si el tope no se activó y ningún salto cruzó 2 o más OE). Probar ambas. (I:9 C:4 H:9 → 2.25) [dep: X5V4-A7, X5V4-B1, X5V4-B2]
  - Claude: construir las dos versiones.
  - Mauricio: elegir con los resultados.
- [ ] **[X5V4-B4] Separar entrenamiento, validación y prueba**: por tiempo, nunca al azar: entrenar con el pasado, probar con el futuro, dejando un hueco de `T`; validación cruzada por bloques de tiempo; `t2` siempre dentro del tramo de entrenamiento; un tramo final intocable (**propuesta**: desde 2026-04-01). (I:10 C:3 H:9 → 3.16) [dep: X5V4-B3]
  - Claude: implementar la separación y las pruebas de que no hay fuga de datos.
  - Mauricio: fijar la fecha del tramo intocable.
- [ ] **[X5V4-B5] REVISAR JUNTOS: dar más peso a los futuros de meses parecidos a hoy** (Mauricio no lo entendió; se revisa antes de entrenar la decisión). **Qué pasa**: al recolectar, `t2` sale al azar de toda la historia; eso está bien. El problema es al decidir: si promedias todos los futuros por igual, la elección no depende de cómo está el mercado hoy. **Ejemplo**: hoy el mercado está muy volátil. Futuro 1 viene de un mes que partió volátil; futuro 2, de uno que partió tranquilo. La configuración X gana 100 en el 1 y 500 en el 2; la Y gana 300 en el 1 y 100 en el 2. Promedio parejo: X = 300, Y = 200, gana X. Si hoy pesa 0,8 el futuro 1 y 0,2 el 2: X = 180, Y = 260, gana Y. La elección cambia según el día: eso es el dinamismo. **Por qué importa**: en BTCUSD la volatilidad de un mes tiene correlación 0,43 con la del siguiente; con meses pegados al azar, 0. **No cambia la recolección** (ya se guardan `t2` y `s_t2`). **Por decidir**: con qué variables se mide "parecido", y si los pesos son suaves o se usan solo los más cercanos. Se compara contra el promedio parejo. (I:9 C:2 H:9 → 4.50) [dep: X5V4-B3]
  - Claude: explicarlo con datos reales y entregar la comparación.
  - Mauricio: decidir si se usa y con qué variables.

**Fase C — Redes para los parámetros rápidos (tu C2)**

- [ ] **[X5V4-C1] Fijar objetivo y riesgo**: objetivo ya decidido (ΔP&L; lo cerrado es informativo). Falta: cuántos de los peores casos mirar en la pérdida condicional en la cola (CVaR; **propuesta**: 10 %), cuánto castigarlos, qué caída mensual toleras y si X1 sigue sin tope. (I:9 C:2 H:10 → 4.74) [dep: —]
  - Claude: mostrar con los datos qué cambia con cada opción.
  - Mauricio: decidir.
- [ ] **[X5V4-C2] Rivales a vencer**: mejor configuración fija y un modelo simple (regresión o árboles sumados) con las mismas entradas que las redes. (I:8 C:3 H:9 → 2.83) [dep: X5V4-B4, X5V4-C1]
  - Claude: calcular y reportar.
- [ ] **[X5V4-C3] Techo y distribución de lo óptimo (decide si se sigue)**: para cada `t`, con `m` escenarios (≥ 50), cuál habría sido la mejor `y*` conociendo `h` y cómo se distribuyen `z*` y `y*`. Si casi no supera a la mejor fija, se detiene y se replantea. (I:10 C:3 H:10 → 3.33) [dep: X5V4-C2]
  - Claude: calcularlo; anotar antes el criterio de corte en `decisiones.md`.
  - Mauricio: fijar el criterio de corte.
- [ ] **[X5V4-C4] Red evaluadora**: red neuronal de propagación hacia adelante (FFNN) `(s_t, h_t, y_t) → z_{t+T}` (ΔP&L y, como apoyo, mayor caída). Recibe también `s_t` y `h_t`, no solo `y_t`. Debe ganarle al modelo simple de `[C2]` fuera de muestra. (I:10 C:5 H:9 → 1.90) [dep: X5V4-C3]
  - Claude: entrenar, validar y reportar errores por tipo de mes.
- [ ] **[X5V4-C5] Red decisora (tu "backpropagation desde adelante al centro")**: `s_t → y_t` = (`A`, `factor_B`, `PERDIDA_MAX`, tope), con salida en forma de S para respetar mínimo y máximo y un límite de cuánto cambia por paso (tu función `f_p`). Se entrena a través de la evaluadora congelada, promediando los `m` escenarios (con los pesos de `[B5]` si se aprueban) y castigando los peores. (I:10 C:6 H:8 → 1.49) [dep: X5V4-C4, X5V4-B5]
  - Claude: implementar y entrenar.
- [ ] **[X5V4-C6] Verificar con el simulador, no con la red**: correr en `X4_v4` lo que la decisora elige, fuera de muestra, contra la mejor fija y el modelo simple. Si no les gana, no hay dinamismo. (I:10 C:3 H:8 → 2.98) [dep: X5V4-C5]
  - Claude: correr y reportar.
  - Mauricio: decidir si se pasa a los soportes.

**Fase D — Soportes (tu C0) y el futuro de X0**

- [ ] **[X5V4-D1] Aprender qué soportes sirven**: desde `(s_t, h_t, y_t)` y `η_t` (o cada nivel, según `[B3]`) al resultado. (I:10 C:6 H:8 → 1.49) [dep: X5V4-C6]
  - Claude: entrenar y comparar las dos formas.
- [ ] **[X5V4-D2] Construir `η_t*`**: el conjunto óptimo y ordenado (`p^j < p^{j+1}`) según el modelo, con escenarios, castigo de la cola y tope de exposición (sin él, todo se amontona en el mejor nivel). (I:9 C:5 H:7 → 1.59) [dep: X5V4-D1]
  - Claude: implementar y verificar en `X4_v4`.
- [ ] **[X5V4-D3] ¿Mueren X0 y `G_slow`?**: `η_t*` contra X0, grilla pareja y soportes al azar, en meses fuera de muestra. (I:9 C:3 H:8 → 2.83) [dep: X5V4-D2]
  - Claude: comparar y recomendar.
  - Mauricio: decidir si X0 sigue, cambia o se retira.
- [ ] **[X5V4-D4] Solo si X0 sigue: parámetros lentos y eficiencia**: red `s_t → [N, K, λ, N_EXP]` y mejora de X0 ("mejor función objetivo (FO) en menos tiempo", tu posdata): primero arreglar la FO (hoy premia la grilla pareja), luego programación dinámica, y medir el impacto en dinero. (I:7 C:6 H:5 → 0.99) [dep: X5V4-D3]
  - Claude: proponer el rediseño y medirlo.
  - Mauricio: aprobar.

**Fase E — Ritmos y examen**

- [ ] **[X5V4-E1] Ritmos C0, C1 y C2**: fijar `paso_c0` y `paso_c1` (múltiplos); `t % paso_c0 == 0 → C0`, `elif t % paso_c1 == 0 → C1`, `else → C2`. C2: solo parámetros rápidos; C1: además soportes nuevos con los lentos vigentes; C0: además lentos nuevos. Revisar si lo rápido necesita un `T` más corto (3 a 7 días). Ojo: aquí C0–C2 son momentos, no las antiguas clases de parámetros. (I:8 C:2 H:8 → 4.00) [dep: X5V4-D3]
  - Claude: medir el efecto de distintos pasos.
  - Mauricio: decidir.
- [ ] **[X5V4-E2] Examen con cuenta continua**: toda la política operando seguida, contra la configuración actual y la mejor fija; tramo intocable una sola vez; ver sensibilidad al spread, hoy en 0. (I:10 C:5 H:7 → 1.67) [dep: X5V4-E1]
  - Claude: implementar y reportar.
  - Mauricio: decidir si pasa a producción.

**Fase F — Producción**

- [ ] **[X5V4-F1] X1 usa la receta**: mismas órdenes que antes (pruebas de `[A1]`), en rama aparte. Actualizar `CLAUDE.md`, que hoy dice que X4 no reimplementa la lógica de X1. (I:8 C:4 H:7 → 1.87) [dep: X5V4-E2]
  - Claude: cambiar X1 y mostrar las pruebas.
  - Mauricio: aprobar antes de unir a `master`.
- [ ] **[X5V4-F2] Lote al cerrar por pérdida máxima (X1)**: `cerrar_posicion` vende el lote de `config.py` y no el de la posición. **Por confirmar**; no depende del resto y se puede adelantar. (I:6 C:1 H:3 → 4.24) [dep: —]
  - Claude: usar el volumen de la posición y probarlo.
  - Mauricio: decidir si se corrige.
- [ ] **[X5V4-F3] Parámetros dinámicos a X1, demo y real**: publicar las decisiones para que X1 las lea (con respaldo a `config.py`), probar en cuenta demo y recién después en real. (I:9 C:4 H:6 → 1.84) [dep: X5V4-F1]
  - Claude: implementar la publicación y la lista de qué mirar.
  - Mauricio: correr en Windows en demo y confirmar el paso a real.
- [ ] **[X5V4-F4] Otros activos**: repetir desde `[A6]` para los demás (requiere datos actualizados desde Windows). (I:7 C:3 H:3 → 1.53) [dep: X5V4-F3]
  - Claude: repetir el proceso.
  - Mauricio: actualizar `Data/` y `Data_minuto/`.
- [ ] **[X5V4-F5] Límite de órdenes en X1**: al chocar con el límite, X1 cancela la OE más lejana y pone la nueva aunque esté más abajo. Debe comparar antes (`oe_a_liberar` en `scripts/reglas_ordenes.py`): si la nueva es la más lejana, se queda en O0. No depende del resto de la fase y se puede adelantar. (I:6 C:2 H:3 → 2.12) [dep: X5V4-A1]
  - Claude: corregir `liberar_orden_lejana` y probarlo en el MetaTrader5 simulado.
  - Mauricio: aprobar y probar en Windows.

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
