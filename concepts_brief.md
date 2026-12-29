# Monitor visual de los loops (X5V5-C13)

* **Author:** Mauricio Valdivia
* **Date:** 2026-12-29

## Overview

Una página local, solo en el Mac, para seguir `/ejecutar_loops` sin abrir la terminal. Un cilindro 3D con una franja por activo (8) gira cuando el loop pasa a otro activo. Debajo van el avance, el tiempo restante, la hora estimada de término y el próximo activo. La página parte y se baja con la skill. No toca los scripts `X5V5_*` ni cambia el resultado de ningún backtesting.

Piezas del diseño actual (`docs/plans/x5v5_monitor.md`):

1. `resources/x5/v5/progreso.log`: ya existe. `Progreso._anotar` agrega una línea de tqdm (biblioteca de barras de progreso) cada 10 s o más, solo al terminar una corrida. La línea no trae hora.
2. `resources/x5/v5/loop_vivo.json`: lo escribiría la skill con `X5V5_monitor.py anotar`. Guarda fase, próximo y estimaciones previas.
3. `scripts/X5V5_monitor.py`: servidor de la biblioteca estándar en `127.0.0.1`, con la página y un endpoint `/estado`. La skill lo levanta con `iniciar` y lo baja con `parar`.

Decisiones del autor que este brief no reabre: variante A (metálica, perspectiva con CSS 3D) con insignias de ticker; solo Mac; sin publicar en claude.ai; una sola sesión de `/ejecutar_loops` a la vez (la garantiza el ítem C14); varios activos a la vez fuera de esta versión; ámbar tras 5 minutos sin avance; no tocar `X5V5_*`.

Resultado de la revisión, en una frase: la idea es viable y el cilindro es la parte barata, pero el diseño tal como está escrito puede mostrar con seguridad un estado falso (loop cortado, servidor huérfano, estimación de tqdm que salta), y varias cifras y reglas del documento no calzan con el código real. Los 7 revisores coinciden en que hay que cerrar eso antes de construir.

## Analysis

### Estado de los revisores

| Revisor | Estado |
| --- | --- |
| `egm-design` | completed |
| `egm-codebase-details` | completed |
| `egm-zoom-out` | completed |
| `egm-comprehension` | completed |
| `egm-implementation-readiness` | completed |
| `egm-structural` | completed |
| `egm-inventive-catalyst` | completed |

Todos entregaron informe. Cada revisor distinguió lo que verificó en el repo de lo que supone; abajo se mantiene esa marca (Verificado / Suposición).

### Lo que el documento dice y el repo no confirma

| El documento dice | El repo dice | Marca |
| --- | --- | --- |
| Línea de ejemplo `1,17corrida/s` (coma decimal) | tqdm formatea con `{rate:5.2f}`: siempre punto (`tqdm/std.py:554`). El log real trae `3.56corrida/s` (`progreso.log:69`) | Verificado |
| Tasa en `corrida/s` | Con menos de 1 corrida/s tqdm cambia a `s/corrida` (`std.py:559`). BTCUSD y ETHUSD rinden unas 8/41 = 0,19 corrida/s, así que sus líneas dirán `5.13s/corrida` | Verificado en el código de tqdm. No hay línea de BTCUSD o ETHUSD en el log actual |
| Línea con tiempo restante | La primera línea de cada tanda trae `[00:00<?, ?corrida/s]` (`progreso.log:1`). El tiempo es `[H:]MM:SS`. La barra real mide 44 caracteres, no 14 | Verificado |
| BTCUSD H045 con 2.013 corridas | 2.013 y H045 son de TSLA (`progreso.log:71`). BTCUSD va en H061 y su máximo es 1.392 corridas (`decisiones.md` R8, `x5v5-loop/SKILL.md:49`) | Verificado |
| JSON de ejemplo con `"tuplas": 12` y el ejemplo numérico con 2.013 corridas | `tuplas` es `len(plan)`, igual al `total` de la barra (`X5V5_correr.py:308,314`). Son la misma cifra escrita dos veces | Verificado |
| `inicio` 17:26:10 con 15 m 49 s transcurridos a las 17:39:05 | De 17:26:10 a 17:39:05 pasaron 12 m 55 s. Con 15:49 el inicio sería 17:23:16. Además, con la tasa de la línea (1,17/s) y 906 corridas faltantes salen 12:54, no 12:25 | Verificado (aritmética) |
| `cerrando` se anota "al terminar el backtesting (pasos 3 y 4)" | El paso 3 es un solo comando bloqueante. `X5V5_iteracion.cerrar` (`X5V5_iteracion.py:157-204`) corre, analiza, retira repetidas, descarta, arma el panel, reescribe el resumen y hace commit. La skill no recupera el control entre la última corrida y el análisis | Verificado |
| "Se lee la última línea de cada activo" | El log es de un solo archivo, solo se agrega y nunca se trunca (`X5V5_correr.py:286`). Una hipótesis retomada repite su ID. La hora de modificación es la del archivo entero | Verificado |
| Una línea de log por hipótesis en curso | `Progreso` solo se crea si `multi` (`len(plan) > 1`, `X5V5_correr.py:654-655`). Una hipótesis de una sola corrida no escribe ninguna línea | Verificado |
| Margen de 30 s de cierre | Sale de `ejecutar_loops/SKILL.md:37`. Tras el 100 % la tanda todavía rehace la corrida ganadora (`X5V5_correr.py:663-665`), unos 41 a 46 s en BTCUSD y ETHUSD. El cierre real de panel y resumen no se midió | Verificado (rehacer) / Suposición (duración del cierre) |
| `:284` como ubicación de `Progreso._anotar` | Es correcto hoy, pero el mismo día estaba en `:292` (`records.md:3758`). Conviene citar el símbolo | Verificado |

### Riesgos, de mayor a menor

**1. Estado falso que se ve vivo** (design, codebase-details, zoom-out, implementation-readiness, inventive-catalyst)

- La sesión puede cortarse sin escribir `terminado`: tope de uso del plan, compactación de contexto, terminal cerrada, reinicio, Mac dormido. `x5v5-loop/SKILL.md:85` lo reconoce. Un caso real: `resources/x5/v5/NVDA/.H045.corriendo/` quedó huérfana con unas 630 de 840 corridas, sin proceso (Verificado por inventive-catalyst).
- `loop_vivo.json` queda en `corriendo` o `formulando` para siempre y el servidor queda vivo si nadie llama a `parar`. El siguiente `iniciar` "solo abre la página" y muestra el estado viejo.
- El ámbar solo se evalúa en `corriendo` (documento, línea 68). `formulando` y `cerrando` no tienen señal de falta de avance.
- La página descuenta el restante con el reloj del navegador (documento, línea 33). Si `/estado` deja de responder, la cuenta regresiva sigue y parece sana.
- La fase `terminado` es casi inalcanzable: la skill anota `terminado` y llama a `parar` casi al mismo tiempo, el servidor cae antes del siguiente sondeo de 2 s. Además la pestaña no se puede cerrar desde el servidor (`window.close()` solo cierra ventanas abiertas por script, Suposición). "La página se baja sola" significa que el servidor cae y la pestaña queda con el último cuadro.
- Un error sin resolver detiene el loop con `parar`, que borraría justo el estado que se quiere mirar.
- Mac dormido: `records.md:3667` documenta ciclos de 15 a 25 minutos por Mac dormido. Es una causa legítima de ámbar con el loop sano.

Mitigaciones que proponen los revisores: `/estado` devuelve la edad de cada dato; la página deja de extrapolar y muestra "sin conexión con el monitor" con la hora del último dato bueno; tres estados distintos (normal, ámbar "sin avance", rojo "sin proceso"); `parar` espera unos segundos tras `terminado`; `iniciar` reinicia `loop_vivo.json`; el servidor se apaga solo tras unas 3 horas sin cambios.

**2. Ciclo de vida del servidor en segundo plano** (design, codebase-details, zoom-out, implementation-readiness)

- En el repo no hay nada reutilizable para esto: grep de `http.server|webbrowser|os.kill|psutil|.pid` no encuentra uso. Lo único cercano es el patrón `fcntl.flock` de `.panel.lock` (`X5V5_panel.py:147-155`).
- pid reutilizado: `monitor.pid` vive en `resources/` y sobrevive a un reinicio. El documento solo cubre "el proceso ya no existe". `os.kill(pid, 0)` da éxito con cualquier proceso que tenga ese pid, y `parar` podría matar uno ajeno. Propuesta: verificar `ps -p PID -o command=` (que contenga `X5V5_monitor.py`) o que `/salud` devuelva ese pid.
- Puerto ocupado: `iniciar` decide por el archivo de pid. Si otro programa tiene el puerto, el hijo falla al hacer bind cuando el padre ya salió, y el navegador abre la página de otro. `MONITOR_PUERTO` no tiene valor en el documento. Propuesta: firma en `/salud` o `/estado` (`{"app": "x5v5_monitor", "pid": ...}`) y salida con error claro si no coincide.
- Contradicción en el documento: `parar` "solo baja el servidor que ella levantó" (línea 82) contra `iniciar` "si ya hay uno corriendo, solo abre la página" (línea 80). Si la sesión anterior se cortó, el monitor vivo no lo levantó la sesión nueva y nadie lo baja nunca. Además la skill pierde esa memoria al compactar el contexto. Propuesta: guardar la propiedad en disco, o quitar la regla (con una sola sesión, un monitor vivo al partir es de una sesión cortada).
- La llamada Bash de Claude Code puede no volver si el servidor hereda stdout o stderr (Suposición). Propuesta: `Popen(..., stdin=DEVNULL, stdout=monitor.log, stderr=monitor.log, start_new_session=True, close_fds=True)`, esperar a que `/salud` responda y recién abrir el navegador.
- `ThreadingHTTPServer` en lugar de `HTTPServer` (Chrome abre conexiones especulativas que pueden bloquear un servidor de un hilo, Suposición). Silenciar `log_message` (con sondeo de 2 s son unas 1.800 líneas por hora). `Cache-Control: no-store`. Sin CORS abierto. `directory=` fijo para los estáticos. Validar el encabezado `Host`.
- Cada `iniciar` abre otra pestaña. Abrir `http://127.0.0.1:PUERTO/` explícito, no `localhost`.
- Opción con menos estado (zoom-out, implementation-readiness): usar el bind del puerto como candado, y que el servidor se apague solo, sin `monitor.pid` ni `parar`. Otra opción: lanzarlo como tarea `run_in_background` de la propia sesión, que muere con ella (hay que probar desde una llamada Bash real; es Suposición que funcione así).

**3. Lectura de datos: parser de tqdm y estimación del restante** (design, codebase-details, comprehension, implementation-readiness, inventive-catalyst, zoom-out)

- El restante de tqdm es una media móvil exponencial (`std.py:1459`, `rate = _ema_dn()/_ema_dt()`) y salta. Líneas 42 a 46 de `progreso.log`: 03:35, 06:29, 07:23, 04:49, 08:16. En la línea 46 (7 m 42 s transcurridos) tqdm dice 08:16 y el real fue 4:10. El promedio acumulado `(total - n) * elapsed / (n - n0)` da 3:44 en esa misma línea. La hora de término de la página saltaría 2 a 4 minutos cada 10 s.
- Otros números que dieron los revisores con las mismas líneas: línea de 02:02, tqdm 16:09 restante, real 9:50, promedio acumulado 9:02; línea 56, tqdm 4:52, real 2:27, promedio acumulado 2:25.
- Propuesta unánime: del log tomar solo activo, hipótesis, `n`, `total` y `elapsed`; ignorar tasa y ETA de tqdm; calcular el restante en el servidor. Variantes: promedio acumulado, ventana de las últimas líneas, o la estimación previa de la skill mientras `n` sea chico (menos de 5 % o 2 minutos), con histéresis para que la hora no parpadee.
- `n0`: en una tanda retomada la primera línea trae `n > 0`. El restante usa `n - n0`. Si esa línea no cabe en la ventana leída, usar el restante de tqdm como respaldo.
- Regex sugerido por implementation-readiness (no usa porcentaje, barra ni tasa): `^(?P<activo>\S+) (?P<hip>H\d+):\s+\d+%\|.*\|\s*(?P<n>\d+)/(?P<total>\d+)\s*\[(?P<el>(?:\d+:)?\d{2}:\d{2})<(?P<rem>(?:\d+:)?\d{2}:\d{2}|\?),`. Si el archivo tiene líneas y ninguna calza, `/estado` devuelve un aviso "formato de progreso no reconocido" y la página lo muestra.
- Lectura: abrir en binario, `seek` a los últimos 64 KB, decodificar con `errors='replace'` (la barra es multibyte), descartar la primera línea si hubo `seek`, ignorar la última si no termina en `\n`. El log crece unos 190 bytes por línea sin rotación.
- Filtrar siempre por activo e hipótesis que dice `loop_vivo.json`, y exigir que la línea sea posterior al `inicio` de la fase. Si no hay línea todavía, mostrar "preparando datos" o "esperando la primera línea" y medir el ámbar desde `inicio`. Sin ese filtro, al partir cada ciclo la página muestra el 100 % de la hipótesis anterior, y si esa línea tiene más de 5 minutos sale ámbar desde el primer momento.
- Prueba de contrato barata: instanciar la clase `Progreso` real (`tests/test_x5v5_correr.py:26` ya importa `X5V5_correr as c`; hoy ninguna prueba toca `Progreso`), llamar a `avanzar` con totales mayores a 1.000, tasa baja e `initial > 0`, y pasar su salida por el parser. Si cambia tqdm o `Progreso`, falla la prueba y no la página. Usar las 71 líneas reales como fixture, más líneas sintetizadas con `tqdm.format_meter` para `s/corrida`, `?`, `H:MM:SS` y línea parcial.
- Otras fuentes estructuradas que el documento no menciona (Verificado en `X5V5_correr.py`): mientras corre, `resources/x5/v5/ACTIVO/.H###.corriendo/` trae `plan.json` con `corridas` (el total), `runs/NNNNN.json` (uno por corrida terminada, escrito de forma atómica, `:229-232`, así que contarlos da `n` exacto) y `tiempo.json` (se reescribe en cada corrida terminada, `:319-326`, su hora de modificación es el último avance real). Al terminar la carpeta se renombra a `H###/` con `corrida.json` (`:725`). Costo: son nombres internos de `X5V5_correr` (`TRABAJO`, `:87`), no la interfaz declarada (R10 declara el log).

**4. Fases: `cerrando` no se puede anotar donde dice la tabla, y `formulando` no tiene señal** (design, codebase-details, zoom-out, implementation-readiness)

- `cerrando` se puede inferir sin que la skill escriba nada: línea con `n >= total`, o carpeta `.H###.corriendo` ausente con `H###/corrida.json` presente. En ese tramo no debe haber ámbar con el mismo umbral. Después de la hora estimada, mostrar "pasada la hora estimada" y no quedarse en 0 s.
- Una tanda cortada por el tope de 2 horas nunca llega a 100 % (el 100 % solo se escribe si `n >= total`, `X5V5_correr.py:278`). Queda con `n < total` y un restante que no llega a 0 mientras la tanda cierra.
- `formulando` dura lo que tarda el modelo en leer memoria, lecciones y mapa de vigentes, escribir la hipótesis, medir con D7_tiempo y correr `revisar`. Con un umbral único de 5 minutos mostraría ámbar en casi todos los ciclos, y un aviso siempre encendido se deja de mirar. Propuesta: umbrales por fase (en `formulando`, "formulando desde HH:MM" sin ámbar o con un umbral de 20 a 30 minutos; en `corriendo`, `max(5 min, 3 veces el mayor intervalo observado)`; en cierre, 10 a 15 minutos). Las duraciones reales de `formulando` y de cierre no se midieron.
- Para el Mac dormido, una leyenda "el Mac pudo estar dormido" evita el susto.

**5. `PRÓXIMO` es una predicción que casi siempre tendrá empate** (design, codebase-details, zoom-out, implementation-readiness, inventive-catalyst)

- Conteo de `X5/v5/hipotesis/*/H*.py` por activo (los revisores contaron en momentos distintos, la cifra exacta cambia con cada ciclo): al menos 4 activos empatados en 43 (ANT, MSFT, GOOGL, AMZN; ETHUSD y NVDA aparecen en 43 en algunos conteos), TSLA entre 44 y 46, BTCUSD en 62. La regla "gana el que tiene menos hipótesis" reparte los ciclos hacia el empate, así que el empate es el estado estable y no una excepción.
- El desempate ("más potencial", luego "más tiempo sin un ciclo", `ejecutar_loops/SKILL.md:20-22`) es un juicio del modelo y no está codificado en ninguna parte del repo. `memoria.json:actualizada` no sirve para "más tiempo sin ciclo" porque `reanudar` la reescribe en cada llamada (`X5V5_memoria.py:166-168, 620-624`). Habría que usar el máximo de `formulada` o `registrada` por hipótesis.
- "Contar una hipótesis más para el activo en curso" cuenta doble si se calcula después del paso 2: el `H00k.py` ya existe. Sobra si el ciclo retoma (`Sigue: correr|analizar`, no se formula nada). El conteo de archivos no es el número de hipótesis (NVDA tiene como última H045 y 43 archivos, por huecos, `X5V5_memoria.py:295-300`): el `H###` sale del prefijo del log, no de un conteo.
- Con `/ejecutar_loops BTCUSD` el próximo es el mismo activo y el cilindro no gira nunca. Con `N` en el último ciclo no hay próximo. El documento no define cómo se muestra ninguno de los dos casos.
- El ejemplo del documento (BTCUSD con ETHUSD de próximo) no representa lo que pasará: BTCUSD está en 62 y tardaría unos 19 ciclos en volver a ser el menor.
- Hasta que C14 saque la frase, "si Mauricio dice que hay otra sesión corriendo un activo, ese se salta" (`ejecutar_loops/SKILL.md:22`) es una entrada humana que ningún código puede predecir. También tensiona el supuesto de una sola sesión: la skill hoy admite otra.
- Con 8 franjas en el anillo, `PRÓXIMO` es cualquiera de las 8 y no la franja vecina del cilindro. Un giro de 4 pasos tiene dos caminos igual de cortos y el prototipo no fija el desempate.

**6. Costo en turnos y fragilidad de `anotar`; el monitor no debe frenar el loop** (design, codebase-details, zoom-out, implementation-readiness, inventive-catalyst)

- `x5v5-loop/SKILL.md:12-14` dice que los tokens se gastan solo en formular. El diseño agrega `iniciar`, 3 a 4 `anotar` y `parar` por ciclo, cada una un turno del modelo con el contexto en cache. El orden de magnitud es Suposición (no se midió el costo de un turno).
- Todo ese estado depende de que el modelo ejecute los comandos y no los olvide al compactar. El mismo `x5v5-loop/SKILL.md:85` dice "nada depende de lo que recuerde la sesión".
- El contador `ciclo` también quedaría en la memoria del modelo. `anotar` debería leerlo del archivo e incrementarlo. `n_ciclos` solo se lee al partir.
- Mitigación unánime: encadenar `anotar` dentro de comandos que la skill ya ejecuta (el `for d in ...` del paso 0, el `date` del paso 2, el `;` después del comando del paso 3), y mover al servidor lo que se puede inferir.
- `x5v5-loop/SKILL.md:81` manda parar ante "cualquier otro error" y `:22` manda parar si el código de un script `X5V5_*` "parece mal". `X5V5_monitor.py` cae bajo ese patrón por su nombre. Un `iniciar`, `anotar` o `parar` que falle (puerto ocupado, disco, JSON roto) podría detener un loop desatendido por algo cosmético. Requisito: SKILL.md dice que una falla del monitor no es un error del ciclo ("sigue y avisa en una línea"), y esas llamadas salen con código 0 y escriben el motivo por stderr. Rollback: borrar las líneas de la skill y los archivos nuevos basta (`loop_vivo.json` y `monitor.pid` sobrantes son inofensivos).
- `config.py`: `x5v5-loop/SKILL.md:22` prohíbe al loop tocarlo. El cambio de `config.py` lo hace esta tarea, no el loop.
- Intérprete: los ejemplos del documento usan `python`. La skill exige `/opt/anaconda3/envs/revenAI/bin/python` con `caffeinate -i` (`x5v5-loop/SKILL.md:16`). `anotar` es instantáneo y no necesita `caffeinate`. `.claude/settings.local.json` ya permite `Bash(python *)` y `Bash(/opt/anaconda3/envs/revenAI/bin/python *)`; no se encontró regla para `caffeinate` (Suposición: podría pedir permiso).
- Reutilización (codebase-details): hay cinco copias privadas de escritura atómica (`X5V5_panel.py:133-144` es el mejor modelo: `mkstemp` único y limpieza si falla; `X5V5_memoria.py:166-178`, `X5V5_resumen.py:84-87`, `X5V5_hipotesis.py:280`, `X5V5_correr.py:229-232`). Importar cualquiera trae pandas; el servidor debería quedar solo con la biblioteca estándar, así que se copia el patrón. Extraerlo a un módulo común tocaría `X5V5_*`. Leer `memoria.json` con `json.loads` directo (forma en `X5V5_g1_evidencia.py:94-111`), no con `X5V5_memoria._leer` (levanta `MemoriaCorrupta` y arrastra pandas).

**7. `loop_vivo.json` por activo y su acople con C14** (los 7 revisores lo tocan; todos coinciden en que está sobredimensionado)

- Hay un solo activo en curso, así que `en_curso` y la única clave de `activos` dicen lo mismo dos veces. No está dicho si `anotar` mezcla o reemplaza: si mezcla, `activos` acumula entradas viejas de ciclos pasados o de una sesión cortada.
- Mezcla campos globales (`ciclo`, `n_ciclos`, `proximo`, `terminado`) con campos por activo (`fase`, `inicio`). `terminado` es global.
- `tuplas` repite el `total` del log. Si discrepan, gana el log.
- Fechas: el ejemplo usa hora local sin zona (`2026-12-29T17:26:10`). `memoria.json` usa UTC con zona (`X5V5_memoria.py:137-138`) y `ejecucion.json` guarda `inicio` con offset. La skill da la hora de término como `HH:MM` sin fecha (cruce de medianoche, cambio de hora de verano). Propuesta: epoch o ISO con zona, y que `anotar` calcule `inicio` y `termino_estimado` con su propio reloj a partir de `--estimado-s`.
- Costo de cambiar el formato después: un escritor (`anotar`) y un lector (`/estado`) en el mismo script, unas 10 líneas. El contrato estable es `/estado`, no el archivo.
- Si algún día corren varias sesiones a la vez, un diccionario en un solo archivo pierde actualizaciones aunque cada escritura sea atómica. Ahí convendría un archivo por activo.
- Acople con C14: el ítem (`todos.md:39-40`, depende de C13) propone "candado con pid y latido dentro de `loop_vivo.json`". Dos ítems con contratos distintos sobre el mismo archivo. Su otra opción, buscar procesos `X5V5_*`, encontraría el servidor `X5V5_monitor.py` como si fuera una sesión de loops. Una sesión del modelo no puede latir mientras espera un proceso en segundo plano, así que el "latido" tendría que ser comprobar procesos o archivos. Opciones: (a) `anotar` hace merge, conserva claves desconocidas y reserva `sesion_pid` y `latido`; (b) C14 usa otro archivo (`loop.lock`) y `loop_vivo.json` queda solo para mostrar. implementation-readiness recomienda (b).

**8. El cilindro frente a `tail -F progreso.log`** (design, codebase-details, zoom-out)

- Lo que el log solo no da: hora de término como hora, próximo, fase, señal de estancamiento, verlo sin terminal y el giro. Nada de eso requiere 3D salvo el giro. El giro es lo único que solo da el cilindro.
- Costo propio del cilindro: el prototipo completo son 173 líneas; el cilindro (CSS 24-63 y JS 100-166, sin variante B ni etiquetas) son unas 70. El costo está en la tubería (servidor, parser, `anotar`, ciclo de vida, enganches en la skill, pruebas), que se necesita igual con una página plana.
- "Un activo nuevo entra al anillo sin tocar el CSS" no se cumple con el prototipo. Está cableado a 8 en varios sitios: `--R:181px` (línea 12), `rotateX(i * -45deg)` (31), `% 8` (124, 126), `181 *` (131). La lista `ANILLO` con orden, glifo y color por activo está escrita a mano (líneas 100-105). La escena mide 430 px y la faceta 150 px; con ese alto fijo, desde 10 activos el diámetro (2R ≈ 462 px) supera la escena.
- Fuentes de la lista de activos (hoy tres, con órdenes distintos): `config.VALORES` (`config.py:46`), `activos.fichas_conocidas()` (`X5V5_activos.py:138-139`, ordenada, con pandas) y los directorios `X5/v5/hipotesis/*/` (los que recorre el paso 0). Falta decidir quién es la fuente única de orden, color y glifo. Si `/estado` entrega la lista, queda duplicada en Python y JS; zoom-out propone `ANILLO` en JS como única fuente, geometría derivada de `ANILLO.length`, y que `/estado` solo devuelva el id del activo en curso (ignora los desconocidos). Los colores del prototipo son la serie oscura de `X5/v5/panel/panel.css` (`--s1..--s8`).
- Discrepancia de orden: el documento dice "de arriba hacia abajo desde BTCUSD: ETHUSD y ANT arriba, TSLA y MSFT abajo". `ANILLO` del prototipo es BTCUSD, TSLA, MSFT, GOOGL, NVDA, AMZN, ANT, ETHUSD. El boceto pone ANT sobre ETH y el documento los nombra al revés. Conviene una tabla de las 8 posiciones.
- Capturas: en reposo se ven 3 de 8 franjas en la variante A. El glifo Ξ se ve como "≡" (tres barras). Las capturas "girando" usan `?pos=` con el resalte aún en el activo anterior; no son un giro real. Con `requestAnimationFrame` pausado en pestañas ocultas (Suposición), al volver conviene saltar a la posición final.
- Faltan estados visuales: `formulando` (barra sin porcentaje), `cerrando`, `terminado`, error de conexión, "ciclo 3 de N" y ámbar. El CSS del prototipo solo tiene `--acento` (azul) y `--bueno` (verde). Tampoco dice qué elementos no pasan a `index.html` (datos de mentira, botón "Girar al siguiente", variante B, `?v=`, `?pos=`, ancho fijo de 1100 px).

**9. El documento mismo** (structural, comprehension, codebase-details)

- No dice qué es `/ejecutar_loops`, qué son ciclo, "paso 0/2/3/4" ni "la línea del ciclo" (los pasos no se enumeran y el paso 1 no aparece), tuplas frente a corridas, H045, panel, ANT, ni "unos 40 s por proceso". "OE/OA" y "Δ" no aparecen en el documento (verificado por grep). C13, C14, E1 y E2 no dicen dónde viven. Falta un párrafo de contexto y un glosario corto de los 8 activos y los pasos.
- No hay sección de riesgos y modos de falla. Los modos de falla están dispersos o ausentes. Tampoco hay contrato de `/estado` (campos, tipos, qué calcula el servidor y qué la página), gramática de `anotar` (argumentos por fase, quién escribe `proximo`, `tuplas`, `termino_estimado`), ni esquema de `loop_vivo.json` por fase (el ejemplo solo muestra `corriendo`).
- El JSON se muestra antes de definir las fases. Las decisiones están repartidas entre Resumen, "Qué queda fuera" y "Supuestos", sin distinguir cerradas de abiertas ni fechar todas. Faltan fecha para los 5 minutos de ámbar, el tema oscuro y "una sola sesión"; `decisiones.md` (2026-12-29) tampoco registra los 5 minutos, `127.0.0.1` ni la sesión única. Quedan abiertas sin decirlo: valor de `MONITOR_PUERTO`, intervalo de 2 s, orden y colores del anillo, nombre del script.
- "Cómo se prueba" son tipos de prueba y no criterios de aceptación (ver Key Decisions). Faltan casos: ámbar con borde de 5 minutos (4:59 y 5:01), `s/corrida`, `?`, línea al 100 %, log vacío o inexistente, última línea cortada, hipótesis de otro activo, `.corriendo` residual, pid reutilizado, puerto ocupado, `anotar` con archivo corrupto, `terminado` visible antes de `parar`, servidor muerto con pestaña abierta, y que los `X5V5_*` existentes no cambien (diff vacío). "Archivos" omite `CLAUDE.md` (lista cada script `X5V5_*`), `decisiones.md`, `todos.md` y los archivos generados.
- "Ninguna toca los scripts `X5V5_*`" choca con que la pieza 3 se llama `X5V5_monitor.py`. Decir "los `X5V5_*` existentes", o renombrarlo.
- Paso 2 de "Cómo se prueba": Chrome sin ventana con `--screenshot` saca una captura por carga y no muestra "la barra cambia sin recargar". Alternativas: una captura por estado con un `/estado` servido desde un archivo fijo, comparando con `--dump-dom`, o dejar "sin recargar" a la inspección (no hay `location.reload`) y al paso 3.
- Convenciones del proyecto: siglas sin concepto completo primero (CSS 3D, pid, HTML, JS, `tqdm`), tres primeras personas con referentes distintos (la vuelvo a publicar, quiero logos, cuando yo diga que pare, y un "tú" en "Supuestos que puedes vetar"), IDs con distinto formato (`[X5V5-C14]`, "E1 y E2" sin prefijo, "(X5V5-C13)" sin corchetes), y dos frases de remate o especulación sobre lo descartado ("Un activo nuevo entra al anillo sin tocar el CSS", "Si más adelante quiero logos, es cambiar el contenido de la insignia").
- La referencia a E1 y E2: structural dice que son ítems de Orca (emparejar el celular y leer una sesión) y no esta página. "El celular sigue en E1 y E2" sería un reemplazo y no una continuación.
- Las cuentas del ejemplo que sí cierran: 1.107 / 2.013 = 0,5499 (el documento escribe 0,55 sin decir que redondea), 12:25 + 30 s = 12:55, 17:39:05 + 12:55 = 17:52:00. La hora de término solo cuadra si la línea se escribió justo a las 17:39:05; el documento no dice si esa hora es la de la página o la del archivo, ni de dónde sale `termino_estimado` frente al cálculo en vivo.

### Contradicciones y cómo las resolvería la revisión

| Contradicción | Resolución propuesta | Costo | Quién |
| --- | --- | --- | --- |
| "No tocar `X5V5_*`" y "tokens solo al formular" contra "necesito fase, activo, hipótesis y hora sin que nadie me avise" (4 a 6 `anotar` por ciclo) | Invertir el flujo: el servidor deriva del disco (`.H###.corriendo/`, `plan.json`, `runs/`, `tiempo.json`, `H###/corrida.json`, `resumen.md`, `errores/`, y procesos vivos con `pgrep`). Queda una sola llamada por ciclo, en el paso 0 (puede ser el mismo comando del `ls`), para lo que no deja huella: "la skill acaba de elegir ACTIVO y está formulando" | Acople a nombres internos de `X5V5_correr`. Mitigación: prueba que arme una carpeta con las funciones reales y un modo "estructura no reconocida". `pgrep` puede dar falso "vivo" si se lanza una corrida a mano (eso es C14) | inventive-catalyst, design |
| "Avance fiable" contra "la línea sale solo al terminar una corrida, sin hora, en un log compartido" | Señal de vida = máximo entre mtime de `runs/` o `tiempo.json`, mtime del log y `resumen.md`, más "hay proceso con ese `--activo`". Tres estados: vivo, en silencio (ámbar informativo, normal en una corrida de 41 s) y detenido (rojo, con causa: error o "cortada en 630/840") | Más ramas que probar; un `pgrep` por sondeo; falso rojo si el proceso se renombra | inventive-catalyst, design |
| "El restante baja solo con el reloj" contra "cada línea trae un ETA distinto" | Parsear solo `n`, `total`, `elapsed`; estimar con promedio acumulado o ventana; mezclar con la estimación previa según la fracción hecha; mostrar la hora redondeada ("~17:52") o un rango | Un estimador propio que mantener; la histéresis oculta algo una desaceleración real | inventive-catalyst, zoom-out, design |
| "El cilindro anuncia el próximo" contra "el próximo se decide recién en el paso 0, con empate resuelto por el modelo" | Pasar la regla del paso 0 a código: `X5V5_monitor.py elegir [--saltar ACTIVO]` imprime la tabla del `ls`, aplica las tres reglas y registra la elección; la skill lo usa en vez del `ls`; la página llama a la misma función. Alternativa más barata: mostrar el conjunto empatado ("ANT, AMZN, MSFT, GOOGL") con franjas tenues y fijar el nombre solo cuando el cilindro gira | `elegir` cambia el comportamiento del loop (el modelo pierde discrecionalidad en el desempate), sin cambiar el resultado de ningún backtesting. La regla queda en dos lugares (código y SKILL.md) salvo que SKILL.md solo diga "usa `elegir`" | inventive-catalyst, design, codebase-details |
| "Se baja solo" contra "la sesión puede cortarse sin avisar" | `iniciar` idempotente que también llama la elección de cada ciclo (resucita el servidor tras un corte); autoapagado tras unas 3 horas sin cambios en log ni `loop_vivo.json` ni proceso `X5V5_*`; la página pasa a "sin conexión" tras 2 o 3 sondeos fallidos y congela la cuenta | Un servidor huérfano consume poca RAM mientras espera; lógica extra de reaper y reconexión; reabrir la pestaña tras un reinicio largo queda manual | inventive-catalyst, design, zoom-out |
| "Dos fuentes de verdad, log y `loop_vivo.json`" que pueden contradecirse | Regla de precedencia: el log gana para `n`, `total`, `elapsed`; `loop_vivo.json` solo aporta lo que el log no sabe. Filtrar el log por activo, hipótesis y `inicio`. Si el log tiene una hipótesis distinta, mostrar "arrancando" y no el 100 % viejo | Una tabla de estados que escribir y probar (ver Key Decisions) | implementation-readiness, design |

### Puntos de desacuerdo entre revisores

- Fuente primaria del avance: codebase-details prefiere el log (es la interfaz declarada, R10) con las carpetas `.corriendo` como respaldo; inventive-catalyst prefiere derivar de disco y procesos y reducir `anotar` a una llamada; design propone usar la carpeta como fuente primaria o como contraste del regex. Queda abierto.
- Cuánto del diseño se puede diferir: zoom-out dice que los 4 "Qué quiero" se cumplen leyendo solo `progreso.log` y que `loop_vivo.json`, fases, `PRÓXIMO`, pid y `parar` son diferibles. Design, implementation-readiness y codebase-details piden las protecciones (estado falso, fallo del monitor, parser) como obligatorias, no diferibles. Las dos posturas se concilian si se descuenta lo que no se necesita para los 4 "Qué quiero" y se mantiene lo que evita mentir (ver Goals).
- Rutas: implementation-readiness recomienda `ARCHIVO_PROGRESO` en `config.py` con una prueba de que coincide con la ruta de `Progreso`. codebase-details dice que `config.py` solo tiene carpetas (`config.py:37-40`; `progreso.log`, `memoria.json` y `.panel.lock` son constantes de cada módulo con `destino: Path = gc.CARPETA_X5_V5`), que el patrón del repo es el parámetro `destino` y que eso permite las "carpetas temporales" del plan de pruebas; `MONITOR_PUERTO` podría ir en el módulo (precedente: `SLUG_PANEL` en `X5V5_panel.py:63`, `HORAS_MAX` en `X5V5_hipotesis.py:99`). El documento actual manda las rutas a `config.py`.
- Cómo bajar el servidor: pid con verificación de identidad y `parar` (design, implementation-readiness, codebase-details), bind del puerto como candado más autoapagado sin pid ni `parar` (zoom-out), o tarea `run_in_background` de la sesión (implementation-readiness, design). Falta el spike para decidir.
- `parar` baja siempre el del `monitor.pid` (implementation-readiness, con una sola sesión) o solo el que la sesión levantó (el documento, que necesita guardar la propiedad en disco).

### Lo que no se pudo verificar

- Duración real de `formulando` y del cierre tras el 100 % (decide los umbrales de ámbar).
- Si un hijo lanzado desde la herramienta Bash de Claude Code sobrevive a la llamada, o si la llamada se queda esperando los pipes, y si hay sandbox que bloquee abrir un puerto (`.claude/settings.local.json` no tiene clave `sandbox`; la configuración de usuario y de la organización no se leyó).
- Líneas de log de BTCUSD o ETHUSD: el `progreso.log` actual es de una sola corrida de TSLA (71 líneas). `s/corrida` está verificado en el código de tqdm, no en el log.
- Costo real por turno de las llamadas `anotar` y su efecto en el tope del plan.
- `requestAnimationFrame` en pestañas ocultas y el bloqueo de `HTTPServer` de un hilo por Chrome: comportamiento conocido, no probado aquí.
- Dos informes (implementation-readiness y codebase-details) fueron marcados por el sistema como texto con forma de instrucción por mencionar `settings.json`. Revisado: no traen instrucciones para el sintetizador. Solo sugieren (implementation-readiness) un hook de sesión en `.claude/settings.json` que llame a `parar`, que no recomiendan sin revisar C14 porque se dispararía en cualquier sesión del repo. No se aplicó nada.

## Goals vs. Non-Goals

### Goals (del autor)

1. Ver qué activo está corriendo, sin abrir la terminal.
2. Ver cuánto falta y a qué hora termina.
3. Que al cambiar de activo se note (el giro).
4. Que no toque los scripts `X5V5_*` ni cambie el resultado de ningún backtesting.

### Goals que salen de la revisión (a confirmar por el autor)

5. Que la página no muestre un estado falso con confianza: si el dato es viejo o `/estado` falla, lo dice y deja de descontar el reloj.
6. Que una falla del monitor (`iniciar`, `anotar`, `parar`, puerto ocupado, JSON roto) nunca detenga ni cambie un ciclo del loop.
7. Que el parser y la estimación del restante se prueben con líneas reales del log y con la clase `Progreso` real.
8. Que `PRÓXIMO` no anuncie un nombre que el paso 0 no pueda cumplir.

### Non-Goals

- Varios activos a la vez. El formato y el log por activo lo permitirían, pero la página muestra uno.
- `x5v5-loop` (un solo activo): solo se engancha `ejecutar_loops`.
- Publicarla en claude.ai.
- Verla desde el celular: "por ahora, solo Mac" (Mauricio, 2026-12-29). El servidor escucha solo en `127.0.0.1`; el celular sigue en E1 y E2.
- Validar que no haya otra sesión de loops corriendo: es C14 (Mauricio, 2026-12-29: "nunca debería ocurrir"). Mientras tanto el monitor supone una sola sesión de `/ejecutar_loops`.
- Tema claro. El tema es oscuro, sin selector.
- Tocar `X5V5_correr.py` o cualquier `X5V5_*` existente, aunque eso haría más fácil el monitor (por ejemplo, que `Progreso` escriba hora o un JSON).

## Alternatives Weighed

### Rechazadas por el autor

| Alternativa | Estado |
| --- | --- |
| Variante B (plana) | Rechazada por el autor: eligió la variante A, metálica y con perspectiva, el 2026-12-29. El documento no da otro motivo. |
| Logos reales de los activos | Rechazada por el autor: eligió insignias con el ticker. El documento solo dice que pasar a logos más adelante es cambiar el contenido de la insignia. |
| Publicarla en claude.ai | Rechazada por el autor: ahí la página solo cambia cuando se vuelve a publicar, y esto necesita leer archivos que cambian cada segundo. |
| Verla desde el celular por ahora | Rechazada por el autor: "por ahora, solo Mac" (2026-12-29). Queda para E1 y E2. |

### Surgidas de la revisión (sin decidir)

| Alternativa | Qué se gana | Qué cuesta |
| --- | --- | --- |
| **Fuente del estado.** (a) Diseño actual: `anotar` en cada fase. (b) Derivar del disco y de procesos, con una sola llamada por ciclo. (c) Híbrido: el log manda para el avance, `anotar` solo para `formulando` y `terminado` | (b) y (c) bajan turnos y tokens y no dependen de lo que recuerde el modelo tras compactar | (b) se acopla a nombres internos de `X5V5_correr` y necesita `pgrep`. (c) deja `cerrando` inferido del log (`n >= total`) |
| **Restante.** (a) El de tqdm. (b) Promedio acumulado. (c) Ventana reciente mezclada con la estimación previa, con histéresis y hora redondeada | (b) y (c) evitan que la hora de término salte 2 a 4 minutos | (c) es un estimador propio que mantener y probar; la histéresis oculta algo una desaceleración real |
| **`PRÓXIMO`.** (a) Un nombre (diseño actual). (b) Omitirlo en la primera versión. (c) Mostrar el conjunto empatado. (d) Función `elegir` compartida por la skill y la página | (b) y (c) no pueden anunciar mal. (d) hace que la predicción y la decisión sean el mismo código | (d) cambia el paso 0 del loop (decisión de diseño que le toca a Mauricio). (c) es menos limpio visualmente |
| **Ciclo de vida del servidor.** (a) `Popen` desacoplado con `monitor.pid` y `parar`. (b) Tarea `run_in_background` de la sesión. (c) Bind del puerto como candado con autoapagado por inactividad, sin pid ni `parar` | (b) no deja huérfano si la sesión se corta. (c) elimina pid, `parar`, propiedad y sus pruebas | (b) depende de cómo Claude Code trata los procesos y no cubre un `kill -9`. (c) deja un servidor vivo hasta que se apague solo. Hace falta un spike para elegir |
| **`loop_vivo.json`.** (a) Por activo, como en el documento. (b) Plano con `version` y campos de sesión reservados. (c) Eliminarlo en la primera versión | (b) es más simple de escribir y probar y deja lugar a C14. (c) deja solo log más inferencia | (b) migrar a `activos{}` si algún día hay varias sesiones. (c) pierde `formulando`, `proximo` y `terminado` |
| **Alcance de la primera entrega.** (a) Todo el diseño. (b) Tubería primero (función pura `estado()`, comando `estado` por consola, servidor, página plana) y cilindro como última capa. (c) Versión mínima: servidor idempotente, `/estado` desde la cola del log, una sola `index.html`, una línea en la skill | (b) hace que un fallo de CSS 3D no bloquee nada y deja `estado --json` reutilizable por E1 y E2. (c) cumple los 4 "Qué quiero" con menos piezas | (b) no entrega el giro hasta el final. (c) deja fuera `PRÓXIMO`, `ciclo`, fase `cerrando`, `parar`, y no cubre bien el estado falso por corte |
| **Rutas.** (a) En `config.py` (documento). (b) Constantes en el módulo con el parámetro `destino`, como los demás `X5V5_*` | (b) sigue el patrón del repo y permite las carpetas temporales de las pruebas | (a) obliga a tocar `config.py`, que el loop no puede editar |
| **Lista de activos del anillo.** (a) `ANILLO` en JS como única fuente. (b) `/estado` entrega orden, color y glifo | (a) una sola lista, geometría desde `ANILLO.length`. (b) un activo nuevo no requiere tocar la página | (b) duplica la fuente en Python y JS salvo que Python sea la única |

## Key Decisions & Staging for Next Steps

### Decisiones que le tocan al autor

Presentadas con la recomendación de la revisión.

**Estado al 2026-12-29.** La 4 la decidió Mauricio: la regla del próximo va en código, como ítem aparte (`[X5V5-C15]`); mientras tanto `PRÓXIMO` muestra "por definir" cuando hay empate, y C13 se cierra sin C15. Las demás son técnicas y quedan resueltas con la recomendación de la tabla (las resuelve Claude, como avisó en el chat; Mauricio no las objetó): 1, 2, 3, 5, 6, 7, 9, 10 y 11. La 8 sigue en parte abierta: el umbral de 5 minutos está confirmado para `corriendo`; los umbrales de `formulando` y de cierre se fijan después de medir su duración real (etapa 4).

| # | Decisión | Recomendación de la revisión |
| --- | --- | --- |
| 1 | Quién es la fuente del estado: `anotar` por fase, derivado del disco, o híbrido | Híbrido: log para el avance, `anotar` solo en el paso 0 (junto al `ls`) y al terminar. `cerrando` se infiere |
| 2 | Quién calcula los estados derivados (ámbar, fase efectiva, restante, término) | El servidor, con una función pura `estado(ahora, rutas)` con reloj inyectado; la página solo pinta y resta `termino - Date.now()` |
| 3 | Fórmula del restante | Promedio acumulado desde `n0`, mezclado con la estimación previa mientras `n` sea chico; parsear solo `n`, `total` y `elapsed` |
| 4 | `PRÓXIMO`: omitir, mostrar el empate o pasar la regla del paso 0 a código | Mostrar el conjunto empatado o "por definir"; `elegir` solo si Mauricio acepta cambiar el paso 0 (decisión de diseño) |
| 5 | Ciclo de vida del servidor | Hacer primero el spike (ver abajo) y decidir con su resultado. En cualquier caso: firma en `/salud`, verificación de identidad antes de matar, `iniciar` espera a que responda, autoapagado |
| 6 | `parar` baja siempre el del `monitor.pid`, o solo el propio | Siempre, tras verificar identidad (con una sola sesión, uno vivo al partir es de una sesión cortada) |
| 7 | Formato de `loop_vivo.json` y relación con C14 | Plano, con `version` y escritura atómica con merge; candado de C14 en otro archivo |
| 8 | Umbrales por fase y estado "sin señal" | Umbral propio en `formulando` y en cierre; "sin señal desde HH:MM" más largo (30 minutos a 1 hora); medir `formulando` y cierre antes de fijarlos |
| 9 | Regla de no frenar el loop | Escribirla en `ejecutar_loops/SKILL.md`: una falla del monitor no es error del ciclo; `anotar` y `parar` salen siempre con 0; aclarar que `X5V5_monitor.py` queda fuera de la regla "no tocar `X5V5_*`" o nombrarlo sin ese prefijo |
| 10 | Rutas en `config.py` o en el módulo | En el módulo, con `destino` |
| 11 | Orden y alcance de la entrega | Tubería primero, cilindro al final |

### Cambios al documento antes de construir

1. Corregir el ejemplo con una línea real de TSLA H045 (punto decimal) y una línea sintetizada con `tqdm.format_meter` para `s/corrida`. Alinear `tuplas`, `inicio` y el restante entre el JSON y el ejemplo.
2. Agregar contexto y glosario al principio (sesión, ciclo, pasos 0 a 4, corridas, hipótesis, los 8 activos).
3. Reordenar "Cómo funciona": piezas; tabla "qué muestra la página y de dónde sale cada dato (fuente, quién lo calcula, precedencia)"; fases; esquema de `loop_vivo.json` por fase con ejemplo en `formulando` y `corriendo`; ejemplo de `/estado` con los números del Ejemplo; arranque y parada.
4. Agregar "Riesgos y modos de falla" (tabla Falla, Qué se ve, Qué hace el monitor, Quién la arregla), una tabla "Decisiones" (cerradas con fecha y autor, abiertas marcadas) y una sección corta "Relación con C14, E1 y E2".
5. Convertir "Cómo se prueba" en criterios con pasa o falla, usando el Ejemplo como caso fijo: tabla de estados con reloj inyectado, ámbar en 4:59 y 5:01, `/estado` refleja una línea nueva en 4 s o menos, `git diff` vacío de los `X5V5_*` existentes, `lsof -i :PUERTO` vacío y sin `monitor.pid` tras `parar`. Para el paso 2, una captura por estado con un `/estado` servido desde archivo.
6. Unificar voz, IDs y siglas según las convenciones del proyecto.

### Orden de construcción propuesto

| Etapa | Qué | Compuerta |
| --- | --- | --- |
| 0 | Spike de ciclo de vida: `Popen` desacoplado frente a `run_in_background`, lanzado desde una llamada Bash real. Revisar si hay sandbox | La llamada vuelve en menos de 2 s, el proceso vive o muere con la sesión según lo decidido, el puerto abre sin permiso extra |
| 1 | Rutas y constantes (según decisión 10) | Prueba de que la ruta del log coincide con la de `Progreso` |
| 2 | Parser puro del log y prueba de contrato con `Progreso` real, con las 71 líneas reales como fixture | pytest en verde, incluidos `?`, `s/corrida`, `H:MM:SS` y línea parcial |
| 3 | `anotar` y lectura de `loop_vivo.json`, atómicos, con merge | pytest de la gramática y del ciclo de vida |
| 4 | `estado(ahora, rutas)` con la tabla de estados y el restante. Medir aquí cuánto dura `formulando` y el cierre en un activo real | Todos los casos de estados en verde |
| 5 | Servidor (`ThreadingHTTPServer`, `/estado`, `/salud`, estáticos con `directory=`), `iniciar` y `parar` | Puerto efímero y carpetas temporales; puerto ocupado, pid ajeno y pid viejo cubiertos; `parar` sin servidor no falla |
| 6 | Página plana con los estados y el aviso de falta de conexión, sobre un `/estado` servido desde archivos fijos | Una captura por estado |
| 7 | Cilindro, a partir del prototipo, con geometría derivada de la lista de activos | Giro por el camino corto con n = 8 y n = 9 |
| 8 | "Skill de mentira" que llame a `anotar` con dos activos y líneas de log inventadas | Giro y ámbar al minuto 5 sin gastar una corrida real |
| 9 | Editar `ejecutar_loops/SKILL.md` (lo único que toca el loop vivo), con la regla de no frenar el loop | Prueba real con `/ejecutar_loops TSLA 2` y lista de chequeo para Mauricio |

### Ítems que conviene anotar aparte (regla del TO DO que se abre)

- Spike del ciclo de vida del servidor (etapa 0), si no se hace dentro de C13.
- Si el autor acepta la función `elegir`, un ítem propio (cambia el paso 0 del loop).
- Medir la duración real de `formulando` y del cierre, para fijar los umbrales de ámbar.
- Ajustar C14 a lo que resuelva C13 sobre `loop_vivo.json` (candado en otro archivo, o campos de sesión reservados) y a que `X5V5_monitor.py` no cuente como sesión.
- Corregir la frase de E1 y E2 en el documento si structural tiene razón.
