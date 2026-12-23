# G1: prueba de extremo a extremo de X5 v5

Ítem `[X5V5-G1]`. Qué se quiere: BTCUSD y ETHUSD con su loop corriendo a la vez durante un día, y al final una lista con cada prueba de aceptación (PA1 a PA4), su evidencia y lo que no se pudo probar. PA5 (consultar desde Orca) queda en `[X5V5-E2]`.

El loop de cada activo es una sesión de Claude Code (`/x5v5-loop ACTIVO`). Yo no las lanzo: las dos corren en tu Mac, cada una en su terminal. La evidencia la junta `scripts/X5V5_g1_evidencia.py`, que solo lee el disco.

## Qué se comprueba

Cada fila sale en el informe con su estado: `ok`, `falla` o `no probado`. Que algo no se pudo probar no cuenta como falla, pero queda escrito.

| Prueba | Qué mira | De dónde sale |
|---|---|---|
| PA1 | 101 niveles y ocho elegibles | `tests/test_x5v5_niveles.py` (con `--pruebas`) |
| PA2 | Sin información futura y repetible con semilla fija | pruebas del repositorio; huella de cada archivo de cada corrida contra lo que ella anotó; `--repetir` rehace una corrida y compara |
| PA3 | Hora prevista y hora efectiva de cada actualización de niveles | `actualizaciones.parquet` de las corridas nuevas y `tests/test_x5v5_reloj.py` |
| PA4 | Hipótesis nuevas sin errores, cada una con la cuenta reiniciada, la mejor que se recupera tras una corrida inferior, y el reinicio del proceso | memoria de cada activo, curvas y las fotos de cada corte |
| G1 | Dura 24 horas, los dos loops con actividad a la vez, el panel al día, nada a medias, lo anterior y el tramo reservado sin tocar, y los loops que siguen tras un aviso sin leer | memoria, panel, `ejecucion.json` y el `git log` de las hipótesis |

Lo de "lo anterior sin tocar" y "siguen tras un aviso" es evidencia para PA5, pero PA5 se cierra en E2, que es donde se consulta desde Orca.

## Lo que el disco no dice

Dos cosas se declaran, no se miden:

- Que no hubo intervención mientras corría. Lo dices tú: ningún mensaje a las sesiones entre el lanzamiento y la hora de parar.
- Que el reporte quedó sin leer. Tampoco se ve en el disco. Lo que sí se ve es que cada loop siguió cerrando iteraciones después de su primer aviso.

## Antes de partir

1. Guardar lo que hay con `/guardar`, para que `git status` quede limpio. El loop hace commits solo de las hipótesis y sus sellos, y así se ve qué cambió durante el día.
2. Panel sin nada pendiente: `caffeinate -i /opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_panel.py pendiente` tiene que decir "Nada que publicar".
3. No copiar datos nuevos a `Data/` ni `Data_minuto/` durante la prueba. Cada corrida usa los datos que haya, y con datos distintos a mitad del día el `--repetir` no puede comparar.
4. Dos sesiones de Claude Code en la raíz del repo, una por activo, sin otra cosa corriendo en ellas.

## Ensayo corto (30 a 40 minutos)

Sirve para ver que todo el procedimiento funciona antes de gastar un día. Las hipótesis del ensayo son hipótesis de verdad: quedan en la memoria y en el panel.

```
caffeinate -i /opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_g1_evidencia.py inicio --prueba ensayo
```

En una sesión `/x5v5-loop BTCUSD 2` y en la otra `/x5v5-loop ETHUSD 2`, al mismo tiempo. Cuando las dos terminen:

```
caffeinate -i /opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_g1_evidencia.py informe --prueba ensayo --horas 0 --minimo 2 --pruebas
```

Con dos iteraciones por activo la fila de "a la vez" puede salir en `falla`, porque cada una dura poco y no alcanzan a coincidir. Eso no importa en el ensayo. Se mira que el informe corra completo, que cada fila diga algo que se entienda y cuánto dura una iteración, para elegir cuándo parar el día completo. Si el ensayo muestra un problema del procedimiento, se corrige antes de seguir.

## Lo que dejó el ensayo (2026-12-22)

Lo corrí yo, con dos agentes en paralelo, uno por activo, cada uno con `/x5v5-loop ACTIVO 2` y hipótesis de hasta 20 corridas. Informe en `resources/x5/v5/g1/ensayo/evidencia.md`.

- Salieron `ok` las pruebas de PA1 a PA4, `--repetir ETHUSD H000`, las hipótesis nuevas (2 por activo, sin errores), la cuenta reiniciada, la mejor tras una corrida inferior (BTCUSD 2 inferiores y ETHUSD 1, ninguna la movió), la integridad de 124 archivos, lo anterior sin tocar, el panel al día y nada a medias.
- "Los dos loops corrieron a la vez" salió `falla` con 18 % de cobertura: ETHUSD cerró sus 2 iteraciones en unos 3 minutos y BTCUSD en unos 6,5. En el día completo no debería pasar, y es lo que hay que mirar.
- "Un reporte sin leer" salió `falla` por un error de la comprobación, no del loop: el primer aviso de ETHUSD vino en su última iteración y no había nada después que mirar. La comprobación ahora dice `no probado` en ese caso y solo falla si un loop se paró más de una hora antes que el otro tras su aviso.
- El reinicio quedó `no probado`: el ensayo no cortó ningún proceso. Se prueba recién en el día.
- Cada iteración gastó entre 48.000 y 60.000 tokens y duró unos 3 minutos. A ese ritmo un día sin `N` son cientos de iteraciones por activo y el tope de uso del plan corta las sesiones mucho antes de las 24 horas.
- Los dos agentes publicaron el panel sin conflicto de versión, pero no a la vez, así que ese caso sigue sin probarse.
- El aviso de H020 de BTCUSD dijo "H015 nueva mejor" siendo que H015 ya era la mejor: el estado del resumen guardaba H019, de antes del cambio al criterio v3, y la primera iteración después del cambio avisa sola. Corregido en `[X5V5-G2]` (2026-12-22): un cambio de criterio o de pesos que mueve la mejor se anota sin avisar.
- Las sesiones de los agentes no tenían `PushNotification`, así que los avisos no salieron. Va con `[X5V5-E1]`.
- H021 de BTCUSD y su `sellos.json` quedan sin commit porque esa iteración no tuvo aviso. Es lo diseñado: los guarda `/guardar`.

## El día

Decidido el 2026-12-22: el día completo corre sin `N`, y los cortes que haga el tope del plan valen como el reinicio de la prueba. Con el ritmo del ensayo (unos 3 minutos y entre 48.000 y 60.000 tokens por iteración) las sesiones se van a cortar solas varias veces antes de las 24 horas.

1. Sacar la foto de partida y anotar la hora. Tiene que decir que no hay hipótesis abiertas ni corridas a medias.

```
caffeinate -i /opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_g1_evidencia.py inicio
```

2. Lanzar `/x5v5-loop BTCUSD` en una sesión y `/x5v5-loop ETHUSD` en la otra, sin `N`. No decirles nada más hasta la hora de parar.

3. Cada vez que una sesión se corte, por el tope del plan o por lo que sea, antes de relanzarla sacar la foto del corte, diciendo qué activo se cortó:

```
caffeinate -i /opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_g1_evidencia.py corte --cortado ETHUSD
```

   Esa foto queda con lo que dice el disco en ese momento: si había una hipótesis abierta o una corrida a medias (`.H0xx.corriendo`). Después relanzar con `/x5v5-loop ETHUSD`. Tiene que retomar desde el último paso confirmado, sin formular una hipótesis de más. Se pueden hacer varios cortes, cada uno queda en su archivo (`corte_1.json`, `corte_2.json`, ...).

   Si pasadas unas 12 horas el plan no ha cortado nada, cortar una sesión a mano. Lo mejor es hacerlo cuando haya una corrida a medias, así se prueba retomar a mitad de un paso:

```
pkill -f "X5V5_iteracion.py --activo ETHUSD"
```

   o cerrar la terminal de esa sesión. Después, la foto del corte y el relanzamiento, igual que arriba.

4. Reporte sin leer: durante todo el día no abrir `resumen.md` de ninguno de los dos activos, ni el panel, ni leer los avisos de las terminales. El loop avisa cuando hay una nueva mejor o cada 5 iteraciones, así que en un día debería haber varios.

5. A las 24 horas desde la partida, decirle a cada sesión que pare al terminar su iteración. Si hay una sesión recién relanzada, dejarla cerrar al menos una iteración antes de pararla: el informe pide que cada activo cortado cierre alguna después de su corte. Es lo único que se les dice, aparte de relanzarlas.

6. El informe:

```
caffeinate -i /opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_g1_evidencia.py informe --pruebas --repetir ETHUSD H000
```

   Escribe `resources/x5/v5/g1/dia/evidencia.md` y sale con código 1 si algo falló. Cuando termine, me avisas y yo analizo los resultados, completo la lista de abajo y te la dejo para que confirmes que el producto sirve.

Dos cosas que se declaran y no se miden: que no hubo intervención (relanzar una sesión cortada cuenta como parte de la prueba, nada más) y que el reporte quedó sin leer.

## Cómo se lee el informe

- `falla` es algo que se rompió: se investiga antes de cerrar G1.
- `no probado` es algo que la prueba no tuvo cómo mostrar. Por ejemplo, si ninguna corrida nueva fue inferior a la mejor del momento, no se vio la recuperación de la mejor tras una corrida mala; hay que decirlo, y si importa, repetir la parte que falta.
- Las filas de PA3 dicen qué Δ se vieron. Si todas las hipótesis del día usaron el mismo Δ, el cambio de frecuencia solo está respaldado por las pruebas del repositorio.

## Resultado

El día corrió 10 h 16 min de las 24 planeadas (2026-12-22 23:25 a 2026-12-23 09:41, hora de Santiago): lo cerré yo, no por una falla. Qué pasó durante el día está en `docs/tracking/done.md` (`[X5V5-G1b]`) y `docs/context/decisiones.md` (2026-12-23). El informe completo está en `resources/x5/v5/g1/dia/evidencia.md` (comando: `informe --pruebas --repetir ETHUSD H000`, con `--horas` y `--minimo` por defecto, para que la fila de 24 horas diga la verdad). Salieron 14 pruebas cumplidas, 3 falladas y 0 sin probar.

Antes de leerlo: una de las 17 filas salía `falla` por un error de la comprobación y no del loop, y se corrigió (`scripts/X5V5_g1_evidencia.py`, con su prueba). Comparaba la hora en que se armó el panel con la del último análisis, pero `X5V5_panel.py` no mueve esa hora cuando `meta.json` no cambia, y después de H058 de BTCUSD la mejor no cambió. El panel sí traía H059, H060 y H038. Ahora la fila mira lo que importa: que el panel tenga todas las hipótesis del disco, la misma mejor que la memoria y todo publicado.

### Lista de pruebas

| Prueba | Estado | Evidencia | Lo que no se pudo probar |
|---|---|---|---|
| PA1: 101 niveles y ocho elegibles | ok | Las 2 pruebas del repositorio (`test_x5v5_niveles.py`) pasan. | Solo está respaldada por esas pruebas: ninguna hipótesis del día pidió 101 niveles. |
| PA2: sin información futura, repetible con semilla fija | ok | 69 pruebas del repositorio pasan; rehacer ETHUSD H000 da los 3 archivos iguales; 494 archivos de las corridas del día tienen la huella que anotó cada corrida. | La repetición fue de H000, que es de una sola corrida. No repetí una de las hipótesis del día (traen variantes y semillas). |
| PA3: hora prevista y hora efectiva de cada actualización de niveles | ok, con una salvedad | 74 corridas del día, 14 Δ distintos (de 1 a 120 horas), así que el cambio de frecuencia sí se vio. 26 pruebas del repositorio pasan. | El mayor atraso salió 14.767 h (H035, H036 y H037 de BTCUSD). Lo miré: son hipótesis que no regeneran por tiempo si el precio bajó más de 5 %; el reloj marcó cada hora, y la regeneración efectiva llegó cuando el precio volvió a estar 5,08 % bajo el de la anterior. Es la regla de la hipótesis y no el reloj, pero la fila no distingue las dos cosas: que el reloj nunca se atrase solo lo respaldan las pruebas del repositorio y no el día. |
| PA4: hipótesis nuevas, cada una analizada y sin errores | falla | 74 hipótesis nuevas analizadas (BTCUSD 39 y ETHUSD 35); 2 quedaron abiertas (H061 y H039). 5 errores técnicos anotados: BTCUSD H028 y H061, ETHUSD H018 (dos veces) y H039. | Los 5 son `FueraDeLimites`: la política salió de su propio rango declarado (4 en la primera hora de datos, 2022-01-01, y H061 en 2023-11-07). Es el vigilante haciendo su trabajo, pero 5 en 76 intentos dice que la formulación todavía se equivoca con el rango. |
| PA4: cada hipótesis parte con la cuenta reiniciada | ok | 74 corridas nuevas parten con 3.000 USD. | |
| PA4: la mejor se recupera tras una corrida inferior | ok | BTCUSD: la mejor (H055) no se movió con 27 corridas inferiores; ETHUSD: la mejor (H037) tampoco, con 27. | |
| PA4: tras reiniciar el proceso se recupera la memoria, la mejor y lo que estaba abierto | ok, con una salvedad | Un corte (ETHUSD, 03:04 UTC): retomó H018 desde su corrida a medias y cerró 21 iteraciones después. | Fue un solo corte y lo provocó un error técnico. El tope del plan nunca cortó una sesión, BTCUSD no se cortó, y no probé el corte a mano ni el reinicio del Mac. |
| G1: dura 24 horas | falla | 10,2 h. | No se cumplió; no lo maquillo. |
| G1: los dos loops con actividad a la vez | ok | 95 % del tiempo, 49 cierres alternados. | |
| G1: un reporte sin leer no detiene los loops | ok | BTCUSD 17 avisos y 38 iteraciones cerradas después del primero; ETHUSD 12 avisos y 33. | El disco no dice si abrí `resumen.md` o el panel. Confirmado por mí (2026-12-23): no abrí `resumen.md` ni leí los avisos de las terminales; el panel sí lo miré cerca de un minuto, para validarlo, y el disco no dice cuándo. Los avisos al celular no salieron (las sesiones no tenían `PushNotification`; eso va con `[X5V5-E1]`). |
| G1: lo anterior y el tramo reservado sin tocar | ok | 26 corridas anteriores iguales; validación y reservado sin cambios. | |
| G1: el panel al día | ok | Mismas hipótesis y misma mejor que la memoria, sin avisos y todo publicado. | Con la corrección de la comprobación (arriba). |
| G1: nada a medias | falla | Quedaron `BTCUSD/.H061.corriendo` y `ETHUSD/.H039.corriendo`. | Es por haber parado a mano en medio de una iteración. Se retoman solas al relanzar cada loop, o se cierran sin tokens con `scripts/X5V5_iteracion.py --activo ACTIVO` (unos 20 y 35 minutos, en otro terminal). Se recomienda dejarlas como están, para que el disco quede como terminó el día. |

### Lo que se declara y no se mide

- Intervención: el loop de ETHUSD se detuvo solo a las 00:03 por el error técnico de H018; Claude corrigió el `H018.py` y lo relanzó a las 00:20, con mi autorización (foto `corte_1.json`). Aparte de eso, ninguna sesión recibió un mensaje (confirmado por mí, 2026-12-23).
- Conflicto de versión al publicar el panel: hubo uno (409) y se resolvió con `get_artifact` y un reintento. Es evidencia para `[X5V5-G3]`, que sigue abierto: ahí falta provocarlo a propósito y mirar que `publicacion.json` quede bien.

### Lo que sigue

- PA5 (consultar desde Orca sin detener la corrida) queda en `[X5V5-E2]`, y los avisos al celular en `[X5V5-E1]`.
- Las dos mejores del día (BTCUSD H055 y ETHUSD H037) no están validadas en el tramo reservado. Eso es `[X5V5-D6]`, `[X5V5-F7]` y `[X5V5-G4]`.
- Confirmo (2026-12-23) que el producto cumple mis expectativas hasta ahora. Me bastó un minuto en el panel para validarlo.
