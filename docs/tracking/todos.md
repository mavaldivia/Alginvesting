## TO DO

**Convención de priorización**: cada ítem pendiente lleva `(I:x C:y H:z → score)` — Impacto, Complejidad de desarrollo, Habilitación, escala 1–10. `score = √(I × H) / C`. Dentro de cada sección los ítems se ordenan de mayor a menor score.

**Convención de labores** (en todo el archivo): cada ítem lleva, cuando corresponde, sub-líneas `Claude:` (lo que hago yo, en Mac) y `Mauricico:` (lo que ejecuta/decide Mauricico, típicamente en Windows con MT5/datos reales, o decisiones que le competen). Si uno de los dos no tiene labor en ese ítem, no se escribe esa línea.

**Etiqueta `[NW]`** (No Windows, 2026-12-07): el ítem se puede avanzar en el Mac sin esperar ni depender de la demo de X1 en Windows (sus labores no piden ejecutar ni leer nada de Windows). Las `[dep: ...]` siguen mandando: un `[NW]` con dependencias sin cerrar sigue bloqueado.

**Convención de skills** (2026-12-21, Mauricio): cada ítem lleva una sub-línea `Skills:` con dónde aportan egm (Elephant-Goldfish Model: diseñar con contexto y revisar con lectores sin contexto) y firecrawl (búsqueda y lectura web). Al ejecutar un ítem se usan:
- `firecrawl`: la invoco yo. Las búsquedas van sin datos personales ni del proyecto.
- `egm`: sus comandos solo los puedes invocar tú. Al partir el ítem te dejo el comando listo (`/egm` + el modo: `lite`, `brainstorm`, `draft`, `review`, `review-loop` o `drift-report`, con el documento). Si no estás, avanzo y la revisión queda anotada como pendiente.

**Sección main** (`/todos main`): X5_V5

**Secciones**: solo dos, `X5_V5` (el foco, secuencial) y `Otros`, que agrupa todo lo demás en subsecciones `####` (2026-12-17).

### X5_V5 — loop autónomo de hipótesis por activo

> **Documento**: encargo de Mauricio y diseño en [`docs/plans/x5v5_plan.md`](../plans/x5v5_plan.md) (decisiones en el apartado 9, qué existe y qué falta en el 10, arquitectura en el 11, panel en el 12, colores y modelos en el 15, evolución de un parámetro y solo las 8 mejores en el 16).
> **Qué se busca**: un loop por activo que formule una hipótesis, la pruebe en todo el periodo con 3.000 USD, aprenda y siga solo. Mauricio lo mira desde Orca y desde un panel. Solo simulación: no envía órdenes reales. Parte con BTCUSD.
> **Se resuelve en orden secuencial**; cada ítem lleva `[dep: ...]`. Lo hecho está en `done.md`. Última revisión completa: [`x5v5_revision_2027-01-01.md`](../plans/x5v5_revision_2027-01-01.md) (2027-01-01).
> **Decisiones (Mauricio, 2026-12-17)**: panel en una página privada de claude.ai; sin tramo reservado desde el 2026-12-23 (`[X5V5-R1]`): cada hipótesis se prueba de principio a fin; criterio = un puntaje por hipótesis (v4, desde el 2026-12-24, `[X5V5-F16]` y `[X5V5-F17]`): `w1·F1 − w2·F2 − w3·F3` (valor final / 3.000, peor caída y error estándar), pesos en la ficha; la mejor es la de mayor puntaje; datos: cada corrida usa los que haya hasta la última vela y, si se actualizan, la siguiente toma los nuevos.
> **Pruebas de aceptación**: PA1 a PA5 son los cinco puntos del apartado 8 del encargo, en orden.
> **Orden por dependencias (2026-12-20, Mauricio)**: los ítems van en una sola lista secuencial, ordenada por sus `[dep: ...]`, con lo que construye el loop (D) lo más arriba que las dependencias permiten. Antes había dos bloques (el loop primero y lo que lo rodea después), pero `[X5V5-D2]` pide `[X5V5-C2]` y `[X5V5-D4]` pide `[X5V5-E1]`, así que el panel (C1, C2) y E1 subieron hasta antes de lo que los necesita. Nada se quitó. **Celular al final (2026-12-21, Mauricio)**: la conexión del celular y su guía (`[X5V5-E1]`, `[X5V5-E2]`) pasaron al final de la Etapa 1. Mientras tanto los avisos del loop salen a la terminal y el resumen queda en `resumen.md`; `[X5V5-D4]` (hecho) y `[X5V5-G1]` ya no los esperan.

**Orden de ejecución (2027-01-01, Claude, tras la revisión S1)**: primero terminar W7 y decidir la demo (S2); después corregir cómo se elige (S3, S4) y cómo llega a X1 (S5, S6), junto con la regla de concentración (F21, F23); recién ahí exportar, reiniciar y volver a correr loops (F24, F22, W9, F25). W6 va segundo mientras W7 no termine.

**Preguntas por responder (Mauricio, 2027-01-02)**: están dentro de cada ítem, con mi recomendación: S2 (qué opera la demo), S3 (cómo entran las partidas al puntaje), F21 (dónde se mide la concentración) y S6 (techo de riesgo en la demo). Se responden al llegar a cada ítem; ninguno se implementa antes.

- [ ] [NW] **[X5V5-W7] Poner al día las corridas con la regla del cupo** (2026-12-30, salió de X5V5-W5): las corridas guardadas, el criterio, el panel y `X5/v5/mejores/` son de la regla vieja y se mezclan con las nuevas. Volver a correr las mejores de cada activo y decidir si el loop busca de nuevo en ANT, ETHUSD y TSLA, los que más cambian. Se verifica: el ranking de cada activo compara solo corridas con la regla nueva. (I:9 C:3 H:8 → 2.83) [dep: X5V5-W5]
  - **PARA CORRER (Mauricio, en el Mac, sin loop corriendo):**

    ```bash
    cd /Users/macasaez/Desktop/claude_projects_v2/Alginvesting
    conda activate revenAI
    caffeinate -i python X5/verificaciones_v5/W7/W7_rehacer.py
    ```

  - Estado (2026-12-30): aprobado rehacer las 8 completas de cada activo (unas 19 h o más; si se corta, el mismo comando sigue). No actualizar datos ni editar `scripts/` mientras corre. **Posición (Mauricio):** primero en X5_V5 hasta que se corra. Después: comparar con `antes.csv`, publicar el panel (si el loop busca de nuevo lo lleva `[X5V5-F25]`).
  - Estado (2027-01-02): la corrida terminó (las 8 mejores de cada activo tienen la regla). Falta comparar con `antes.csv` y publicar el panel; `X5/v5/mejores/` no se sube antes de F24. La regla cambió el orden en ETHUSD (H051 baja de 3,08 a 0,02 de puntaje) y en ANT; en los otros casi nada.
  - Claude: proponer cómo rehacerlas (cuántas y cuánto demora) y correrlo.
  - Mauricio: aprobar el alcance.
  - Skills: egm: no aplica. firecrawl: no aplica.
- [ ] [NW] **[X5V5-W6] La regla del cupo en la demo de Windows** (2026-12-30, salió de X5V5-W5): `git pull --ff-only` y reiniciar `X1 --hipotesis`. Se verifica: en ningún activo las OE pasan de (cupo − OA) y `errores.log` no trae errores nuevos. **En espera (2026-12-30):** X1 está corriendo con la regla. **Posición (Mauricio):** va último en X5_V5 hasta el 2026-12-31; desde esa fecha, primero, o segundo mientras `[X5V5-W7]` siga sin correr (se mueve al listar con `/todos`). (I:8 C:2 H:6 → 3.46) [dep: X5V5-W5]
  - Estado (2027-01-01): el zip del 2026-12-31 muestra BTCUSD y ETHUSD dentro del cupo (ETHUSD: 2 OA y 30 OE con cupo 32) y `errores.log` sin errores nuevos. Faltan las acciones, con mercado abierto desde el 2027-01-04.
  - Claude: paso a paso y revisión del zip.
  - Mauricio: correrlo en Windows y traer el zip.
  - Skills: egm: no aplica. firecrawl: no aplica.
- [ ] **[X5V5-S2] Qué opera la demo mientras se corrige** (2027-01-01, salió de la revisión S1, [`x5v5_revision_2027-01-01.md`](../plans/x5v5_revision_2027-01-01.md)): las mejores de hoy fallan al partir con una cuenta nueva entre 2025 y 2026 (13 de 28 pruebas la queman) y la demo es ese caso. Se verifica: la demo corre solo con los activos elegidos. (I:8 C:1 H:8 → 8.00)
  - **POR RESPONDER (Mauricio):** ¿(a) solo ANT y ETHUSD, los dos que no se quemaron ni bajaron de 3.000 USD en las partidas probadas (también las versiones que Windows ya tiene, H048 y H051, aunque ninguna de las dos cumple la concentración de F21), (b) los 8 como hoy, para juntar datos de ejecución, o (c) detener? Recomiendo (a): `python scripts/X1_trading.py --hipotesis --activos ANT ETHUSD`. Los demás cancelan sus OE y solo se cuidan sus OA. Ojo: esas OA pasan a los parámetros de `config.py`, así que alguna puede cerrarse por pérdida máxima.
  - Claude: antes de reiniciar, revisar qué OA se cerrarían.
  - Mauricio: elegir y reiniciar X1 en Windows.
  - Skills: egm: no aplica. firecrawl: no aplica.
- [ ] [NW] **[X5V5-S3] Probar cada hipótesis desde varias fechas de partida** (2027-01-01, salió de S1): hoy el puntaje mira una sola partida y premia a la que tuvo suerte con la fecha. Cada hipótesis se corre además con cuentas nuevas de 3.000 USD que parten en otras fechas. Usa todo el periodo: no vuelve el tramo reservado (`[X5V5-R1]`). Se verifica: AMZN H050, que se quema en las 6 partidas alternativas, deja de ser la mejor, y el panel muestra el resultado por partida. (I:10 C:5 H:9 → 1.90) [dep: X5V5-W7]
  - **POR RESPONDER (Mauricio):** ¿cómo entran al criterio? (a) Quemarse en cualquier partida la deja no válida y el puntaje es la mediana de todas, o (b) solo se agrega el filtro y el puntaje sigue con la partida de siempre. Recomiendo (a): con (b) sigue ganando la de mejor fecha entre las que no se queman. Es un criterio v5 y cambia el ranking.
  - Claude: proponer las fechas y cuántas corridas suma (el tope es 2 horas por hipótesis; partir solo con las combinaciones finalistas), implementar y volver a medir las 8 mejores. Base: `X5/verificaciones_v5/S1/S1_partidas.py`.
  - Mauricio: elegir el criterio.
  - Skills: egm: `review` del diseño. firecrawl: no aplica.
- [ ] [NW] **[X5V5-S4] Sin fechas fijas dentro de la política** (2027-01-01, salió de S1): AMZN, TSLA, MSFT y GOOGL no ponen niveles hasta una fecha elegida mirando toda la historia (por ejemplo `@2022-12-20`). TSLA sin esa fecha termina en 41 USD. Se verifica: el revisor rechaza una política que decide según una fecha escrita, con prueba, y acepta una condición del estado (por ejemplo, el rango visto). (I:9 C:2 H:8 → 4.24) [dep: X5V5-S3]
  - Claude: agregarlo al revisor y a la skill del loop, y marcar las hipótesis que la usan.
  - Skills: egm: no aplica. firecrawl: no aplica.
- [ ] [NW] **[X5V5-S5] X1 no debe heredar las OA de la simulación** (2027-01-01, salió de S1): al partir, X1 copia los niveles de la corrida simulada, que incluyen sus OA. En NVDA son 181 de 226 niveles, y quedan 88 bajo el precio en vez de 216. Se verifica: al reiniciar con una cuenta distinta de la simulada, los niveles salen de las OA reales; prueba nueva en `tests/test_x1_hipotesis.py`, que hoy usa la misma cuenta y no lo ve. (I:8 C:3 H:8 → 2.67) [dep: X5V5-W7]
  - Claude: regenerar los niveles al partir con las OA y la cuenta reales, sin perder el reloj ni la memoria de la política, y revisar si en BTCUSD explica los 2 niveles bajo el precio de 70.
  - Skills: egm: no aplica. firecrawl: no aplica.
- [ ] [NW] **[X5V5-F21] Regla de concentración: coeficiente de variación de los huecos** (2027-01-01, Mauricio; contexto en el apartado 17 de `x5v5_plan.md`): una hipótesis vale solo si el coeficiente de variación de los huecos entre mínimo visto, niveles (OE, OA y O0) y máximo visto no pasa de 0,5 en ninguna regeneración. La que no cumple no es válida; no se reajusta. Se verifica: el revisor y el motor la marcan como no válida, con prueba, y el panel y las métricas no la cuentan. (I:9 C:3 H:9 → 3.00) [dep: X5V5-W5, X5V5-W7]
  - **POR RESPONDER (Mauricio, de la revisión S1):** ¿el coeficiente se mide en todo el rango visto o solo en la zona donde la hipótesis pone niveles? En todo el rango cumplen 2 de 64, y cualquier hipótesis que concentre niveles cerca del precio queda fuera aunque estén bien separados; el hueco mínimo (F23) ya evita el montón de ANT. Lo decidido hasta ahora es todo el rango, con 0,5; responder antes de implementar.
  - Claude: implementarlo y probarlo cuando termine W7 (no tocar `scripts/` antes).
  - Skills: egm: no aplica. firecrawl: no aplica.
- [ ] [NW] **[X5V5-F23] Hueco mínimo de un cuarto del promedio** (2027-01-01, se separó de F21): regla del reparto, no causa de eliminación: no se genera un nivel a menos de un cuarto del hueco promedio de otro nivel o de una OA. Vale igual en el backtesting y en `X1 --hipotesis`, porque comparten el generador. Se verifica: ningún nivel libre queda más cerca que eso de un vecino. (I:6 C:2 H:5 → 2.74) [dep: X5V5-F21]
  - Claude: implementarlo en `X5V5_niveles.py` y revisar que no suba el coeficiente de variación.
  - Skills: egm: no aplica. firecrawl: no aplica.
- [ ] [NW] **[X5V5-S6] Revisión automática antes de exportar a X1** (2027-01-01, salió de S1): hoy el loop exporta cada nueva mejor sin mirar nada, y X1 la toma un minuto después del `pull`. Exportar solo si pasa las partidas (S3), no trae fechas fijas (S4), cumple la concentración (F21) y respeta el techo de riesgo. Se verifica: una que no cumple no cambia `X5/v5/mejores/` y el motivo queda escrito. (I:9 C:2 H:8 → 4.24) [dep: X5V5-S3, X5V5-S4, X5V5-F21]
  - **POR RESPONDER (Mauricio):** ¿el techo de nivel de riesgo 14 vale también para la demo? Hoy AMZN va en 100, GOOGL en 75, NVDA en 40 y MSFT en 38. Recomiendo que sí: la demo ensaya la cuenta real. El loop puede seguir buscando sobre 14, pero eso no se exporta.
  - Claude: implementarlo en `X5V5_exportar.py`.
  - Mauricio: confirmar el techo.
  - Skills: egm: no aplica. firecrawl: no aplica.
- [ ] [NW] **[X5V5-F24] Retirar las no válidas y exportar la mejor válida** (2027-01-01, se separó de F21): medir de nuevo las 8 mejores de cada activo (`X5/verificaciones_v5/F21/F21_medir.py`), retirar las que no cumplen, volver a correr las válidas con el hueco mínimo y exportar a `X5/v5/mejores/` la mejor válida de cada activo; un activo sin válida queda sin exportar una nueva y anotado. Se verifica: cada archivo de `mejores/` que cambie apunta a una hipótesis que cumple. (I:9 C:2 H:8 → 4.24) [dep: X5V5-F21, X5V5-F23, X5V5-S6]
  - Nota (S1): "válida" incluye ahora S3 y S4. La candidata de ANT (H023) no trae fecha fija y pasó las dos partidas probadas.
  - Claude: hacerlo; antes del commit y push, pedir el visto bueno.
  - Mauricio: aprobar el commit y push.
  - Skills: egm: no aplica. firecrawl: no aplica.
- [ ] [NW] **[X5V5-F22] Reiniciar en X1 un activo cuya hipótesis no cumple** (2027-01-01, Mauricio): si la hipótesis que opera no cumple F21 y hay una válida que la reemplace, X1 cierra todas las OA del activo aunque sea con pérdida, cancela sus OE y parte de cero. Sin reemplazo válido no cierra nada. Vale para los casos futuros. En demo está autorizado sin preguntar; antes de una cuenta real se vuelve a decidir. Se verifica: con el MetaTrader5 simulado, no quedan OA ni OE anteriores antes de poner las nuevas. (I:9 C:3 H:7 → 2.65) [dep: X5V5-F21]
  - Nota (S1): al reiniciar, partir también de cero con el máximo de la cuenta (`valor_maximo`), que hoy se hereda al cambiar de hipótesis y mueve la caída que ve la política.
  - Claude: implementarlo en X1 con pruebas.
  - Skills: egm: no aplica. firecrawl: no aplica.
- [ ] **[X5V5-W9] Reinicio en la demo de Windows** (2027-01-01): `git pull --ff-only` y reiniciar `X1 --hipotesis`. El primero es ANT (opera H048, no válida; 24 OA al 2027-01-01). Se repite por cada activo que consiga una válida. Se verifica: el zip muestra que el activo reiniciado quedó solo con OE y OA de la hipótesis nueva y `errores.log` no trae errores. (I:9 C:2 H:7 → 3.97) [dep: X5V5-F22, X5V5-F24, X5V5-S5]
  - Claude: dejar el script de chequeo y el paso a paso (skill `mac-to-windows`).
  - Mauricio: correrlo en Windows y traer el zip.
  - Skills: egm: no aplica. firecrawl: no aplica.
- [ ] [NW] **[X5V5-F25] Loops hasta tener una hipótesis válida en cada activo** (2027-01-01): BTCUSD, ETHUSD, TSLA, GOOGL, NVDA, AMZN y MSFT no tenían ninguna válida entre sus 8 mejores. Se corre `/ejecutar_loops` con la regla puesta, partiendo por esos 7; cada activo que consiga una pasa por F24 y W9. Reemplaza la pregunta de W7 sobre buscar de nuevo en ANT, ETHUSD y TSLA. Se verifica: los 8 activos con una válida exportada. (I:9 C:3 H:8 → 2.83) [dep: X5V5-F21, X5V5-F23, X5V5-S3, X5V5-S4]
  - Nota (S1): no lanzarlo antes de S3 y S4. Con el criterio de hoy volvería a elegir hipótesis que solo funcionan partiendo en 2022 o 2023.
  - Claude: dirigir el loop y avisar cada activo que consiga una válida.
  - Mauricio: lanzar `/ejecutar_loops`.
  - Skills: egm: no aplica. firecrawl: no aplica.
- [ ] **[X5V5-S7] Medir el swap y decidir si entra al simulador** (2027-01-01, salió de S1): mantener una OA de un día para otro puede costar, y el backtesting no lo cuenta. Con un 5 % anual supuesto serían unos 5.700 USD en AMZN y 2.400 en BTCUSD. Se verifica: tabla con el swap de compra de cada activo según MT5 y lo ya cobrado en la demo, y el costo estimado en cada mejor. (I:7 C:2 H:7 → 3.50)
  - Claude: script de lectura para Windows (`mac-to-windows`; de paso, el apalancamiento que aplica el bróker) y la cuenta por activo. Si pesa, queda un ítem nuevo para sumarlo al motor.
  - Mauricio: correrlo en Windows y traer el zip (puede ir junto con el de W9).
  - Skills: egm: no aplica. firecrawl: condiciones de swap del bróker.
- [ ] [NW] **[X5V5-S8] Seguimiento hacia adelante de lo exportado** (2027-01-01, salió de S1): los datos posteriores a la exportación son los únicos que la hipótesis no vio. En cada actualización semanal (O7), correr lo exportado desde su fecha de exportación con 3.000 USD y compararlo con H000 y con la demo. Se verifica: una tabla por activo que crece cada semana. (I:8 C:3 H:7 → 2.49) [dep: X5V5-F24]
  - Claude: script y una línea en el cierre de O7.
  - Skills: egm: no aplica. firecrawl: no aplica.

**Cuenta común (subió sobre el celular el 2027-01-01, tras la revisión S1)**

- [ ] [NW] **[X5V5-M1] Motor con cuenta común**: varios activos en el mismo reloj, con un solo saldo, margen y tope. Sumar curvas individuales no sirve. Se verifica: con un solo activo da lo mismo que el motor de la primera etapa. (I:10 C:6 H:9 → 1.58) [dep: X5V5-G1]
  - Nota (S1): ya no es futuro. X1 opera los 8 activos en una cuenta y los topes de las mejores suman 14,3 veces su valor. Va antes de cualquier cuenta real.
  - Claude: proponer el diseño e implementar.
  - Skills: egm: `brainstorm` + `draft` + `review` del diseño. firecrawl: cómo calcula MT5 el margen y el stop-out de una cuenta con varios activos.
- [ ] [NW] **[X5V5-M2] Reparto de capital y riesgo, y loop conjunto**: cómo se divide el tope entre activos (hoy en la demo cada uno tiene el suyo contra toda la cuenta) y un loop que parte de la mejor hipótesis de cada activo. (I:8 C:6 H:7 → 1.25) [dep: X5V5-M1]
  - Claude: proponer alternativas y simularlas.
  - Mauricio: decidir el reparto.
  - Skills: egm: `brainstorm` + `review-loop` sobre las alternativas de reparto. firecrawl: métodos de reparto de capital y riesgo (Kelly fraccionado, paridad de riesgo).

**Al final de la Etapa 1 — celular y Orca (2026-12-21, Mauricio: "olvida los reportes al celular, déjalo para el final")**

- [ ] [NW] **[X5V5-E1] Qué permite Orca y conexión del celular**: en el Mac está la 1.4.309 corriendo. Probar emparejar el celular, una sesión por activo, leer el avance sin escribirle a la sesión, y si llegan avisos. Lo que no se pueda queda escrito con su reemplazo (el resumen persistente y el panel). Se verifica en tu celular, con una sesión de prueba. (I:8 C:2 H:8 → 4.00) [dep: X5V5-G1]
  - Claude: preparar la sesión de prueba y los pasos.
  - Mauricio: ~~instalar la app Orca en el celular~~ ya la tiene (2026-12-17); falta emparejarla con el Mac y probar conmigo.
  - Skills: egm: `review-loop` sobre lo que quede escrito de Orca. firecrawl: documentación vigente de Orca (celular, avisos).
- [ ] [NW] **[X5V5-E2] Guía y ejercicio en Orca**: `docs/plans/x5v5_orca.md`: conectarse, distinguir activos, ver avances sin interrumpir, leer la curva y comparar con la mejor, pausar y reorientar. Ejercicio con BTCUSD y con ETHUSD. Se verifica (PA5): consultar durante una corrida no la detiene ni cambia su resultado. (I:8 C:2 H:7 → 3.74) [dep: X5V5-D3, X5V5-E1, X5V5-F1]
  - Claude: escribir la guía y comprobar PA5.
  - Mauricio: hacer el ejercicio desde el celular.
  - Skills: egm: `review-loop` sobre `x5v5_orca.md` (¿se entiende sin contexto?). firecrawl: documentación de Orca para los pasos de la guía.

**Opcional**

- [ ] [NW] **[X5V5-O8] Volver a correr las ganadoras con los datos nuevos** (2026-12-29, salió de X5V5-O7): tras actualizar, correr en las 8 mejores de cada activo solo la combinación ganadora (con sus semillas), para que el ranking quede con los mismos datos. Se verifica: las 8 mejores de cada activo quedan con la fecha de datos nueva. (I:5 C:4 H:4 → 1.12) [dep: X5V5-S3]
  - Claude: hacerlo en un comando (`--rehacer` hoy exige los mismos datos) y medir cuánto demora.
  - Skills: egm: no aplica. firecrawl: no aplica.
- [ ] [NW] **[X5V5-F6] Opcional: medir `a_minimo` contra ticks en las acciones y ANT** (ETHUSD se cerró el 2027-01-01: cumple desde `A` = 1, está en `done.md`): hoy es el de BTCUSD (3) multiplicado por la escala de `A`, sin medirlo (GOOGL 0,83; NVDA 0,6; AMZN 0,98; MSFT 1,58; TSLA 2,17; ANT 1,5). No bloquea nada (Mauricio, 2026-12-22): sin ticks el motor usa la regla por defecto. De la revisión S1: las mejores de AMZN usan `factor_B` de 0,03 a 0,20, más chico que lo probado contra ticks (0,2 a 0,7), así que conviene medir también esa combinación. Se verifica: en cada activo, ticks y minutos ordenan igual las hipótesis desde el `A` que quede como mínimo (`X5V5_ticks.py medir`). (I:5 C:4 H:5 → 1.25) [dep: X5V5-F3]
  - Claude: `X5V5_ticks.py` hoy no pasa `fuera_de_sesion` ni `aperturas` al motor: agregarlo, escalar la grilla de `A` por activo, dejarte los comandos y poner el valor medido en la ficha con su origen. Los ticks de las acciones parten el 2026-06-01; para más historia hay que bajarlos en Windows (`FECHA_INICIAL_TICKS` más atrás, borrar el parquet del activo y `python scripts/X0_data_supports.py --ticks`; el bróker puede no tenerlos).
  - Mauricio: decidir si traes los ticks y correr los comandos; si no, el ítem queda como está.
  - Skills: egm: `lite` sobre el resultado de la medición. firecrawl: no aporta.
- [ ] [NW] **[X5V5-O9] Confirmar en Windows el `hash` nuevo de X2** (2026-12-29, salió de X5V5-O6): tras `git pull` y un par de días, `hashrate` de BTCUSD en `x2_history.json` cambia de un día a otro y ETHUSD queda vacío. (I:4 C:1 H:3 → 3.46) [dep: X5V5-O6]
  - Claude: revisar el historial que traigas.
  - Mauricio: `git pull` en Windows y traer `resources/x2/x2_history.json`.
- [ ] [NW] **[X5V5-C16] Umbrales de "sin señal" del monitor con datos directos** (2026-12-29, salió de X5V5-C13): hoy valen 60 minutos en `formulando` y entre ciclos y 10 en el cierre, medidos de forma indirecta con las tandas guardadas (`docs/context/decisiones.md`). Con unos días de loops corriendo, el monitor guarda `inicio_fase` de cada fase y da la duración real. Se verifica: los umbrales quedan fijados con la duración medida (p95 o similar) y no hay ámbar falso en los ciclos de esos días. (I:3 C:3 H:3 → 1.00) [dep: X5V5-C13]
  - Claude: leer `inicio_fase` de varios ciclos (o dejar que `anotar` guarde un historial chico), calcular las duraciones por fase y ajustar `UMBRAL_SIN_SENAL_S` y `UMBRAL_CIERRE_S` en `scripts/X5V5_monitor.py`.
  - Mauricio: dejar correr los loops con el monitor unos 3 días.
  - Skills: egm: no aplica. firecrawl: no aplica.

**En pausa: historia de X2 (2027-01-01; ninguna de las 8 mejores usa X2, se retoma si una hipótesis la necesita)**

- [ ] [NW] **[X5V5-O3] Cripto: historia de X2 para ETHUSD** (2026-12-28): sumar ETHUSD a `X5V5_x2_historia.py`, con las mismas métricas salvo `supply_ratio` (no tiene máximo) y `hash` (Ethereum ya no mina). Se verifica: calza con `x2_history.json` con las tolerancias de O1. (I:4 C:3 H:3 → 1.15) [dep: X5V5-O1]
  - Claude: confirmar las fuentes para ETH, construir y probar.
  - Skills: egm: no aplica. firecrawl: fuentes de ETH.
- [ ] [NW] **[X5V5-O4] Acciones: historia de X2 para TSLA, GOOGL, NVDA, AMZN y MSFT** (2026-12-28): sus métricas son otras (`roe`, `margins`, `fcf_yield`, etc.) y cada dato entra recién desde que la empresa lo publicó. Se verifica: calza con `x2_history.json` por métrica y cambiar un dato posterior a `t` no cambia nada anterior. (I:5 C:7 H:3 → 0.55) [dep: X5V5-O1]
  - Claude: proponer fuentes con fecha de publicación antes de construir; contrastar también los valores de hoy de X2 contra esa fuente.
  - Skills: egm: `lite` una vez elegidas las fuentes. firecrawl: es lo principal.
- [ ] [NW] **[X5V5-O5] ANT: historia de X2 desde que cotiza** (2026-12-28): empresa que debutó el 2026-11-19, con pocos estados financieros publicados; puede que varias métricas no existan todavía. Se verifica: cada métrica queda con dato o con el motivo de por qué no hay. (I:3 C:4 H:2 → 0.61) [dep: X5V5-O4]
  - Claude: ver qué métricas de acciones existen para ANT y sumarlas.
  - Skills: egm: no aplica. firecrawl: publicaciones de ANT.

**En espera de datos de Windows (2026-12-23, Mauricio: "déjalo como último to do por ahora")**

- [ ] **[X5V5-F11] (RETOMAR DESDE EL 2027-01-04) Registrar los horarios de mercado de cada activo desde X0** (Mauricio, 2026-12-23: "buscar métodos para entender los horarios de cada activo que agregue", con `market_status.py` dentro de X0 y JSONs): cada ciclo de X0 (una hora) agrega una foto del estado del mercado a `resources/x0/horarios/{VALOR}.jsonl` (hora UTC y de Nueva York, offset del servidor, estado, `trade_mode`, edad del último tick, próximo cambio) y `scripts/horarios_mercado.py base` saca el horario real de cada activo desde las velas H1 de `Data/`. Se verifica: en Windows, tras unos ciclos de X0, hay una línea por ciclo por activo; y la línea base calza con lo que X0 observa. (I:5 C:2 H:6 → 2.74) [dep: X5V5-F9]
  - Claude: hecho (2026-12-23): `scripts/horarios_mercado.py`, enganchado en `_ciclo_activo` de X0 bajo `mt5_lock` y con su prueba (`tests/test_horarios_mercado.py`, 5). Falta leer los JSONs cuando haya días de datos: contrastar `estado` y `edad_tick_s` con la línea base, y decidir si `market_status.py` necesita un horario propio por activo (ver Estado).
  - Mauricio: (en curso desde 2026-12-23, lo está corriendo) en Windows, `git pull --ff-only`, reiniciar X0 y dejarlo correr varios días (incluido un fin de semana y, si se puede, un feriado de EE.UU.); copiar o subir `resources/x0/horarios/` cuando quieras que lo analice.
  - Skills: egm: no aplica. firecrawl: calendario de feriados y cierres anticipados de NYSE/Nasdaq y horarios de extensión del bróker, para comparar con lo observado.
  - Estado (2026-12-29): las fotos parten recién ahora (Windows estaba en código del 2026-12-21 y no tenía el registro). X0 reiniciado; dejarlo corriendo hasta el 2027-01-04 y ese día correr en Windows `python scripts/windows/o2_f11.py` (pasos en `docs/plans/windows_o2_f11.md`) y traer el zip.
  - Estado (2026-12-23): línea base sacada en el Mac (`resources/x0/horarios/linea_base.json`). Desde el 2026-11-17, en hora de Nueva York y un martes: TSLA y NVDA/AMZN/MSFT con velas de 6 a 16 h (más de noche algunos días desde el 2026-12-07); GOOGL de 9 a 16 h; ANT de 4 a 20 h casi todos los días. Con esto `market_status.py` (pre-market de 4:00 a 9:30 para todas) no calza con GOOGL ni con ANT. Que haya vela no prueba que se pueda operar: la corrida de Windows lo dice (`estado`, `trade_mode`, `edad_tick_s`).

**Periódicos**

- [ ] **[X5V5-O7] (SEMANAL, DESDE EL 2027-01-05) Actualizar los datos desde Windows** (2026-12-29, Mauricio): correr un `.py` en Windows y traer el zip. **Periódico:** al cerrarlo se anota en `done.md` con su fecha y se vuelve a crear aquí el mismo ítem, con la fecha corrida una semana desde el día en que se hizo. **Posición (2026-12-29, Mauricio):** antes de su fecha va último en X5_V5; desde su fecha, primero (se mueve al listar con `/todos`). Se verifica: `cobertura_datos.py` no marca nada. (I:6 C:1 H:5 → 5.48)
  - Mauricio: en Windows, `python scripts/windows/o2_f11.py` (`git pull --ff-only` solo si Claude avisa que cambió el script o hay un activo nuevo); dejar `windows_o2_f11.zip` en la carpeta del repo del Mac y escribir "dejé el zip".
  - Claude: sin loop corriendo, `python scripts/windows/o2_f11.py instalar`, `python scripts/X5V5_x2_historia.py BTCUSD` y `python scripts/cobertura_datos.py`; cerrar y volver a crear el ítem.
  - Skills: egm: no aplica. firecrawl: no aplica.

### Otros

Todo lo que hoy no es el foco; se avanza cuando lo pida Mauricio. Ojo: la demo de X1 en Windows (`[X5V4-P5]`) sigue corriendo y su primer paso cierra hacia el 2027-01-12.

#### Prioridad_0

#### X5_V4 — plan de la propuesta v4

> **Documentos**: propuesta manuscrita [`X5/X5V4.pdf`](../../X5/X5V4.pdf) (transcripción `X5V4_transcripcion.pdf`) y respuesta [`X5/X5V4_v2.pdf`](../../X5/X5V4_v2.pdf). Pruebas: `X5/verificaciones_v4/`. El plan vigente es esta sección (el informe v2 quedó atrás en tope, minutos y spread).
> **Se resuelve en orden secuencial** (A1, A2, …); cada ítem lleva `[dep: ...]`. La sección X5 se cerró el 2026-12-11 (`[X5-1]`): la meta es primero el control de riesgo, y el dinamismo solo se retoma si aparece señal en otro activo o en la demo.
> **Decisiones tomadas (2026-11-28 y 29)**: una sola receta de órdenes para X1 y el simulador, y **X1 manda**; no se cambia cómo se imita al bróker (sin cambiar precio de compra en un salto ni de cierre por pérdida máxima; en un salto se compran todas las OE cruzadas, al precio más bajo de ellas); **spread = 0** por ahora; minutos solo cuando son necesarios, con un tramo al azar ajustado a la hora; objetivo = cambio del valor de la cuenta (ΔP&L), no ΔP&L + Δcerrado; `P_max` = `max(High)` (**hecho** en X0, sin commit); `N` de 40 a 180; `A` de 1 a 20 (mínimo 1, decidido por Mauricio el 2026-12-02 en `[A3b]`); tope de posiciones como **fracción 0,5 a 1, más el caso sin tope**; `t2` hasta `tF − T`; velas trasladadas multiplicando; `T` = 365 días (era 1 mes; configurable en `scripts/X5_sampleo_config.py`, que reúne también los rangos de los 8 parámetros C1); guardar todo lo necesario. Todo parte con BTCUSD.

> **Orden de trabajo (2026-12-04)**: el objetivo es biobjetivo, no quemar la cuenta y ganar lo más posible (`decisiones.md`, `P4_resultados.md`); el estado del mercado no ayuda a cambiar los parámetros (`P1_resultados.md`). Se parte en demo con `NIVEL_RIESGO` = 10 (tope 0,85) y pérdida máxima 250, y Mauricio lo sube por pasos (`P3_resultados.md`: la quema empieza sobre tope 1,0).
> 1. `[P3]` **hecho** (2026-12-04). 2. `[P2]`: X1 con tope (rama aparte). 3. `[F5]` **hecho** (2026-12-07, probado en Windows y unido a `master`). 4. `[P5]` demo (mientras corre, en el Mac: `[P7]` zonas con 180 soportes **hecho** (2026-12-10) y `[P6]` demo contra simulador, **pospuesto el 2026-12-12**). 5. `[F4]` otros activos: ahora lo primero (`[F4a]` a `[F4g]`, ETHUSD y TSLA). 6. `[Q1]` a `[Q3]` **hechos** (2026-12-08): el dinamismo según la cuenta no le ganó a la fija y se descartó (`Q_resultados.md`); `[Q4]` descartado. Redes y soportes: `X5_V4_pausa`.

**Fase P — Llevar a demo lo que ya sabemos**

- [ ] **[X5V4-P5] Demo: observar y subir el tope por pasos**: con X1 en demo (BTCUSD; desde el 2026-12-15 también ETHUSD y TSLA), mirar cada semana: valor de la cuenta, cuántas Órdenes Abiertas hay contra el cupo, caída máxima y si se acercó a la mitad del capital. Mauricio sube `NIVEL_RIESGO` de config.py por pasos (parte en 10, tope 0,85; plan: hasta 21, tope 1,235, `[X5V4-P7]`) cuando pasen 4 semanas sin acercarse al colchón; zonas en `config.py` (verde 0–14, amarilla 15–21, roja 22+). Pasar a cuenta real solo si Mauricio lo decide (la simulación no mostró quema hasta nivel 14). (I:9 C:2 H:7 → 3.97) [dep: X5V4-P2, X5V4-P3]
  - Claude: dejar la lista de qué mirar y el criterio de cada paso; revisar los resultados que traiga Mauricio. Lista y criterios hechos el 2026-12-05 en [`docs/plans/x5v4_p5_demo.md`](../plans/x5v4_p5_demo.md) (umbrales propuestos, falta tu aprobación); falta revisar resultados. En cada zip, mirar también los errores sueltos de MT5 que el chequeo no cuenta (en P2w: 4 con retcode 10013 al eliminar OE y 2 con 10011 al mover el SL en 63 h; X1 siguió sin problema).
  - Mauricio: antes de partir, en Windows, con `master` ya con `[X5V4-P2]` y `[X5V4-F5]`: en `scripts/config.py` volver `TOPE_OA_FRACCION` a `0.5 + 3.5 * NIVEL_RIESGO / 100` (en P2w estaba en `0.2` para forzar cupo 2; deja `VALORES = ['BTCUSD']`, sin commitear, y no uses `git restore`), reiniciar `python scripts/X1_demo.py correr` y anotar la fecha de partida (F5 ya está probado y en `master`): desde ahí cuentan las 4 semanas. Luego dejar correr la demo y decidir el paso a real.
  - Estado (2026-12-17, zip `demo_p2_20261217_1237.zip`, 259 h de corrida): 3 de 4 pruebas de P2 OK; la 4 falla por un `PermissionError` al reemplazar `cambios_BTCUSD.jsonl` (15-dic 17:36, probablemente OneDrive; X1 siguió y no afectó las órdenes). El tope funciona: BTCUSD queda con 10 OA y 0 OE; el 15-dic, con X1 apagado 28 h, había 12 OA contra cupo 10 y al reiniciar eliminó 45 OE. Equity 3.146 (99 % de 3.180) y mínimo 2.777 (87 %, 16-dic). **Cambió lo que se mide**: ETHUSD y TSLA entraron a `VALORES` el 2026-12-15 11:50 y cada activo tiene su cupo (10, 13 y 13: hasta 36 OA; máximo visto 18) contra el equity de toda la cuenta. El conteo de 4 semanas se **reinició el 2026-12-15** (confirmado por Mauricio y aplicado en Windows el 2026-12-17, con el `desde` de `p5_estado.json` en `2026-12-15T11:50:43` y X1 reiniciado): el primer paso cierra hacia el 2027-01-12. Lo del 2026-12-07 queda solo como referencia de BTCUSD. El 2026-12-17 (~13:30) ETHUSD y TSLA pasaron a tope 0,50 (cupo 7) y Mauricio decidió no reiniciar el conteo: los primeros 2 días de ETHUSD y TSLA fueron con cupo 13, hay que leerlos así.
  - Claude: ~~arreglar el resumen de `scripts/X1_demo.py` para que mire cada activo con su cupo~~ **hecho el 2026-12-17** (sin tocar la lógica de X1; `tests/test_x1_demo.py`, 22 pruebas OK): `equity_demo.csv` guarda las OA y el cupo de cada activo (`por_activo`), `evaluar_paso` pide que **algún** activo llene y libere su cupo y `chequear` cuenta cierres y aperturas por activo. Falta que Mauricio lo lleve a Windows (abajo). Sin detalle por activo quedan las filas del 15 al 17-dic.
  - Mauricio: para que el resumen nuevo funcione, en Windows: `git pull` (sin `git restore`: `config.py` tiene cambios locales) y reiniciar `python scripts/X1_demo.py correr`. No cambia el conteo (el `desde` queda en `p5_estado.json`); el primer minuto agrega la columna `por_activo` a `equity_demo.csv` sin perder filas. Evitar tener ese CSV abierto en Excel en ese momento.
  - Mauricio: ~~en Windows cambiar `desde` a `2026-12-15T11:50:43` en `resources/x1/logs/p5_estado.json` (sin borrar el archivo: así queda el capital de referencia 3.180,18)~~ **hecho el 2026-12-17**, con X1_demo detenido y vuelto a partir; el bloque P5 de `empaquetar` muestra `desde 2026-12-15`.
  - Skills: egm: `review-loop` sobre el criterio de cada paso, antes de subir el nivel. firecrawl: condiciones del bróker y significado de los retcode de MT5 (10011, 10013).

> **Secuencia ETHUSD y TSLA (2026-12-12)**: lo que sigue, en el orden de Mauricio: `[X5V4-F4a]` (**hecho el 2026-12-12**) → `[X5V4-F4b]` (**hecho el 2026-12-13**) → `[X5V4-F4c]` (**hecho el 2026-12-14**; `[X5V4-F4d]` **hecho el 2026-12-13**) → `[X5V4-F4e]` (**hecho el 2026-12-15**) → `[X5V4-F4f]` (**hecho el 2026-12-16**) → `[X5V4-F4g]` solo si hace falta. `[X5V4-P6]` se pospuso el 2026-12-12 (Mauricio) hasta tener más semanas de demo y los ticks; `[X5V4-F4a]` ya no depende de él. Las `[dep: ...]` fijan ese orden y ETHUSD y TSLA van juntos en cada paso. Para poder comparar con BTCUSD, `s_t` parte con las 5 variables de siempre; las variables de X3 se prueban recién en `[X5V4-F4g]`. Los fundamentales de X2 no entran: su historia parte el 2026-06-25, después del examen final (2026-04-01); siguen en `[X5V4-F6]`.

- [ ] [NW] **[X5V4-F4g] Opcional: variables de X3 en `s_t` de TSLA**: `[X5V4-F4f]` cerró sin que la red gane en TSLA; solo si quieres probarlo. Agregar al catálogo de `calcular_estado` (`X5V4_estado.py`) las que elijas (RSI, MACD, momentum), calculadas desde las velas H1 y no desde `resources/x3/` (en el Mac solo está ETHUSD, y `dist_nearest_support`, `dist_floor_support` y `density_2pct` dependen de soportes que en v4 se sortean). Con su prueba causal y medidas con el criterio de `[X5V4-B1]` antes de reentrenar. (I:5 C:4 H:5 → 1.25) [dep: X5V4-F4f]
  - Claude: implementar las variables, medirlas y reentrenar si pasan el criterio de B1.
  - Mauricio: elegir qué variables de X3 probar.
  - Skills: egm: `lite` para las variables y su prueba causal. firecrawl: no aporta.
- [ ] **[X5V4-F4] Otros activos: demo y resto de acciones**: lo que queda del proceso después de `[X5V4-F4a]` a `[X5V4-F4g]` (ETHUSD y TSLA): `14_biobjetivo.py` por activo con los rangos nuevos, sumarlos a `VALORES` en la demo y después GOOGL, NVDA, AMZN y MSFT. Medir en días de mercado, sobre todo TSLA. (I:7 C:3 H:3 → 1.53) [dep: X5V4-P2, X5V4-P3, X5V4-F4e]
  - ~~Cuándo (propuesta 2026-12-11): sumar ETHUSD y TSLA a `VALORES` recién al cerrar el primer paso de `[X5V4-P5]` (hacia el 2027-01-04)~~ **Mauricio los sumó a la demo el 2026-12-15 11:50**, antes de lo propuesto y sin decidir el reparto del tope entre activos: hoy cada uno tiene su cupo (10, 13 y 13) contra el equity de toda la cuenta, y los tres corren con `NIVEL_RIESGO` 10 (TSLA tenía propuesta 0, tope 0,50). Por eso el conteo de `[X5V4-P5]` se reinicia ese día. Ojo con TSLA: apalancamiento 5 contra 400 de BTCUSD (el margen pesa mucho más) y `UNITS` 100. Primeros 2 días: deals cerrados con ganancia en ETHUSD (+44,9 USD, 4 cierres) y TSLA (+26,3 USD, 9 cierres), sin errores nuevos de órdenes.
  - Falta: ~~`14_biobjetivo.py` de ETHUSD~~ **hecho el 2026-12-17** (ver abajo) y decidir el reparto del tope entre activos.
  - Claude: correr `14_biobjetivo.py` para ETHUSD y TSLA con las tablas de `[X5V4-F4e]`, proponer su `NIVEL_RIESGO` de partida en demo y repetir el proceso con GOOGL, NVDA, AMZN y MSFT.
  - Estado (2026-12-14): TSLA hecha, en [`F4_resultados.md`](../../X5/verificaciones_v4/F4_resultados.md): propuesta `NIVEL_RIESGO` 0 (tope 0,50) con pérdida máxima 200. Antes de sumarla a `VALORES` hay que decidir cómo repartir el tope entre activos (hoy X1 lo aplica a cada uno contra toda la cuenta).
  - Estado (2026-12-17): ETHUSD hecha, en [`F4_resultados.md`](../../X5/verificaciones_v4/F4_resultados.md): propuesta `NIVEL_RIESGO` 0 (tope 0,50), como TSLA. Con pérdida máxima 170 a 190 no hay quema hasta tope 1,0; la casi quema va de 5,3 % (tope 0,50 a 0,60) a 27,3 % (0,85 a 1,00), con ganancia de +233 a +419. La demo la tiene hoy en 10 (tope 0,85). Falta que Mauricio apruebe el nivel de partida de ETHUSD y de TSLA.
  - Claude: **hecho el 2026-12-17** el tope por activo, tras "partamos con 0,5" de Mauricio: ETHUSD y TSLA con `NIVEL_RIESGO_ACTIVO` 0 (tope 0,50, cupo 7 con equity 3.000); BTCUSD sigue en 10 (0,85, cupo 10). Cambios en `config.py` (`tope_oa_fraccion`), `X1_trading.py` (`cupo_de_valor`, `imprimir_estado_tope`) y `X1_demo.py` (`_muestra_cuenta`); 32 pruebas OK. Registrado en `decisiones.md`. Sin commit todavía.
  - Mauricio: ~~para que ETHUSD y TSLA pasen a 0,50, en Windows: `git pull`, reescribir `VALORES` a mano y reiniciar `python scripts/X1_demo.py correr`~~ **hecho el 2026-12-17** (commit `e8ea401`; la consola de Windows muestra `equity 3,189.06: BTCUSD 9/10 (0.85) | ETHUSD 1/7 (0.50) | TSLA 1/7 (0.50)`: cupos 10, 7 y 7 como se esperaba). Queda el `stash@{0}` de Windows (solo `VALORES`): borrarlo cuando ETHUSD y TSLA corran bien. El conteo de `[X5V4-P5]` **sigue desde el 2026-12-15** (decidido por Mauricio el 2026-12-17).
  - Mauricio: ~~actualizar `Data/` y `Data_minuto/` (ETHUSD y TSLA incluidos)~~ **hecho el 2026-12-11** (BTCUSD, ETHUSD y TSLA, hora y minuto, hasta el 2026-12-12 02:00 en cripto y 2026-12-11 21:00 en TSLA; sin duplicados ni nulos). Falta traer desde Windows GOOGL, NVDA, AMZN y MSFT cuando toque.
  - Skills: egm: `review-loop` sobre la propuesta de nivel y reparto del tope. firecrawl: especificaciones y horarios de GOOGL, NVDA, AMZN y MSFT en el bróker.
- [ ] **[X5V4-F6] Acciones: ¿los fundamentales explican cuánto invertir?**: idea de Mauricio (2026-12-07). En BTCUSD el estado del mercado no ayudó (`P1_resultados.md`), pero en acciones el score fundamental de X2 (`[0,1]`, `resources/x2/`) podría explicar si conviene invertir fuerte, débil o no invertir (tope de Órdenes Abiertas, `A`, pérdida máxima o apagar el activo por un tiempo). Entrenar solo para acciones (TSLA, GOOGL, NVDA, AMZN, MSFT) con los fundamentales como variable de entrada. Antes de entrenar, mostrar con un análisis estadístico que el fundamental se relaciona con el resultado (ganancia, caída máxima, casi quemar) y escribir el criterio antes de calcular, igual que en `[X5V4-Q1]`. Ojo: solo sirve si hay fundamentales con su fecha real (sin mirar el futuro) en todo el periodo recolectado. (I:8 C:6 H:5 → 1.05) [dep: X5V4-F4]
  - Claude: ver cuánta historia puntual de fundamentales hay (`x2_history.json`), proponer el análisis y el criterio, y si pasa, entrenar con el mismo esquema de las redes pausadas (`X5V4_tablas.py`) y comparar contra la fija por activo.
  - Mauricio: aprobar el criterio y traer desde Windows el historial de X2 si falta aquí.
  - Skills: egm: `review-loop` sobre el análisis y el criterio, antes de calcular. firecrawl: fuentes de fundamentales con fecha real de publicación.
- [ ] **[X5V4-P6] Comparar la demo con el simulador en los mismos días** (pospuesto el 2026-12-12, después de ETHUSD y TSLA): en menos de 4 días de demo hubo 68 ventas (42 el primer día) y el simulador promedia unas 3 al día; no se sabe si fue el mercado o una diferencia entre simulador y robot. Correr `X4_v4_recolector` sobre los mismos días con los soportes y parámetros de la demo y comparar ventas, Órdenes Abiertas máximas y valor de la cuenta con `deals.csv`, `ordenes.csv` y `equity_demo.csv` de los zips (`resources/x1/entrega/`). Puede partir con los zips ya entregados y repetirse con más semanas. Mirar también spread y swap reales (el simulador los pone en 0; en esas 68 ventas el bróker no cobró swap ni comisión). (I:8 C:5 H:7 → 1.50)
  - Claude: **primera corrida 2026-12-12**: el simulador opera como la demo con 3,7 días (ventas por día dentro de 1; OA 7 contra 6) y gana 12 a 14 % más; causas (spread de compra y, sin probar, atraso del trailing stop de X1) en [`P6_resultados.md`](../../X5/verificaciones_v4/P6_resultados.md). Quedó abierto a propósito: se repite con más semanas de demo y con ticks. Sin revisar una por una: las 8 compras solo de la demo y las 10 solo del simulador. **Avance 2026-12-11**: los soportes se reconstruyen con `cambios_BTCUSD.jsonl` (un registro por reemplazo, hasta 2026-12-07 15:45 hora del PC; desde ahí X0 no los cambió y quedan fijos), así que no hace falta la copia horaria en `X1_demo.py` ni tocar la demo. Script listo: `X5/verificaciones_v4/21_p6_demo_vs_simulador.py`. Dos cosas a mirar al leer el resultado: X1 estuvo apagado del 2026-12-07 15:49 al 22:09 (hora del PC) mientras el bróker seguía con sus OE y stops, y el tope fue 0,20 solo entre las 13:42 y las 15:49 de ese día (0,85 el resto).
  - Mauricio: ~~**bloqueante**: copiar `Data/BTCUSD.parquet` y `Data_minuto/BTCUSD.parquet` actualizados~~ **desbloqueado el 2026-12-11**: ya están al día (hasta el 2026-12-12 02:00). El script ya corrió. Si quieres cubrir más días, entregar un zip nuevo en `resources/x1/entrega/`. Pendiente para cuando se retome (2026-12-12): traer los ticks de los días de la demo (`python scripts/X0_data_supports.py --ticks` en Windows y copiar `Data_ticks/BTCUSD.parquet`, hoy llega al 2026-12-01 09:49) para ver si el atraso del trailing stop de X1 explica la diferencia de ganancia; Mauricio los entregará más adelante.
  - Skills: egm: `review-loop` sobre `P6_resultados.md`. firecrawl: cómo trata MT5 el spread de compra y el trailing stop.

**Heredados de la sección X5** (cerrada el 2026-12-11)

- [ ] [NW] **[X5-2] Respaldo de `X5_otros/` fuera del Mac**: 635 MB; lo irrecuperable son `resources/x5_alt/q5/` (104 MB) y los PDF. Antes de mover o borrar nada. No se archiva ninguna pieza en `X5/archivo/` mientras no se retomen las redes. (I:7 C:2 H:8 → 3.74)
  - Claude: zip verificado (2026-12-13, 262 MB, 4.109 archivos, `unzip -t` sin errores) en `~/Desktop/X5_otros_respaldo_2026-12-13.zip`. Si `X5_otros/` cambia, rehacerlo.
  - Mauricio: mover ese zip a un disco externo o a tu nube (falta para cerrar; en este Mac no está fuera todavía).
  - Skills: egm: no aporta. firecrawl: no aporta.

#### X5_V4_pausa — redes, estado y soportes (en pausa)

> **En pausa desde el 2026-12-04**: `[P1]` mostró que el estado del mercado no cambia la mejor configuración rápida en BTCUSD (4 años). Se retoma solo si `[P3]` u otros activos muestran señal de estado. Desde el 2026-12-10 la evaluadora también perdió en la ronda 3 de `[C4]`; se repite `[C4]` con un activo nuevo (acción, p. ej. TSLA). Las tablas de entrenamiento ya están hechas (`[B3]`, `scripts/X5V4_tablas.py`). Si se retoma el dinamismo, de la escalera de noviembre faltan sin probar `A`, `factor_B` y pérdida máxima en unidades de volatilidad (ATR) y los parámetros de búsqueda de soportes.

- [ ] [NW] **[X5V4-C5] Red decisora (tu "backpropagation desde adelante al centro")**: `s_t → y_t` = (`A`, `factor_B`, `PERDIDA_MAX`, tope), con salida en forma de S para respetar mínimo y máximo y un límite de cuánto cambia por paso (tu función `f_p`). Se entrena a través de la evaluadora congelada, promediando los `m` escenarios por igual (`[B5]` descartado: los pesos por parecido no le ganaron a la fija) y castigando los peores. (I:10 C:6 H:8 → 1.49) [dep: X5V4-C4, X5V4-B5, X5V4-C1d, X5V4-C1e]
  - Claude: implementar y entrenar.
  - Skills: egm: `draft` + `review` de la red antes de entrenar. firecrawl: referencias de redes evaluadora y decisora con límite de cambio por paso.
- [ ] [NW] **[X5V4-C6] Verificar con el simulador, no con la red**: correr en `X4_v4` lo que la decisora elige, fuera de muestra, contra la mejor fija y el modelo simple. Si no les gana, no hay dinamismo. (I:10 C:3 H:8 → 2.98) [dep: X5V4-C5]
  - Claude: correr y reportar.
  - Mauricio: decidir si se pasa a los soportes.
  - Skills: egm: `review-loop` sobre el reporte. firecrawl: no aporta.
- [ ] [NW] **[X5V4-D1] Aprender qué soportes sirven**: desde `(s_t, h_t, y_t)` y `η_t` (o cada nivel, según `[B3]`) al resultado. (I:10 C:6 H:8 → 1.49) [dep: X5V4-C6]
  - Claude: entrenar y comparar las dos formas.
  - Skills: egm: `brainstorm` + `review` de las dos formas. firecrawl: trabajos de aprendizaje sobre niveles de soporte.
- [ ] [NW] **[X5V4-D2] Construir `η_t*`**: el conjunto óptimo y ordenado (`p^j < p^{j+1}`) según el modelo, con escenarios, castigo de la cola y tope de exposición (sin él, todo se amontona en el mejor nivel). (I:9 C:5 H:7 → 1.59) [dep: X5V4-D1]
  - Claude: implementar y verificar en `X4_v4`.
  - Skills: egm: `draft` + `review` de la optimización. firecrawl: métodos de optimización con castigo de cola (CVaR).
- [ ] [NW] **[X5V4-D3] ¿Mueren X0 y `G_slow`?**: `η_t*` contra X0, grilla pareja y soportes al azar, en meses fuera de muestra. (I:9 C:3 H:8 → 2.83) [dep: X5V4-D2]
  - Claude: comparar y recomendar.
  - Mauricio: decidir si X0 sigue, cambia o se retira.
  - Skills: egm: `review-loop` sobre la recomendación. firecrawl: no aporta.
- [ ] [NW] **[X5V4-D4] Solo si X0 sigue: parámetros lentos y eficiencia**: red `s_t → [N, K, λ, N_EXP]` y mejora de X0 ("mejor función objetivo (FO) en menos tiempo", tu posdata): primero arreglar la FO (hoy premia la grilla pareja), luego programación dinámica, y medir el impacto en dinero. (I:7 C:6 H:5 → 0.99) [dep: X5V4-D3]
  - Claude: proponer el rediseño y medirlo.
  - Mauricio: aprobar.
  - Skills: egm: `brainstorm` + `draft` + `review` del rediseño de la FO. firecrawl: programación dinámica para ubicar niveles (k-medianas en 1D).
- [ ] [NW] **[X5V4-E1] Ritmos C0, C1 y C2**: fijar `paso_c0` y `paso_c1` (múltiplos); `t % paso_c0 == 0 → C0`, `elif t % paso_c1 == 0 → C1`, `else → C2`. C2: solo parámetros rápidos; C1: además soportes nuevos con los lentos vigentes; C0: además lentos nuevos. Revisar si lo rápido necesita un `T` más corto (3 a 7 días). Ojo: aquí C0–C2 son momentos, no las antiguas clases de parámetros. (I:8 C:2 H:8 → 4.00) [dep: X5V4-D3]
  - Claude: medir el efecto de distintos pasos.
  - Mauricio: decidir.
  - Skills: egm: `review-loop` sobre la comparación de pasos. firecrawl: no aporta.
- [ ] [NW] **[X5V4-E2] Examen con cuenta continua**: toda la política operando seguida, contra la configuración actual y la mejor fija; tramo intocable una sola vez; ver sensibilidad al spread, hoy en 0. (I:10 C:5 H:7 → 1.67) [dep: X5V4-E1]
  - Claude: implementar y reportar.
  - Mauricio: decidir si pasa a producción.
  - Skills: egm: `review` del protocolo del examen antes de usar el tramo intocable. firecrawl: rangos reales de spread del bróker para la sensibilidad.
- [ ] [NW] **[X5V4-F1] X1 usa la receta**: mismas órdenes que antes (pruebas de `[A1]`), en rama aparte. Actualizar `CLAUDE.md`, que hoy dice que X4 no reimplementa la lógica de X1. (I:8 C:4 H:7 → 1.87) [dep: X5V4-E2]
  - Claude: cambiar X1 y mostrar las pruebas.
  - Mauricio: aprobar antes de unir a `master`.
  - Skills: egm: `lite` con revisión del diff; `drift-report` para dejar `CLAUDE.md` al día. firecrawl: no aporta.
- [ ] **[X5V4-F3] Parámetros dinámicos a X1, demo y real**: publicar las decisiones para que X1 las lea (con respaldo a `config.py`), probar en cuenta demo y recién después en real. (I:9 C:4 H:6 → 1.84) [dep: X5V4-F1]
  - Claude: implementar la publicación y la lista de qué mirar.
  - Mauricio: correr en Windows en demo y confirmar el paso a real.
  - Skills: egm: `brainstorm` + `draft` + `review` de la publicación de parámetros y su respaldo. firecrawl: escritura atómica en Windows con OneDrive y paquete `MetaTrader5`.

> **Dónde queda cada idea del documento**: p1: `s_t` → B1; límites y suavidad `f_p` → C5; `G_slow`/`G_fast` → C5 y D4. p2: ritmos → E1; `s_t → y_t` → C5; `y_t → z` → C4. p3: objetivo → C1; `h_t` → B2; `m` escenarios y riesgo → C3 y C5; distribución de `z*` y `y*` → C3. p4: C1 con X0 → E1; eficiencia de X0 y red de lo lento → D4; retropropagación → C4 y C5. p5: soportes al azar → A4; `η_t` óptimo → D1 y D2. p6: `t0`, `t1`, `tF`, `t2` → A4. p7: traslado y sampleo → A4; sobreajuste → B4; `T` → A4 y E1. p8: negativo → A2; 3.000 y cerrado 0 → A4; muerte de X0 → D3; inicializar una iteración → A4.

#### X1 — Robustez y estabilidad

- [ ] **X1: confirmar en Windows que las acciones conservan sus OE con el mercado cerrado**: probar el arreglo del 2026-12-28 con los activos de hoy. Cubre solo a los activos que el bróker ya rechazó en ese cierre: si no hubo ningún intento (X1 recién partido, o sin O0 por poner), `liberar_orden_lejana` todavía puede cancelar sus OE fuera de la sesión regular. Además, un activo que X1 parte viendo cerrado no recibe OE hasta que abra. (I:7 C:2 H:4 → 2.65)
  - Claude: revisar la consola y `cambios_{VALOR}.jsonl`; si aún se pierden OE, sumar el horario de sesión de `market_status.py` como segundo filtro.
  - Mauricio: en Windows, actualizar el repo, reiniciar X1 y entregar el zip después de al menos un cierre de acciones.
  - Skills: egm: no aporta. firecrawl: horarios y retcode 10044 del bróker, si se repite.

#### X4 — X4_backtester.py

> Plan de implementación: [`docs/plans/x4_plan.md`](../plans/x4_plan.md)

- [ ] **X4: usar los minutos reales cuando se requiera**: hoy `_bloque_m1` toma 60 minutos al azar; usar los de esa hora (pasar la clase `Minutos` de `X4_v4_recolector` a X4 y que X4_v4 la importe). Revisar también `_necesita_intravela`: solo mira OE y OA, no los soportes en O0 que en la misma hora pueden pasar a OE y a OA. Efecto del azar (simulador, febrero 2025): +884 USD contra -1.449 con minutos reales. Los resultados del piloto cambian. (I:8 C:2 H:7 → 3.74)
  - Claude: implementar y verificar que la copia de X4 sobre el simulador dé diferencia 0.
  - Mauricio: decidir si cambia también el criterio de cuándo usar minutos.
  - Skills: egm: `lite`. firecrawl: no aporta.
- [ ] **X4.py**: implementar según `docs/plans/x4_plan.md`. Config, estructura de carpetas, lógica de trading y secuencia de fases ya documentadas. (I:9 C:8 H:9 → 1.13)
  - Claude: implementar `X4_backtester.py` completo según el plan (config, estructura de carpetas, lógica de trading, fases).
  - Mauricico: ejecutar el backtester en Windows con datos reales y validar resultados.
  - Skills: egm: `drift-report` de `x4_plan.md` contra el código antes de hacer nada. firecrawl: no aporta.

#### Backlog

- [ ] **X0: reintentar cuando Windows niega el acceso a un archivo** (2026-12-29, salió de X5V5-F11): `errores.log` tiene `WinError 5` sueltos desde septiembre al guardar H1, M1 y ticks y al correr X2 (en ticks, una vez: BTCUSD el 2026-12-22), probablemente porque OneDrive tiene tomado el archivo; el ciclo sigue y se recupera. Se verifica: tras una semana no aparece en `errores.log`. (I:3 C:2 H:3 → 1.50)
  - Claude: reintentar el reemplazo en `_guardar_parquet_atomico` de `scripts/X0_data_supports.py`, con su prueba.
  - Mauricio: `git pull --ff-only` y reiniciar X0; opcional, sacar la carpeta del repo de OneDrive.
- [ ] Evaluar compatibilidad de librería MT5 en macOS — si se resuelve, simplifica mucho el flujo Mac↔Windows. (I:6 C:3 H:5 → 1.83)
  - Claude: investigar si existe soporte oficial o no oficial de `MetaTrader5` para macOS.
  - Mauricico: decidir si vale la pena migrar el flujo si se confirma compatibilidad.
  - Skills: egm: `review-loop` sobre la conclusión. firecrawl: es lo principal: soporte oficial o alternativas para macOS.
- [ ] Revisar con Mauricio la lógica de scoring de `calcular_FO` — ya se agregaron `v` y `f` (lo de mayor impacto); queda pendiente discutir ajustes menores (ej. `h_dist` por volatilidad, conteo de retests) (I:2 C:3 H:2 → 0.67)
  - Claude: preparar el análisis de los ajustes menores propuestos (`h_dist` por volatilidad, conteo de retests).
  - Mauricico: discutir y decidir cuáles implementar.
  - Skills: egm: `review-loop` sobre el análisis de ajustes. firecrawl: cómo se mide en la literatura la fuerza de un soporte (conteo de retests).

#### Definir si hacer

Ítems válidos técnicamente pero cuyo valor real no está claro. Antes de implementarlos hay que decidir si efectivamente tienen sentido.

- [ ] Separar descarga de datos en módulo independiente (hoy está en X0) (I:4 C:5 H:4 → 0.80)
  - Mauricico: decidir si vale la pena separar este módulo antes de implementarlo.
  - Skills: egm: `review-loop` sobre si vale la pena; `lite` si se hace. firecrawl: no aporta.
- [ ] **S7 — Criterio de parada por tasa de mejora**: agregar criterio adicional en `nuevo_optimizador_2` — si el promedio de las últimas `VENTANA_MEJORAS=10` mejoras aceptadas < `EPSILON_TASA=1e-6`, declarar convergencia aunque queden soportes sin evaluar. Complementa (no reemplaza) el criterio binario actual. Impacto principalmente cuando `delta_inicial` es muy pequeño. (I:1 C:2 H:1 → 0.50)
  - Mauricico: decidir si implementar este criterio adicional en `nuevo_optimizador_2`.
  - Skills: egm: `lite` si se implementa. firecrawl: no aporta.

---
