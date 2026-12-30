---
name: ejecutar_loops
description: Loop de X5 v5 sobre todos los activos. En cada ciclo elige un activo, formula una hipótesis, corre el backtesting, la carga al panel y vuelve a elegir. Con un activo como argumento (/ejecutar_loops BTCUSD) hace lo mismo solo para ese. Usar cuando el usuario invoque /ejecutar_loops o pida "corre los loops".
---

# ejecutar_loops

Argumentos: `[ACTIVO] [N]`. Sin `ACTIVO` se elige uno en cada ciclo; con `ACTIVO` todos los ciclos son de ese. `N` es cuántos ciclos hacer en total; sin `N`, sigue hasta que Mauricio diga que pare o haya un error sin resolver.

El procedimiento de cada ciclo es el de `x5v5-loop`. Lee `.claude/skills/x5v5-loop/SKILL.md` antes del primer ciclo (y de nuevo si el contexto se compactó). Sus reglas valen igual, con un cambio: aquí la sesión pasa por varios activos, de a uno por ciclo. "No tocar otro activo" significa no tocar uno distinto del elegido en ese ciclo.

## Una sola sesión

Antes de cualquier otra cosa (antes del monitor, que pisaría el estado de la otra sesión):

```
/opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_candado.py tomar --skill ejecutar_loops
```

- Si sale con error, hay otra sesión de loops o un backtesting corriendo (`[X5V5-C14]`). No partas: di el motivo que imprime (activo y hora de inicio) y termina. No llames al monitor ni a `soltar`.
- Al terminar o parar los loops, por cualquier motivo: `X5V5_candado.py soltar`, junto con el `parar` del monitor. Si la sesión se corta, no hay que hacer nada: el candado de una sesión que ya no existe no frena.

## Monitor

Una página local (`X5/v5/monitor/`, `[X5V5-C13]`, diseño en `docs/plans/x5v5_monitor.md`) sigue estos ciclos. Las llamadas son `/opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_monitor.py ...`, sin `caffeinate` (son instantáneas), y van pegadas a comandos que el ciclo ya ejecuta, para no gastar turnos.

- Antes del primer ciclo, con el candado ya tomado: `iniciar` (con `--n-ciclos N` si vino `N` y `--activo-fijo ACTIVO` si vino el activo). Levanta el servidor y abre la página.
- Al terminar o parar los loops, también ante un error sin resolver: `parar` (con `--motivo "..."` si hubo error).
- Una falla del monitor no es un error del ciclo. `iniciar`, `anotar` y `parar` salen siempre con código 0 y dejan el motivo por stderr. Si fallan, el ciclo sigue y se avisa en una línea. `X5V5_monitor.py` queda fuera de la regla de no tocar los `X5V5_*`: no lo corrijas aunque falle.

## Un ciclo

**0. Elegir activo** (se salta si vino como argumento).

```
/opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_proximo.py
```

El activo que imprime es el del ciclo (la regla está en el script, `[X5V5-C15]`). No cuentes por qué salió: queda en la línea del ciclo (ver paso 2).

**1. Definir la hipótesis.** Pasos 1 y 2 de `x5v5-loop` para ese activo. El primer comando con el activo elegido lleva delante `tomar --activo ACTIVO` (deja escrito qué se está corriendo; si falla, no sigas) y `anotar --activo ACTIVO`, que abre el ciclo en el monitor (fase `formulando`), también cuando la memoria dice que sigue `correr` o `analizar`:

```
/opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_candado.py tomar --skill ejecutar_loops --activo ACTIVO && /opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_monitor.py anotar --activo ACTIVO && caffeinate -i /opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_memoria.py --activo ACTIVO
```

Lo demás del paso, igual. La hipótesis sale de los datos y la memoria de ese activo. No se copia la idea que funcionó en otro. Si la memoria dice que sigue `correr` o `analizar`, no formules: pasa directo al backtesting.

**2. Línea del ciclo.** Con la hipótesis ya revisada (`revisar` pasó) y antes de correrla, escribe una sola línea:

```
ACTIVO - HIPÓTESIS (ID) - TUPLAS - TIEMPO ESTIMADO - HORA ESTIMADA DE TÉRMINO
```

Ejemplo: `TSLA - H003 - 12 - 1 min - 01:46`.

- `TUPLAS`: las iteraciones distintas que corre la hipótesis (combinaciones por semillas; una hipótesis sin variantes cuenta 1).
- `TIEMPO ESTIMADO`: tuplas por los segundos por corrida de la última hipótesis del activo (`segundos / corridas` en `resources/x5/v5/ACTIVO/H###/ejecucion.json`; si no hay, 10 s con 8 procesos), más unos 30 s de cierre (análisis, panel, resumen). Si el activo no tiene `ejecucion.json`, usa 10 s por corrida.
- `HORA ESTIMADA DE TÉRMINO`: la hora local de ahora (`date '+%H:%M'`) más el tiempo estimado. El comando del `date` lleva delante `anotar --hipotesis`, con el tiempo estimado en segundos (`SEGUNDOS`), que pasa el monitor a la fase `corriendo`:

```
/opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_monitor.py anotar --hipotesis H### --estimado-s SEGUNDOS; date '+%H:%M'
```

Esa línea es todo lo que se reporta por ciclo. No resumas la hipótesis, los números ni el panel: ya quedan en la memoria, el `resumen.md` y el panel. Solo se dice algo más si hay un error sin resolver, algo bloqueado o una decisión que le toca a Mauricio.

**3. Backtesting.** Paso 3 de `x5v5-loop` (`X5V5_iteracion.py --activo ACTIVO`), con `anotar --fin-ciclo` pegado detrás. Así el monitor sabe que el ciclo terminó y el código de salida de la iteración no se pierde (tampoco en segundo plano):

```
caffeinate -i /opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_iteracion.py --activo ACTIVO; rc=$?; /opt/anaconda3/envs/revenAI/bin/python scripts/X5V5_monitor.py anotar --fin-ciclo; exit $rc
```

**4. Panel.** Paso 4 de `x5v5-loop`: publicar lo que falta y mandar los avisos.

**5. Repetir.** Vuelve al paso 0 sin esperar aprobación.

Si un ciclo falla, se aplica la sección "Errores" de `x5v5-loop`.
