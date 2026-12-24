---
name: ejecutar_loops
description: Loop de X5 v5 sobre todos los activos. En cada ciclo elige un activo, formula una hipótesis, corre el backtesting, la carga al panel y vuelve a elegir. Con un activo como argumento (/ejecutar_loops BTCUSD) hace lo mismo solo para ese. Usar cuando el usuario invoque /ejecutar_loops o pida "corre los loops".
---

# ejecutar_loops

Argumentos: `[ACTIVO] [N]`. Sin `ACTIVO` se elige uno en cada ciclo; con `ACTIVO` todos los ciclos son de ese. `N` es cuántos ciclos hacer en total; sin `N`, sigue hasta que Mauricio diga que pare o haya un error sin resolver.

El procedimiento de cada ciclo es el de `x5v5-loop`. Lee `.claude/skills/x5v5-loop/SKILL.md` antes del primer ciclo (y de nuevo si el contexto se compactó). Sus reglas valen igual, con un cambio: aquí la sesión pasa por varios activos, de a uno por ciclo. "No tocar otro activo" significa no tocar uno distinto del elegido en ese ciclo.

## Un ciclo

**0. Elegir activo** (se salta si vino como argumento).

```
for d in X5/v5/hipotesis/*/; do echo "$(basename $d) $(ls $d | grep -c '^H[0-9]*\.py$')"; done | sort -k2 -n
```

- Gana el que tiene menos hipótesis.
- Si empatan, gana el de más potencial: aquel cuya última hipótesis quedó como la mejor (todavía está subiendo). Si eso no decide, el que lleva más tiempo sin un ciclo.
- Si Mauricio dice que hay otra sesión corriendo un activo, ese se salta.

No cuentes por qué elegiste ese activo: queda en la línea del ciclo (ver paso 2).

**1. Definir la hipótesis.** Pasos 1 y 2 de `x5v5-loop` para ese activo. La hipótesis sale de los datos y la memoria de ese activo. No se copia la idea que funcionó en otro. Si la memoria dice que sigue `correr` o `analizar`, no formules: pasa directo al backtesting.

**2. Línea del ciclo.** Con la hipótesis ya revisada (`revisar` pasó) y antes de correrla, escribe una sola línea:

```
ACTIVO - HIPÓTESIS (ID) - TUPLAS - TIEMPO ESTIMADO - HORA ESTIMADA DE TÉRMINO
```

Ejemplo: `TSLA - H003 - 12 - 1 min - 01:46`.

- `TUPLAS`: las iteraciones distintas que corre la hipótesis (combinaciones por semillas; una hipótesis sin variantes cuenta 1).
- `TIEMPO ESTIMADO`: tuplas por los segundos por corrida de la última hipótesis del activo (`segundos / corridas` en `resources/x5/v5/ACTIVO/H###/ejecucion.json`; si no hay, 10 s con 8 procesos), más unos 30 s de cierre (análisis, panel, resumen). Si el activo no tiene `ejecucion.json`, usa 10 s por corrida.
- `HORA ESTIMADA DE TÉRMINO`: la hora local de ahora (`date '+%H:%M'`) más el tiempo estimado.

Esa línea es todo lo que se reporta por ciclo. No resumas la hipótesis, los números ni el panel: ya quedan en la memoria, el `resumen.md` y el panel. Solo se dice algo más si hay un error sin resolver, algo bloqueado o una decisión que le toca a Mauricio.

**3. Backtesting.** Paso 3 de `x5v5-loop` (`X5V5_iteracion.py --activo ACTIVO`).

**4. Panel.** Paso 4 de `x5v5-loop`: publicar lo que falta y mandar los avisos.

**5. Repetir.** Vuelve al paso 0 sin esperar aprobación.

Si un ciclo falla, se aplica la sección "Errores" de `x5v5-loop`.
