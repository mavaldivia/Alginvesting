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

### X5_V4 — plan de la propuesta v4

> **Documentos**: propuesta manuscrita [`X5/X5V4.pdf`](../../X5/X5V4.pdf) (transcripción `X5V4_transcripcion.pdf`) y respuesta [`X5/X5V4_v2.pdf`](../../X5/X5V4_v2.pdf). Pruebas: `X5/verificaciones_v4/`. El plan vigente es esta sección (el informe v2 quedó atrás en tope, minutos y spread).
> **Se resuelve en orden secuencial** (A1, A2, …); cada ítem lleva `[dep: ...]`. La sección X5 se cerró el 2026-12-11 (`[X5-1]`): la meta es primero el control de riesgo, y el dinamismo solo se retoma si aparece señal en otro activo o en la demo.
> **Decisiones tomadas (2026-11-28 y 29)**: una sola receta de órdenes para X1 y el simulador, y **X1 manda**; no se cambia cómo se imita al bróker (sin cambiar precio de compra en un salto ni de cierre por pérdida máxima; en un salto se compran todas las OE cruzadas, al precio más bajo de ellas); **spread = 0** por ahora; minutos solo cuando son necesarios, con un tramo al azar ajustado a la hora; objetivo = cambio del valor de la cuenta (ΔP&L), no ΔP&L + Δcerrado; `P_max` = `max(High)` (**hecho** en X0, sin commit); `N` de 40 a 180; `A` de 1 a 20 (mínimo 1, decidido por Mauricio el 2026-12-02 en `[A3b]`); tope de posiciones como **fracción 0,5 a 1, más el caso sin tope**; `t2` hasta `tF − T`; velas trasladadas multiplicando; `T` = 365 días (era 1 mes; configurable en `scripts/X5_sampleo_config.py`, que reúne también los rangos de los 8 parámetros C1); guardar todo lo necesario. Todo parte con BTCUSD.

> **Orden de trabajo (2026-12-04)**: el objetivo es biobjetivo, no quemar la cuenta y ganar lo más posible (`decisiones.md`, `P4_resultados.md`); el estado del mercado no ayuda a cambiar los parámetros (`P1_resultados.md`). Se parte en demo con `NIVEL_RIESGO` = 10 (tope 0,85) y pérdida máxima 250, y Mauricio lo sube por pasos (`P3_resultados.md`: la quema empieza sobre tope 1,0).
> 1. `[P3]` **hecho** (2026-12-04). 2. `[P2]`: X1 con tope (rama aparte). 3. `[F5]` **hecho** (2026-12-07, probado en Windows y unido a `master`). 4. `[P5]` demo (mientras corre, en el Mac: `[P7]` zonas con 180 soportes **hecho** (2026-12-10) y `[P6]` demo contra simulador, **pospuesto el 2026-12-12**). 5. `[F4]` otros activos: ahora lo primero (`[F4a]` a `[F4g]`, ETHUSD y TSLA). 6. `[Q1]` a `[Q3]` **hechos** (2026-12-08): el dinamismo según la cuenta no le ganó a la fija y se descartó (`Q_resultados.md`); `[Q4]` descartado. Redes y soportes: `X5_V4_pausa`.

**Fase P — Llevar a demo lo que ya sabemos**

- [ ] **[X5V4-P5] Demo: observar y subir el tope por pasos**: con X1 en demo (BTCUSD), mirar cada semana: valor de la cuenta, cuántas Órdenes Abiertas hay contra el cupo, caída máxima y si se acercó a la mitad del capital. Mauricio sube `NIVEL_RIESGO` de config.py por pasos (parte en 10, tope 0,85; plan: hasta 21, tope 1,235, `[X5V4-P7]`) cuando pasen 4 semanas sin acercarse al colchón; zonas en `config.py` (verde 0–14, amarilla 15–21, roja 22+). Pasar a cuenta real solo si Mauricio lo decide (la simulación no mostró quema hasta nivel 14). (I:9 C:2 H:7 → 3.97) [dep: X5V4-P2, X5V4-P3]
  - Claude: dejar la lista de qué mirar y el criterio de cada paso; revisar los resultados que traiga Mauricio. Lista y criterios hechos el 2026-12-05 en [`docs/plans/x5v4_p5_demo.md`](../plans/x5v4_p5_demo.md) (umbrales propuestos, falta tu aprobación); falta revisar resultados. En cada zip, mirar también los errores sueltos de MT5 que el chequeo no cuenta (en P2w: 4 con retcode 10013 al eliminar OE y 2 con 10011 al mover el SL en 63 h; X1 siguió sin problema).
  - Mauricio: antes de partir, en Windows, con `master` ya con `[X5V4-P2]` y `[X5V4-F5]`: en `scripts/config.py` volver `TOPE_OA_FRACCION` a `0.5 + 3.5 * NIVEL_RIESGO / 100` (en P2w estaba en `0.2` para forzar cupo 2; deja `VALORES = ['BTCUSD']`, sin commitear, y no uses `git restore`), reiniciar `python scripts/X1_demo.py correr` y anotar la fecha de partida (F5 ya está probado y en `master`): desde ahí cuentan las 4 semanas. Luego dejar correr la demo y decidir el paso a real.

> **Secuencia ETHUSD y TSLA (2026-12-12)**: lo que sigue, en el orden de Mauricio: `[X5V4-F4a]` → `[X5V4-F4b]` → `[X5V4-F4c]` (larga; mientras corre, Claude hace `[X5V4-F4d]`) → `[X5V4-F4e]` → `[X5V4-F4f]` → `[X5V4-F4g]` solo si hace falta. `[X5V4-P6]` se pospuso el 2026-12-12 (Mauricio) hasta tener más semanas de demo y los ticks; `[X5V4-F4a]` ya no depende de él. Las `[dep: ...]` fijan ese orden y ETHUSD y TSLA van juntos en cada paso. Para poder comparar con BTCUSD, `s_t` parte con las 5 variables de siempre; las variables de X3 se prueban recién en `[X5V4-F4g]`. Los fundamentales de X2 no entran: su historia parte el 2026-06-25, después del examen final (2026-04-01); siguen en `[X5V4-F6]`.

- [ ] [NW] **[X5V4-F4a] ETHUSD y TSLA: rangos, margen y horario en el simulador**: `scripts/X5_sampleo_config.py` está calibrado para BTCUSD. La pérdida máxima (150 a 400 USD por lote mínimo) equivale a 30 a 85 % de 0,01 BTC (~475 USD), pero a más del 100 % de 0,1 ETH (~146 USD) y a 43 a 114 % de 1 TSLA (~350 USD): casi nunca cortaría. Lo mismo vale para `A` y el capital de 3.000 USD. Antes de recolectar hay que dejar rangos por activo, ver el margen de TSLA y decidir el horario. (I:8 C:3 H:9 → 2.83)
  - Claude: (1) proponer rangos de `A`, pérdida máxima y capital para ETHUSD y TSLA, escalados al valor del lote mínimo, dejando los de BTCUSD intactos (no mezclar iteraciones con reglas distintas). (2) Margen de TSLA: apalancamiento 5 contra 400; con el capital elegido, cuántas Órdenes Abiertas caben antes del stop-out de 50 % y cuánto del rango de tope queda sin efecto (el simulador anota `quemada` pero no cierra la cuenta). (3) Horario: las ventanas de `s_t` (7, 30 y 56 días) y `T` = 365 son días corridos, que en TSLA son unos 252 días de mercado; decidir si se quedan así (comparable dentro del activo) o pasan a días de mercado, y comprobar que el sorteo de `t` solo caiga en velas con mercado abierto. Dejarlo anotado en `docs/context/decisiones.md`.
  - Mauricio: aprobar los rangos y el capital por activo.
- [ ] [NW] **[X5V4-F4b] Piloto de 500 iteraciones de ETHUSD y TSLA**: `X5V4_recolectar.py --n 500`, y después `X5V4_resumen.py` y `X5V4_control.py`, como en `[X5V4-A6]`: velocidad, tamaño, cuentas quemadas, peso del tope y cuántas veces corta la pérdida máxima con los rangos nuevos. Si en un activo no se quema nunca o se quema casi todo, se vuelve a `[X5V4-F4a]`. (I:7 C:2 H:8 → 3.74) [dep: X5V4-F4a]
  - Claude: dejar los comandos listos (con `caffeinate -i`) y leer el resumen y el control.
  - Mauricio: correr los dos pilotos en otro terminal y avisar cuando terminen.
- [ ] [NW] **[X5V4-F4c] Recolección completa de ETHUSD y TSLA**: 25.000 iteraciones cada uno, semilla 0 (BTCUSD partió igual en `[X5V4-A7]`; se amplía solo si `[X5V4-F4f]` lo pide), revisadas con `X5V4_control.py`. Por la estimación de `[X5V4-A6]` son unas 12 a 16 h en ETHUSD; TSLA tiene unas 10 velas por día de mercado contra 24 de BTCUSD y debería ir más rápido (lo mide el piloto). (I:8 C:2 H:8 → 4.00) [dep: X5V4-F4b]
  - Claude: dejar los comandos listos y, mientras corre, avanzar con `[X5V4-F4d]`.
  - Mauricio: lanzar las dos recolecciones en otro terminal y avisar cuando terminen.
- [ ] [NW] **[X5V4-F4d] Scripts de análisis por activo**: `14_biobjetivo.py`, `16_c2_rivales.py` y `17_c3_techo.py` tienen `BTCUSD_s0` fijo; `19_c4_evaluadora.py` y `21_c4_ronda3.py` importan de `16`. Agregar `--activo` y `--semilla` (por defecto BTCUSD y 0) y que los resultados salgan con el nombre del activo, sin pisar `C2_resultados.md` ni `resources/x5/v4_c2/`. (I:7 C:2 H:9 → 3.97) [dep: X5V4-F4b]
  - Claude: hacerlo mientras corre `[X5V4-F4c]` y probar que con BTCUSD reproduce los números ya publicados (R² 0,374 de los árboles de `[X5V4-C2]`).
- [ ] [NW] **[X5V4-F4e] Tablas, separación y control de calidad de ETHUSD y TSLA**: `X5V4_tablas.py`, `X5V4_separacion.py` y `X5V4_control.py` para cada activo. Mismo examen final (`X5V4_FECHA_INTOCABLE`, 2026-04-01), que se abre una sola vez por activo; revisar que TSLA no quede con pocas iteraciones en el tramo de examen (menos días de mercado). (I:7 C:2 H:9 → 3.97) [dep: X5V4-F4c, X5V4-F4d]
  - Claude: correr lo corto, dejar el comando de lo largo y revisar el control.
  - Mauricio: correr lo largo en otro terminal si pasa de unos minutos.
- [ ] [NW] **[X5V4-F4f] Repetir `[X5V4-C4]` con ETHUSD y TSLA**: primero anotar el criterio en `decisiones.md` antes de calcular: el de la ronda 3 (la red gana si supera a los árboles en R² del ΔP&L, R² de la mayor caída y AUC de casi quemar, con todas las filas juntas y en 2 de 3 bloques). Propuesta, a fijar al anotarlo: una sola ronda por activo con la grilla de la ronda 3 (`alpha` 10, 30 y 100, elección anidada por bloques de tiempo), porque BTCUSD ya llevó 63 ajustes. Luego `16_c2_rivales.py` por activo (la mejor fija y los árboles) y `19_c4_evaluadora.py` / `21_c4_ronda3.py`, con `s_t` de 5 variables. (I:10 C:4 H:9 → 2.37) [dep: X5V4-F4e]
  - Claude: anotar el criterio, correr y reportar el veredicto por activo. Si la red gana en alguno, no pasa sola a `[X5V4-C5]`.
  - Mauricio: aprobar el criterio antes de calcular y decidir si algún resultado pasa a `[X5V4-C5]`. Si pierde en los dos, la sección de redes se cierra.
- [ ] [NW] **[X5V4-F4g] Opcional: variables de X3 en `s_t` de TSLA**: solo si `[X5V4-F4f]` no gana en TSLA y quieres probarlo. Agregar al catálogo de `calcular_estado` (`X5V4_estado.py`) las que elijas (RSI, MACD, momentum), calculadas desde las velas H1 y no desde `resources/x3/` (en el Mac solo está ETHUSD, y `dist_nearest_support`, `dist_floor_support` y `density_2pct` dependen de soportes que en v4 se sortean). Con su prueba causal y medidas con el criterio de `[X5V4-B1]` antes de reentrenar. (I:5 C:4 H:5 → 1.25) [dep: X5V4-F4f]
  - Claude: implementar las variables, medirlas y reentrenar si pasan el criterio de B1.
  - Mauricio: elegir qué variables de X3 probar.
- [ ] **[X5V4-F4] Otros activos: demo y resto de acciones**: lo que queda del proceso después de `[X5V4-F4a]` a `[X5V4-F4g]` (ETHUSD y TSLA): `14_biobjetivo.py` por activo con los rangos nuevos, sumarlos a `VALORES` en la demo y después GOOGL, NVDA, AMZN y MSFT. Medir en días de mercado, sobre todo TSLA. (I:7 C:3 H:3 → 1.53) [dep: X5V4-P2, X5V4-P3, X5V4-F4e]
  - Cuándo (propuesta 2026-12-11, a ajustar): en la demo de Windows, sumar ETHUSD y TSLA a `VALORES` recién cuando BTCUSD cierre el primer paso de `[X5V4-P5]` (4 semanas desde 2026-12-07, o sea hacia el 2027-01-04): el tope de Órdenes Abiertas y el límite de órdenes son de la cuenta, y agregar activos en medio de esas 4 semanas cambia lo que se está midiendo en BTCUSD y reinicia el conteo. Ojo con TSLA: apalancamiento 5 contra 400 de BTCUSD (el margen pesa mucho más) y `UNITS` 100.
  - Claude: correr `14_biobjetivo.py` para ETHUSD y TSLA con las tablas de `[X5V4-F4e]`, proponer su `NIVEL_RIESGO` de partida en demo y repetir el proceso con GOOGL, NVDA, AMZN y MSFT.
  - Mauricio: ~~actualizar `Data/` y `Data_minuto/` (ETHUSD y TSLA incluidos)~~ **hecho el 2026-12-11** (BTCUSD, ETHUSD y TSLA, hora y minuto, hasta el 2026-12-12 02:00 en cripto y 2026-12-11 21:00 en TSLA; sin duplicados ni nulos). Falta traer desde Windows GOOGL, NVDA, AMZN y MSFT cuando toque.
- [ ] **[X5V4-F6] Acciones: ¿los fundamentales explican cuánto invertir?**: idea de Mauricio (2026-12-07). En BTCUSD el estado del mercado no ayudó (`P1_resultados.md`), pero en acciones el score fundamental de X2 (`[0,1]`, `resources/x2/`) podría explicar si conviene invertir fuerte, débil o no invertir (tope de Órdenes Abiertas, `A`, pérdida máxima o apagar el activo por un tiempo). Entrenar solo para acciones (TSLA, GOOGL, NVDA, AMZN, MSFT) con los fundamentales como variable de entrada. Antes de entrenar, mostrar con un análisis estadístico que el fundamental se relaciona con el resultado (ganancia, caída máxima, casi quemar) y escribir el criterio antes de calcular, igual que en `[X5V4-Q1]`. Ojo: solo sirve si hay fundamentales con su fecha real (sin mirar el futuro) en todo el periodo recolectado. (I:8 C:6 H:5 → 1.05) [dep: X5V4-F4]
  - Claude: ver cuánta historia puntual de fundamentales hay (`x2_history.json`), proponer el análisis y el criterio, y si pasa, entrenar con el mismo esquema de las redes pausadas (`X5V4_tablas.py`) y comparar contra la fija por activo.
  - Mauricio: aprobar el criterio y traer desde Windows el historial de X2 si falta aquí.
- [ ] **[X5V4-P6] Comparar la demo con el simulador en los mismos días** (pospuesto el 2026-12-12, después de ETHUSD y TSLA): en menos de 4 días de demo hubo 68 ventas (42 el primer día) y el simulador promedia unas 3 al día; no se sabe si fue el mercado o una diferencia entre simulador y robot. Correr `X4_v4_recolector` sobre los mismos días con los soportes y parámetros de la demo y comparar ventas, Órdenes Abiertas máximas y valor de la cuenta con `deals.csv`, `ordenes.csv` y `equity_demo.csv` de los zips (`resources/x1/entrega/`). Puede partir con los zips ya entregados y repetirse con más semanas. Mirar también spread y swap reales (el simulador los pone en 0; en esas 68 ventas el bróker no cobró swap ni comisión). (I:8 C:5 H:7 → 1.50)
  - Claude: **primera corrida 2026-12-12**: el simulador opera como la demo con 3,7 días (ventas por día dentro de 1; OA 7 contra 6) y gana 12 a 14 % más; causas (spread de compra y, sin probar, atraso del trailing stop de X1) en [`P6_resultados.md`](../../X5/verificaciones_v4/P6_resultados.md). Quedó abierto a propósito: se repite con más semanas de demo y con ticks. Sin revisar una por una: las 8 compras solo de la demo y las 10 solo del simulador. **Avance 2026-12-11**: los soportes se reconstruyen con `cambios_BTCUSD.jsonl` (un registro por reemplazo, hasta 2026-12-07 15:45 hora del PC; desde ahí X0 no los cambió y quedan fijos), así que no hace falta la copia horaria en `X1_demo.py` ni tocar la demo. Script listo: `X5/verificaciones_v4/21_p6_demo_vs_simulador.py`. Dos cosas a mirar al leer el resultado: X1 estuvo apagado del 2026-12-07 15:49 al 22:09 (hora del PC) mientras el bróker seguía con sus OE y stops, y el tope fue 0,20 solo entre las 13:42 y las 15:49 de ese día (0,85 el resto).
  - Mauricio: ~~**bloqueante**: copiar `Data/BTCUSD.parquet` y `Data_minuto/BTCUSD.parquet` actualizados~~ **desbloqueado el 2026-12-11**: ya están al día (hasta el 2026-12-12 02:00). El script ya corrió. Si quieres cubrir más días, entregar un zip nuevo en `resources/x1/entrega/`. Pendiente para cuando se retome (2026-12-12): traer los ticks de los días de la demo (`python scripts/X0_data_supports.py --ticks` en Windows y copiar `Data_ticks/BTCUSD.parquet`, hoy llega al 2026-12-01 09:49) para ver si el atraso del trailing stop de X1 explica la diferencia de ganancia; Mauricio los entregará más adelante.

**Heredados de la sección X5** (cerrada el 2026-12-11)

- [ ] [NW] **[X5-2] Respaldo de `X5_otros/` fuera del Mac**: 635 MB; lo irrecuperable son `resources/x5_alt/q5/` (104 MB) y los PDF. Antes de mover o borrar nada. No se archiva ninguna pieza en `X5/archivo/` mientras no se retomen las redes. (I:7 C:2 H:8 → 3.74)
  - Mauricio: copiar `X5_otros/` a un disco externo o a la nube.

### X5_V4_pausa — redes, estado y soportes (en pausa)

> **En pausa desde el 2026-12-04**: `[P1]` mostró que el estado del mercado no cambia la mejor configuración rápida en BTCUSD (4 años). Se retoma solo si `[P3]` u otros activos muestran señal de estado. Desde el 2026-12-10 la evaluadora también perdió en la ronda 3 de `[C4]`; se repite `[C4]` con un activo nuevo (acción, p. ej. TSLA). Las tablas de entrenamiento ya están hechas (`[B3]`, `scripts/X5V4_tablas.py`). Si se retoma el dinamismo, de la escalera de noviembre faltan sin probar `A`, `factor_B` y pérdida máxima en unidades de volatilidad (ATR) y los parámetros de búsqueda de soportes.

- [ ] [NW] **[X5V4-C4] Red evaluadora**: red neuronal de propagación hacia adelante (FFNN) `(s_t, h_t, y_t) → z_{t+T}` (ΔP&L y, como apoyo, mayor caída). Recibe también `s_t` y `h_t`, no solo `y_t`. Debe ganarle al modelo simple de `[C2]` fuera de muestra. (I:10 C:5 H:9 → 1.90) [dep: X5V4-C3]
  - Claude: **hecho el 2026-12-07** (`X5/verificaciones_v4/19_c4_evaluadora.py`, resultados en `C4_resultados.md`): la red empata en ΔP&L (R² 0,377 contra 0,374) y pierde en mayor caída (0,212 contra 0,266) y casi quemar (AUC 0,783 contra 0,832); por el criterio escrito antes, no gana. Dentro de una iteración ordena las 5 configuraciones casi igual que los árboles. Recomendación: detener la sección aquí.
  - Claude: **ronda 3 hecha el 2026-12-10** (`X5/verificaciones_v4/21_c4_ronda3.py`, criterio anotado antes en `decisiones.md`, resultados en `C4_resultados.md`): con `alpha` 10, 30 y 100 y elección anidada por tiempo la red empata en ΔP&L (R² 0,3739 contra 0,3741) y pierde en mayor caída (0,156 contra 0,266) y casi quemar (AUC 0,789 contra 0,832); no gana, y ningún ajuste de la grilla cumple el criterio ni mirando afuera. Por lo decidido, la sección de redes se detiene y este ítem se repite con ETHUSD y TSLA en `[X5V4-F4f]` (sección X5_V4), cuando `[X5V4-F4e]` tenga sus tablas; este ítem se cierra con ese veredicto.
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
