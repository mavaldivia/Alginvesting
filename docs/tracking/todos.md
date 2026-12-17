## TO DO

**Convención de priorización**: cada ítem pendiente lleva `(I:x C:y H:z → score)` — Impacto, Complejidad de desarrollo, Habilitación, escala 1–10. `score = √(I × H) / C`. Dentro de cada sección los ítems se ordenan de mayor a menor score.

**Convención de labores** (en todo el archivo): cada ítem lleva, cuando corresponde, sub-líneas `Claude:` (lo que hago yo, en Mac) y `Mauricico:` (lo que ejecuta/decide Mauricico, típicamente en Windows con MT5/datos reales, o decisiones que le competen). Si uno de los dos no tiene labor en ese ítem, no se escribe esa línea.

**Etiqueta `[NW]`** (No Windows, 2026-12-07): el ítem se puede avanzar en el Mac sin esperar ni depender de la demo de X1 en Windows (sus labores no piden ejecutar ni leer nada de Windows). Las `[dep: ...]` siguen mandando: un `[NW]` con dependencias sin cerrar sigue bloqueado.

**Sección main** (`/todos main`): X5_V5

**Secciones**: solo dos, `X5_V5` (el foco, secuencial) y `Otros`, que agrupa todo lo demás en subsecciones `####` (2026-12-17).

### X5_V5 — loop autónomo de hipótesis por activo

> **Documento**: encargo de Mauricio y diseño en [`docs/plans/x5v5_plan.md`](../plans/x5v5_plan.md) (decisiones en el apartado 9, qué existe y qué falta en el 10, arquitectura en el 11, panel en el 12).
> **Qué se busca**: un loop por activo que formule una hipótesis, la pruebe en todo el periodo con 3.000 USD, aprenda y siga solo. Mauricio lo mira desde Orca y desde un panel. Solo simulación: no envía órdenes reales. Parte con BTCUSD.
> **Se resuelve en orden secuencial** (A1, A2, …); cada ítem lleva `[dep: ...]`. **Todos están planificados, ninguno ejecutado**. Lo que ya tiene evidencia es lo heredado de X5_V4: el simulador, la receta de órdenes y su comparación con ticks.
> **Decisiones (Mauricio, 2026-12-17)**: panel en una página privada de claude.ai; se reserva el último 10 % (el loop aprende hasta el 2026-06-18 y el tramo reservado parte el 2026-06-19); criterio provisorio = valor final y peor caída, el definitivo se define en `[X5V5-D5]`; datos: cada corrida usa los que haya hasta la última vela y, si se actualizan, la siguiente toma los nuevos.
> **Pruebas de aceptación**: PA1 a PA5 son los cinco puntos del apartado 8 del encargo, en orden.

**Fase A — Motor y datos**

- [ ] [NW] **[X5V5-A1] Ficha por activo y versión de los datos**: `scripts/X5V5_activos.py` con una ficha corta por activo (fechas de inicio y corte, inicio del tramo reservado, 24/7 o por sesión, spread, umbral de aviso); lo del bróker se lee de `config.py`. Queda la ficha de BTCUSD y una huella de los datos que se guarda con cada corrida. Se verifica con `revisar BTCUSD`: corte en la última vela que haya (hoy 2026-12-12 02:00), reserva desde 2026-06-19, y aviso de vacíos, duplicados y horas sin minutos. (I:9 C:2 H:9 → 4.50)
  - Claude: implementar y probar con los datos que haya; si Mauricio los actualiza, la corrida siguiente los toma sola.
- [ ] [NW] **[X5V5-A2] Motor que cambia niveles y parámetros a mitad de corrida**: `scripts/X5V5_motor.py` extiende `Simulador` de `X4_v4_recolector.py`, sin copiarlo: en un instante dado recibe niveles, `A`, `factor_B` y `PERDIDA_MAX` nuevos, reemplaza las OE con `decidir_ordenes` y sigue gestionando las OA. Una cuenta quemada se cierra ahí. Se verifica: con niveles y parámetros fijos da diferencia 0 contra `Simulador.correr` en todo el periodo, y con niveles que cambian toma las mismas decisiones que el loop de X1 sobre el MetaTrader5 simulado. (I:10 C:5 H:10 → 2.00)
  - Claude: implementar, pruebas en `tests/` y medir cuánto tarda con cambios diarios (con niveles fijos son 43 s).
- [ ] [NW] **[X5V5-A3] Hasta qué `A` se le puede creer al motor**: con `A` = 1 el motor gana de más unos 825 USD por caso de un mes contra ticks, con `A` = 3 unos 97 y con `A` = 10 unos 3 (`A3_resultados.md`). Un loop que busca más valor final se iría a `A` = 1 por un error del simulador. Repetir la medición con niveles que cambian y el tope de la demo, en los meses con ticks (2026-01 a 2026-06), y fijar un `A` mínimo para explorar. Queda el mínimo en la ficha y un comando que compara cualquier hipótesis contra ticks. Se verifica: sobre el mínimo, el orden entre hipótesis es el mismo con minutos que con ticks. (I:9 C:4 H:9 → 2.25) [dep: X5V5-A2]
  - Claude: medir, fijar el mínimo y dejarlo en `decisiones.md`. Los ticks no sirven para todo el periodo (solo hay desde 2026-01-01), así que se usan de control y no dentro de la corrida.
- [ ] [NW] **[X5V5-A4] Tabla de estado `S_t` sin mirar el futuro**: `scripts/X5V5_estado.py`: una fila por hora con precios, indicadores de X3 (importados, sin las tres variables que dependen de soportes) y X2 con su último dato publicado y su antigüedad; el estado de la cuenta lo agrega el motor. En `t` solo entran datos hasta `t−1`. Se verifica (PA2): calcular con la historia cortada en `t` da lo mismo que con toda la historia, y cambiar precios futuros no mueve ninguna decisión pasada. (I:9 C:4 H:9 → 2.25) [dep: X5V5-A1]
  - Claude: implementar y probar. X2 parte el 2026-06-25, después del tramo de aprendizaje: queda en la tabla, pero el loop no puede usarlo todavía (ver `[X5V5-O1]`).
- [ ] [NW] **[X5V5-A5] Generador de niveles**: `scripts/X5V5_niveles.py`: grilla equidistante y N precios al azar con semilla, entre el mínimo y el máximo vistos hasta ese momento, ajustados al tick sin salirse del rango. Las OA cuentan dentro de los N, como en X0, para no comprar casi lo mismo cada día. Se guarda cuántos niveles quedaron en O0, cuántos pasaron a OE y por qué no los demás. Se verifica (PA1 y PA2): mínimo 100, máximo 200 y N = 101 dan 100, 101, …, 200; con precio 110 y distancia 3 hay ocho elegibles (100 a 107); la misma semilla repite los mismos niveles. (I:9 C:3 H:9 → 3.00) [dep: X5V5-A2, X5V5-A4]
  - Claude: implementar y probar.
- [ ] [NW] **[X5V5-A6] Reloj de actualización `Δ`**: cada cuánto se regeneran los niveles, separado de la resolución del motor. Parte en 24 horas desde el primer recálculo válido, en hora del bróker; si falta la vela, se actualiza en la primera que exista. N nuevo rige recién al regenerar. Se guarda la hora prevista y la efectiva. Se verifica (PA3): con `Δ` de 24 horas y de 7 días el motor decide igual cuándo bajar a minutos, y con niveles constantes el resultado es idéntico. (I:8 C:3 H:8 → 2.67) [dep: X5V5-A5]
  - Claude: implementar y probar; dejar resuelto qué pasa con un `Δ` menor a una hora.

**Fase B — Una corrida completa**

- [ ] [NW] **[X5V5-B1] Formato de una hipótesis**: un archivo por hipótesis en `X5/v5/hipotesis/{ACTIVO}/`, con las reglas de N, `A`, `factor_B`, `PERDIDA_MAX`, `D` y `Δ`, el mecanismo esperado, cómo comprobarlo y contra cuál se compara. `MAX_OA` no se elige: sale de `cupo_oa`, con `NIVEL_RIESGO` fijo en 10. Queda el formato y un revisor que rechaza hipótesis incompletas o fuera de límites. Se verifica: una hipótesis cambiada después de correr se detecta por su huella. (I:8 C:2 H:9 → 4.24) [dep: X5V5-A6]
  - Claude: definir el formato y el revisor.
- [ ] [NW] **[X5V5-B2] Correr una hipótesis y guardar todo**: `scripts/X5V5_correr.py --activo BTCUSD --hipotesis H000`. Guarda en `resources/x5/v5/{ACTIVO}/{H}/` la configuración, versión de código y datos, semillas, curva horaria (valor de la cuenta, saldo, resultado flotante, caída, exposición, parámetros), actualizaciones de niveles y eventos de órdenes. El tramo reservado va en un archivo aparte. Los errores técnicos quedan separados de los malos resultados. Se verifica (PA2): dos corridas iguales dan archivos iguales, y cortar el proceso a la mitad no deja una corrida a medias como buena. (I:9 C:4 H:10 → 2.37) [dep: X5V5-B1]
  - Claude: implementar y probar; reutilizar la escritura por partes de `X5V4_recolectar.py`.
- [ ] [NW] **[X5V5-B3] Métricas y criterio provisorio (v0)**: por hipótesis: valor final, peor caída desde el máximo (contando los 3.000 iniciales), cuánto duró y si se recuperó o seguía abajo al corte, resultado por año, máximo de OA, compras, costo estimado por spread (en la demo, 4,48 USD de precio por compra en BTCUSD) y nivel de riesgo. Mejor provisoria: mayor valor final al 2026-06-18 sin quemar la cuenta, junto con las que ninguna otra supera en valor final y peor caída a la vez. El criterio lleva versión y cambiarlo recalcula el historial sin repetir corridas. Se verifica con curvas inventadas de resultado conocido. (I:9 C:3 H:9 → 3.00) [dep: X5V5-B2]
  - Claude: implementar con `frontera` de `X5V4_objetivo.py` y probar.
- [ ] [NW] **[X5V5-B4] H_0 de BTCUSD**: grilla equidistante de 180 niveles entre el mínimo y el máximo conocidos, `Δ` de 24 horas y los parámetros de la demo fijos (`A` 3, `factor_B` 0,5, `PERDIDA_MAX` 250, `NIVEL_RIESGO` 10). Si `[X5V5-A3]` fija un `A` mínimo mayor que 3, se corre además H_0 con ese mínimo y esa pasa a ser la referencia. Queda la primera corrida completa. Se verifica: sin errores, curva de todo el periodo y métricas que calzan con una cuenta hecha a mano sobre las operaciones. (I:9 C:2 H:9 → 4.50) [dep: X5V5-B3, X5V5-A3]
  - Claude: correr y explicar en qué años gana y en cuáles pierde.

**Fase C — Panel**

- [ ] [NW] **[X5V5-C1] Panel para el PC y el celular**: página privada en claude.ai con el valor de la cuenta en todo el periodo, una línea por hipótesis y el tramo reservado sombreado. Filtros por activo y por hipótesis. Tabla con valor final, peor caída, duración, recuperación, nivel de riesgo, máximo de OA, compras, costo y resultado por año, más la ficha de cada hipótesis (qué cambió y qué se aprendió). Se verifica con H_0 y un par de variantes de prueba: las cifras calzan con las de `[X5V5-B3]` y se lee bien en una pantalla de celular. (I:9 C:4 H:9 → 2.25) [dep: X5V5-B4]
  - Claude: construir `X5/v5/panel/`, publicarla y pasar el link.
  - Mauricio: abrirla en el PC y en el celular y decir qué falta o qué sobra.
- [ ] [NW] **[X5V5-C2] Cada corrida se agrega sola al panel**: `scripts/X5V5_panel.py` prepara los datos de la corrida X cuando termina y se publican sin tocar la página. Si falla, la corrida no se pierde ni se detiene nada: se reintenta con la siguiente. Se verifica: terminar una corrida nueva la muestra en el panel sin pasos a mano, y publicar no obliga a la sesión que formula hipótesis a leer el tramo reservado. Si obliga, publica otra sesión. (I:8 C:3 H:9 → 2.83) [dep: X5V5-C1]
  - Claude: implementar, probar con una corrida nueva y con una falla provocada.

**Fase D — Loop autónomo en BTCUSD**

- [ ] [NW] **[X5V5-D1] Memoria del activo**: `scripts/X5V5_memoria.py`: historial con todas las corridas (también las malas), mejor hipótesis, lecciones y en qué paso va. Parte con lo aprendido en X5_V4: el estado del mercado no ayudó (`P1`), bajar el tope cuando la cuenta cae protege pero cuesta (`Q3`) y la quema empieza sobre tope 1,0 (`P3`). Se verifica (PA4): tras una corrida peor la mejor no cambia, y al matar el proceso en cada paso retoma desde el último confirmado. (I:9 C:3 H:9 → 3.00) [dep: X5V5-B3]
  - Claude: implementar y probar los cortes.
- [ ] [NW] **[X5V5-D2] H_1 y H_2, paso a paso**: primer ciclo guiado para probar el método antes de soltarlo. H_1 cambia solo `Δ` (por ejemplo 7 días) y deja lo demás igual a H_0. H_2 se formula mirando H_0 y H_1. Además, niveles al azar con varias semillas para saber cuánto se mueve el resultado por pura suerte. Queda el análisis de cada una: qué cambió, en qué periodos funcionó y qué sigue. Se verifica (PA4): cada cuenta parte en 3.000 y la memoria junta las tres. (I:9 C:3 H:9 → 3.00) [dep: X5V5-B4, X5V5-C2, X5V5-D1]
  - Claude: formular, correr, analizar y anotar cuánta diferencia entre hipótesis es solo suerte.
- [ ] [NW] **[X5V5-D3] Loop que sigue solo**: skill del proyecto `x5v5-loop` con una iteración completa: leer la memoria, formular H_(k+1), guardarla, correrla, analizarla, actualizar panel y memoria, y seguir. Incluye resumen para celular cada cierta cantidad de corridas, aviso por nueva mejor o salto importante (umbral en la ficha), pausa y reorientación solo con una instrucción explícita, y un máximo de iteraciones por día para cuidar el uso del plan de Claude. Se verifica: cinco iteraciones seguidas sin intervención, con un reporte sin leer en medio. (I:10 C:4 H:10 → 2.50) [dep: X5V5-D2]
  - Claude: escribir la skill, probarla y dejar el resumen en `resources/x5/v5/{ACTIVO}/resumen.md`.
  - Mauricio: decir cada cuántas corridas quieres resumen y cuántas iteraciones por día aceptas (propuesta: cada 5 y hasta 20).
- [ ] [NW] **[X5V5-D4] Dejarlo correr en BTCUSD**: al menos 20 hipótesis. Queda un informe corto: qué mejoró, qué no, qué ideas se repiten y si la mejor se sostiene contra ticks (`[X5V5-A3]`). Se verifica: ninguna corrida perdida y cada una se puede reconstruir desde lo guardado. (I:10 C:2 H:8 → 4.47) [dep: X5V5-D3, X5V5-E1]
  - Claude: supervisar que no se trabe y escribir el informe.
  - Mauricio: dar la partida y dejar el Mac prendido.
- [ ] [NW] **[X5V5-D5] Definir el criterio de mejora definitivo**: con las primeras 20 hipótesis a la vista, elegir cómo se combinan valor final y peor caída (por ejemplo, más valor final con un máximo de caída). Queda la versión 1 del criterio y el historial recalculado. Se verifica: el panel y la memoria muestran la misma mejor con el criterio nuevo. (I:9 C:1 H:8 → 8.49) [dep: X5V5-D4]
  - Claude: mostrar qué hipótesis ganaría con cada criterio, con números.
  - Mauricio: elegir el criterio y cuánta caída aceptas.
- [ ] [NW] **[X5V5-D6] Validar la mejor en el tramo reservado**: con las reglas congeladas y anotadas, comparar la mejor contra H_0 desde el 2026-06-19, con la cuenta que venía y con una nueva de 3.000. Queda marcada en el panel como validada o no. Se usa una sola vez por candidata y queda el conteo, porque mirar muchas veces gasta el tramo. Se verifica: el registro muestra que las reglas se congelaron antes de abrirlo. (I:9 C:2 H:7 → 3.97) [dep: X5V5-D5]
  - Claude: anotar el criterio antes de abrir el tramo, correr y reportar.

**Fase E — Orca** (E1 se puede avanzar en paralelo desde ya)

- [ ] [NW] **[X5V5-E1] Qué permite Orca y conexión del celular**: en el Mac está la 1.4.309 corriendo. Probar emparejar el celular, una sesión por activo, leer el avance sin escribirle a la sesión, y si llegan avisos. Lo que no se pueda queda escrito con su reemplazo (el resumen persistente y el panel). Se verifica en tu celular, con una sesión de prueba. (I:8 C:2 H:8 → 4.00)
  - Claude: preparar la sesión de prueba y los pasos.
  - Mauricio: ~~instalar la app Orca en el celular~~ ya la tiene (2026-12-17); falta emparejarla con el Mac y probar conmigo.
- [ ] [NW] **[X5V5-E2] Guía y ejercicio en Orca**: `docs/plans/x5v5_orca.md`: conectarse, distinguir activos, ver avances sin interrumpir, leer la curva y comparar con la mejor, pausar y reorientar. Ejercicio con BTCUSD y con ETHUSD. Se verifica (PA5): consultar durante una corrida no la detiene ni cambia su resultado. (I:8 C:2 H:7 → 3.74) [dep: X5V5-D3, X5V5-E1, X5V5-F1]
  - Claude: escribir la guía y comprobar PA5.
  - Mauricio: hacer el ejercicio desde el celular.

**Fase F — Otros activos, cada uno por su cuenta**

- [ ] [NW] **[X5V5-F1] Sumar ETHUSD solo con sus datos**: un comando (`python scripts/X5V5_activos.py alta ETHUSD`) revisa los datos, propone los rangos escalando los de BTCUSD, crea su carpeta y memoria, deja lista su propia H_0 y lo muestra en el panel. Se verifica (PA5): no hay que cambiar código aparte de la ficha, y una falla provocada en ETHUSD no toca a BTCUSD. (I:9 C:3 H:9 → 3.00) [dep: X5V5-C2, X5V5-D3]
  - Claude: implementar el comando y correr H_0 a H_2 de ETHUSD.
  - Mauricio: confirmar los datos de la ficha (los precios de ETHUSD ya están en el Mac).
- [ ] **[X5V5-F2] TSLA y el resto de las acciones**: lo mismo con un activo que no opera de noche ni fines de semana: `Δ` por sesión y saltos en la apertura. Después GOOGL, NVDA, AMZN y MSFT. Se verifica: las actualizaciones caen en horas con mercado abierto. (I:7 C:3 H:6 → 2.16) [dep: X5V5-F1]
  - Claude: ajustar el reloj por sesión y correr H_0 a H_2 de TSLA.
  - Mauricio: traer desde Windows los precios de GOOGL, NVDA, AMZN y MSFT.

**Fase G — Verificación final**

- [ ] [NW] **[X5V5-G1] Prueba de extremo a extremo**: BTCUSD y ETHUSD corriendo a la vez durante un día: hipótesis nuevas sin intervención, un reinicio en medio, una consulta desde el celular, un reporte sin leer y el panel al día. Queda una lista con cada prueba de aceptación (PA1 a PA5), su evidencia y lo que no se pudo probar. (I:10 C:2 H:8 → 4.47) [dep: X5V5-D6, X5V5-E2, X5V5-F1]
  - Claude: preparar la prueba, juntar la evidencia y reportar.
  - Mauricio: consultar desde el celular y confirmar que el producto sirve.

**Etapa 2 — Varios activos en una misma cuenta (futuro, no parte hasta cerrar `[X5V5-G1]`)**

- [ ] [NW] **[X5V5-M1] Motor con cuenta común**: varios activos en el mismo reloj, con un solo saldo, margen y tope. Sumar curvas individuales no sirve. Se verifica: con un solo activo da lo mismo que el motor de la primera etapa. (I:8 C:6 H:8 → 1.33) [dep: X5V5-G1]
  - Claude: proponer el diseño e implementar.
- [ ] [NW] **[X5V5-M2] Reparto de capital y riesgo, y loop conjunto**: cómo se divide el tope entre activos (hoy en la demo cada uno tiene el suyo contra toda la cuenta) y un loop que parte de la mejor hipótesis de cada activo. (I:8 C:6 H:7 → 1.25) [dep: X5V5-M1]
  - Claude: proponer alternativas y simularlas.
  - Mauricio: decidir el reparto.

**Opcional**

- [ ] [NW] **[X5V5-O1] Reconstruir la historia de X2 para BTCUSD**: hoy parte el 2026-06-25 y no cubre el aprendizaje. Ver qué componentes tienen historia pública con fecha real de publicación (miedo y codicia, hash, capitalización) y armarla desde 2022. Solo si el loop se queda sin ideas con precios y X3. Se verifica: en los días que se cruzan con el X2 real, los valores calzan. (I:5 C:4 H:4 → 1.12) [dep: X5V5-A4]
  - Claude: revisar fuentes y proponer antes de construir.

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

> **Secuencia ETHUSD y TSLA (2026-12-12)**: lo que sigue, en el orden de Mauricio: `[X5V4-F4a]` (**hecho el 2026-12-12**) → `[X5V4-F4b]` (**hecho el 2026-12-13**) → `[X5V4-F4c]` (**hecho el 2026-12-14**; `[X5V4-F4d]` **hecho el 2026-12-13**) → `[X5V4-F4e]` (**hecho el 2026-12-15**) → `[X5V4-F4f]` (**hecho el 2026-12-16**) → `[X5V4-F4g]` solo si hace falta. `[X5V4-P6]` se pospuso el 2026-12-12 (Mauricio) hasta tener más semanas de demo y los ticks; `[X5V4-F4a]` ya no depende de él. Las `[dep: ...]` fijan ese orden y ETHUSD y TSLA van juntos en cada paso. Para poder comparar con BTCUSD, `s_t` parte con las 5 variables de siempre; las variables de X3 se prueban recién en `[X5V4-F4g]`. Los fundamentales de X2 no entran: su historia parte el 2026-06-25, después del examen final (2026-04-01); siguen en `[X5V4-F6]`.

- [ ] [NW] **[X5V4-F4g] Opcional: variables de X3 en `s_t` de TSLA**: `[X5V4-F4f]` cerró sin que la red gane en TSLA; solo si quieres probarlo. Agregar al catálogo de `calcular_estado` (`X5V4_estado.py`) las que elijas (RSI, MACD, momentum), calculadas desde las velas H1 y no desde `resources/x3/` (en el Mac solo está ETHUSD, y `dist_nearest_support`, `dist_floor_support` y `density_2pct` dependen de soportes que en v4 se sortean). Con su prueba causal y medidas con el criterio de `[X5V4-B1]` antes de reentrenar. (I:5 C:4 H:5 → 1.25) [dep: X5V4-F4f]
  - Claude: implementar las variables, medirlas y reentrenar si pasan el criterio de B1.
  - Mauricio: elegir qué variables de X3 probar.
- [ ] **[X5V4-F4] Otros activos: demo y resto de acciones**: lo que queda del proceso después de `[X5V4-F4a]` a `[X5V4-F4g]` (ETHUSD y TSLA): `14_biobjetivo.py` por activo con los rangos nuevos, sumarlos a `VALORES` en la demo y después GOOGL, NVDA, AMZN y MSFT. Medir en días de mercado, sobre todo TSLA. (I:7 C:3 H:3 → 1.53) [dep: X5V4-P2, X5V4-P3, X5V4-F4e]
  - ~~Cuándo (propuesta 2026-12-11): sumar ETHUSD y TSLA a `VALORES` recién al cerrar el primer paso de `[X5V4-P5]` (hacia el 2027-01-04)~~ **Mauricio los sumó a la demo el 2026-12-15 11:50**, antes de lo propuesto y sin decidir el reparto del tope entre activos: hoy cada uno tiene su cupo (10, 13 y 13) contra el equity de toda la cuenta, y los tres corren con `NIVEL_RIESGO` 10 (TSLA tenía propuesta 0, tope 0,50). Por eso el conteo de `[X5V4-P5]` se reinicia ese día. Ojo con TSLA: apalancamiento 5 contra 400 de BTCUSD (el margen pesa mucho más) y `UNITS` 100. Primeros 2 días: deals cerrados con ganancia en ETHUSD (+44,9 USD, 4 cierres) y TSLA (+26,3 USD, 9 cierres), sin errores nuevos de órdenes.
  - Falta: ~~`14_biobjetivo.py` de ETHUSD~~ **hecho el 2026-12-17** (ver abajo) y decidir el reparto del tope entre activos.
  - Claude: correr `14_biobjetivo.py` para ETHUSD y TSLA con las tablas de `[X5V4-F4e]`, proponer su `NIVEL_RIESGO` de partida en demo y repetir el proceso con GOOGL, NVDA, AMZN y MSFT.
  - Estado (2026-12-14): TSLA hecha, en [`F4_resultados.md`](../../X5/verificaciones_v4/F4_resultados.md): propuesta `NIVEL_RIESGO` 0 (tope 0,50) con pérdida máxima 200. Antes de sumarla a `VALORES` hay que decidir cómo repartir el tope entre activos (hoy X1 lo aplica a cada uno contra toda la cuenta).
  - Estado (2026-12-17): ETHUSD hecha, en [`F4_resultados.md`](../../X5/verificaciones_v4/F4_resultados.md): propuesta `NIVEL_RIESGO` 0 (tope 0,50), como TSLA. Con pérdida máxima 170 a 190 no hay quema hasta tope 1,0; la casi quema va de 5,3 % (tope 0,50 a 0,60) a 27,3 % (0,85 a 1,00), con ganancia de +233 a +419. La demo la tiene hoy en 10 (tope 0,85). Falta que Mauricio apruebe el nivel de partida de ETHUSD y de TSLA.
  - Claude: **hecho el 2026-12-17** el tope por activo, tras "partamos con 0,5" de Mauricio: ETHUSD y TSLA con `NIVEL_RIESGO_ACTIVO` 0 (tope 0,50, cupo 7 con equity 3.000); BTCUSD sigue en 10 (0,85, cupo 10). Cambios en `config.py` (`tope_oa_fraccion`), `X1_trading.py` (`cupo_de_valor`, `imprimir_estado_tope`) y `X1_demo.py` (`_muestra_cuenta`); 32 pruebas OK. Registrado en `decisiones.md`. Sin commit todavía.
  - Mauricio: ~~para que ETHUSD y TSLA pasen a 0,50, en Windows: `git pull`, reescribir `VALORES` a mano y reiniciar `python scripts/X1_demo.py correr`~~ **hecho el 2026-12-17** (commit `e8ea401`; la consola de Windows muestra `equity 3,189.06: BTCUSD 9/10 (0.85) | ETHUSD 1/7 (0.50) | TSLA 1/7 (0.50)`: cupos 10, 7 y 7 como se esperaba). Queda el `stash@{0}` de Windows (solo `VALORES`): borrarlo cuando ETHUSD y TSLA corran bien. El conteo de `[X5V4-P5]` **sigue desde el 2026-12-15** (decidido por Mauricio el 2026-12-17).
  - Mauricio: ~~actualizar `Data/` y `Data_minuto/` (ETHUSD y TSLA incluidos)~~ **hecho el 2026-12-11** (BTCUSD, ETHUSD y TSLA, hora y minuto, hasta el 2026-12-12 02:00 en cripto y 2026-12-11 21:00 en TSLA; sin duplicados ni nulos). Falta traer desde Windows GOOGL, NVDA, AMZN y MSFT cuando toque.
- [ ] **[X5V4-F6] Acciones: ¿los fundamentales explican cuánto invertir?**: idea de Mauricio (2026-12-07). En BTCUSD el estado del mercado no ayudó (`P1_resultados.md`), pero en acciones el score fundamental de X2 (`[0,1]`, `resources/x2/`) podría explicar si conviene invertir fuerte, débil o no invertir (tope de Órdenes Abiertas, `A`, pérdida máxima o apagar el activo por un tiempo). Entrenar solo para acciones (TSLA, GOOGL, NVDA, AMZN, MSFT) con los fundamentales como variable de entrada. Antes de entrenar, mostrar con un análisis estadístico que el fundamental se relaciona con el resultado (ganancia, caída máxima, casi quemar) y escribir el criterio antes de calcular, igual que en `[X5V4-Q1]`. Ojo: solo sirve si hay fundamentales con su fecha real (sin mirar el futuro) en todo el periodo recolectado. (I:8 C:6 H:5 → 1.05) [dep: X5V4-F4]
  - Claude: ver cuánta historia puntual de fundamentales hay (`x2_history.json`), proponer el análisis y el criterio, y si pasa, entrenar con el mismo esquema de las redes pausadas (`X5V4_tablas.py`) y comparar contra la fija por activo.
  - Mauricio: aprobar el criterio y traer desde Windows el historial de X2 si falta aquí.
- [ ] **[X5V4-P6] Comparar la demo con el simulador en los mismos días** (pospuesto el 2026-12-12, después de ETHUSD y TSLA): en menos de 4 días de demo hubo 68 ventas (42 el primer día) y el simulador promedia unas 3 al día; no se sabe si fue el mercado o una diferencia entre simulador y robot. Correr `X4_v4_recolector` sobre los mismos días con los soportes y parámetros de la demo y comparar ventas, Órdenes Abiertas máximas y valor de la cuenta con `deals.csv`, `ordenes.csv` y `equity_demo.csv` de los zips (`resources/x1/entrega/`). Puede partir con los zips ya entregados y repetirse con más semanas. Mirar también spread y swap reales (el simulador los pone en 0; en esas 68 ventas el bróker no cobró swap ni comisión). (I:8 C:5 H:7 → 1.50)
  - Claude: **primera corrida 2026-12-12**: el simulador opera como la demo con 3,7 días (ventas por día dentro de 1; OA 7 contra 6) y gana 12 a 14 % más; causas (spread de compra y, sin probar, atraso del trailing stop de X1) en [`P6_resultados.md`](../../X5/verificaciones_v4/P6_resultados.md). Quedó abierto a propósito: se repite con más semanas de demo y con ticks. Sin revisar una por una: las 8 compras solo de la demo y las 10 solo del simulador. **Avance 2026-12-11**: los soportes se reconstruyen con `cambios_BTCUSD.jsonl` (un registro por reemplazo, hasta 2026-12-07 15:45 hora del PC; desde ahí X0 no los cambió y quedan fijos), así que no hace falta la copia horaria en `X1_demo.py` ni tocar la demo. Script listo: `X5/verificaciones_v4/21_p6_demo_vs_simulador.py`. Dos cosas a mirar al leer el resultado: X1 estuvo apagado del 2026-12-07 15:49 al 22:09 (hora del PC) mientras el bróker seguía con sus OE y stops, y el tope fue 0,20 solo entre las 13:42 y las 15:49 de ese día (0,85 el resto).
  - Mauricio: ~~**bloqueante**: copiar `Data/BTCUSD.parquet` y `Data_minuto/BTCUSD.parquet` actualizados~~ **desbloqueado el 2026-12-11**: ya están al día (hasta el 2026-12-12 02:00). El script ya corrió. Si quieres cubrir más días, entregar un zip nuevo en `resources/x1/entrega/`. Pendiente para cuando se retome (2026-12-12): traer los ticks de los días de la demo (`python scripts/X0_data_supports.py --ticks` en Windows y copiar `Data_ticks/BTCUSD.parquet`, hoy llega al 2026-12-01 09:49) para ver si el atraso del trailing stop de X1 explica la diferencia de ganancia; Mauricio los entregará más adelante.

**Heredados de la sección X5** (cerrada el 2026-12-11)

- [ ] [NW] **[X5-2] Respaldo de `X5_otros/` fuera del Mac**: 635 MB; lo irrecuperable son `resources/x5_alt/q5/` (104 MB) y los PDF. Antes de mover o borrar nada. No se archiva ninguna pieza en `X5/archivo/` mientras no se retomen las redes. (I:7 C:2 H:8 → 3.74)
  - Claude: zip verificado (2026-12-13, 262 MB, 4.109 archivos, `unzip -t` sin errores) en `~/Desktop/X5_otros_respaldo_2026-12-13.zip`. Si `X5_otros/` cambia, rehacerlo.
  - Mauricio: mover ese zip a un disco externo o a tu nube (falta para cerrar; en este Mac no está fuera todavía).

#### X5_V4_pausa — redes, estado y soportes (en pausa)

> **En pausa desde el 2026-12-04**: `[P1]` mostró que el estado del mercado no cambia la mejor configuración rápida en BTCUSD (4 años). Se retoma solo si `[P3]` u otros activos muestran señal de estado. Desde el 2026-12-10 la evaluadora también perdió en la ronda 3 de `[C4]`; se repite `[C4]` con un activo nuevo (acción, p. ej. TSLA). Las tablas de entrenamiento ya están hechas (`[B3]`, `scripts/X5V4_tablas.py`). Si se retoma el dinamismo, de la escalera de noviembre faltan sin probar `A`, `factor_B` y pérdida máxima en unidades de volatilidad (ATR) y los parámetros de búsqueda de soportes.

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

#### X1 — Robustez y estabilidad


#### X4 — X4_backtester.py

> Plan de implementación: [`docs/plans/x4_plan.md`](../plans/x4_plan.md)

- [ ] **X4: usar los minutos reales cuando se requiera**: hoy `_bloque_m1` toma 60 minutos al azar; usar los de esa hora (pasar la clase `Minutos` de `X4_v4_recolector` a X4 y que X4_v4 la importe). Revisar también `_necesita_intravela`: solo mira OE y OA, no los soportes en O0 que en la misma hora pueden pasar a OE y a OA. Efecto del azar (simulador, febrero 2025): +884 USD contra -1.449 con minutos reales. Los resultados del piloto cambian. (I:8 C:2 H:7 → 3.74)
  - Claude: implementar y verificar que la copia de X4 sobre el simulador dé diferencia 0.
  - Mauricio: decidir si cambia también el criterio de cuándo usar minutos.
- [ ] **X4.py**: implementar según `docs/plans/x4_plan.md`. Config, estructura de carpetas, lógica de trading y secuencia de fases ya documentadas. (I:9 C:8 H:9 → 1.13)
  - Claude: implementar `X4_backtester.py` completo según el plan (config, estructura de carpetas, lógica de trading, fases).
  - Mauricico: ejecutar el backtester en Windows con datos reales y validar resultados.

#### Backlog

- [ ] Evaluar compatibilidad de librería MT5 en macOS — si se resuelve, simplifica mucho el flujo Mac↔Windows. (I:6 C:3 H:5 → 1.83)
  - Claude: investigar si existe soporte oficial o no oficial de `MetaTrader5` para macOS.
  - Mauricico: decidir si vale la pena migrar el flujo si se confirma compatibilidad.
- [ ] Revisar con Mauricio la lógica de scoring de `calcular_FO` — ya se agregaron `v` y `f` (lo de mayor impacto); queda pendiente discutir ajustes menores (ej. `h_dist` por volatilidad, conteo de retests) (I:2 C:3 H:2 → 0.67)
  - Claude: preparar el análisis de los ajustes menores propuestos (`h_dist` por volatilidad, conteo de retests).
  - Mauricico: discutir y decidir cuáles implementar.

#### Definir si hacer

Ítems válidos técnicamente pero cuyo valor real no está claro. Antes de implementarlos hay que decidir si efectivamente tienen sentido.

- [ ] Separar descarga de datos en módulo independiente (hoy está en X0) (I:4 C:5 H:4 → 0.80)
  - Mauricico: decidir si vale la pena separar este módulo antes de implementarlo.
- [ ] **S7 — Criterio de parada por tasa de mejora**: agregar criterio adicional en `nuevo_optimizador_2` — si el promedio de las últimas `VENTANA_MEJORAS=10` mejoras aceptadas < `EPSILON_TASA=1e-6`, declarar convergencia aunque queden soportes sin evaluar. Complementa (no reemplaza) el criterio binario actual. Impacto principalmente cuando `delta_inicial` es muy pequeño. (I:1 C:2 H:1 → 0.50)
  - Mauricico: decidir si implementar este criterio adicional en `nuevo_optimizador_2`.

---
