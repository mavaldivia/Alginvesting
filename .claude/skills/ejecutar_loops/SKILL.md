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

Di en una línea cuál elegiste y por qué.

**1. Definir la hipótesis.** Pasos 1 y 2 de `x5v5-loop` para ese activo. La hipótesis sale de los datos y la memoria de ese activo. No se copia la idea que funcionó en otro. Si la memoria dice que sigue `correr` o `analizar`, no formules: pasa directo al backtesting.

**2. Backtesting.** Paso 3 de `x5v5-loop` (`X5V5_iteracion.py --activo ACTIVO`).

**3. Panel.** Paso 4 de `x5v5-loop`: publicar lo que falta y mandar los avisos.

**4. Repetir.** Vuelve al paso 0 sin esperar aprobación.

Si un ciclo falla, se aplica la sección "Errores" de `x5v5-loop`.
