# Monitor visual de los loops (X5V5-C13)

## Contexto

Para entender este documento sin haber leído el resto del proyecto:

- **Loops de X5 v5.** Una sesión de Claude Code que corre la skill `/ejecutar_loops` y va probando hipótesis de trading en simulación. No envía órdenes reales.
- **Ciclo.** Una vuelta de la skill. Tiene estos pasos (`.claude/skills/ejecutar_loops/SKILL.md`): paso 0 elegir el activo, paso 1 formular la hipótesis, paso 2 escribir la línea del ciclo (activo, hipótesis, tuplas, tiempo y hora estimada), paso 3 correr el backtesting (`X5V5_iteracion.py`, que también analiza, arma el panel y hace commit), paso 4 publicar el panel, paso 5 repetir.
- **Hipótesis.** Una idea que se prueba para un activo. Es un archivo `H###.py` (por ejemplo `H045`).
- **Corrida.** Una simulación completa de una combinación de parámetros. Una hipótesis lanza de decenas a 5.000 corridas, con 8 procesos en paralelo. En BTCUSD y ETHUSD una corrida dura unos 40 s por proceso; en los demás activos, entre 0,5 y 4 s.
- **Tuplas.** Las corridas programadas de la hipótesis. Es la misma cifra que el `total` de la barra de progreso.
- **Los 8 activos.** BTCUSD, ETHUSD, TSLA, GOOGL, NVDA, AMZN, MSFT y ANT.
- **Panel.** La página privada de claude.ai donde se comparan las hipótesis. El monitor de este documento es otra cosa: sigue el avance mientras el loop corre.
- **tqdm.** La biblioteca de Python que dibuja la barra de progreso de las corridas.
- **pid.** El número que el sistema le da a un proceso.

## Resumen

Una página local para seguir `/ejecutar_loops` de un vistazo. Arriba, un cilindro horizontal con una franja por activo: el activo en curso queda al frente y, cuando el loop pasa a otro, el cilindro gira solo. Abajo, el avance del activo en curso: barra, tiempo restante, hora de término y próximo.

Corre solo en el Mac y no se publica en claude.ai: ahí la página solo cambia cuando la vuelvo a publicar, y esto necesita leer archivos que cambian cada segundo. Parte y se baja con la skill.

El prototipo de las dos variantes está en `X5/verificaciones_v5/C13/` (`prototipo.html` y las capturas) y el boceto a mano en `docs/plans/img/x5v5_monitor_boceto.jpeg`. Una revisión con 7 lectores sin contexto (egm brainstorm, 2026-12-29) corrigió varias cifras y reglas de la primera versión de este documento: el resultado completo está en `concepts_brief.md`, en la raíz del proyecto.

## Qué quiero

- Ver qué activo está corriendo, sin abrir la terminal.
- Ver cuánto falta y a qué hora termina.
- Que al cambiar de activo se note (el giro).
- Que no toque los `X5V5_*` que ya existen ni cambie el resultado de ningún backtesting.
- Que la página no muestre un estado falso con confianza: si el dato es viejo o el servidor no responde, lo dice y deja de descontar el reloj.
- Que una falla del monitor nunca detenga ni cambie un ciclo del loop.

## Ejemplo con números

TSLA H045, con 2.013 corridas programadas. Son las 17:39:09 y la última línea de `resources/x5/v5/progreso.log` se escribió a las 17:39:05 (hora de modificación del archivo; la línea no trae hora). Es la línea 46 del log real de esa tanda, con la barra recortada:

```
TSLA H045:  67%|█████████▏ ...|  1355/2013 [07:42<08:16,  1.32corrida/s]
```

De esa línea el servidor toma solo tres números: 1.355 corridas hechas, 2.013 programadas y 07:42 transcurridos (462 s). Ignora el `08:16` y la tasa: tqdm calcula el restante con una media móvil que salta (en las líneas 42 a 46 dio 03:35, 06:29, 07:23, 04:49 y 08:16, y la tanda terminó 4:10 después de esa línea).

- Progreso: 1.355 / 2.013 = 0,673, o sea 67 %.
- Restante del backtesting: (2.013 − 1.355) × 462 / 1.355 = 224 s (3 m 44 s), el promedio de lo que llevan las corridas hechas.
- Más 30 s de cierre (análisis, panel y resumen, el margen que ya usa la línea del ciclo): 254 s a las 17:39:05.
- Hora estimada de término: 17:39:05 + 254 s = 17:43:19, que se muestra como 17:43.
- Tiempo restante en la página a las 17:39:09: 4 m 10 s. Después baja solo con el reloj de la página, hasta que llegue otra línea.
- Próximo: "por definir" (ver `[X5V5-C15]`).

Con BTCUSD o ETHUSD la línea trae `s/corrida` en vez de `corrida/s` (tqdm cambia de unidad cuando rinde menos de 1 corrida por segundo, por ejemplo `5.13s/corrida`), y el servidor la lee igual porque no usa la tasa.

## Cómo funciona

### Piezas

1. `resources/x5/v5/progreso.log`. Ya existe: la clase `Progreso` de `scripts/X5V5_correr.py` agrega una línea de tqdm cada 10 s o más, y solo cuando termina una corrida. Es un solo archivo para todos los activos, solo se agrega y nunca se trunca.
2. `resources/x5/v5/loop_vivo.json`. Lo escribe la skill con `X5V5_monitor.py anotar`, encadenado a comandos que ya ejecuta (sin turnos extra). Guarda lo que el log no sabe.
3. `scripts/X5V5_monitor.py`. Un servidor chico de la biblioteca estándar en `127.0.0.1`, con la función pura `estado(ahora, rutas)` que junta las dos fuentes, un endpoint `/estado`, un `/salud` y la página (`X5/v5/monitor/`). Es un script nuevo: no modifica ninguno de los `X5V5_*` que ya existen.

La página le pregunta a `/estado` cada 2 segundos. Todo lo derivado (estado, fase, restante, hora de término, aviso de falta de avance) lo calcula el servidor; la página solo pinta y resta `termino − hora actual`.

### Qué muestra la página y de dónde sale cada dato

| Dato | Fuente | Quién lo calcula | Si las fuentes se contradicen |
|---|---|---|---|
| Activo en curso | `loop_vivo.json` | `anotar` en el paso 0 | manda el archivo |
| Hipótesis | prefijo de la línea del log (`TSLA H045`) | servidor | manda el log |
| Corridas hechas y programadas | `n` y `total` de la línea del log | servidor | manda el log (`tuplas` no se guarda) |
| Progreso | `n / total` | servidor | |
| Tiempo restante | promedio acumulado desde `n0` (ver abajo) más 30 s de cierre | servidor | |
| Hora estimada de término | hora de la línea + restante | servidor | |
| Ciclo y `N` | `loop_vivo.json` | `anotar` lee el archivo y suma 1 | |
| Fase | `loop_vivo.json` y el log | servidor | `cerrando` se infiere cuando `n ≥ total` |
| Próximo | `proximo` de `loop_vivo.json`; si no hay, "por definir" | `[X5V5-C15]` | |
| Aviso de falta de avance | edad del dato más reciente | servidor | |

**El restante.** `n0` es el `n` de la primera línea de la tanda (distinto de 0 si la tanda se retomó). El restante del backtesting es `(total − n) × transcurrido / (n − n0)`. Mientras hayan pasado menos de 2 minutos o menos del 5 % de las corridas, se usa en su lugar la estimación que la skill anotó en el paso 2 (`estimado_s`) menos lo transcurrido.

**Filtro del log.** Se lee la cola del archivo (los últimos 64 KB, descartando la primera línea si hubo salto y la última si no termina en salto de línea) y se usa solo una línea del activo y la hipótesis que dice `loop_vivo.json`, escrita después de que partió la fase. Si no hay ninguna todavía, la página dice "preparando datos" en vez de mostrar el 100 % de la hipótesis anterior. Si el archivo tiene líneas y ninguna calza, dice "formato de progreso no reconocido".

### Fases

Lo que se guarda en `loop_vivo.json` y lo que muestra la página:

| Fase | Quién la anota | Qué muestra la página |
|---|---|---|
| `iniciando` | `iniciar`, al partir la skill (borra el estado de una sesión anterior) | "iniciando", barra sin porcentaje |
| `formulando` | `anotar --activo`, junto al primer comando que corre con el activo elegido (el estado de la memoria, paso 1), porque recién ahí se sabe cuál es | barra sin porcentaje, "definiendo hipótesis" en la cabecera y, destacado bajo la barra, con el tiempo que lleva (`[X5V5-C18]`) |
| `corriendo` | `anotar` en el paso 2, junto al `date` de la línea del ciclo | barra con n / total, restante y término |
| `cerrando` | nadie: se infiere (`n ≥ total`, o la carpeta `.H###.corriendo` ya no existe y está `H###/corrida.json`) | barra llena, "análisis, panel y resumen", sin aviso ámbar con el umbral de `corriendo` |
| `ciclo_listo` | `anotar` después del comando del paso 3 | "ciclo terminado, eligiendo el siguiente" |
| `terminado` | `parar`, con el motivo si hubo error | "loops detenidos a las HH:MM", sin giro |

El paso 3 es un solo comando que no devuelve el control a la skill entre la última corrida y el análisis, por eso `cerrando` se infiere y no se anota.

### Esquema de `loop_vivo.json`

Plano, con versión. Se escribe de forma atómica (archivo temporal y renombrar) y `anotar` mezcla lo que recibe con lo que ya había, conservando las claves que no conoce. Las horas van con zona (`-03:00`), no solo `HH:MM`.

En `formulando`:

```json
{"version": 1, "ciclo": 3, "n_ciclos": null, "activo": "TSLA", "fase": "formulando",
 "inicio_fase": "2026-12-29T17:29:40-03:00"}
```

En `corriendo`:

```json
{"version": 1, "ciclo": 3, "n_ciclos": null, "activo": "TSLA", "hipotesis": "H045", "fase": "corriendo",
 "inicio_fase": "2026-12-29T17:31:20-03:00", "estimado_s": 800, "proximo": null}
```

- `ciclo` lo suma `anotar` desde el archivo, no la memoria de la sesión. `n_ciclos` es el `N` de `/ejecutar_loops [ACTIVO] [N]` y se anota solo al partir.
- `inicio_fase` y el término estimado los calcula `anotar` con su propio reloj, a partir de `--estimado-s` (el tiempo que la skill ya calcula en el paso 2).
- `terminado` y `motivo` los escribe `parar`.
- El candado de `[X5V5-C14]` va en otro archivo; este solo sirve para mostrar.

### Lo que devuelve `/estado`

Con los números del ejemplo (las 17:39:09):

```json
{"ahora": "2026-12-29T17:39:09-03:00", "edad_dato_s": 4, "estado": "normal",
 "ciclo": 3, "n_ciclos": null, "activo": "TSLA", "hipotesis": "H045", "fase": "corriendo",
 "hechas": 1355, "total": 2013, "progreso": 0.673, "transcurrido_s": 462,
 "restante_s": 250, "termino": "2026-12-29T17:43:19-03:00", "proximo": null, "sin_avance_desde": null}
```

`estado` toma uno de estos valores: `normal`, `sin_avance` (ámbar, en `corriendo`), `sin_senal` (ámbar, en `formulando` o en el cierre), `detenido` y `sin_datos` (no hay `loop_vivo.json` o no se puede leer).

La página no recibe la lista de activos: el anillo vive en `monitor.js` y `/estado` solo entrega el nombre del activo en curso (uno desconocido se ignora).

### El cilindro

Anillo de franjas dibujado con CSS 3D (el estilo de perspectiva del navegador), como en la variante A del prototipo. La lista `ANILLO` de `monitor.js` fija el orden de los activos (el logo de cada uno está en `logos/{ACTIVO}.svg`); el ángulo es `360 / n` y el radio `H / (2 · tan(180 / n))`, con `n = ANILLO.length`, así que un activo nuevo entra agregándolo a esa lista y a nada más. Orden de arriba hacia abajo desde BTCUSD, el del prototipo: BTCUSD, TSLA, MSFT, GOOGL, NVDA, AMZN, ANT, ETHUSD. Los colores son la serie oscura de `X5/v5/panel/panel.css` (`--s1` a `--s8`).

Cada franja lleva el logo real del activo sobre una baldosa clara (decisión de Mauricio, 2026-12-29, después de ver el monitor andando; antes eran insignias con el ticker). Los SVG están guardados en `X5/v5/monitor/logos/` (la página no baja nada de internet; fuentes en su `README.md`) y, si falta uno, la franja muestra el ticker. Un activo nuevo necesita su `{ACTIVO}.svg` y su fila en `ANILLO`; una prueba avisa si `ANILLO` y `VALORES` de `config.py` no coinciden o falta un logo. El giro toma el camino más corto hasta el activo nuevo; con n = 8, un salto de 4 pasos tiene dos caminos iguales y se fija uno (hacia abajo).

Del prototipo no pasan a `index.html` los datos de mentira, el botón "Girar al siguiente", la variante B, los parámetros `?v=` y `?pos=` ni el ancho fijo de 1100 px.

### Arranque y parada

- `iniciar`: levanta el servidor en segundo plano, espera a que `/salud` responda (la respuesta lleva la firma `{"app": "x5v5_monitor", "pid": ...}`) y recién entonces abre `http://127.0.0.1:PUERTO/` en el navegador. Si ya hay uno que responde con esa firma, solo abre la página. Si el puerto lo usa otro programa, termina con un mensaje claro y no abre nada.
- `parar`: escribe `terminado` en `loop_vivo.json`, espera unos 6 segundos (tres sondeos de la página) para que se vea, y baja el servidor del `monitor.pid` después de comprobar que ese pid es un `X5V5_monitor.py` (`ps -p PID -o command=`). Si el pid viejo ya no existe, borra el archivo. La pestaña del navegador queda abierta con el último cuadro: el servidor no puede cerrarla.
- El servidor se apaga solo tras unas 3 horas sin cambios en el log ni en `loop_vivo.json`, para no quedar huérfano si la sesión se corta.
- El proceso se lanza con `subprocess.Popen` desacoplado (`start_new_session=True`, `stdin` en `DEVNULL`, salida a `monitor.log`, `close_fds=True`). El spike de la etapa 0 lo comprobó el 2026-12-29: ver más abajo.
- `iniciar`, `anotar` y `parar` salen siempre con código 0 y escriben el motivo por stderr si fallan: una falla del monitor no es un error del ciclo.

Servidor: `ThreadingHTTPServer` (un hilo por conexión, porque Chrome abre conexiones de más), sin registro de cada petición, con `Cache-Control: no-store`, sin CORS abierto, los archivos estáticos desde un directorio fijo y validando el encabezado `Host`.

## Riesgos y modos de falla

| Falla | Qué se ve | Qué hace el monitor | Quién la arregla |
|---|---|---|---|
| La sesión se corta sin escribir `terminado` (tope de uso, terminal cerrada, reinicio) | tras 5 minutos sin línea nueva en `corriendo`: "sin avance desde las HH:MM", en ámbar | no toca el loop y muestra el último dato con su edad | Mauricio retoma con `/ejecutar_loops`; `iniciar` reinicia el estado viejo |
| Mac dormido | el mismo ámbar, con la leyenda "el Mac pudo estar dormido" | igual | se resuelve al despertar |
| `formulando`, el cierre o el paso entre ciclos se alargan | "sin señal desde las HH:MM" en ámbar: a los 60 minutos en `formulando` y entre ciclos, a los 10 en el cierre (ver Decisiones) | igual | |
| El servidor del monitor se cae con la pestaña abierta | tras 3 sondeos fallidos (6 s): "sin conexión con el monitor, último dato a las HH:MM"; la cuenta regresiva se congela | la página deja de descontar el reloj | Mauricio o la skill (`iniciar`) |
| Servidor huérfano porque nadie llamó a `parar` | sigue vivo | se apaga solo a las 3 horas sin cambios; `iniciar` lo reutiliza si responde la firma | |
| Puerto ocupado por otro programa | `iniciar` avisa y no abre nada | el loop sigue | Mauricio cambia `MONITOR_PUERTO` |
| pid reutilizado por un proceso ajeno | nada | `parar` comprueba el comando del pid antes de matar | |
| Log vacío, inexistente, de otro activo o con formato desconocido | "preparando datos" o "formato de progreso no reconocido" | filtra por activo, hipótesis y hora de inicio de la fase | |
| Tanda cortada por el tope de 2 horas de la hipótesis (`n < total`, el 100 % nunca se escribe) | el restante no llega a 0 | tras la hora estimada muestra "pasada la hora estimada" | |
| `loop_vivo.json` corrupto | `sin_datos` | trata el archivo como ausente | `anotar` lo reescribe en el ciclo siguiente |
| `iniciar`, `anotar` o `parar` fallan | nada en el loop | código 0 y motivo por stderr | |
| Un error sin resolver detiene el loop y llama a `parar` | "loops detenidos a las HH:MM", con el motivo | el último cuadro queda en la pestaña | |

## Decisiones

Cerradas por Mauricio, todas el 2026-12-29:

| Decisión | Detalle |
|---|---|
| Variante A con logos reales | Cilindro metálico con perspectiva; el logo de cada activo sobre una baldosa clara (primero fueron insignias con el ticker; cambiado el 2026-12-29) |
| Solo Mac | El servidor escucha en `127.0.0.1`; el celular queda fuera |
| Sin publicar en claude.ai | La página lee archivos del Mac en vivo |
| Una sola sesión a la vez | La valida `[X5V5-C14]`, ítem aparte |
| Ámbar tras 5 minutos | "sin avance desde las HH:MM", en `corriendo` |
| La regla del próximo va en código | `[X5V5-C15]`, ítem aparte; hasta entonces `PRÓXIMO` dice "por definir" |

Técnicas, resueltas por Claude con la recomendación de la revisión (2026-12-29):

| Decisión | Elegido |
|---|---|
| Fuente del estado | Híbrida: el log manda para el avance; `anotar` solo en los pasos 0, 2 y 3, encadenado a comandos que ya existen; `cerrando` se infiere |
| Quién calcula lo derivado | El servidor, con `estado(ahora, rutas)` pura y el reloj inyectado |
| Fórmula del restante | Promedio acumulado desde `n0`; antes del 5 % o de 2 minutos, la estimación previa |
| Ciclo de vida del servidor | `Popen` desacoplado (resultado del spike); firma en `/salud`, identidad del pid antes de matar, `iniciar` espera la respuesta, autoapagado |
| `parar` | Baja siempre el del `monitor.pid`, después de verificarlo (con una sola sesión, un monitor vivo al partir es de una sesión que se cortó) |
| Formato de `loop_vivo.json` | Plano, con versión y escritura atómica con mezcla; el candado de C14 va aparte |
| Una falla del monitor | No es un error del ciclo: se escribe en `SKILL.md`. `X5V5_monitor.py` queda fuera de la regla "no tocar los `X5V5_*`" del loop |
| Rutas | Constantes dentro del módulo con el parámetro `destino` (como `X5V5_panel.py` y `X5V5_memoria.py`), no en `config.py`, que el loop no puede editar |
| Orden de entrega | La tubería primero y el cilindro al final |
| Umbrales de "sin señal" | 60 minutos en `formulando` y entre ciclos, 10 en el cierre. Medidos de forma indirecta con las tandas guardadas: entre el fin de una tanda y el inicio de la siguiente (formular, cerrar, cargar) hay una mediana de 13 minutos y un p90 de 65 en 60 tandas, con pausas incluidas; hasta el commit del ciclo pasan unos 5 s (19 ciclos), más 41 a 46 s del rehacer en BTCUSD y ETHUSD. Cuando el monitor lleve días corriendo, `inicio_fase` da la medida directa |

Abiertas: el valor de `MONITOR_PUERTO` (8765 por ahora; se cambia si choca con otro programa) y el intérprete de las llamadas (la skill usa `/opt/anaconda3/envs/revenAI/bin/python`; `anotar` es instantáneo y no necesita `caffeinate`).

## Qué queda fuera

- Varios activos a la vez: la página muestra uno. El log ya trae el activo en cada línea; si algún día corren varias sesiones, `loop_vivo.json` pasaría a un archivo por activo.
- `x5v5-loop` (un solo activo): solo se engancha `ejecutar_loops`.
- Publicarla en claude.ai, verla desde el celular y un tema claro.
- Modificar `X5V5_correr.py` o cualquier `X5V5_*` existente, aunque eso haría más fácil el monitor (por ejemplo, que `Progreso` escribiera la hora).

## Relación con otros ítems

- `[X5V5-C14]`: valida que no haya otra sesión. Su candado va en un archivo distinto de `loop_vivo.json`, y el servidor del monitor no cuenta como sesión.
- `[X5V5-C15]`: pasa la regla del paso 0 a una función. Cuando exista, `anotar` escribe `proximo` y la página lo muestra; hasta entonces `PRÓXIMO` dice "por definir".
- `[X5V5-E1]` y `[X5V5-E2]`: son los ítems de Orca en el celular. Este monitor no los reemplaza ni los continúa; es una página del Mac.

## Cómo se prueba

Cada criterio pasa o falla; el caso fijo es el ejemplo de arriba.

1. **Lector del log.** Con las 71 líneas reales de TSLA H045 como fixture: cada línea entrega el `n`, el `total` y el transcurrido esperados. Líneas inventadas con `tqdm.format_meter` para `s/corrida`, `?`, `H:MM:SS` y una línea cortada: las que son válidas se leen y la cortada se descarta.
2. **Contrato con `Progreso`.** Una instancia real de `Progreso` con un total sobre 1.000 y una tasa baja escribe líneas que el lector entiende. Si cambia tqdm o `Progreso`, falla esta prueba y no la página.
3. **`estado(ahora, rutas)` con el reloj inyectado.** Con el ejemplo: progreso 0,673, restante 250 s y término 17:43:19. Sin aviso a los 4 m 59 s de la última línea y ámbar a los 5 m 01 s. `formulando` sin línea, log de otra hipótesis ("preparando datos"), `n ≥ total` ("cerrando"), `terminado`, log vacío, log inexistente y `loop_vivo.json` corrupto.
4. **`anotar`.** Escritura atómica y mezcla (conserva claves desconocidas); con el archivo corrupto, sale con código 0.
5. **Servidor.** En un puerto efímero y con carpetas temporales: `/estado` refleja una línea nueva en 4 s o menos; puerto ocupado termina con mensaje y código 0; un pid ajeno no se mata; `parar` sin servidor no falla; tras `parar`, `lsof -i :PUERTO` no muestra nada y no queda `monitor.pid`.
6. **Los `X5V5_*` existentes no cambian.** `git diff` vacío sobre ellos en cada paso.
7. **Página.** Una captura por estado (normal, formulando, corriendo, cerrando, ámbar, sin conexión, terminado) con un `/estado` servido desde un archivo fijo, comparando el DOM. Que la barra avance sin recargar se comprueba con la página abierta y dos respuestas distintas de `/estado`, sin ningún `location.reload`.
8. **Cilindro.** Giro por el camino corto con n = 8 y con n = 9.
9. **Una skill de mentira.** Un script que llama a `anotar` con dos activos y escribe líneas de log inventadas: el cilindro gira y el ámbar sale al minuto 5, sin gastar una corrida real.
10. **Prueba real (la mira Mauricio).** `/ejecutar_loops TSLA 2`, con una lista de chequeo: la página se abre sola, muestra el activo en curso, avanza sin recargar y se baja al terminar.

## Resultado del spike (etapa 0, 2026-12-29)

Un servidor de prueba (`ThreadingHTTPServer` en `127.0.0.1`, puerto efímero) lanzado con `Popen` desacoplado desde una llamada de Bash real, con el intérprete de la skill (`/opt/anaconda3/envs/revenAI/bin/python`):

- La llamada volvió en 0,17 s (el lanzador esperó 0,11 s a que el puerto abriera).
- El proceso siguió vivo en la llamada siguiente y `/salud` respondió con su pid.
- El puerto abrió sin pedir ningún permiso y `lsof` mostró un solo proceso escuchando.
- `ps -p PID -o command=` devolvió la línea de comando completa, suficiente para comprobar que el pid es del servidor antes de bajarlo. Tras el `kill` el proceso desapareció y el puerto quedó libre.

Se descartó la tarea en segundo plano de la sesión: `Popen` funciona, no depende de cómo la herramienta trate los procesos de fondo y no despierta a la sesión cuando el servidor se apaga. No se probó qué pasa si la sesión se corta (el servidor queda huérfano y el autoapagado de 3 horas lo cubre) ni si otro modo de permisos de la sesión bloquea abrir el puerto.

## Orden de construcción

Estado al 2026-12-29: hechas las etapas 0 a 9 (la skill `ejecutar_loops` ya llama a `iniciar`, `anotar` y `parar`). Falta la prueba real, el criterio 10.

| Etapa | Qué | Compuerta |
|---|---|---|
| 0 | Spike del ciclo de vida: lanzar un servidor con `Popen` desacoplado desde una llamada de Bash real. **Hecho el 2026-12-29** | la llamada vuelve en menos de 2 s, el proceso vive después de la llamada y el puerto abre sin pedir permiso |
| 1 | Rutas y constantes dentro del módulo | la ruta del log coincide con la de `Progreso` |
| 2 | Lector del log y prueba de contrato | criterios 1 y 2 |
| 3 | `anotar` y lectura de `loop_vivo.json`; comando `estado` por consola | criterio 4 |
| 4 | `estado(ahora, rutas)`; medir cuánto duran `formulando` y el cierre en un activo real | criterio 3 y umbrales fijados |
| 5 | Servidor, `iniciar` y `parar` | criterio 5 |
| 6 | Página plana con todos los estados y el aviso de falta de conexión | criterio 7 |
| 7 | Cilindro, a partir del prototipo | criterio 8 |
| 8 | Skill de mentira | criterio 9 |
| 9 | Editar `ejecutar_loops/SKILL.md` (lo único que toca el loop vivo), con la regla de que una falla del monitor no frena el ciclo | criterio 10 |

**Dónde está cada criterio** (2026-12-29): 1 a 6 en `tests/test_x5v5_monitor.py` (25 pruebas, con el log real en `tests/fixtures/progreso_tsla_h045.log`); 7 en `X5/verificaciones_v5/C13/capturar_estados.py`, que deja una captura por estado en `estados/`; 8 en `prueba_cilindro.html`; 9 en `skill_de_mentira.py`. El 10, la prueba real, la mira Mauricio con `/ejecutar_loops TSLA 2`.

## Archivos

- Nuevos: `scripts/X5V5_monitor.py`, `tests/test_x5v5_monitor.py` (con las líneas reales del log como fixture), `X5/v5/monitor/index.html`, `monitor.css` y `monitor.js`.
- Editados: `.claude/skills/ejecutar_loops/SKILL.md`, `CLAUDE.md` (la entrada de `X5V5_monitor.py` en la tabla de scripts), `docs/context/decisiones.md` y `docs/tracking/todos.md`.
- Generados al correr: `resources/x5/v5/loop_vivo.json`, `monitor.pid` y `monitor.log`.
- Verificaciones en `X5/verificaciones_v5/C13/`: el prototipo y sus capturas, `capturar_estados.py`, `prueba_cilindro.html` y `skill_de_mentira.py`.
