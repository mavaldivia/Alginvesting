# Alginvesting | Loop autónomo de hipótesis por activo

## Encargo inicial para Claude Code

Claude, lee todo este documento y revisa el estado actual de Alginvesting. Con ese contexto, **crea un plan de trabajo de principio a fin y transfórmalo en TODOs** siguiendo la forma en que ya trabajamos en el proyecto. Registra el plan y sus TODOs en una sección llamada exactamente `X5_V5`.

Define tú la secuencia de trabajo. Parte de lo que ya funciona, identifica qué falta y decide qué construir primero, qué depende de cada resultado y cómo comprobar que cada paso permite avanzar al siguiente. Usa los apartados de este documento como requisitos del producto. Divide o agrupa su contenido según las tareas reales de implementación.

El plan debe llevar desde el estado actual del repositorio hasta un loop autónomo por activo que Mauricio pueda supervisar desde Orca. Incluye una verificación final de extremo a extremo que demuestre que el producto funciona y que Mauricio puede consultarlo sin interrumpirlo.

Sigue la estructura y las convenciones que ya utiliza el proyecto para sus secciones y TODOs. Revisa primero qué está implementado. Si la sección ya existe, complétala sin duplicar tareas. Ordena los TODOs por dependencias y especifica para cada uno qué hacer, qué resultado debe quedar y cómo verificarlo.

Cubre el recorrido completo desde los datos y el motor de backtesting hasta el aprendizaje autónomo, los reportes y la capacitación en Orca. Separa los TODOs de la primera etapa por activo de los de la futura integración multiactivo. Vincula las pruebas de aceptación del apartado 8 con los TODOs correspondientes.

El primer entregable es la sección `X5_V5` con sus TODOs registrados en el proyecto. Indica dónde quedó y resume el orden de ejecución. Distingue las tareas planificadas de las que ya cuentan con evidencia de ejecución.

## Responsabilidades durante la implementación

Claude Code, asume la responsabilidad técnica de principio a fin. Inspecciona el repositorio de Alginvesting, diseña la arquitectura, implementa el ciclo de investigación en Python sobre el motor de backtesting existente, verifica su funcionamiento y ejecuta los backtests. Usa los resultados para formular, implementar y evaluar cada nueva hipótesis. Documenta tus decisiones y conserva evidencia reproducible de cada corrida.

Mauricio supervisará los resultados desde Orca y decidirá cuándo intervenir. Configura el monitoreo, comprueba qué funciones están disponibles y enséñale a utilizarlas desde el celular. Las consultas y los informes deben permitir que el loop continúe sin esperar una respuesta. Si una dependencia impide la ejecución, identifica el bloqueo concreto y distingue las pruebas realizadas de las pendientes.

### Objetivo y alcance

Empieza con BTCUSD. En cada iteración decide cómo variar los parámetros, dónde ubicar órdenes potenciales y cuándo actualizar los Buy Limits. Evalúa la trayectoria completa de la cuenta y usa la evidencia acumulada para formular la siguiente hipótesis. El alcance es simulación. No envíes órdenes reales.

La primera etapa es independiente por activo. BTCUSD, ETHUSD, TSLA y cada nuevo símbolo parten de su propia hipótesis cero, con cuenta simulada, criterio de mejora, historial y mejor hipótesis propios. Mantén interfaces compatibles para una segunda etapa de backtesting simultáneo. En esa etapa habrá que simular las interacciones en una cuenta común y definir cómo compartir capital y riesgo. Sumar curvas individuales no resuelve esa evaluación.

## 1. Datos y estado observable

Para un valor, sea S_t el vector de información disponible al decidir en t. Siguiendo el informe, usa datos hasta t−1 cuando t representa la apertura de una vela. La tabla maestra indexada por timestamp reúne OHLC, fundamentales X2 e indicadores técnicos X3. Conserva acceso a minutos y ticks para resolver la ejecución intrahoraria. Incorpora el estado de la cuenta generado por la propia corrida, incluyendo equity, saldo, exposición, órdenes y drawdown.

El ejemplo abarca desde el 1 de enero de 2022 hasta ayer, el 16 de diciembre de 2026 para esta conversación. Parametriza el corte. Al actualizar datos, registra la versión y compara estrategias sobre el mismo horizonte. Si cambia el corte, vuelve a evaluar la referencia antes de declarar una mejora.

La tabla se supone completa. Para cubrir vacíos usa únicamente datos ya disponibles en ese instante. Para X2, conserva el último dato publicado y registra su antigüedad. Evita interpolar con una publicación futura. Si falta historia inicial, documenta el período de preparación. Verifica que cambiar datos futuros deje intactas las decisiones pasadas.

## 2. Qué define una hipótesis

Sea H_k la hipótesis de la corrida k. Antes de ejecutarla, guarda las funciones de G_fast, la regla de distribución D, la regla de actualización Δ, el mecanismo esperado y cómo comprobarlo. Se fijan las reglas antes de correr. Sus resultados se calculan durante la simulación con el estado disponible en cada instante.

| Componente | Decisión |
| --- | --- |
| N(t) | Cantidad entera de órdenes potenciales en estado cero. Para este experimento pasa de G_slow a G_fast. |
| A(t) y factor_B(t) | Parámetros del trailing stop. Respeta la fórmula, unidades y límites de la implementación vigente. |
| PERDIDA_MAX(t) | Regla de riesgo que puede responder al estado de la cuenta. |
| MAX_OA(t) | Quinto componente, derivado de PERDIDA_MAX según el repositorio. Verifica esa dependencia y evita optimizarlo por separado. |
| D(t) | Método de generación y parámetros de los N niveles de precio. |
| Δ(t) | Tiempo simulado entre actualizaciones de Buy Limits. Punto de partida tentativo de un día. |

Conserva K, N_EXP y λ en G_slow según el informe. Identifica en el código qué partes de X0 y de las categorías C0, C1 y C2 intervienen al cambiar N o regenerar niveles. Documenta qué se reutiliza y qué se reemplaza para esta prueba. No atribuyas al informe original el cambio de grupo de N.

Como hipótesis exploratoria, un drawdown más profundo podría justificar menor exposición. Evalúa si la protección reduce las caídas y cuánto cuesta en recuperación o rendimiento. Calcula el drawdown con la equity de esa corrida respecto de su máximo acumulado, incluyendo los USD 3.000 iniciales. Documenta el signo y el tratamiento de insolvencia del simulador.

## 3. Generación y actualización de órdenes

En cada recálculo τ, determina L_τ y U_τ como el mínimo de los mínimos y el máximo de los máximos observados desde el inicio hasta la decisión. Incluye solo precios conocidos. Nunca uses los extremos del horizonte completo para generar niveles anteriores.

1. Evalúa N(τ) y D(τ) con S_τ. Genera N precios dentro de [L_τ, U_τ]. Guarda niveles, parámetros y semilla si hay azar.
2. Distingue una grilla equidistante de N muestras uniformes aleatorias. También puedes ensayar distribuciones truncadas, mezclas o distribuciones condicionadas por mercado y cuenta. Mantén el rango incluso tras ajustar al tick permitido.
3. Aplica las reglas existentes de elegibilidad, distancia, duplicados y riesgo. Registra cuántas órdenes quedaron en estado cero, cuántas pasaron a espera y por qué se excluyeron las demás.
4. Actualiza las órdenes pendientes según el motor. Conserva la gestión de las órdenes activas. Registra los cambios y programa la siguiente actualización con la regla de H_k.

**Ejemplo de control.** Con mínimo 100, máximo 200 y N = 101, una grilla inclusiva produce 100, 101, …, 200. Si el precio es 110 y se exige una distancia mínima de 3, son elegibles ocho niveles de 100 a 107, ambos incluidos, antes de otros filtros. Esta cuenta supone que se permite la igualdad.

**Frecuencia.** Para H_0 propone actualizar cada día simulado. Explicita la zona horaria, el primer recálculo y si el día se mide como 24 horas o por sesión. Para BTCUSD se propone empezar con 24 horas desde el primer recálculo válido. En hipótesis posteriores prueba otras frecuencias o una regla adaptativa. Define cuándo se evalúa esa regla, qué ocurre si falta una vela y cuándo se materializa un cambio de N. Como criterio inicial, aplica el nuevo N al regenerar niveles y mantén entre actualizaciones la gestión ordinaria del motor.

## 4. Tres ritmos independientes

| Ritmo | Qué controla |
| --- | --- |
| Resolución del motor | Avanza hora a hora. Baja a minutos solo si la vela horaria requiere detalle y a ticks solo si el minuto lo requiere. Conserva los criterios actuales del motor. |
| Actualización de Buy Limits | Se rige por Δ dentro del tiempo simulado. Una vela nueva por sí sola no obliga a regenerar niveles. |
| Comunicación al supervisor | Se rige por la cantidad configurable de corridas terminadas, los hitos y las consultas desde Orca. |

Si una frecuencia exige decisiones dentro de una hora, comprueba que el motor las pueda ejecutar en el momento previsto sin anticipar el cierre. Registra la frecuencia efectiva.

## 5. Iteración autónoma y memoria

1. Inspecciona el repositorio, identifica el comando Python reproducible y documenta las reglas vigentes. Define para cada activo una métrica de mejora explícita y versionada. Mantén el criterio estable durante comparaciones.
2. Formula H_0. Usa como referencia las reglas vigentes donde existan. Declara cualquier supuesto adicional. Guarda la configuración antes de correr.
3. Reinicia la cuenta en USD 3.000 y ejecuta el horizonte completo. Guarda la curva horaria de equity, saldo, resultado realizado y flotante, drawdown, exposición, G_fast, actualizaciones de niveles y eventos de órdenes. Añade detalle intrahorario cuando el motor lo consulte.
4. Compara H_k con H_0, la mejor comparable y todo el historial. Explica qué cambió, en qué períodos funcionó o falló y qué evidencia sustenta la siguiente prueba. En H_2 considera tanto H_0 como H_1.
5. Conserva la mejor hipótesis aunque la exploración empeore. Registra también resultados negativos y errores técnicos por separado. Guarda el estado de forma persistente y reanuda desde la última etapa confirmada tras una interrupción.
6. Formula H_(k+1) y continúa sin esperar aprobación ni respuesta a reportes. Al principio usa hipótesis razonadas. Después puedes incorporar aprendizaje sobre resultados anteriores, dejando trazabilidad del método.

Cada corrida debe poder reconstruirse por símbolo, ID, versión de código y datos, fechas, hipótesis, configuración, semillas, métricas, curva, diagnóstico y estado. Evita que un fallo en un activo bloquee los otros.

## 6. Evaluación propuesta

La función objetivo específica por activo queda abierta. Como propuesta inicial, compara rendimiento junto con drawdown máximo, duración de las caídas, tiempo de recuperación, estabilidad por períodos y costos. Muestra en qué tramos se separan las curvas. Diferencia una recuperación incompleta al corte de una recuperación observada.

Para aislar el efecto de Δ, prueba primero dos frecuencias manteniendo las demás reglas y los datos constantes. Con muestreo aleatorio repite con varias semillas y compara la dispersión. Registra si cambió el número de reemplazos y cuánto impactaron los costos.

Cada horizonte consultado repetidamente por Claude pasa a ser exploratorio. Para validar generalización, reserva datos que Claude no use al formular hipótesis o valida en períodos nuevos con reglas congeladas. Identifica por separado el mejor resultado exploratorio y el validado. Si se usa toda la historia hasta ayer para aprender, la validación independiente queda pendiente.

## 7. Supervisión desde Orca

Prepara una guía práctica para Mauricio desde el celular. Verifica primero qué permite la instalación de Orca. Explica cómo conectarse, distinguir sesiones por símbolo, consultar avances sin interrumpir, leer la curva y comparar una corrida con la mejor. Incluye un ejercicio con BTCUSD y otro activo. Si los avisos automáticos no están disponibles, deja un resumen persistente accesible desde la sesión e indica esa limitación.

Ofrece consultas a demanda, resúmenes cada cantidad configurable de iteraciones y avisos por nueva mejor hipótesis o salto importante. Define y registra el umbral por activo. Mantén separados los reportes informativos y las instrucciones explícitas para intervenir, pausar o reorientar.

**Plantilla breve para celular**

- Activo, estado, corrida y fecha simulada alcanzada.
- Hipótesis en prueba y cambio respecto de la referencia.
- Mejor corrida, rendimiento y peor caída, con diferencia frente a H_0.
- Qué se aprendió, qué sigue y si la mejora cuenta con validación independiente.

## 8. Pruebas de aceptación

- Reproducir el ejemplo de 101 niveles y ocho elegibles antes de filtros adicionales.
- Verificar límites históricos, ausencia de información futura y repetibilidad con semilla fija.
- Cambiar la frecuencia de actualización sin alterar el recorrido jerárquico del motor. Registrar tiempos previstos y efectivos.
- Ejecutar H_0, H_1 y H_2 con reinicio de cuenta y memoria acumulada. Recuperar la mejor tras una corrida inferior y tras reiniciar el proceso.
- Comprobar que consultar un activo desde Orca o dejar un reporte sin leer no detiene las corridas ni altera otro activo.

---

# Diseño del plan (Claude, 2026-12-17)

Lo de arriba es el encargo de Mauricio, sin cambios. Desde aquí, lo decidido y el diseño que siguen los TO DO de la sección `X5_V5` de [`docs/tracking/todos.md`](../tracking/todos.md). Todo está planificado; lo único con evidencia de ejecución es lo marcado como "ya existe" en el apartado 10.

## 9. Decisiones

| Tema | Decisión | Quién |
| --- | --- | --- |
| Panel | Página privada en claude.ai, visible solo para Mauricio, en el PC y en el celular. Cada corrida terminada agrega su línea. | Mauricio |
| Sin tramo reservado (2026-12-23) | Desde `[X5V5-R1]` cada hipótesis se simula con todas las velas del activo, de la primera a la última, y no se aparta un 10 % final (Mauricio: "aquí no vamos a dejar un periodo de validación"). Sustituye la regla del 90 / 10 del 2026-12-22. Cada activo es independiente. Contra el sobreajuste quedan el error estándar entre semillas (F3) y la confiabilidad del promedio. | Mauricio |
| Datos | Cada corrida usa los datos que haya, hasta la última vela. Si Mauricio los actualiza, la corrida siguiente toma los nuevos y las anteriores no se repiten. La huella de los datos queda guardada con cada corrida. Las hipótesis se siguen comparando sobre el mismo horizonte: la mejor se elige con el valor al 2026-06-18, que no cambia al llegar datos; lo que crece es el tramo reservado. | Mauricio |
| Criterio de mejora | Definitivo por ahora (v4, desde el 2026-12-24: el v3 de abajo con `w_i = α_i / promedio(F_i)` y `α` = (1, ½, 1), `[X5V5-F17]`, más la condición de validez del puntaje siguiente, `[X5V5-F16]`; el v3, desde el 2026-12-21, `[X5V5-D5]`, con los tres `α` en 1): `w1 · F1 − w2 · F2 − w3 · F3`, con `F1` = valor final / 3.000 (sin logaritmo), `F2` = peor caída de la cuenta y `F3` = error estándar, entre semillas, de `w1 · F1 − w2 · F2`. Pesos `w_i = 1 / promedio(F_i)` de cada activo, con sus propias hipótesis y sobre el periodo completo (`[X5V5-R1]`, 2026-12-23), fijos en su ficha: BTCUSD sobre las 105 candidatas de H000 a H019 (0,95, 1,39 y 18,7), ETHUSD sobre sus 298 combinaciones (0,89, 4,33 y 30,5) y cada acción con su `w1` y su `w2`; el `w3` de las acciones no se calcula porque sin semillas `F3` vale 0 (`[X5V5-R2]`); sin tope de caída. Sumar un objetivo es agregar su término y su peso, en una versión nueva. | Mauricio |
| Qué es mejor en v4 | La de mayor puntaje entre las que no se quemaron y operan al menos 12 compras al año (a igual puntaje, la más antigua). En una hipótesis con variantes la condición es por combinación: gana la de mayor puntaje entre las que operan, y si ninguna opera la hipótesis queda "sin operar", fuera de la mejor y de la frontera pero en el panel, detrás de las que operan (Mauricio, 2026-12-24, `[X5V5-F16]`). Sin ella, una cuenta quieta (cupo de OA en 0, 2 niveles) ganaba por no arriesgar. En lo demás vale lo del v3:  Dentro de una hipótesis gana la combinación de mayor puntaje y esa es la corrida que se guarda completa. Una cuenta quemada se puntúa como si hubiera terminado con el 1 % del capital y no compite. Como `F3` descuenta, la mejor puede no estar en la frontera de valor final y peor caída. Profundizar una hipótesis anterior (más semillas) es una hipótesis válida: baja `F3` y sube el puntaje. El v2 (`ln(valor final / 3.000) − peor caída`), el v1 y el v0 siguen con `--criterio`. Cambiar criterio o pesos no repite las tandas: se recalcula sobre lo guardado y `--realinear` rehace solo la corrida completa que cambie. | Claude |
| Quién corre los backtests | El loop los lanza solo. Es una excepción a la regla de dejarle a Mauricio las corridas largas: el encargo lo pide y cada corrida dura minutos. | Encargo |
| Nivel de riesgo | `MAX_OA` sale de `cupo_oa` = tope × valor de la cuenta / `PERDIDA_MAX`. El tope (`NIVEL_RIESGO`) es una perilla aparte que el encargo no menciona: queda fijo en 10 (0,85, el de la demo) y cada hipótesis lo declara. | Claude |
| Hipótesis con variantes (2026-12-20) | Una hipótesis puede declarar varias opciones por decisión (`A`, `factor_B`, `PERDIDA_MAX`, `N`, distribución de `N`, `Δ`, ...). Se corre un backtesting por cada combinación entre decisiones y la hipótesis queda con la de mayor puntaje. Con una sola opción por decisión es una hipótesis simple, como H_0. Tope de 5.000 corridas en total (2026-12-20, Mauricio; hasta el 2026-12-24 había además un tope de 500 combinaciones, que `[X5V5-R4]` quitó porque sin azar impedía llegar a 500 corridas con más de las que el mínimo exige): con niveles al azar cada combinación se corre con las semillas que elija la hipótesis (`d.semillas`) y su puntaje es el promedio; sin azar corre una sola vez. **Mínimo de 2.000 corridas y tope de 2 horas** (Mauricio, `[X5V5-R4]` y `[X5V5-R8]`; partió en 500): una hipótesis nueva suma al menos 2.000 corridas (40 % del tope, en amplitud, en profundidad o en las dos) y su tanda no pasa de 2 horas; el máximo y el mínimo salen del tiempo que toma un backtesting en el activo (`SEG_BACKTESTING`, hoy 0,5 a 46,5 s con 8 procesos, medido de nuevo en `[X5V5-R7]`) y, si 500 no caben en 2 horas, el mínimo baja a los que caben. El revisor aplica ambos solo a las hipótesis sin sello. **Tope de tiempo real** (2026-12-24, `[X5V5-R5]`): pasado el plazo (2 horas menos dos rondas) no se lanzan corridas nuevas, las combinaciones salen barajadas, el análisis usa solo las que terminaron sus semillas y lo que faltó queda en `pendientes.json` y en la memoria, para la hipótesis siguiente. Detalle de implementación en `[X5V5-B5]` y en `decisiones.md`. | Mauricio |
| Cómo se formulan las hipótesis (2026-12-20) | Por familia, de a una: parámetros C1 (`A`, `factor_B`, `PERDIDA_MAX`, tope), `N`, distribución de `N` (forma y modo) y `Δ`. Cada hipótesis cambia una familia y deja el resto igual a la mejor vigente, para atribuir el efecto. Se juzgan con todos los componentes del criterio a la vez: mejora si entra a la frontera. | Mauricio |
| Confiabilidad estadística de la ganadora (2026-12-20) | Cada hipótesis con azar muestra en el panel la confiabilidad estadística de su combinación ganadora, de 0 a 100 %: la probabilidad de que el promedio real de su puntaje esté a menos de `tol` del que medimos (Student, n − 1 grados de libertad, `tol` en la ficha, propuesta 0,10), con su promedio, desviación, error estándar (desviación / √n) y número de semillas, y las fórmulas escritas en el panel con los números de esa hipótesis. Ejemplo H002: 20 semillas, confiabilidad 52 %; 95 % pide unas 150. También cuánto se separa de la segunda combinación. Cada hipótesis tiene su propio promedio (no se juntan semillas de hipótesis distintas) y una que profundiza otra se compara con el promedio anterior. Solo se lee: no entra al criterio v2; el promedio menos 2 errores se decide en `[X5V5-D5]`. Detalle en `[X5V5-C3]`. | Mauricio |
| Tokens del loop (2026-12-20) | Solo formular la hipótesis (con sus combinaciones) gasta tokens. Correr, anotar el análisis con los números, armar el panel, reescribir `resumen.md` y decidir los avisos lo hace `scripts/X5V5_iteracion.py`, con computador. `publish_files` y el aviso al celular son llamadas de la sesión y no se pueden evitar, pero van sin análisis. Resumen al celular cada 5 iteraciones cerradas (`resumen_cada` en la ficha), aviso por nueva mejor y por salto (valor final que sube al menos `umbral_aviso_usd`), y sin tope de iteraciones por día: ocupa la capacidad del plan y retoma desde la memoria. Detalle en `[X5V5-D3]` y en `decisiones.md`. | Mauricio |
| Dos caídas (2026-12-20) | La de la cuenta (`peor_caida`) es componente del criterio. La del precio del activo (X3 `drawdown_{w}`) no depende de la hipótesis, así que no es componente: es contexto para leer los resultados (cuánto cae la cuenta cuando el precio cae X) y entrada para reglas de la política. La caída de lo que aporta cada activo a la cuenta común queda para `[X5V5-M1]`. | Mauricio |
| Sin máximos ni mínimos fijos (2026-12-22) | Los rangos de la ficha son dónde mirar primero, no topes. Si el ganador de un parámetro es un borde de lo probado, la siguiente hipótesis lo desafía y busca un borde nuevo. Solo hay pisos de validez (`A` desde `a_minimo`, `PERDIDA_MAX` mayor que cero, `Δ` desde una hora). Hay dos topes rígidos: `factor_B` entre 0 y 1 (2026-12-24, `[X5V5-F14]`) y `N` de 2 a 250 niveles por activo, es decir, la cantidad de OE no pasa de 250 (2026-12-24, `[X5V5-F19]`). El `nivel_riesgo` también lo elige la hipótesis (0 a 100); el techo de 14 es de la plata real, no de la búsqueda. Lo que decide es siempre el criterio de tres componentes (valor final, peor caída y error estándar). | Mauricio |
| C1 dinámicos con el estado (2026-12-24) | Es parte de lo que el loop explora: `A`, `factor_B`, `PERDIDA_MAX`, tope, `N` y `Δ` pueden depender del estado (precios, caída desde el máximo, X2, X3, ...), no solo ser valores fijos. A hoy ninguna hipótesis mueve `A`, `factor_B` ni el tope; `PERDIDA_MAX` se movió en 24 de 118, sobre todo en ETHUSD. Cada parámetro de cada hipótesis lleva su descripción y se ve en la ficha del panel (`[X5V5-C10]`). | Mauricio |

El panel muestra la curva completa, de principio a fin y sin sombreado. Como no hay tramo apartado, nada de lo que se ve queda fuera de lo que el loop puede mirar para formular hipótesis.

## 10. Qué ya existe y qué falta

| Pieza | Ya existe | Falta |
| --- | --- | --- |
| Motor | `X4_v4_recolector.Simulador`: hora a hora, minutos solo si cambian el resultado, curva horaria de la cuenta. Probado contra X1 y contra ticks (`A3_resultados.md`). `scripts/X5V5_motor.py` (`[X5V5-A2]`, 2026-12-17): corre la hipótesis como política, con la pausa de X1 y cuenta quemada cerrada; con una política que no cambia nada da diferencia 0 contra el simulador en todo BTCUSD y con niveles que cambian calza con X1; 43 s con niveles fijos y 36 s con un cambio de niveles por día. Reloj `Δ` (`[X5V5-A6]`, 2026-12-20): `Reloj` y `Motor(reloj=...)`, con hora prevista y efectiva por actualización; con niveles constantes `Δ` de 24 horas y de 7 días dan lo mismo que sin reloj. | (`[X5V5-A4]`, 2026-12-18: `scripts/X5V5_estado.py` ya arma el estado `S_t` con X2 y X3 y el motor lee su fila anterior a cada hora). |
| Reglas de órdenes | `reglas_ordenes.py` (distancia, reemplazo de OE, stop, pérdida máxima, cupo). | Registrar por qué un nivel no pasó a OE. |
| Velocidad | 5 años de BTCUSD con 180 niveles fijos: 43 s en un núcleo (medido el 2026-12-17; el Mac tiene 8). | Medirlo con niveles que cambian cada día. |
| Activos | Ficha de BTCUSD en el código (`X5V5_activos.FICHAS`) y `alta ACTIVO` para los demás (`[X5V5-F1]`, 2026-12-22): ficha propuesta en `X5/v5/fichas/{ACTIVO}.json`, `H000.py` con la receta de la demo y memoria propia. ETHUSD dado de alta, H000 y H001 corridos con su propio corte y en el panel; un activo roto no frena el panel de los otros (PA5). | Revisión de la ficha de ETHUSD por Mauricio; ticks de ETHUSD para medir `a_minimo`; pesos propios del criterio. TSLA ya está dado de alta con reloj por sesión y velas de fuera sin órdenes (`[X5V5-F2]`, `docs/plans/x5v5_f2_reloj_sesion.md`); GOOGL, NVDA, AMZN, MSFT y ANT faltan (`[X5V5-F3]`; ANT no tiene historia en el aprendizaje). |
| Datos | BTCUSD, ETHUSD y TSLA, hora y minuto, hasta el 2026-12-12. Ticks de BTCUSD de 2026-01-01 a 2026-12-01. Nada por ahora: cada corrida usa lo que haya (apartado 9). |
| X3 | Las funciones existen y se calculan desde las velas. | Historia completa de BTCUSD, sin las tres variables que dependen de soportes. |
| X2 | Historia diaria desde el 2026-06-25. Son varias métricas por activo (BTCUSD: 7, en `raw`), no solo el `score`. | No hay X2 en el tramo de aprendizaje: la tabla lo lleva con su antigüedad, pero el loop no puede aprender de él. Hoy `S_t` solo lleva el `score` y sus derivados, sin las métricas; `[X5V5-O1]` las reconstruye una por una y las agrega como columnas. |
| Orca | App 1.4.309 corriendo en el Mac, con comandos para leer una sesión sin escribirle (`orca agent read`, `orca terminal read`) y para programar tareas (`orca automations`). | Mauricio ya tiene la app en el celular (2026-12-17). Falta emparejarla con el Mac y probar avisos. |

**Dos cuidados que salen de X5_V4**

1. **Con `A` chico el motor promete plata que no existe.** Contra ticks, con `A` = 1 gana de más unos 825 USD por caso de un mes; con `A` = 3, unos 97; con `A` = 10 el error es de 3. Un loop que busca más valor final se iría directo a `A` = 1. Por eso va `[X5V5-A3]` antes de explorar. Medido de nuevo con niveles que cambian y el tope (2026-12-18, `X5/verificaciones_v5/A3/A3_resultados.md`): el sesgo por caso es 53 USD con `A` = 1, 45 con `A` = 2, 11 con `A` = 3 y menos de 8 desde 4; el orden entre hipótesis se sostiene desde `A` = 3, que queda como `a_minimo` en la ficha.
2. **No partimos de cero.** En BTCUSD el estado del mercado no ayudó a mover los parámetros (`P1_resultados.md`) y bajar el tope cuando la cuenta cae protegió, pero costó entre 24 y 131 USD de ganancia media (`Q_resultados.md`). La memoria del loop parte con esas lecciones.

H_0 de BTCUSD (`[X5V5-B4]`, 2026-12-20): 180 niveles parejos entre el mínimo y el máximo vistos, regenerados cada 24 horas, con los parámetros de la demo. Termina el aprendizaje (2026-06-18) en 1.091 USD, con peor caída de 88,9 % sin recuperar. Gana en 2023 a 2025, cuando el precio sube, y pierde en 2022 y 2026, cuando baja. Antes la referencia con el mínimo y el máximo de toda la historia (que no se conocen en el momento) daba 2.574 USD y 87 %.

## 11. Arquitectura

| Pieza | Archivo | Qué hace |
| --- | --- | --- |
| Fichas | `scripts/X5V5_activos.py` | Una ficha corta por activo. Es lo único que se toca al sumar uno nuevo. |
| Estado | `scripts/X5V5_estado.py` | Tabla `S_t`: precios, X3, X2 con su antigüedad. El estado de la cuenta lo agrega el motor en cada decisión. |
| Niveles | `scripts/X5V5_niveles.py` | Generadores `D`: grilla, uniforme al azar y los que vayan apareciendo. |
| Motor | `scripts/X5V5_motor.py` | Extiende `Simulador` (sin copiarlo) con el reloj `Δ` y la política de la hipótesis: en cada hora de decisión la llama con el estado y aplica lo que devuelve. |
| Hipótesis | `X5/v5/hipotesis/{ACTIVO}/H000.py` y `scripts/X5V5_hipotesis.py` | Reglas de `G_fast`, `D` y `Δ`, mecanismo esperado y cómo comprobarlo (`[X5V5-B1]`, 2026-12-20). El archivo trae `HIPOTESIS` (lo declarado, con valor inicial y rango de `N`, `A`, `factor_B`, `PERDIDA_MAX` y `Δ`) y `politica(estado)`. `revisar` rechaza lo incompleto o fuera de los límites del activo, `sellar` anota su huella en `sellos.json` antes de la primera corrida y `vigilar` corta la corrida si la política sale de su rango. Se guarda en git antes de correr. |
| Corrida | `scripts/X5V5_correr.py` | `python scripts/X5V5_correr.py --activo BTCUSD --hipotesis H000` (`[X5V5-B2]`, 2026-12-20). Sella y carga la hipótesis, corre su política con la guardia en el motor y guarda en `resources/x5/v5/{ACTIVO}/H000/`: `corrida.json` (todo lo que identifica la corrida y la huella de cada archivo), `curva.parquet`, `actualizaciones.parquet` y `eventos.parquet`, con lo que cae desde el 2026-06-19 en `reservado/`. Se arma en una carpeta aparte y se renombra al terminar; los errores técnicos van en `{ACTIVO}/errores/`. BTCUSD completo: 33 s y 2,6 MB. |
| Memoria | `scripts/X5V5_memoria.py` | Historial, mejor hipótesis, lecciones y punto de reanudación, por activo (`[X5V5-D1]`, 2026-12-20). Un `memoria.json` por activo en `resources/x5/v5/{ACTIVO}/`, escrito entero y de una vez. Una hipótesis pasa por `formulada` (el archivo pasa la revisión), `corrida` (la carpeta tiene `corrida.json`) y `analizada`, y solo hay una abierta. `reanudar` mira la memoria y el disco, anota lo que falte (corridas terminadas, archivos de hipótesis, errores técnicos) y dice qué toca; `recalcular` decide la mejor de nuevo con otro criterio sin repetir corridas. Sin subcomando muestra el estado; `analizar` y `leccion` anotan. |
| Panel | `X5/v5/panel/` y `scripts/X5V5_panel.py` | La página y el script que arma los datos de todo el periodo y dice qué falta publicar (`[X5V5-C1]`, `[X5V5-C2]`, 2026-12-20). La página es privada en claude.ai y se actualiza con `publish_files` en modo `patch`. |
| Validación (archivada) | `scripts/archivo_x5v5/` | `X5V5_validar.py` (`[X5V5-D6]`), `X5V5_brecha.py` (`[X5V5-G4]`) y `X5V5_panel_reservado.py` con sus pruebas se archivaron el 2026-12-23 por `[X5V5-R1]`: ya no hay tramo reservado que validar. No se usan; `scripts/archivo_x5v5/README.md` dice qué eran. |
| Loop | `.claude/skills/x5v5-loop/`, `scripts/X5V5_iteracion.py` y `scripts/X5V5_resumen.py` | La skill trae el procedimiento (`[X5V5-D3]`, 2026-12-20): leer la memoria, formular H_(k+1), cerrar con `X5V5_iteracion.py` (corre, analiza con los números, arma el panel y el resumen, sin tokens), publicar y avisar, seguir. `X5V5_resumen.py` reescribe `{ACTIVO}/resumen.md` y dice qué avisar sin repetir (`resumen_estado.json`). Una sesión de Claude Code por activo en Orca. |

Los activos no comparten nada que se escriba: cada uno tiene su carpeta, su memoria y su sesión.

**Reglas del motor que cambian poco pero importan**
- Los niveles nuevos parten con las OA contadas dentro de los N, como en X0. Si no, al regenerar cada día se acumularían compras casi repetidas (100,00 y 100,01 son dos niveles distintos para el motor).
- La hipótesis es una política: `A(t)`, `factor_B(t)`, `PERDIDA_MAX(t)` y los niveles son funciones del tiempo y del estado. Una constante es el caso más simple; también valen un cambio en una fecha o una regla sobre el valor de la cuenta, el drawdown, X2(t−1) o X3(t−1). El estado que recibe incluye solo datos hasta `t−1`.
- `A`, `B` y `PERDIDA_MAX` nuevos rigen también para las OA que ya existen, como en X1.
- Una cuenta quemada se cierra en ese momento y la curva termina ahí, igual que en X5_V4.
- `t` es la apertura de la vela y se decide con datos hasta `t−1`. `Δ` se cuenta en horas de reloj del bróker; para BTCUSD, 24 horas desde el primer recálculo.

## 12. Panel

- **Filtros** (`[X5V5-C5]`, 2026-12-22): activo (uno a la vez) y las hipótesis. Las 8 mejores según el criterio vigente van siempre en color, de la mejor a la peor, cada una con un color de la paleta (`--s1` a `--s8`) que conserva mientras siga entre las 8; las demás van en gris dentro del desplegable "Otros" (su línea, su punto, su fila de la tabla, su ficha y su fila del tooltip se leen igual). Al abrir se ven todas; tocar un chip oculta o muestra su línea, y los botones "Mostrar todas" y "Solo las 8" lo hacen de una vez. El tramo reservado punteado es solo de las 8 en color. Quien arma los colores es `X5V5_panel.py` (`puesto` y `color` en `hipotesis.json`; el reparto anterior vive en `resources/x5/v5/panel/colores.json`), no la página: así el color no depende del navegador ni de quién mira. Cambia con `[X5V5-F13]` (apartado 16): solo las 8, sin "Otros". Y con `[X5V5-C12]` (apartado 16): los dos botones salen y entra la lista «Top N».
- **Gráfico**: valor de la cuenta en el tiempo, una línea por hipótesis, todo el periodo, con la línea de los 3.000 USD iniciales.
- **Métricas por hipótesis**: valor final al cierre del aprendizaje y al corte, peor caída y cuánto duró, si se recuperó, nivel de riesgo (`NIVEL_RIESGO` y su zona, más la mayor parte de la cuenta que estuvo en juego), máximo de OA, compras, costo estimado por spread, resultado por año y si está validada.
- **Ficha de la hipótesis**: qué cambió, por qué y qué se aprendió.
- **Criterio y puntaje de cada hipótesis** (`[X5V5-C6]`, 2026-12-21): arriba de la tabla, una sola vez, el bloque "Criterio vigente" con la fórmula (`puntaje = w1 · F1 − w2 · F2 − w3 · F3`), su versión y, por término, el peso `w_i`, el promedio de `F_i` con que se fijó (`w_i = 1 / promedio`) y de dónde salió ese promedio (las 105 candidatas de H000 a H019 en BTCUSD). La tabla trae, bajo "Cómo sale el puntaje", `F1`, `F2`, `F3` y lo que aporta cada uno (`w1·F1`, `−w2·F2`, `−w3·F3`, con su signo, de modo que las tres sumen el puntaje); la ficha trae la cuenta con los números de esa hipótesis. `F1` y `F2` son el promedio de las semillas de la mejor combinación de la hipótesis y `F3` su error estándar (0 si hubo una sola corrida). Todo sale de `meta.json` (`criterio`: fórmula, términos, pesos, promedios y origen, que arma `_criterio` en `X5V5_panel.py` desde la ficha del activo) y de `hipotesis.json` (`f1`, `f2`, `f3` y `aportes`): la página no tiene números del criterio, así que cambiarlo o sumar un activo no pide tocar `panel.js`.
- **Actualización**: al terminar la corrida X se agrega sola. Si la publicación falla, la corrida sigue y se reintenta con la siguiente.
- **Cómo se publica** (`[X5V5-C2]`): la sesión del loop, tras cada corrida, corre `python scripts/X5V5_panel.py`; si dice qué hay pendiente, hace una llamada a `publish_files` en modo `patch` con esos archivos y después `python scripts/X5V5_panel.py publicado --version V`. Una corrida ilegible queda en `avisos` y no frena a las demás; una publicación que falla no se anota y reaparece como pendiente. Publicar solo se puede desde una sesión de Claude, no desde Python.
- **Tramo reservado** (retirado el 2026-12-23, `[X5V5-R1]`): el panel tenía una línea punteada por hipótesis (`datos/reservado.json`), una marca de validación (`datos/validacion.json`) y el grupo de columnas "Periodo validación". Ya no existen: todas las hipótesis se miden de principio a fin y esos dos archivos salieron del panel publicado.

## 13. Sumar un activo

Mauricio entrega: símbolo, los dos archivos de precios (`Data/{ACTIVO}.parquet` y `Data_minuto/{ACTIVO}.parquet`), lote mínimo, unidades, apalancamiento, spread y si opera 24/7 o por sesión. Los siete activos actuales ya tienen lo del bróker en `config.py`. Los rangos de `A` y `PERDIDA_MAX` se calculan escalando los de BTCUSD, como en `[X5V4-F4a]`. Con eso, un solo comando revisa los datos, crea la carpeta, deja lista H_0 y el activo aparece en el panel.

## 14. Dónde se prueba cada punto del apartado 8

| Prueba de aceptación | TO DO |
| --- | --- |
| PA1: 101 niveles y ocho elegibles | `[X5V5-A5]` |
| PA2: límites históricos, sin información futura, repetible con semilla | `[X5V5-A4]`, `[X5V5-A5]`, `[X5V5-B2]` |
| PA3: cambiar la frecuencia sin alterar el recorrido del motor | `[X5V5-A6]` |
| PA4: H_0, H_1 y H_2 con memoria, recuperar la mejor y reanudar | `[X5V5-D1]`, `[X5V5-D2]` |
| PA5: consultar o no leer no detiene ni altera otro activo | `[X5V5-E2]`, `[X5V5-F1]` |
| Todas juntas, de extremo a extremo | `[X5V5-G1]` |

## 15. Anotado para después (Mauricio, 2026-12-21)

Solo anotado, sin código todavía.

**Colores del panel**
- Problema: `colorDe` (`X5/v5/panel/panel.js`) da color según el número de la hipótesis y solo tiene 8. De H008 en adelante salen todas grises.
- Qué quiero: que las hipótesis que estén filtradas se distingan lo más posible entre sí. Con 5 marcadas, 5 colores bien distintos.
- Propuesta: asignar el color de forma dinámica según las marcadas, no según el número. Los primeros 8 salen de la paleta actual y, si hay más, se suman tonos repartidos en el círculo de color y trazos distintos (continuo, rayas, puntos), sin usar el trazo punteado que ya marca el tramo reservado. El mismo color en chips, líneas, planos, tooltip y tabla. En claro y en oscuro.

**Panel: solo las 8 mejores en color** (`[X5V5-C5]`, hecho el 2026-12-22; ver el apartado 12)
- Qué quiero: ver siempre las 8 mejores hipótesis, cada una con un color distinto. Las demás, agrupadas en un desplegable "Otros", con sus líneas en gris y su información disponible para leerla.
- Qué cambia respecto del apartado 12: hoy el panel parte con H_0, la mejor y las últimas, y el filtro elige qué líneas se ven. Con esto las 8 las define el criterio vigente, no el filtro.
- Cuidado: la 8.ª puede cambiar al entrar una hipótesis nueva. Cada una conserva su color mientras siga entre las 8, para que el color no salte entre una corrida y otra. Desde el 2026-12-23 Mauricio pide solo las 8, sin "Otros" ni grises (apartado 16).

**Modelos en las hipótesis**
- Qué quiero: que al formular también se prueben random forests, regresión lineal múltiple (RLM), clasificación logística, redes neuronales y similares. Con creatividad, pero centrado: cada modelo responde a una pregunta concreta y a un mecanismo esperado, como cualquier hipótesis.
- Dónde calzan: en la política, decidiendo `A`, `factor_B`, `PERDIDA_MAX`, tope, `N`, distribución de `N` o `Δ` desde el estado `S_t`.
- Cuidados: el modelo se entrena dentro de la simulación solo con datos hasta `t−1` (reentrenando hacia adelante en el tiempo), nunca con el periodo completo; semilla fija; partir por lo simple (RLM, logística) antes de random forests o redes; comparar contra la mejor vigente. Con cinco años de un activo hay pocos episodios independientes, así que el sobreajuste es el riesgo principal.
- Cómo entrenar hoy: la política recibe solo el `Estado` de cada hora, así que tiene que ir guardando lo que ve. El mismo módulo corre varias combinaciones y semillas seguidas: lo guardado se borra cuando `ts` no avanza, o la segunda corrida ve el futuro.
- La skill del loop ya apunta a este apartado. Comprobado con una RLM que decide `A` (`[X5V5-D7]`, 2026-12-21; informe en `X5/verificaciones_v5/D7/D7_informe.md`, pruebas en `tests/test_x5v5_modelos.py`): no ve el futuro, da lo mismo sola, en lote y en paralelo, y alarga la corrida 1,5 veces (reentrena cada 120 h) a 2,6 veces (cada 24 h). Hizo falta fijar `VECLIB_MAXIMUM_THREADS=1` en los scripts de entrada por una caída con `fork`. Los colores fueron `[X5V5-C4]` y hoy son `[X5V5-C5]` (8 en color y el resto en gris; el reparto de más de 8 tonos de C4 se sacó).

## 16. Pedidos del 2026-12-23 (Mauricio): evolución de un parámetro y solo las 8 mejores

Van en el TO DO como `[X5V5-C8]` y `[X5V5-F13]`, después de `[X5V5-R1]`. C8 ya está hecho y cerrado (2026-12-24); F13 sigue planificado, sin código todavía.

**Gráfico de la evolución de un parámetro C1** (`[X5V5-C8]`)
- Qué quiero: en el panel, un gráfico donde filtro un activo, una hipótesis y un parámetro de categoría 1 (C1) y veo su evolución en el tiempo. Aunque solo se pueda para las hipótesis posteriores.
- Cuándo se ve (Mauricio, 2026-12-23): si y solo si hay un activo filtrado y un parámetro C1 filtrado. No hace falta filtrar hipótesis: se muestra una línea por hipótesis. El filtro de hipótesis también existe, para ocultar o mostrar líneas.
- Qué entra (Mauricio, 2026-12-23: "incluye en los parámetros C1: N, OA_max"): para este gráfico, `A`, `factor_B`, `PERDIDA_MAX`, el tope (la fracción) y además `N` y `OA_max`. `OA_max` es el cupo de OA que usa el motor cada hora, el número máximo de OA que deja abrir: piso(tope × valor de la cuenta / `PERDIDA_MAX`), el de "Nivel de riesgo" del apartado 9. Cambia con la cuenta aunque el tope sea constante. La distribución de `N` y `Δ` quedan fuera. Esto no cambia las familias del apartado 9, solo qué se grafica.
- Qué ya hay: `curva.parquet` de cada corrida guarda por hora `a`, `factor_b` y `perdida_max` (`CURVA` en `X5V5_correr.py`). Es la corrida completa de la combinación ganadora, una sola semilla. Por eso esos tres se pueden graficar también para las hipótesis que existen hoy, no solo para las posteriores. `N` sale de `actualizaciones.parquet` (`n_niveles`, un valor por cada actualización de niveles), también en las 118. Con lo guardado al 2026-12-23, 24 de las 118 mueven `A`, `factor_B` o `PERDIDA_MAX` en el tiempo; las otras 94 los dejan constantes, así que su gráfico es una línea plana y el título lo dice para que no parezca roto. `N` todavía no se miró hipótesis por hipótesis.
- Qué falta: el tope y `OA_max` no se guardan por hora. Se suman las columnas `tope` y `cupo_oa` (el que usó el motor esa hora) a `CURVA`. Las corridas hechas antes no las tienen: mostrarán el tope que declara la hipótesis, constante, y un `OA_max` recalculado con la fórmula desde `valor`, `PERDIDA_MAX` y ese tope, marcado como calculado (puede diferir en 1 OA, porque el motor usa el valor de la cuenta al abrir la hora y la curva guarda el del cierre). Las re-corridas de `[X5V5-R1]` que están corriendo hoy ya salen sin esas columnas. Ahí sí vale lo de "solo las posteriores".
- Cómo (propuesta): `X5V5_panel.py` arma `datos/parametros.json` con cada parámetro como lista de cambios (hora y valor nuevo), no una fila por hora: casi siempre cambia poco y pesa unos KB. `OA_max` cambia con el valor de la cuenta y tiene muchos más cambios; si pesa, se resume por día. `panel.js` suma el filtro de parámetro (parte sin elegir) y el gráfico, que no se dibuja mientras falte el activo o el parámetro: ni título ni ejes vacíos. Con los dos elegidos, una línea escalonada por hipótesis (el valor se mantiene hasta el próximo cambio), con el color que esa hipótesis ya tiene en el resto del panel; los chips de hipótesis que ya existen ocultan o muestran cada línea, como en los otros gráficos. Hoy el filtro de activo siempre tiene uno elegido (parte con el último que se miró), así que en la práctica el gráfico aparece al elegir el parámetro; si ese filtro gana una opción "ninguno", el gráfico se esconde con ella.
- Dónde quedó (Mauricio, 2026-12-24, hecho): tarjeta propia "Evolución de un parámetro" arriba de "Valor de la cuenta contra caída desde el máximo"; activo e hipótesis son los filtros de arriba y el parámetro se elige dentro de la misma tarjeta, sobre el gráfico. Los datos son `datos/parametros.json`.
- Cuántas líneas: las hipótesis que el panel muestre. Con las 8 mejores de `[X5V5-F13]` son a lo más 8 por activo (esa parte se puede adelantar al paso del panel de `[X5V5-R1]`); sin ese filtro serían 61 líneas en BTCUSD, que no se leen. Se arma después de `[X5V5-R1]`, con el panel ya sin sombreado.

**Solo las 8 mejores, en el panel y en el sistema** (`[X5V5-F13]`)
- Qué quiero: "SIEMPRE en el panel, muéstrame solo las 8 mejores hipótesis en verdad... mantén siempre las 8 mejores por activo en el sistema de hecho... puedes incluso ir borrando las demás".
- Qué cambia: el panel deja el desplegable "Otros" y las líneas grises de `[X5V5-C5]` (apartados 12 y 15) y muestra solo las 8 mejores de cada activo según el criterio vigente. Además el disco guarda solo esas 8 por activo; borrar las demás queda permitido. Hoy solo BTCUSD (61) y ETHUSD (39) pasan de 8; las seis acciones tienen 3 cada una y no pierden nada. De las 118 quedarían unas 34 a 36.
- Propuesta de Claude, a confirmar antes del primer borrado:
  1. H000 no tiene excepción (Mauricio, 2026-12-24): queda solo si está entre las 8 mejores. En BTCUSD y ETHUSD no lo está, así que su corrida saldría. Se conservan `H000.py` (en git) y su línea en `memoria.json`, con lo que el análisis sigue comparando contra H000 con sus números finales; `tests/test_x5v5_h000.py` salta solas las dos pruebas que leen su carpeta (revisado: nada más depende de ella).
  2. Lo que se borra son las tablas pesadas de la corrida (curva, eventos, actualizaciones, `corridas.parquet`, `analisis.json`). Se conservan el `H###.py` (está en git y casi no pesa) y su línea en `memoria.json` con la idea, el mecanismo, los números finales (valor final, peor caída, puntaje, confiabilidad) y la razón de salida. Así el loop no vuelve a proponer lo que ya probó, y la corrida se puede rehacer desde su `.py` con `X5V5_correr.py --rehacer` si hiciera falta.
  3. Riesgo: si cambia el criterio o los pesos, una hipótesis que hoy es 9.ª podría pasar a ser 3.ª, y para verla otra vez hay que correrla de nuevo (en BTCUSD, hasta unos 40 minutos por hipótesis con variantes). `[X5V5-R1]` ya dejó los pesos fijos (2026-12-24), así que eso ya no frena el primer borrado.
  4. El primer borrado se hace con `--simular`, que lista lo que sacaría sin tocar nada, y tú lo revisas. Después va dentro del ciclo: `X5V5_iteracion.py` lo aplica al cerrar cada iteración, sin gastar tokens, y solo después de anotar el análisis con los números, así la que sale queda registrada antes de borrarse.
  5. Va después de `[X5V5-F12]`. Si dos hipótesis casi idénticas ocupan dos de las 8, se pierde un puesto; retirando antes las repetidas, las 8 son distintas. Mauricio lo dejó como regla (2026-12-24, "siempre en ese orden"): primero se retiran las repetidas y después se eligen las 8 mejores de las que quedan; vale para lo que hay y para lo que venga. Entre parecidas queda la de mejor puntaje y entre idénticas la de ID más reciente. `[X5V5-F12]` ya está hecho y aplicado (19 retiradas de 118).
  6. Qué toca: `X5V5_memoria.py` (`reanudar` hoy trata una hipótesis sin carpeta como algo que falta, y tiene que distinguir "fuera de las 8"), `mt.corridas`, `X5V5_panel.py` (se saca el reparto de grises), `X5V5_resumen.py`, `X5V5_g1_evidencia.py` (compara las corridas anteriores: un borrado autorizado no puede verse como alteración) y la skill del loop.
- El panel con solo las 8 no necesita el borrado: **hecho el 2026-12-24** en `X5V5_panel.py` (`armar_activo` solo construye las 8 primeras del orden del criterio; las demás siguen contando como previas de la confiabilidad, que no cambia). La frontera, `mejor` y la meta son entre las 8. El JS no cambió: con solo 8, «Otros» queda oculto solo. El borrado se aplicó el 2026-12-24 con tu visto bueno (`X5V5_memoria.py descartar`, dentro del ciclo en `X5V5_iteracion.py`): BTCUSD 47 y ETHUSD 23 corridas, 169 MiB; detalle en `decisiones.md`. Las repetidas retiradas también pierden su carpeta (Mauricio, 2026-12-24: se borraron las 19 que había y las futuras se borran al retirarse).
- Las carpetas `reservado/` viejas y `.previas/` que dejó `[X5V5-R1]` son otra cosa: las borró `[X5V5-R3]` el 2026-12-24, con tu visto bueno (255 MiB; ya no queda ninguna).

**Filtro «Top N» en vez de «Solo las 8»** (`[X5V5-C12]`, 2026-12-24)
- Qué quiero: "donde en el panel dice solo las 8... ahora me diga solo las top, y puedo ahí seleccionar, por ejemplo, top 1, 2, 3, 4, 5, 6, 7, 8".
- Qué cambia: el panel ya trae solo las 8 mejores (`[X5V5-F13]`), así que «Solo las 8» y «Mostrar todas» hacían lo mismo. Ahora hay una lista «Top 1» a «Top 8» (por defecto 8, y recuerda la última elección). Es un filtro de todo el panel: con «Top 3» quedan solo los puestos 1 a 3 en los gráficos, en el plano de cada par, en la tabla y en los chips, cada una con su color de siempre. La frontera se recalcula en la página entre las N que se ven (`fronteraDe` en `panel.js`, la misma regla que `frontera_n` de `X5V5_metricas.py`; con las 8 da lo mismo en los 8 activos). «Mostrar todas» salió (propuesta de Claude; falta la confirmación de Mauricio). `X5V5_panel.py` no cambió.
- Pruebas: `tests/test_x5v5_panel_top.py` (node: la frontera contra `frontera_n`, y el caso de una hipótesis dominada por otra que vuelve a la frontera al achicar el top).

## 17. Concentración de niveles y reinicio de activos (Mauricio, 2027-01-01)

**De dónde sale.** En la demo, ANT quedó con 24 OA: 12 de la demo anterior con soportes de X0 (cada ~0,49 USD, 155,48 a 157,91 y cercanas) y 12 entre 152,32 y 152,54 (cada ~0,02 USD) compradas por `X1 --hipotesis` con H048, que ponía 239 de sus 250 niveles entre 148,84 y 153,24. Se compraron de más porque Windows aún no tenía la regla del cupo (`[X5V5-W5]`); esto último se deduce del código y los registros, sin la hora de cada compra. La regla del cupo limita cuántas, no lo juntas que quedan.

**La regla.** Los huecos `H_1..H_{n+1}` entre el mínimo visto, los niveles (OE, OA y O0) y el máximo visto deben tener un coeficiente de variación (desviación / promedio) de a lo más 0,5 en todas las regeneraciones (`[X5V5-F21]`). En X0 existía solo como penalización (`LAMBDA · cv`), sin tope; X5 v5 no tenía control. La hipótesis que no cumple no es válida (se descartó mezclarla con la grilla para reajustarla). El umbral lo eligió Claude por delegación de Mauricio.

**Hueco mínimo.** Un cuarto del promedio, como regla del reparto y no como eliminación (`[X5V5-F23]`): el coeficiente de variación no ve un montón chico (238 niveles parejos más 12 a 0,02 dan 0,21). Como eliminación habría sacado también a ANT H023, cuyo hueco más chico es 0,12 del promedio.

**Medición** (`X5/verificaciones_v5/F21/`, con `[X5V5-W7]` aún corriendo, faltaban 3 corridas de AMZN): de las 8 mejores de cada activo cumplen 2 de 64, ANT H023 (0,15; la mejor) y H024 (0,11). El resto va de 3,5 (BTCUSD) a 15,2 (ETHUSD). El resultado no cambia con umbrales de 0,5 a 3.

**Reinicio.** Si la hipótesis que opera un activo no cumple y hay una válida que la reemplace, se cierran todas sus OA aunque sea con pérdida y se parte de cero (`[X5V5-F22]`, `[X5V5-W8]`). Sin reemplazo no se cierra nada. Autorizado sin preguntar mientras la cuenta sea demo.

**Estado al cerrar la sesión.** Sin código cambiado en `scripts/`. `X5/v5/mejores/` tiene cambios sin commit hechos por W7 (ANT ya apunta a H023); solo ANT de esos es válida, así que no subirlos sin pasar por `[X5V5-F24]`.

