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

El día se cerró a las 10 h 16 min de las 24 planeadas (2026-12-22 23:25 a 2026-12-23 09:41), por decisión de Mauricio. Qué pasó está en `docs/tracking/done.md` (`[X5V5-G1b]`) y `docs/context/decisiones.md` (2026-12-23). La lista de pruebas con su evidencia se llena en `[X5V5-G1]`, con la fila de 24 horas declarada como no cumplida.
