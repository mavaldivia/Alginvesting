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

> **Documento**: encargo de Mauricio y diseño en [`docs/plans/x5v5_plan.md`](../plans/x5v5_plan.md) (decisiones en el apartado 9, qué existe y qué falta en el 10, arquitectura en el 11, panel en el 12, colores y modelos en el 15).
> **Qué se busca**: un loop por activo que formule una hipótesis, la pruebe en todo el periodo con 3.000 USD, aprenda y siga solo. Mauricio lo mira desde Orca y desde un panel. Solo simulación: no envía órdenes reales. Parte con BTCUSD.
> **Se resuelve en orden secuencial** (A1, A2, …); cada ítem lleva `[dep: ...]`. **A1 a A6, B1 a B5, C1 a C4, D1 a D4 y D7 ya están hechos (en `done.md`), el resto está planificado**. Lo que ya tiene evidencia es lo heredado de X5_V4: el simulador, la receta de órdenes y su comparación con ticks.
> **Decisiones (Mauricio, 2026-12-17)**: panel en una página privada de claude.ai; se reserva el último 10 % (el loop aprende hasta el 2026-06-18 y el tramo reservado parte el 2026-06-19); criterio provisorio = un puntaje por hipótesis (v2, desde el 2026-12-20): `w1 · ln(valor final / 3.000) − w2 · peor caída`, con `w1` = `w2` = 1 en la ficha; la mejor es la de mayor puntaje y la frontera queda para leer; el definitivo se confirma en `[X5V5-D5]`; datos: cada corrida usa los que haya hasta la última vela y, si se actualizan, la siguiente toma los nuevos.
> **Pruebas de aceptación**: PA1 a PA5 son los cinco puntos del apartado 8 del encargo, en orden.
> **Orden por dependencias (2026-12-20, Mauricio)**: los ítems van en una sola lista secuencial, ordenada por sus `[dep: ...]`, con lo que construye el loop (D) lo más arriba que las dependencias permiten. Antes había dos bloques (el loop primero y lo que lo rodea después), pero `[X5V5-D2]` pide `[X5V5-C2]` y `[X5V5-D4]` pide `[X5V5-E1]`, así que el panel (C1, C2) y E1 subieron hasta antes de lo que los necesita. Nada se quitó. **Celular al final (2026-12-21, Mauricio)**: la conexión del celular y su guía (`[X5V5-E1]`, `[X5V5-E2]`) pasaron al final de la Etapa 1. Mientras tanto los avisos del loop salen a la terminal y el resumen queda en `resumen.md`; `[X5V5-D4]` (hecho) y `[X5V5-G1]` ya no los esperan.

**Orden de ejecución**: D5 → C6 → D6 → C5 → D4b → F1 → F2 → G1, después el celular (E1 → E2), la Etapa 2 (M1 → M2) y lo opcional (O1).

- [ ] [NW] **[X5V5-D5] Definir el criterio de mejora definitivo**: con las primeras 20 hipótesis a la vista, revisar el puntaje (v2: escala y pesos de valor final y peor caída) y decidir si se queda o cambia (por ejemplo, más valor final con un máximo de caída). Queda el criterio definitivo (versión 3 si cambia algo) y el historial recalculado. Se verifica: el panel y la memoria muestran la misma mejor con el criterio nuevo. (I:9 C:1 H:8 → 8.49) [dep: X5V5-D4]
  - Claude: mostrar qué hipótesis ganaría con cada criterio, con números. Incluir la variante que elige la mejor por el promedio menos 2 errores estándar (versión 3, con el KPI de `[X5V5-C3]`): ver si cambia quién gana y si empuja a profundizar las combinaciones con pocas semillas.
  - Claude: pasar `X5V5_metricas.py` a la versión 3 con tres objetivos (`F1` = valor final / 3.000 sin logaritmo, `F2` = peor caída y `F3` = error estándar del puntaje por semilla de los dos primeros) y los pesos `w_i = 1 / promedio(F_i)`, con el promedio sobre las 105 candidatas de H000 a H019 (`w1` 0,65, `w2` 1,50 y `w3` 20,2, como en `X5/verificaciones_v5/D5/D5_criterios.py`; sin otro peso de importancia); los `w_i` quedan fijos en la ficha del activo (si se recalcularan con cada hipótesis, el puntaje de todas se movería) y se recalculan solo en una versión nueva del criterio; de modo que sumar un objetivo después sea agregar un componente y su peso; recalcular el historial (memoria y panel) y comprobar que ambos muestran la misma mejor (con el criterio nuevo debe ser H015 `comb 0`, aceptado por Mauricio); dejar al día el `CLAUDE.md`, el apartado 9 del plan y `decisiones.md`. Idea de Mauricio (2026-12-21): una hipótesis nueva puede ser correr más semillas de una hipótesis o versión anterior, y con v3 eso debe subir su puntaje porque baja el error estándar. Comprobarlo con una prueba (mismo promedio y más semillas: menos error estándar y más puntaje; las semillas nuevas deben ser distintas de las ya usadas, porque con la misma semilla da lo mismo) y agregar a la skill `x5v5-loop` que profundizar una anterior es una hipótesis válida.
  - Mauricio: ~~elegir el criterio y cuánta caída aceptas~~ **hecho el 2026-12-21** (ver Estado).
  - Estado (2026-12-21): parte de Claude hecha en `X5/verificaciones_v5/D5/` (`D5_informe.md`, `D5_criterios.md`, `D5_criterios.py`). Con v2, sus variantes de peso, v3, Calmar y v0 gana la misma (H019 `piso50_95`, 7.600 USD, caída 55,5 %); con tope de 55 % gana H013 (6.386 USD) y con 50 % nadie cumple (la menor caída es 52,7 %). Para que gane otra por peso de la caída, w2 tendría que ser 15 veces w1. La elección quedó hecha (abajo). No se hizo el `review-loop`.
  - Estado (2026-12-21, decisión de Mauricio): criterio = v3, `w1 · F1 − w2 · F2 − w3 · F3` con `w_i = 1 / promedio(F_i)` (idea de Mauricio: que los tres objetivos queden al mismo nivel; no hay otro peso de importancia), `F1` = valor final / 3.000 (sin logaritmo), `F2` = peor caída y `F3` = error estándar, y sin tope de caída: acepta el riesgo de la ganadora actual (H019 `piso50_95`, 55,5 %). Pidió que el criterio sea siempre un puntaje ponderado de varios objetivos, que premie a las hipótesis que bajen la caída y que más adelante se pueda sumar otro (confiabilidad o cantidad de iteraciones). Con los `w_i`, 10 puntos menos de caída suman 0,15 y 10 % más de valor final 0,17. Con las 105 candidatas gana H015 `comb 0` (la misma regla está en H016 y H017; 6.858 USD, caída 55,4 %, puntaje 0,244) y H019 `piso50_95` (7.600 USD) queda 7.ª (0,167) porque sus semillas varían más en dólares; pasar de 30 a 100 semillas le sube a la ganadora unos 0,19. Con logaritmo y escalas por valor absoluto ganaba H019. Mauricio aceptó (2026-12-21) que la ganadora sea H015 `comb 0`.
  - Skills: egm: `review-loop` sobre la propuesta de criterio antes de que elijas. firecrawl: métricas de riesgo y retorno (Calmar, ln del valor final, error estándar entre semillas).
- [ ] [NW] **[X5V5-C6] Panel: los pesos y los tres objetivos de cada hipótesis** (2026-12-21, Mauricio, importante): el panel muestra una sola vez, en un bloque del criterio vigente, la fórmula `puntaje = w1·F1 − w2·F2 − w3·F3`, su versión y los tres pesos `w1`, `w2` y `w3` con su origen (`w_i = 1 / promedio(F_i)` sobre las 105 candidatas de H000 a H019, con el promedio de cada `F`). Y por cada hipótesis muestra `F1`, `F2` y `F3` (valor final / 3.000, peor caída y error estándar) con lo que aporta cada uno (`w1·F1`, `w2·F2`, `w3·F3`) y el puntaje, en la tabla y en la ficha. Se verifica: el bloque sale una sola vez y no se repite por hipótesis; en H015 `comb 0` se leen `F1`, `F2` y `F3` y la cuenta da 0,244; la mejor de la tabla es la misma que `mejor` en la memoria. (I:7 C:2 H:6 → 3.24) [dep: X5V5-D5]
  - Claude: en `scripts/X5V5_panel.py`, poner en `meta.json` el criterio (versión, `w1`, `w2`, `w3` y los promedios) y en `hipotesis.json` los `F` y los aportes de la combinación que muestra cada hipótesis (la mejor de las suyas); en `X5/v5/panel/panel.js`, el bloque del criterio una sola vez arriba de la tabla y las columnas y la cuenta en la ficha, leyendo todo de esos archivos y sin copiar números a mano, para que un criterio nuevo se vea solo. Actualizar `tests/test_x5v5_panel.py` y el apartado 12 del plan, publicar los tres archivos de la página (no solo `datos/`) y mirarla en claro y en oscuro.
  - Mauricio: abrir el panel en el PC y en el celular y decir si se entienden los pesos y las tres columnas.
  - Skills: egm: `lite` para el cambio. firecrawl: no aporta.
- [ ] [NW] **[X5V5-D6] Validar la mejor en el tramo reservado**: con las reglas congeladas y anotadas, comparar la mejor contra H_0 desde el 2026-06-19, con la cuenta que venía y con una nueva de 3.000. Queda marcada en el panel como validada o no. Se usa una sola vez por candidata y queda el conteo, porque mirar muchas veces gasta el tramo. Se verifica: el registro muestra que las reglas se congelaron antes de abrirlo. (I:9 C:2 H:7 → 3.97) [dep: X5V5-D5]
  - Claude: anotar el criterio antes de abrir el tramo, correr y reportar.
  - Estado (2026-12-21, decisión de Mauricio): autoriza abrir el tramo una sola vez con la ganadora que deje `[X5V5-D5]` (con el criterio de D5 saldría H015 `comb 0`), con las reglas congeladas y anotadas antes de abrirlo, y el conteo en 1. El `review` de egm del protocolo no lo corre el lote (solo Mauricio invoca egm): queda anotado como pendiente.
  - Skills: egm: `review` del protocolo (reglas congeladas y criterio) contra el código, antes de abrir el tramo. firecrawl: cómo se evita gastar el tramo reservado (sobreajuste por mirar muchas veces); sin buscar precios ni noticias del tramo.
- [ ] [NW] **[X5V5-C5] Panel: solo las 8 mejores en color y el resto en "Otros"** (2026-12-21, Mauricio): el panel muestra siempre las 8 mejores hipótesis según el criterio vigente, cada una con un color distinto. Todas las demás quedan agrupadas en un desplegable "Otros": su línea va en gris en el gráfico y en los planos, y su información se puede leer igual (fila de la tabla, ficha y tooltip). Cuando entra una hipótesis mejor que la 8.ª, la 8.ª pasa a Otros y se pone gris. Se verifica: con las 20 hipótesis de BTCUSD salen 8 colores distintos y 12 líneas grises dentro de Otros; con una nueva que supera a la 8.ª, entra con color y la 8.ª pasa a gris; el orden de las 8 es el mismo que el de `mejor` en la memoria. (I:6 C:3 H:5 → 1.83) [dep: ninguna; si `[X5V5-D5]` cambia el criterio, las 8 siguen al nuevo]
  - Claude: en `scripts/X5V5_panel.py`, marcar en `hipotesis.json` el puesto de cada una con el criterio de `X5V5_metricas` (el mismo de la memoria). En `X5/v5/panel/panel.js`, cambiar los chips por las 8 fijas más el desplegable Otros; las 8 usan la paleta (`--s1` a `--s8`) y cada una conserva su color mientras siga entre las 8 (la que entra toma el color de la que sale); lo demás va gris en gráfico, planos, tooltip y tabla; el tramo reservado punteado solo para las 8. Sacar el reparto de más de 8 tonos de `[X5V5-C4]`, que ya no se usa. Actualizar `tests/test_x5v5_panel.py` y `tests/test_x5v5_panel_colores.py`, y el apartado 12 del plan. Publicar los tres archivos de la página (no solo `datos/`) y mirarla en claro y en oscuro (el oscuro quedó sin ver en `[X5V5-C4]`).
  - Mauricio: abrir el panel en el celular y decir si con tantas líneas grises el gráfico se lee.
  - Skills: egm: `lite` para el cambio. firecrawl: no aporta.
- [ ] [NW] **[X5V5-D4b] `X5V5_ticks.py` con el reloj `Δ`**: `MotorSobreTicks.correr_ticks` llama a la política sin pasar por el reloj (se escribió antes de `[X5V5-A6]`), así que con una hipótesis que espera `actualiza` (de H015 en adelante) no recibe niveles y no compra nada. `X5/verificaciones_v5/D4/ticks_mejor.py` lo resuelve desde afuera con una envoltura de la política. Se verifica: con el reloj dentro de `correr_ticks`, H019 da en ticks lo mismo que la envoltura (-1.506 USD de enero a junio de 2026) y `tests/test_x5v5_ticks.py` sigue pasando. (I:5 C:2 H:4 → 2.24)
  - Claude: aplicar el reloj dentro de `correr_ticks` (misma lógica que `Motor._politica`), agregar la prueba con un reloj y borrar la envoltura del script de D4. Toca un script `X5V5_*`: no lo hace el loop.
  - Skills: egm: `lite` para el cambio. firecrawl: no aporta.
- [ ] [NW] **[X5V5-F1] Sumar ETHUSD solo con sus datos**: un comando (`python scripts/X5V5_activos.py alta ETHUSD`) revisa los datos, propone los rangos escalando los de BTCUSD, crea su carpeta y memoria, deja lista su propia H_0 y lo muestra en el panel. Se verifica (PA5): no hay que cambiar código aparte de la ficha, y una falla provocada en ETHUSD no toca a BTCUSD. (I:9 C:3 H:9 → 3.00) [dep: X5V5-C2, X5V5-D3]
  - Claude: implementar el comando y correr H_0 a H_2 de ETHUSD.
  - Mauricio: ~~confirmar los datos de la ficha (los precios de ETHUSD ya están en el Mac)~~ pasó a revisión posterior (ver Estado).
  - Estado (2026-12-21, decisión de Mauricio): acepta los rangos que proponga el comando escalando los de BTCUSD y que se corra H_0 a H_2 de ETHUSD sin su confirmación previa. La ficha queda anotada como propuesta y la revisa después de la corrida; si no le convence, se corrige y se repite. Esa revisión no es requisito para cerrar el ítem.
  - Skills: egm: `lite` para el comando `alta`. firecrawl: especificaciones de ETHUSD en el bróker (apalancamiento, lotaje mínimo, horario).
- [ ] **[X5V5-F2] TSLA y el resto de las acciones**: lo mismo con un activo que no opera de noche ni fines de semana: `Δ` por sesión y saltos en la apertura. Después GOOGL, NVDA, AMZN y MSFT. Se verifica: las actualizaciones caen en horas con mercado abierto. (I:7 C:3 H:6 → 2.16) [dep: X5V5-F1]
  - Claude: ajustar el reloj por sesión y correr H_0 a H_2 de TSLA.
  - Mauricio: traer desde Windows los precios de GOOGL, NVDA, AMZN y MSFT.
  - Skills: egm: `brainstorm` + `draft` + `review` del reloj por sesión. firecrawl: calendario y horarios de mercado, feriados y cambios de hora de TSLA y el resto.
- [ ] [NW] **[X5V5-G1] Prueba de extremo a extremo**: BTCUSD y ETHUSD corriendo a la vez durante un día: hipótesis nuevas sin intervención, un reinicio en medio, un reporte sin leer y el panel al día. Queda una lista con cada prueba de aceptación (PA1 a PA4; PA5 queda en `[X5V5-E2]`), su evidencia y lo que no se pudo probar. (I:10 C:2 H:8 → 4.47) [dep: X5V5-D6, X5V5-F1]
  - Claude: preparar la prueba, juntar la evidencia y reportar.
  - Mauricio: confirmar que el producto sirve.
  - Skills: egm: `drift-report` (plan contra código) y `review-loop` sobre la lista de evidencia. firecrawl: no aporta.

**Al final de la Etapa 1 — celular y Orca (2026-12-21, Mauricio: "olvida los reportes al celular, déjalo para el final")**

- [ ] [NW] **[X5V5-E1] Qué permite Orca y conexión del celular**: en el Mac está la 1.4.309 corriendo. Probar emparejar el celular, una sesión por activo, leer el avance sin escribirle a la sesión, y si llegan avisos. Lo que no se pueda queda escrito con su reemplazo (el resumen persistente y el panel). Se verifica en tu celular, con una sesión de prueba. (I:8 C:2 H:8 → 4.00) [dep: X5V5-G1]
  - Claude: preparar la sesión de prueba y los pasos.
  - Mauricio: ~~instalar la app Orca en el celular~~ ya la tiene (2026-12-17); falta emparejarla con el Mac y probar conmigo.
  - Skills: egm: `review-loop` sobre lo que quede escrito de Orca. firecrawl: documentación vigente de Orca (celular, avisos).
- [ ] [NW] **[X5V5-E2] Guía y ejercicio en Orca**: `docs/plans/x5v5_orca.md`: conectarse, distinguir activos, ver avances sin interrumpir, leer la curva y comparar con la mejor, pausar y reorientar. Ejercicio con BTCUSD y con ETHUSD. Se verifica (PA5): consultar durante una corrida no la detiene ni cambia su resultado. (I:8 C:2 H:7 → 3.74) [dep: X5V5-D3, X5V5-E1, X5V5-F1]
  - Claude: escribir la guía y comprobar PA5.
  - Mauricio: hacer el ejercicio desde el celular.
  - Skills: egm: `review-loop` sobre `x5v5_orca.md` (¿se entiende sin contexto?). firecrawl: documentación de Orca para los pasos de la guía.

**Etapa 2 — Varios activos en una misma cuenta (futuro, no parte hasta cerrar `[X5V5-G1]`)**

- [ ] [NW] **[X5V5-M1] Motor con cuenta común**: varios activos en el mismo reloj, con un solo saldo, margen y tope. Sumar curvas individuales no sirve. Se verifica: con un solo activo da lo mismo que el motor de la primera etapa. (I:8 C:6 H:8 → 1.33) [dep: X5V5-G1]
  - Claude: proponer el diseño e implementar.
  - Skills: egm: `brainstorm` + `draft` + `review` del diseño. firecrawl: cómo calcula MT5 el margen y el stop-out de una cuenta con varios activos.
- [ ] [NW] **[X5V5-M2] Reparto de capital y riesgo, y loop conjunto**: cómo se divide el tope entre activos (hoy en la demo cada uno tiene el suyo contra toda la cuenta) y un loop que parte de la mejor hipótesis de cada activo. (I:8 C:6 H:7 → 1.25) [dep: X5V5-M1]
  - Claude: proponer alternativas y simularlas.
  - Mauricio: decidir el reparto.
  - Skills: egm: `brainstorm` + `review-loop` sobre las alternativas de reparto. firecrawl: métodos de reparto de capital y riesgo (Kelly fraccionado, paridad de riesgo).

**Opcional**

- [ ] [NW] **[X5V5-O1] Reconstruir la historia de X2 para BTCUSD**: hoy parte el 2026-06-25 y no cubre el aprendizaje. Ver qué componentes tienen historia pública con fecha real de publicación (miedo y codicia, hash, capitalización) y armarla desde 2022. Solo si el loop se queda sin ideas con precios y X3. Se verifica: en los días que se cruzan con el X2 real, los valores calzan. (I:5 C:4 H:4 → 1.12) [dep: X5V5-A4]
  - Claude: revisar fuentes y proponer antes de construir.
  - Skills: egm: `lite` una vez elegidas las fuentes. firecrawl: es lo principal: fuentes con historia y fecha real de publicación (miedo y codicia, hash, capitalización).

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
